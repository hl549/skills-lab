# WeChat media delivery failures (diagnose, don't blindly resend)

Incident 2026-08-21: user reported three times that figures were not received. Root cause found via gateway log — **not** a figure problem.

## Symptom pattern
- Agent sends `MEDIA:/path/figure.png`; text part of the message arrives, image does not.
- User: "没有收到" / "没收到图片".

## Diagnosis order (encode this in SKILL.md Pitfall #5 if you can patch it)
1. First report → resend the SAME `MEDIA:` path once only. Do NOT regenerate unless content was wrong.
2. Second non-delivery report → check the log BEFORE any further attempt:
   ```
   journalctl --user -u hermes-gateway.service --since "30 min ago" | grep -iE "send_document|CDN upload|Failed to send image"
   ```
   Key error shape (2026-08-21, all 5 attempts failed this way):
   ```
   ERROR gateway.platforms.weixin: [Weixin] send_document failed to=o9cq...: CDN upload HTTP 500:
   ERROR gateway.platforms.base: [Weixin] Failed to send image: CDN upload HTTP 500:
   ```
3. If `CDN upload HTTP 5xx` appears on every attempt, the WeChat CDN is rejecting uploads **server-side for this account**. Evidence it's not local:
   - All sizes fail — even a ~600-byte test PNG generated with PIL fails identically (size/format are ruled out).
   - CDN hosts are reachable from the host: `curl -o /dev/null -w '%{http_code}' https://novac2c.cdn.weixin.qq.com/` → 4xx is normal for a bare request (host up); DNS resolves to weixin.qq.com IPs.
   - Local regression ruled out by `git diff gateway/platforms/weixin.py` — any local patches (e.g. the 2026-08-18 cooldown wait-out patch) only touch text-send rate-limit paths, not `_send_file`/`_upload_ciphertext`.
4. Correct user-facing response: plain statement that WeChat's media-upload endpoint is returning server errors right now; **text messages still work**; figures will deliver once the WeChat side recovers. Offer to retry later or send via another channel (e.g. WhatsApp home channel). Do NOT keep resending — each attempt just logs another 500.

## Adapter internals (why the log lines look like this)
`WeixinAdapter._send_file` flow: read file → `_get_upload_url` (iLink API, AES key + md5) → `_aes128_ecb_encrypt` → POST ciphertext to CDN (`_upload_ciphertext`, 120 s timeout) expecting `x-encrypted-param` header. Any non-200 raises `CDN upload HTTP {status}` which bubbles up as the SendResult error quoted in base.py ("Failed to send image"). No retry logic exists around the CDN POST — a transient server-side 5xx window fails every attempt within it.

## Recovery check (before re-attempting delivery later)
```
journalctl --user -u hermes-gateway.service --since "10 min ago" | grep -c "CDN upload HTTP"
```
Zero new errors after one successful small test image = CDN recovered; then deliver the real figures.
