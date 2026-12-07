---
name: wechat-delivery
description: Use when preparing WeChat batches or fixing failed sends.
version: 2.0.0
metadata:
  aliases:
  - weixin-presend-gate
  - weixin-media-fallback
---


# WeChat delivery

## Shared transport envelope and verification

Discover the actual transport/send-result schema and destination. Read the configured limits and recent measured behavior before sending. The inherited observation was loss at ten messages; use **one conservative budget of six total message units**, capped further by the configured/measured transport limit. Six is a local operating budget, not a WeChat service guarantee; target-host measurement is unverified (2026-10-28). The text budget is at most 2000 Python characters only if that matches the configured adapter's unit; UTF-16/byte-counting adapters need their own lower measured cap. Count every resulting text chunk, attachment, fallback URL and gate report. Keep the gate report inside one counted text unit where possible.

1. Draft all outgoing units and their purposes. Remove duplicates and routine process/retry noise; retain conclusions, artifact handles, evidence caveats and next actions. Aim for one concise summary plus one bundled attachment. Save the exact plan/destination and a unique delivery ID in the task log.
2. Validate local files (size, actual type, archive/PDF parse as applicable), hash them and gate the full plan with `scripts/check_envelope.py plan.json`. That script checks the configured character/chunk count, attachment existence and all overhead; it does not authorize or send anything. Use the transport's actual measured envelope; missing measurements must remain visible.
3. Send within the user's authorized scope and destination. Record per-unit receipt/message ID and status: confirmed, failed or unknown. An accepted API response is not necessarily recipient receipt. On ambiguous timeout, inspect delivery history/status before retrying; retry only missing units, at most once after the measured cooldown. Never regenerate a valid artifact to repair transport.
4. If media fails but text works, inspect supported gateway logs/status for rate-limit versus CDN/upload errors and local-file validity. Logs without success are inconclusive; do not assert an outage from silence alone. Avoid competing concurrent retries.
5. For fallback links, use an already authorized storage destination with known access/expiry. Bundle related files if useful, upload, then **full GET and byte compare** against the source (e.g. `curl --fail --location --max-time 60 URL --output downloaded.bin`, then `cmp downloaded.bin original`). HEAD/Content-Length is insufficient. Report link scope/expiry and verification; no provider promises permanent availability or guaranteed text delivery. An unknown upload result needs readback before another upload/send.

## Variants and triggers

- **weixin-presend-gate** — “WeChat 发前审核 / multi-message report / digest”: run the plan/filter/merge/count steps before send; include a compact count and dropped-duplicates note within the counted envelope. Large reports belong in attachments.
- **weixin-media-fallback** — “没收到 / 又没发过来 / attachment disappeared / text works but media fails”: diagnose, check prior delivery IDs, reuse the verified file and use one authorized verified-link fallback. Report the observed failure and unresolved delivery status honestly.

WhatsApp pairing/session limits belong to the hermes-messaging-gateway internal adapter and must not inherit this WeChat envelope. This skill does not assume Hermes `MEDIA:` syntax exists on another runtime.

## Plan input schema

Copy [the plan example](examples/plan.json) and fill its null values only after adapter measurement/config inspection. `measured_message_limit` and `measured_char_limit` are positive integers; `measurement_date` records the check. `messages` contains `{kind:"text", text:...}` or `{kind:"attachment", path:...}` objects. `additional_transport_units` is a nonnegative integer for overhead not already in those messages. Unknown measurements fail the gate; an empty or oversized plan cannot pass.
