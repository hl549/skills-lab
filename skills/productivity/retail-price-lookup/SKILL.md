---
name: retail-price-lookup
description: Use when checking a live price for an item or flight.
version: 2.0.0
---


# Retail price lookup

Preflight Python 3.10+ for the bundled stdlib probe, HTTP access and an available browser if the site renders prices client-side. No retailer API contract is assumed. Use source pages at retrieval time; blocked or absent prices remain unknown.

1. Fix exact model/SKU and compatibility: size, interface, mount, color/variant, region, pack quantity and condition. A photo can help but must not resolve illegible details by guesswork.
2. Discover real product URLs using the retailer's search, navigation, sitemap or structured category ItemList. Bound search attempts; empty results or a 200 JS shell do not establish that the product is unavailable. Route blocked pages through web-retrieval; a snapshot is not a live quote.
3. Run `python scripts/retail_price.py URL [URL ...]` from this skill root. It parses JSON-LD, including lists and @graph, into product/offer candidates and listing links; it never takes the first unrelated price as the quote. Read the product's identity and offer together; multiple variants/aggregate low/high prices require disambiguation. Probe output is evidence to review, not an automatically verified match.
4. Confirm the exact SKU/spec on the fetched detail page and visible offer/checkout context as needed. Record currency, unit/pack, VAT inclusion, shipping, availability, condition, source URL and UTC retrieval timestamp. “Add to basket” is not stock proof. Unknown VAT/shipping/stock stays unknown. Never treat a dated estimate as a live quote.
5. Preserve snapshot/hash and extraction output. Re-read extracted values against the actual source, then present a decision table grouped by role and price where comparable. Keep labour/consumables/taxes/shipping separate and label scenario totals with their assumptions. Recurring watches belong to product-price-monitor; equipment choice belongs to lab-equipment-procurement.

Failure/readback: HTTP, transport and JSON-LD parsing errors remain explicit; a page without offers is not a zero price. The probe prints incomplete records and exits 2 if any fetch/extraction fails. Browser-only offers require a separate verified browser observation. No purchase or external write is implied by a price lookup.
