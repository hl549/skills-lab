> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# Gateway outbound-egress failure — "inbound alive, outbound dead" diagnosis

When several gateway platforms that talk to ONE vendor (e.g. weixin iLink + QQ → Tencent 43.x overseas CDN pods) all lose outbound at the same moment while inbound polling keeps working, suspect a network egress-path problem, not gateway/config/token.

## Verified triage sequence (worked 2026-09-07, eduroam case)
1. **Split inbound vs outbound**: check last `inbound from=` in `~/.hermes/logs/gateway.log` + mtime of `~/.hermes/weixin/accounts/*.sync.json`. Sync file still updating = poller alive = channel NOT down. Outbound death shows as repeating `send chunk failed ... attempt=N/5` / `send failed` loops.
2. **Control test**: `curl` a neutral host (example.com/google) AND the vendor domain. Neutral OK + vendor 10s timeout = path-specific egress block (corporate/eduroam Wi-Fi, new-lease filtering), not total outage.
3. **Correlate start time** with network events: `journalctl` for NetworkManager-dispatcher, tailscaled `LinkChange`, wpa_supplicant reauth around the first failure (here: eduroam re-lease 19:21–23 introduced a new secondary IP `/32` right as outbound failed at 19:20).
4. **Find the gateway's source IPs**: `ss -tnp | grep <vendor-IP>` — long-lived keep-alive connections expose their local source IP. Kernel now sources NEW connections from the newest lease IP; old keep-alives still carry the poller (explains the asymmetric symptom).
5. **A/B the source IP (decisive)**:
   ```bash
   curl --interface <good_ip> --max-time 9 -sS -o /dev/null -w "%{http_code} t=%{time_total}\n" https://<vendor>/
   curl --interface <bad_ip>  --max-time 9 -sS -o /dev/null -w "%{http_code} t=%{time_total}\n" https://<vendor>/
   ```
   Repeat 2–3×. Here: 3/3 good-IP → 404 in 0.7s (server answered), bad-IP → 000/timeout. Also test via tailscale interface to rule that path in/out.
6. **TCP-OK-but-TLS-hangs signature**: `bash -c 'echo > /dev/tcp/<ip>/443'` succeeds while `curl` hangs after "Client hello" and `openssl s_client` produces no CERTIFICATE — consistent with egress filtering mid-handshake.
7. **Fix candidates**:
   - Re-lease the Wi-Fi (reconnect eduroam / switch to phone hotspot) so the bad secondary IP disappears — simplest, no root needed.
   - Pin egress source for the vendor range: `sudo ip route add 43.0.0.0/8 via <default-gw> dev <iface> src <good_ip> table 220` (+ check `ip route get <vendor-ip>` to see which table — this host also has a `main` table route; add to both). Revert: `sudo ip route del 43.0.0.0/8 table 220`. ⚠️ SUDO requires interactive password — headless agent sessions CANNOT run it; hand the one-liner to the user. (Route-pin variant was approved by user but NOT yet confirmed working at session end; the re-lease alternative was also on the table.)
8. **After the path is fixed, SIGUSR1 the gateway** (`kill -USR1 $(cat ~/.hermes/gateway.pid)`) — the in-process connection pool keeps reusing connections bound to the bad source; only re-established connections pick up the new route.

## Red flags that mark this class (vs token/pairing/rate-limit issues)
- Multiple platforms to one vendor down simultaneously.
- Inbound still flowing (inbound + sync.json fresh) while outbound retries loop.
- Vendor IPs identical across 8.8.8.8 / 1.1.1.1 / 223.5.5.5 (CDN serves the same overseas pod IPs) → not a DNS problem.
- Host has several source IPs (DHCP secondary `/32`, tailscale, lo alias) and new connections source from the newest one.
