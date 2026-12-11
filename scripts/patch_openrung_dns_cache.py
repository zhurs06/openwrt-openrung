#!/usr/bin/env python3
"""Explicitly enable sing-box's bounded, TTL-respecting DNS response cache."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
target = root / "connectcore/client/singbox_config.go"
source = target.read_text(encoding="utf-8")
old = '''\t\tdns := map[string]any{
\t\t\t"servers": dnsServerObjects(dnsServers),
\t\t\t"final":   "dns-0",
\t\t}'''
new = '''\t\tdns := map[string]any{
\t\t\t"servers":        dnsServerObjects(dnsServers),
\t\t\t"final":          "dns-0",
\t\t\t"disable_cache":  false,
\t\t\t"disable_expire": false,
\t\t\t"cache_capacity": 4096,
\t\t}'''
if source.count(old) != 1:
    raise SystemExit(f"DNS cache patch anchor mismatch: {source.count(old)}")
target.write_text(source.replace(old, new, 1), encoding="utf-8")

test = root / "connectcore/client/dns_cache_test.go"
if test.exists():
    raise SystemExit("refusing to overwrite existing DNS cache test")
test.write_text("""package client

import "testing"

func TestOpenWrtDNSCacheEnabledAndTTLExpiryPreserved(t *testing.T) {
    dns := buildDNSConfig(SingBoxConfigInput{DNSShape: DNSShapeTCPProxied}, []string{"1.1.1.1", "8.8.8.8"}, nil)
    if disabled, ok := dns["disable_cache"].(bool); !ok || disabled {
        t.Fatalf("DNS response cache must be enabled by default: %#v", dns["disable_cache"])
    }
    if disabled, ok := dns["disable_expire"].(bool); !ok || disabled {
        t.Fatalf("DNS TTL expiration must remain enabled: %#v", dns["disable_expire"])
    }
    if capacity, ok := dns["cache_capacity"].(int); !ok || capacity != 4096 {
        t.Fatalf("expected bounded 4096-entry cache, got %#v", dns["cache_capacity"])
    }
}
""", encoding="utf-8")
print("OpenRung DNS cache patch and regression test applied.")
