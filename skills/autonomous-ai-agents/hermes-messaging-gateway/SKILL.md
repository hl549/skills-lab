---
name: hermes-messaging-gateway
description: Use when configuring Hermes messaging gateways.
version: 2.0.0
category: hermes-internal
---



# Hermes messaging gateway — internal only

Category: hermes-internal. Requires the actual Hermes checkout/runtime, selected profile and supported gateway configuration interface. Preflight `hermes --version`, `hermes gateway --help`, `hermes pairing --help` and installed adapter source/docs. Internal methods, env precedence, session files and signals are **unverified (2026-10-28)** on this host until inspected; v0.20 observations are not a current contract.

1. Resolve profile/config root, platform and owner identity without printing secrets. Use the supported setup/login route. A write-protected file or blocked restart is a boundary: do not switch to Python/os.replace or signals to bypass it. Prepare the concrete config change and use a supported authorized operator route if needed.
2. QR login: run a task-owned bounded interactive session, capture the adapter-provided URL/code and deliver only in the requested pairing channel. QR expiry comes from the current session; refresh only the expired task-owned login, never kill unrelated gateways. Inspect the actual adapter method/signature before writing any driver. One gateway instance per token avoids session locks.
3. Confirm credential save with the adapter status (do not expose credential contents). Verify pairing list and approve only the intended user/destination within task authorization. Test an explicitly authorized inbound/outbound exchange and read back message/receipt state.
4. WhatsApp: distinguish bot identity from senders. Phone JIDs and LIDs may differ; inspect the live bidirectional mapping before changing the allowlist. Preserve owner access, apply the supported configuration update and restart only through the supported authorized mechanism. Verify effective allowlist, connected session and a scoped test after restart.
5. For expiry, rejected sender, throttling or CDN failure inspect scoped logs/status and exact adapter version before choosing recovery. Preserve unknown outcomes; do not promise permanent pairing, a fixed QR TTL, fixed group support or a universal restart delay. WeChat file/batch handling belongs to wechat-delivery; WhatsApp limits are independent.

[WeChat adapter reference](references/wechat-ilink.md) preserves the historical env/file/pairing knowledge. Confirm each against installed source/help; do not run private helper paths from an old host. This internal skill is kept outside the portable catalog.
