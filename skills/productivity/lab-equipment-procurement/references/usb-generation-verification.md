# Verifying Unspecified Interface Generations in Vendor Spec Tables (user-caught correction, 2026-09)

Stemmer's camera catalog lists the JAI Go/GoX/Spark/Apex and Teledyne Lumenera
"-USB" models' interface column simply as **"USB"** — no generation. A prior analysis
tiered all 31 of those rows as USB2 (0.48 Gbit/s) from that bare label. **Wrong, and the
user challenged it** ("Jai系列都是USB2吗？带宽真的这么菜？").

Vendor product pages prove every one of them is USB3-class:
| Model page (stemmer-imaging.com/en/…) | Page text (grep evidence) |
|---|---|
| jai-gox12401musb | "USB3 Vision interface" |
| jai-go5100musb / jai-go5100mpusb | "USB3.0" |
| jai-go5000musb | "USB3.0" |
| jai-gox2402musb | "USB3 Vision" |
| jai-ap1600tusb (Apex) | "USB3 Vision" |
| teledyne-lumenera-ltc4060 / ltc1610 | "USB3 / USB3.1 compliant" |

**Rule for this class of task:** when a bandwidth-affecting field (USB generation, CXP
lane rate) is unspecified in a spec table, fetch ONE representative vendor product page
per family (`curl -A "<browser UA>"` — urllib gets 403, curl works) and grep for
`USB3 Vision` / `USB3.0` / `SuperSpeed` BEFORE tiering. A wrong tier is a ~10× error in
every downstream feasibility number; state the evidence (page + quoted text) in the
deliverable so the user can audit it.

Note: the corrected USB3 tier adds JAI GOX-2402M-USB (IMX392, 1920×1200 @162fps full)
and GO-2400M-USB (1936×1216 @159fps full) as no-grabber PIV candidates alongside
ALVIUM 1800U-203M — all reach ~390–400 fps @1MP ROI @8-bit.

## Deliverable-legibility preference (also user-caught this session)
The user opened the throughput CSV and asked "最后一列是什么意思" about a column
named `max_roi_kpx_at500_8bit`. For this user's attachments:
- CSV/Excel headers must be human-readable Chinese, not code identifiers
  (e.g. '1MP窗口上限fps@8bit', '500fps@8bit时ROI约为 935x935px').
- Pre-compute the derived column the user would otherwise hand-calculate
  (bandwidth → fps ceiling at each bit depth; max square ROI window side in px).
- When the user asks what a column means, **fix and re-send the file itself**
  (new versioned filename; mark the old link stale), not just answer in chat.
