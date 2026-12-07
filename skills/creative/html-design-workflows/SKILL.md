---
name: html-design-workflows
description: Use when designing HTML or comparing UI sketches.
version: 2.0.0
metadata:
  aliases:
  - claude-design
  - sketch
---


# HTML design workflows

## Shared brief, composition, build and preview core

1. Establish audience, core action, output format and locked constraints from the request and existing repo/assets. Ask only for missing information that changes the result. Read actual UI/token/component files before choosing a direction; supplied copy and data are authoritative. Do not fabricate metrics, testimonials or product claims. Mark sample content as placeholder.
2. Choose a surface/composition (editorial document, monitor/dashboard, tool, landing page, deck or component lab) before tokens. Define a small color/type/spacing/interaction system grounded in the source. [Design craft](references/design-craft.md) preserves typography, hierarchy, density, motion and source-fidelity guidance; its aesthetic diagnostic is a heuristic, not an objective quality score.
3. Build complete local artifacts. Plain HTML/CSS/JS can need no install; embed styles/scripts and use local/system fonts when offline portability matters. If dependencies are needed, pin exact versions and record them; CDN fonts/scripts require network and are not self-contained offline. For production work, use the repo's existing stack, lockfile, components and tokens. [Artifact formats](references/artifact-formats.md) covers HTML decks, prototypes and React tradeoffs.
4. Preflight an available browser/preview capability and local server if file access is unsupported; do not invent hosted designer tools. Open each output, read console errors, inspect actual screenshots at requested/mobile viewports, and exercise the primary action, keyboard focus and state changes. Check overflow, missing assets, contrast and reduced-motion handling. If browser verification is unavailable, state exactly which static checks ran and what remains unverified.
5. Re-read saved files, preserve earlier major variants, and return paths with comparison/verification. Publishing is a separate requested action. Hosted Claude Design panes/edit toolbars are not assumed; an optional small in-page Tweaks panel can expose density/type/theme changes without dominating the final view.

## Variants and triggers

### claude-design — finished artifact or production integration

“Design a landing page / polished HTML deck / prototype / component lab.” Choose one coherent direction or explore options if asked, then consolidate into the requested finished artifact. Honor real content and source-code fidelity. HTML decks need usable navigation/slide count and print layout when requested; prototypes need the relevant empty/loading/error/success states. A request for production code should modify the real app rather than deliver only a mockup. Keep popular-web-designs for reference catalogs and design-md for token-spec output.

### sketch — disposable 2–3 visual directions

“Sketch this screen / mockup before building / compare A vs B / show variants.” Build two or three meaningfully different stances (density, emphasis, layout or aesthetic), not just color swaps. Each has a complete HTML page, a short stance/tradeoff note and a visible primary-action/state transition. Name folders by stance and compare them side by side. Shared theme tokens may be local files; package them with the variants. [Comparison/frontier guidance](references/sketch-comparison.md) retains next-screen, state-coverage, responsive and consistency exploration. User selection promotes the winner into real code; disposable mockups do not silently become production.

Attribution: original design workflow authors retained in source history; sketch approach adapted from GSD, MIT © 2025 Lex Christopherson. Upstream project maintenance status is unverified (2026-10-28); no upstream install is required.
