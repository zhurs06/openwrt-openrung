#!/usr/bin/env python3
"""Enable VLESS smux only for relays advertising signed multiplex capability."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
schema = root / "brokerapi/relay_schema.go"
source = schema.read_text(encoding="utf-8")
anchor = '\tWSSFronts        []RelayWSSFront `json:"wss_fronts,omitempty"`\n'
replacement = anchor + '\t// MultiplexCapable is trusted only because the relay descriptor is broker-signed.\n\t// Older brokers omit it, which deliberately keeps ordinary VLESS transport.\n\tMultiplexCapable bool `json:"multiplex_capable,omitempty"`\n'
if source.count(anchor) != 1:
    raise SystemExit(f"relay schema patch anchor mismatch: {source.count(anchor)}")
schema.write_text(source.replace(anchor, replacement, 1), encoding="utf-8")

target = root / "connectcore/client/singbox_config.go"
source = target.read_text(encoding="utf-8")
start = source.find('"outbounds": []any{')
end = source.find('\n\t\t"route": buildRouteConfig(input, probeSuffixes),', start)
if start < 0 or end < 0:
    raise SystemExit("could not locate outbound config block")
block = source[start:end]
if block.count('"packet_encoding": "xudp"') != 1 or block.count('"type": "direct"') != 1:
    raise SystemExit("unexpected VLESS outbound block; refusing patch")
newblock = '''"outbounds": []any{
\t\t\tbuildVLESSOutbound(input, serverHost, serverPort),
\t\t\tmap[string]any{"type": "direct", "tag": "direct"},
\t\t\tmap[string]any{"type": "block", "tag": "block"},
\t\t},'''
source = source[:start] + newblock + source[end:]
helper_anchor = '\n// buildInbound constructs the single inbound for the requested mode.'
helper = '''
// buildVLESSOutbound enables smux only when the broker-signed relay descriptor
// explicitly advertises support. Missing capability metadata from older brokers
// remains compatible and uses ordinary VLESS transport.
func buildVLESSOutbound(input SingBoxConfigInput, serverHost string, serverPort int) map[string]any {
\toutbound := map[string]any{
\t\t"type": "vless", "tag": "proxy", "server": serverHost,
\t\t"server_port": serverPort, "uuid": input.Relay.ClientID,
\t\t"flow": input.Relay.Flow, "network": "tcp", "packet_encoding": "xudp",
\t\t"tls": map[string]any{
\t\t\t"enabled": true, "server_name": input.Relay.ServerName,
\t\t\t"utls": map[string]any{"enabled": true, "fingerprint": "chrome"},
\t\t\t"reality": map[string]any{"enabled": true, "public_key": input.Relay.RealityPublicKey, "short_id": input.Relay.ShortID},
\t\t},
\t}
\tif input.Relay.MultiplexCapable {
\t\toutbound["multiplex"] = map[string]any{
\t\t\t"enabled": true, "protocol": "smux",
\t\t\t"max_connections": 4, "min_streams": 4, "padding": false,
\t\t}
\t}
\treturn outbound
}
'''
if source.count(helper_anchor) != 1: raise SystemExit("buildInbound helper anchor mismatch")
source = source.replace(helper_anchor, "\n"+helper+helper_anchor, 1)
target.write_text(source, encoding="utf-8")

test = root / "connectcore/client/multiplex_test.go"
if test.exists(): raise SystemExit("refusing to overwrite existing multiplex regression test")
test.write_text("""package client

import (
    "encoding/json"
    "testing"
    "time"
)

func TestOpenWrtVLESSMultiplexRequiresSignedRelayCapability(t *testing.T) {
    now := time.Date(2026, 6, 11, 12, 0, 0, 0, time.UTC)
    cases := []struct { name string; capable, wantMux bool }{
        {name: "legacy or unknown relay defaults to ordinary transport"},
        {name: "broker-attested relay enables smux", capable: true, wantMux: true},
    }
    for _, tc := range cases {
        t.Run(tc.name, func(t *testing.T) {
            relay := validRelay(now)
            relay.MultiplexCapable = tc.capable
            cfg, err := BuildSingBoxConfig(SingBoxConfigInput{Relay: relay})
            if err != nil { t.Fatalf("build sing-box config: %v", err) }
            var decoded map[string]any
            if err := json.Unmarshal(cfg, &decoded); err != nil { t.Fatalf("decode config: %v", err) }
            proxy := decoded["outbounds"].([]any)[0].(map[string]any)
            mux, exists := proxy["multiplex"].(map[string]any)
            if !tc.wantMux {
                if _, exists := proxy["multiplex"]; exists { t.Fatalf("unknown relay must not receive forced mux: %#v", proxy["multiplex"]) }
                return
            }
            if !exists || mux["enabled"] != true || mux["protocol"] != "smux" { t.Fatalf("attested relay should use smux: %#v", proxy) }
            if mux["max_connections"] != float64(4) || mux["min_streams"] != float64(4) || mux["padding"] != false { t.Fatalf("unexpected smux settings: %#v", mux) }
        })
    }
}
""", encoding="utf-8")
