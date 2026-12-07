# No-Grabber (Plug-and-Play) PIV Camera Feasibility — Bandwidth-First Recipe

Capture from a 2026-09 Stemmer-Imaging PIV-camera session. Scenario: user drops the
"need >500 fps at ~1 MP mono" wish to a **no frame-grabber** constraint (USB3 / GigE
plug-and-play only), and asks to sort by *maximum transferable information* — because if
the ceiling is a bandwidth wall (not a sensor limit), you just spend the biggest pipe and
ROI-down for the fps you want.

## The one-line principle
For plug-and-play links the transferable amount is set by the **interface generation**,
not the sensor — every USB3 camera tops out at the same ~3.5 Gbit/s payload, every GigE at
~1 Gbit/s. So sort = tier by generation; within a tier sort by sensor max fps. ROI only
**redistributes** the fixed data budget; it never creates bandwidth.

`Gbit/s = (W × H) × fps × bits / 1e9`  ← compute this BEFORE quoting any "fits".

## Corrected per-generation @1 MP ceilings (mono, per-bit-depth)
| Gen | 8-bit | 10-bit | 12-bit |
|---|---|---|---|
| USB3 (~3.5 Gbit/s eff) | ~438 fps | ~350 fps | ~292 fps |
| GigE (~1 Gbit/s eff)   | ~125 fps | ~100 fps | ~83 fps |
| USB2 (~0.48 Gbit/s)    | ~60 fps  | ~50 fps  | ~42 fps |

⇒ **1 MP @ 500 fps @8-bit is impossible without a grabber** (USB3 tops ~438). To hit 500
fps no-grabber you must ROI down to ~0.87 MP (936×936) @8-bit. At 10/12-bit + ≥500 fps
there is **no** no-grabber answer → CXP (or USB3.1 Gen2 10-Gbps port).

CXP reference rates: CXP1 1.25 / CXP2 2.5 / CXP3 3.75 / CXP4 7.5 Gbit/s per lane.
Optronis Cyclone -2 (2 MP @2.16 kHz) just fits CXP3 full-frame; go CXP4 for 10-bit/5MP.

## Stemmer no-grabber candidates (mono + global, from the 2152-model catalog)
Fastest USB3 full-frame fps in catalog (dedup by base model):
| Model (base) | Sensor | Full res | Full-frame fps | 1MP-ROI est @8-bit |
|---|---|---|---|---|
| ALVIUM 1800U-052M | IMX426 | 0.51MP | 688 | n/a (0.5MP native, ~650 fps) |
| BFS-U3-04S (FLIR) | IMX287 | 0.39MP | 522 | 0.4MP native ~490 |
| ALVIUM 1800U-040M | IMX287 | 0.4MP | 494 | ~450 |
| **ALVIUM 1800U-203M** | **IMX422** | **2.04MP** | 200 | **~400 fps** (PIV pick) |
| ALVIUM 1800U-240M | IMX392 | 2.35MP | 178 | ~390 |
| ALVIUM 1800U-291M | IMX421 | 2.86MP | 144 | ~380 |
| ALVIUM 1800U-158M | IMX273 | 1.58MP | 257 | ~380 |

(052M's 9 µm pixels are kind to bubble PIV; 203M gives ~1 MP FOV with ~400 fps headroom.)

## Pitfalls that actually costed time this session
- **Unit mixup (user-caught):** I put a "cap 3.5" (Gbit/s) next to "need 0.5" (Gpixel/s)
  in one table → user asked why it's "tight" when 0.5 ≪ 3.5. Fix: 0.5 Gpixel/s @8-bit =
  4 Gbit/s > 3.5 cap. **Label units + bit depth on every column; re-verify every
  fits/doesn't-fit claim in ONE consistent unit before sending.**
- **CXP grabber cost was underquoted** earlier this thread (+£200–400). Real: a CXP PCIe
  capture card is a **£2–5k line item** (IKS / intec / Matrox O28xx / Xiris). Put it in
  the budget explicitly; CXP's long-cable (50–100 m) lab advantage is the reason to pay it.
- **Dedup the catalog by base model before ranking.** Stemmer's 2152 area-scan rows split
  one sensor into ~8 housing/mount/FOV variants (-CH-C/-OH-CS/-BB/-90…). Strip the suffix
  and keep max-fps per base, or the "transferable-sorted" table is 500 near-duplicates.
- **ROI fps is sensor-specific:** the table's "1MP-ROI est" is a pipe extrapolation; confirm
  against each vendor datasheet before quoting. Binning/ROI on Sony IMX global sensors is
  not a clean ×N.

## Workflow (reproducible)
1. Load `/tmp/stemmer_specs_batch_*.json` (92-series crawl) → filter area + Monochrome +
   Shutter~global + Interface∈{USB,USB3,GigE,GigE} (excludes CXP/CLHS = grabber).
2. Per row compute `transferable8 = min(W·H·fps·8/1e9, pipe_cap)`; sort desc; dedup by base.
3. Deliver a 3-tier table (USB3 / GigE / USB2) + "what changes when you ROI down 1MP".
4. State the feasibility answer explicitly: which spec points are reachable no-grabber,
   which force a grabber or CXP.
Output convention: full CSV → `/home/haihanli/docs/…` + MEDIA attach; 2–4 narrowing
questions inline (WeChat truncates). See sibling `stemmer-imaging-cameras.md` for the
crawl mechanics + the hyphen-domain pitfall.
