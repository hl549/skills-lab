# Vendor Catalog XLSX Triage (Basler ace 2 / Edmund Optics UK, 2026-08)

Use when the user shares a vendor catalog export (xlsx/csv) instead of live web access — it is often
the BEST data source for SKU-level selection: real stock numbers, sensor, shutter type, fps columns,
and sometimes UK pricing. This session's file: Edmund Optics UK "Basler-ace2-USB-30-Cameras.xlsx"
(60 SKUs; 49 global-shutter), saved at `~/.hermes/cache/documents/doc_*.xlsx`.

## Procedure
1. Parse with openpyxl in the shared venv: `~/.venvs/xlsx/bin/python` (openpyxl + pypdf + python-docx live there).
   `load_workbook(path, data_only=True)`; header row is usually row 2 or 3 — print first 5 rows to find it.
2. Filter in code before naming SKUs: shutter == "global", color == "mono" (for PIV), mount contains
   "C-mount", interface matches the budget tier (USB3/GigE). Then rank by **fps at full resolution**
   first, sensor pixel size second — for this user's constraint ("largest FOV at any target frame rate"),
   max-full-frame-fps wins because it leaves ROI headroom.
3. Cross-check each shortlisted SKU against the task hard requirements from its own row: trigger I/O
   (optocoupled GPIO), exposure time range, bit depths. Cite the stock number in every deliverable.
4. When PRO vs Basic (or similar) suffixes show identical imaging specs — it is a commercial tier, not
   hardware: warranty years + occasional external-DC supply option only. Recommend PRO for long-lived lab
   instruments; note the cheaper variant as the "only zero-side-effect cut" if budget pressure appears.

## ace 2 USB3 mono outcomes (2026-08, Edmund UK stock numbers)
| SKU | Sensor | Full-frame fps | Note |
|---|---|---|---|
| a2A1920-160umPRO (EO 16-629) | IMX392 global mono | **160** @1920×1200 | chosen: max full-frame fps in USB3 mono line = largest FOV at any target rate; C-mount, µs exposure, optocoupled GPIO trigger all confirmed from catalog row |
| a2A2448-75umPRO (EO 74-998) | IMX547 global mono | 75 @2448×2048 | largest sensor; only worth it if SNR forces longer exposures |
| a2A2048-114umPRO (EO 74-991) | IMX900 global mono | ~114 | middle option, no decisive edge |

fps@ROI estimate for bandwidth-bound USB3 cams: scale from full-frame fps by pixel-count ratio
(160um @720p ≈ 400fps/8-bit, ±15%) — label as estimate; vendor confirms the official table pre-order.

## Pitfall
- "Recertified" / -RCD- SKUs in the same catalog are refurbished units: never recommend for a primary
  research instrument.
- Do NOT quote full-frame fps without stating performance at the user's ROI spec point (see main skill step 4).
