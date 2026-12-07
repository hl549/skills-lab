---
name: findmy
description: Use when checking an owned device in macOS Find My.
version: 2.0.0
---


# Find My — optional macOS observation adapter

Use for the user's owned devices/items already available in their Find My account (keys/bag/AirTag/iPhone/AirPods). This workflow reports **displayed last-known location**, not continuous tracking or guaranteed current coordinates. Do not infer a route between stale observations or a location that is not visible.

Preflight macOS, signed-in Find My, Screen Recording/Accessibility permissions, and an available screenshot/UI tool. Record `sw_vers`, the UI tool version and exact window identity. This Linux host cannot demonstrate the macOS workflow: **runtime unverified (2026-10-28)**. UI labels/selectors vary by version/language; discover them from the current accessibility tree rather than using fixed button IDs.

1. Open Find My via the supported launcher/UI and select the explicitly named owned item. Inspect Devices/Items and confirm the selected item title; ambiguous duplicate names require identification before reporting location.
2. Capture a **specific window ID** using the current screenshot tool's noninteractive window option, after checking its help. On macOS, inspect `screencapture -h` for `-l WINDOW_ID`; discover the actual ID with the UI tool. The `-w` interactive window picker is unsuitable for an unattended job. Set a bounded timeout and fail if the window disappears; do not launch an infinite picker loop.
3. Read the location text/map label, selected item, displayed last-seen/updated time and offline/not-found state. Record screenshot path/hash, observation UTC time, displayed timestamp (including timezone/relative wording) and uncertainty. Observation time is not the device fix time. Do not infer exact coordinates from a map pin or vague address.
4. Recheck that the capture belongs to the intended item/window and that the timestamp did not remain stale. If unavailable/stale, say last known or unavailable. No evidence here supports “AirTags update only while foregrounded” or “updates stop when minimized.”
5. Repeated observations are opt-in and require a successful foreground test first. Use finite count/duration, unique capture files, duplicate/stale detection and explicit cancellation. Scheduling is not implicit. Each record preserves the device fix timestamp; never claim live movement from unchanged screenshots.

Readback acceptance: correct owned item, actual visible location/status, capture/last-seen timestamps and bounded capture completed. Missing permissions or a UI/service failure is incomplete, not a location answer.
