---
name: image-processing
description: Use when inspecting or transforming image files.
---


## Runtime preflight and acceptance

Resolve helper paths from this loaded skill directory (`SKILL_ROOT`), and keep task outputs in the chosen workspace. Discover the actual tool/CLI schema, platform, credentials and project context before using host-specific examples. Pin the validated tool/package versions and record the input/output identifiers. Unless a dated runtime check is stated, external service and adapter examples are **unverified (2026-10-28)** on this host. Read back every changed artifact/state using the checks below; skipped checks stay explicit. Repository-owned build/test commands are conditional on that repository actually containing them.

# Image processing

Use this skill when a user asks to inspect, extract information from, or modify an attached image.

## Workflow

1. Use `vision_analyze` on the attached image before planning an edit. Treat its description and coordinates as observations, not guaranteed ground truth; ask for confirmation when an ambiguous region could cause an irreversible or privacy-sensitive result.
2. Restate the requested edit as explicit operations and inputs. Preserve the source image.
3. Run `scripts/process_image.py` for deterministic operations. Write results under `~/.hermes/cache/images/processed/` unless the user gives another safe output directory.
4. Use `vision_analyze` on the result to verify the requested visible change. If exact text or coordinates matter, also compare dimensions and operation metadata reported by the script.
5. Return the processed image using the channel's native media mechanism.

Supported deterministic operations include crop, resize, rotate, autocontrast, contrast, brightness, sharpness, grayscale, blur, rectangular redaction, and text annotation. Multiple `--op` arguments run in order. Do not describe these as generative edits; adding or replacing semantic image content requires a separately configured image-generation provider.

Examples:

```bash
python scripts/process_image.py INPUT --op 'crop:100,80,900,700' --op 'autocontrast' --output OUTPUT
python scripts/process_image.py INPUT --op 'redact:40,50,420,140' --output OUTPUT
python scripts/process_image.py INPUT --op 'rotate:90' --op 'resize:1200,0' --output OUTPUT
```

Crop and redact coordinates are `left,top,right,bottom`. A zero resize dimension preserves aspect ratio. Annotation syntax is `annotate:x,y,text`.
