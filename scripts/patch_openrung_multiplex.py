#!/usr/bin/env python3
"""Enable conservative sing-box multiplexing on the OpenRung VLESS proxy outbound."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
target = root / "connectcore/client/singbox_config.go"
source = target.read_text(encoding="utf-8")
anchor = '\t\t\t\t"packet_encoding": "xudp",\n'
replacement = anchor + '''\t\t\t\t"multiplex": map[string]any{
\t\t\t\t\t"enabled":        true,
\t\t\t\t\t"protocol":       "smux",
\t\t\t\t\t"max_connections": 4,
\t\t\t\t\t"min_streams":    4,
\t\t\t\t\t"padding":        false,
\t\t\t\t},
'''
if source.count(anchor) != 1:
    raise SystemExit(f"multiplex patch anchor mismatch: {source.count(anchor)}")
target.write_text(source.replace(anchor, replacement, 1), encoding="utf-8")

test = root / "connectcore/client/multiplex_test.go"
if test.exists():
    raise SystemExit("refusing to overwrite existing multiplex regression test")
test.write_text("""package client

import (
    "encoding/json"
    "testing"
    "time"
)

func TestOpenWrtVLESSMultiplexEnabledByDefault(t *testing.T) {
    cfg, err := BuildSingBoxConfig(SingBoxConfigInput{Relay: validRelay(time.Date(2026, 6, 11, 12, 0, 0, 0, time.UTC))})
    if err != nil {
        t.Fatalf("build sing-box config: %v", err)
    }
    var decoded map[string]any
    if err := json.Unmarshal(cfg, &decoded); err != nil {
        t.Fatalf("decode sing-box config: %v", err)
    }
    outbounds := decoded["outbounds"].([]any)
    proxy := outbounds[0].(map[string]any)
    mux, ok := proxy["multiplex"].(map[string]any)
    if !ok {
        t.Fatalf("VLESS proxy outbound has no multiplex config: %#v", proxy)
    }
    if mux["enabled"] != true || mux["protocol"] != "smux" {
        t.Fatalf("multiplex must be enabled with smux: %#v", mux)
    }
    if mux["max_connections"] != float64(4) || mux["min_streams"] != float64(4) {
        t.Fatalf("unexpected conservative multiplex limits: %#v", mux)
    }
    if mux["padding"] != false {
        t.Fatalf("padding must remain disabled for compatibility: %#v", mux)
    }
}
""", encoding="utf-8")
print("OpenRung VLESS multiplex patch and regression test applied.")
