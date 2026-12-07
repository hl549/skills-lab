---
name: lab-equipment-procurement
description: Use when comparing laboratory equipment purchases.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms:
- linux
metadata:
  hermes:
    tags:
    - Procurement
    - Lab-Equipment
    - UK
    - Pricing
    - Research-Gear
    related_skills:
    - retail-price-lookup
    - product-price-monitor
    - web-retrieval
---


## Runtime preflight and acceptance

Resolve helper paths from this loaded skill directory (`SKILL_ROOT`), and keep task outputs in the chosen workspace. Discover the actual tool/CLI schema, platform, credentials and project context before using host-specific examples. Pin the validated tool/package versions and record the input/output identifiers. Unless a dated runtime check is stated, external service and adapter examples are **unverified (2026-10-28)** on this host. Read back every changed artifact/state using the checks below; skipped checks stay explicit. Repository-owned build/test commands are conditional on that repository actually containing them.

# Lab Equipment Procurement (UK)

Advisory procurement methodology for lab/industrial equipment purchases (worked context: a Cambridge-based researcher buying gear in GBP; named suppliers and price tiers below are UK examples, adapt to your region). Unlike `retail-price-lookup` (exact live price for one item), the deliverable here is **spec-driven selection**: physical constraint math → tiered model options with budget ranges → UK supplier map → open questions to pin the final choice.

## Procedure

1. **Pin the spec from first principles, not catalogs.** Derive hard constraints arithmetically before naming any product (bandwidth limits, power dissipation, FOV/ROI trade-offs). The constraint math justifies every tier and kills infeasible wishes early — show it to the user in 3–5 lines. Only then map specs onto real model families.
2. **Attempt live prices with a strict budget.** Expect Farnell/RS/DDG-lite to rate-limit or Access-Deny datacenter IPs; Edmund Optics UK pages load but are JS-rendered (price extraction often fails). Budget 1–3 fetch attempts, then pivot per `retail-price-lookup`. Do NOT hammer.
3. **When all live fetches fail: deliver labeled tiers, not silence.** For procurement advisory it is acceptable to quote "2025/26 typical market ±15%, verify before purchase" tier ranges — but state explicitly that real-time prices could not be fetched and offer to verify exact model pages if the user shares links/screenshots. Never present a memory-based number as a live quote.
4. **Deliver tiered options, cheapest-first.** Each row: concrete model family (not "some USB3 camera"), interface/form factor, performance AT the spec point (e.g. fps at usable ROI — not full-frame), GBP range, UK supplier that stocks it. End with 1–2 total-budget scenarios and 2–4 sharp questions to narrow the choice — the user usually answers one in the next message; be ready to converge fast on the follow-up turn.
5. **Write the full comparison table to `the user-selected output directory/<topic>.md` and deliver it through the requested attachment mechanism**, with only conclusions + open questions inline. WeChat truncates long text; this user explicitly prefers attached deliverables over pasted tables.
6. **Prefer local/UK-advantaged suppliers:** Pico Technology (headquartered in Cambridge Abington), CPC Flamingo (UK-based, good test-equipment value), Edmund Optics UK, Farnell/RS (next-day to Cambridge), Mouser UK, vendor-direct (Basler, Teledyne FLIR, IDS ship to UK).

## Pitfalls

- Quoting full-frame specs for high-speed cameras without computing the ROI trade-off — users buy on headline fps and discover the usable window is tiny. Always state performance at the user's actual spec point.
- Recommending a cheap variant that silently fails a hidden requirement (rolling-shutter "high speed" camera for motion work; mono-only model when color separation is needed). Surface the trade-off explicitly instead of hiding it in tier labels.
- Letting one failed live-fetch attempt abort the whole answer — fall back to labeled tiers and keep momentum; offer post-hoc verification.
- Long inline comparison tables in chat → truncated on WeChat. Attachment + short summary, always.

## Verification

- [ ] Constraint math shown (why the wish list is feasible/infeasible at what cost).
- [ ] Every tier row has model family + performance-at-spec + GBP range + UK supplier.
- [ ] Live-fetch status stated honestly; memory-based prices explicitly labeled as estimates.
- [ ] Full table written to `the user-selected output directory/` and attached via `MEDIA:`.
- [ ] 2–4 narrowing questions posed (or choices converged if user already answered).

## References

- `references/high-speed-imaging-cameras.md` — knowledge bank: bandwidth math for USB3/GigE/CoaXPress, global-vs-rolling shutter, color-Bayer frame-rate penalty, RGB dual-phase PIV technique, CW-lighting validity + LED PWM flicker test, UK supplier & price tiers (2025/26).
