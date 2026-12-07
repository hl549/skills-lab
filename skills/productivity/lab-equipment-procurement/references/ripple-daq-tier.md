# Ripple / bandwidth → DAQ tier (electrolysis V/I rigs)

Decision rule a local model tends to miss: **the log rate and the waveform you want to
resolve are different things.** A 10 samples/s stream gives a 5 Hz Nyquist limit and cannot
characterize a 100 Hz ripple component. Resolving a 100 Hz *waveform* needs ≥ ~1 kS/s
**simultaneous** sampling per signal + anti-alias filtering — not a faster log of the same
multiplexed ADCs.

## Why the multiplexed-ADC default is NOT enough for ripple
- ADS1115: **860 conversions/s TOTAL per chip** (not per channel). 4 muxed channels →
  ~215 samples/s/channel, sequential skew. Two channels on *different* ADCs have independent
  clocks, so a software `Ei − REF` subtraction is not simultaneous — ripple can masquerade as
  a differential error.
- So an ADS1115/LMC6484 front end is fine for **slow, non-negative, quasi-static** electrochemical
  trends, but wrong for ripple waveform.

## GBP tiers (2025/26, verify live — Pico/RS pages are JS-rendered, live price usually ungettable from datacenter IPs)
- **Trends only (no ripple waveform): +£0.** Keep the ADS1115, log at 10 Hz. Nothing extra.
- **Ripple waveform, cheapest:** used PicoScope 2000C / 2100C ≈ **£300–500 ex VAT** (check
  Thinkscape / eBay UK / Pico refurb).
- **Ripple waveform, new:** PicoScope **2200C** (4-ch, 100 MS/s, simultaneous) ≈ **£1,100 ex VAT
  (~£1,320 incl)** — Pico HQ is Cambridge Abington, local warranty support.
- **Trial before buying:** PST rental ~**£100–200/day** — cheapest way to validate the requirement
  before committing. Pico also has 2400C / 3000C / 6000C if you need more channels/bandwidth later.
- Add a **low-Ω series ripple tap** (~10 mΩ metal-strip shunt, 1 W, ~£10 ex VAT) on one
  representative channel; diff-pair the scope across it. The integrated-current-sensor's internal
  shunt is usually not externally tappable for high-speed capture.

## Present it as a decision, not a line item
In the BOM, tier it as OPTIONAL with the trigger ("only if resolving 100 Hz ripple waveform is
required") and put the decision to the user / their advisor — the base rig works without it.
That's the "budget holds a slot, don't buy blind" pattern from electrical-monitoring-bom.md.
