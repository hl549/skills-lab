# High-Speed Imaging / PIV Camera Selection — Knowledge Bank

Condensed from a real procurement session (2026-08) for bubble-dynamics + fluorescent-particle PIV in water electrolysis. User's old camera: JAI Spark, usable only at 2000×250 ROI @ 400 fps → FOV-starved.

## Bandwidth math (use this first — it decides feasibility)

USB3 / GigE single link ≈ **3.5–4 Gpixel/s effective** at 8-bit:
- ~0.2 MP ROI → 700–1000 fps
- **~0.5–1 MP ROI → 350–700 fps (sweet spot for most PIV)**
- ~2 MP full frame → 150–200 fps ceiling
- Full-frame 2K (≈5 MP) × ≥400 fps is **not possible** on USB3/GigE — requires CoaXPress multi-link or dedicated high-speed cameras (£4k–15k+).

Always present the user's spec point as "fps at usable ROI", never headline full-frame fps.

## Shutter & color constraints

- **Global shutter is non-negotiable** for PIV/motion; many cheap "high speed" industrial cameras are rolling-shutter — flag explicitly.
- **Color (Bayer) penalty**: each pixel samples one channel → ~1/3 single-channel sensitivity vs mono of same sensor, plus demosaicing. High-speed + global + color is the scarcest intersection; realistic workhorse = Sony IMX264-class 5 MP-class global-shutter Bayer sensors (Basler ace 2 "gc" models acA2040-75gc family, Teledyne FLIR Blackfly S color-global variants).
- Pico HSC6000 (Cambridge) ≈1 MP global @ ~1 kHz USB3 — **mono only**; good budget option for pure-bubble PIV, fails RGB needs.

## RGB dual-phase PIV technique (fluorescent particles vs bubbles)

Goal: measure electrolyte flow via fluorescent tracer particles while tracking rising bubbles, in the same image.
- Laser = excitation source (λ_ex); particles emit at longer λ_em; LED white panel = bubble backlight.
- Long-pass / bandpass filter before lens (£50–300, Edmund Optics) transmits λ_em + bubble-scattered light → **particles and bubbles land in different color channels**; threshold per channel → separate masks → run cross-correlation on each phase separately; same-exposure = perfect temporal alignment for bubble-liquid interaction analysis.
- Don't run both light sources simultaneously (spectral interference, wasted dynamic range) — switch per measurement, or dichroic-split the paths.
- Cheapest alternative: two separate experiments with one mono camera (laser+filter pass = particles; LED-only pass = bubbles). Only use dual-camera + dichroic beam-splitter when single color channel's SNR/frames at ROI is insufficient (~£3k–6k+, precise alignment + hard trigger sync required).

## CW lighting validity for bubble PIV

- Rising bubbles are SLOW (typically 1–50 mm/s) — unlike classic particle PIV, µs laser pulses are NOT strictly required.
- Check motion blur in-exposure: v=50 mm/s × 50 µs exposure = 2.5 µm drift ≪ bubble diameter → fine at 30–100 µs exposures.
- Frame-interval check: at 400–1000 fps, inter-frame displacement ~50–125 µm — well inside interrogation windows for cross-correlation.
- **LED PWM flicker test (do this first thing on arrival)**: capture ~2000 frames of a static scene; CV = std/mean of per-frame mean brightness. CV > 1% or strong FFT peak (50/100 Hz harmonics, driver frequency) → panel is dimming via PWM and corrupts frame-to-frame cross-correlation. Fixes: full-brightness mode off / constant-current drive / better PSU.
- Laser sheet as illumination = advantage for depth-selectivity (~1–2 mm in-focus band rejects out-of-plane bubbles); watch speckle on bubble/electrode surfaces (>5 mW eye-safety).

## UK supplier & price map (2025/26 typical market, ±15% — verify live before purchase)

| Tier | Example families | Capability | GBP |
|---|---|---|---|
| Fast industrial USB3/GigE global mono/color ~1–5 MP | Basler ace 2 (acA…gc/gm), Teledyne FLIR Blackfly S, Daheng Mercury / Hikvision MV-CS (−20–30% price) | ~1 MP ROI @ hundreds of fps; µs exposure + hard trigger standard | £600–2,500 (+ lens £100–400) |
| Pico HSC6000 (Cambridge local HQ) | — | ~1 MP global @ ~1 kHz USB3, mono only | £1,500–2,500 |
| CoaXPress full-frame high-speed RGB | IDS uEye X, Teledyne-Dalsa HS line | full FOV × ≥400 fps × color | £4k–15k+ |

Suppliers: Edmund Optics UK (edmundoptics.co.uk — Basler/Teledyne/Daheng + filters one-stop), Farnell / RS Components (next-day to Cambridge; fewer high-speed models), CPC Flamingo (UK test-equipment value, DC power loggers ~£100–200), Mouser UK, vendor-direct.

## Multi-channel power monitoring (same session)

- INA226/ADS1115-style USB boards: 4–16 independent V/I/P channels via I²C→USB; £30–80 import / ~£100–200 CPC Flamingo DC Power Logger.
- Wiring rule that prevents 90% of bad readings: SHUNT+/- in series with load positive; VIN+/GND parallel at the LOAD; star-ground everything (board GND, measured-device GNDs, USB chassis).
- Range math before power-on: INA226 limits ≈36 V bus / ±320 mV shunt drop → 5 A class uses 0.05 Ω sense resistor (full-scale 6.4 A); derate resistor power P=I²R (10 A × 0.05 Ω = 5 W → buy 8–10 W).
- PC side options: vendor software (CPC) / Arduino+pyserial CSV logger / USB-I²C bridge (CH347/FTDI, £15–30) + Python smbus2 reading registers directly.
