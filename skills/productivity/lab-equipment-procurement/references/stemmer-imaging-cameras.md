# Stemmer Imaging — Camera Catalog Knowledge Bank

Supplier: **Stemmer GmbH (Germany)** — `stemmer-imaging.com` (NOTE the hyphen; the
no-hyphen `stemmerimaging.com` is a DIFFERENT company and is SNI-filtered/dead from
datacenter IPs — verify the exact domain first, see pitfall below).
B2B distributor, **no public pricing** (inquiry-only; pages have no price field).
Budget 2025/26 market estimate ±15%, verify via Stemmer or a UK distributor (Edmund
Optics UK also proxies some Allied Vision / FLIR).

## Catalog shape (crawl via JSON-LD ItemList, 2026-09)
- 92 series total: area-scan 49, line-scan 19, 3D 22, smart 2.
- Area-scan shutter mix: **~78% global shutter** (good for PIV/motion).
- Series pages expose a 20-col spec table: Product Name / Wavelength / Resolution(MP) /
  Frame rate(Hz) / Lens mount / Interface / Sensor model / Pixel size(µm) / Shutter type /
  Sensor type / Scan type / dimensions / weight. Crawl = parse
  `application/ld+json` CollectionPage ItemList → per-series page → `<table>` rows.

## PIV-relevant tiers (global shutter, 2K-class, 500–1000 fps target)
| Tier | Model (rep) | Format | fps | µm px | I/F | Sensor | color? |
|---|---|---|---|---|---|---|---|
| A (primary) | Optronis CamPerform Cyclone / CyclonePlus **-2** | 1920×1080 (2MP) | **~2.2k** | 10 | CoaXPress | LUX19HS | -M mono / -C Bayer |
| B (wider FOV) | Optronis Cyclone / CyclonePlus **-5** | 2560×1920 (5MP) | ~700 | 4.5 | CXP | LUX51 | yes |
| C (value) | IMPERX Cheetah CXP **C1941M** | 1920×1472 (2.8MP) | 371 | 4.5 | CXP | IMX421 | C1941C |
| 0.5MP budget | FLIR Blackfly S BFS-U3-04S2 | 720×540 | 522 | 6.9 | USB3 | IMX287 | yes |

Key fact: the **Optronis CamPerform Cyclone family is the only series that is
simultaneously color + global shutter + 2K+ + >700 fps** — that's the answer if the
user keeps the RGB dual-phase PIV route. Mono variant = cheaper + better SNR.
Optronis units ≈ £3–5k (estimate, ±15%, inquiry). Cheetah CXP ≈ £1.5–2.5k.

## What does NOT meet a 500–1000 fps PIV target
- JAI **SP-5000** (successor to user's old JAI Spark, 5.2MP Lince5M): tops out **253 fps** — below 500.
- JAI Go / Go-X 2400 series: 159–165 fps — too slow.
- GigE color high-speed: bandwidth ceiling ~200 fps at 5MP full frame.
- 0.3–0.5MP parts (Blackfly S / Alvium 1800 / Genie Nano): ¼ of 2K, FOV-starved.
- DALSA Falcon4 CLHS 1200 fps is fast but CameraLink-HS frame-grabber (+£2–4k, aging) — not recommended.

## Pitfall (costs real time)
The user named the vendor colloquially ("stemmer imaging"). I first crawled the
no-hyphen `stemmerimaging.com` (a different, SNI-filtered host) and burned ~10
fetch attempts on dead TLS / 403 / empty Wayback before a search revealed the real
`stemmer-imaging.com`. Rule: when a domain comes from a fuzzy vendor name, **search
the vendor name and confirm the canonical domain first** (Bing's `u=` param is
`a1`+base64 of the true URL — it decodes even when titles are mangled). Same IP ≠ same
company. Only then start the blocked-page-recovery ladder.

## Deliverable convention (matches user preference)
Full comparison → `/home/haihanli/docs/<topic>.md` + CSV shortlist, attached via
MEDIA, with only conclusions + 2–4 narrowing questions inline (WeChat truncates long
tables). Catbox fallback: `curl -F "reqtype=fileupload" -F "fileToUpload=@f"
https://catbox.moe/user/api.php` (the `reqtype` field is REQUIRED; omit it and catbox
returns `Norequesttypegiven?`).
