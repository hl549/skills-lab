# Electrolysis measurement rig cross-review gates

Use this checklist when reviewing a multi-electrode electrolysis BOM/schematic before purchase.

## Electrical range and accuracy

- Recalculate sensor headroom from the IC input limit and the **verified installed shunt**; do not infer shunt value from a marketed current-range name.
- For ADS1115, use actual full-scale ranges and LSBs: ±4.096 V = 125 µV/count; ±2.048 V = 62.5 µV/count. After a 1:3 divider, input-referred counts are 375 µV and 187.5 µV respectively.
- Independent 0.1% 20 kΩ/10 kΩ resistors give about ±0.133% worst-case ratio error, roughly ±4 mV at 3 V per channel. Op-amp input offset is not multiplied by three after divider reconstruction; ADC error is.
- Bound every electrode/reference input relative to AFE ground during startup, switching and shutdown. A single-supply rail-to-rail op amp still cannot measure negative excursions or inputs outside its rails.

## Topology and grounding

- Draw named domains: cell star, ADC/AFE ground, MCU supply, relay-coil supply/return, isolated-USB downstream ground, and PC-side USB/PE.
- If USB isolation is used, downstream ground may join cell star; upstream PC USB/PE remains across the barrier. Check for bypass paths through PSU earth, oscilloscopes, cameras and trigger cables.
- A relay board advertised as opto-isolated still needs its exact input-return topology verified. Never parallel unrelated 5 V outputs.
- A potential-sense lead landed directly at the electrode terminal excludes upstream shunt/relay/cable drop. Kelvin attachment addresses local connector/electrode-body drop; Luggin/reference placement addresses electrolyte iR.

## Bandwidth and switching

- Do not equate log rate with resolvable signal bandwidth. A 100-sample/s stream cannot resolve 100 Hz ripple.
- ADS1115's 860 SPS is per chip total; four scanned channels are at most about 215 SPS/channel and are sequential, not simultaneous. Meaningful 100 Hz waveform amplitude/phase normally needs around 1 kS/s/channel, anti-alias filtering, and preferably simultaneous sampling.
- Verify exact relay DC contact rating, loaded switching count, default-OFF boot behavior, and opening transient. Do not prescribe an RC/TVS value before measuring or bounding the transient; suppression may disturb open-circuit electrode potential.

## Electrochemistry and safety

- Confirm reference-electrode compatibility, junction/filling solution, contamination, conversion convention, and physical Luggin/reference geometry for the actual concentrated alkali and temperature.
- Treat concentrated KOH plus H2/O2 generation as a commissioning blocker until ventilation, spill containment, materials compatibility, PPE, emergency shutdown and institutional risk controls are documented.
- Complete the order with electrode/reference mating connectors, ferrule tooling, protection parts, strain relief, labels, test points and calibration provisions.
