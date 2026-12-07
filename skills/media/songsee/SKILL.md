---
name: songsee
description: Use when visualizing audio with songsee.
version: 1.0.0
author: community
license: MIT
platforms:
- linux
- macos
- windows
metadata:
  hermes:
    tags:
    - Audio
    - Visualization
    - Spectrogram
    - Music
    - Analysis
    homepage: https://github.com/steipete/songsee
prerequisites:
  commands:
  - songsee
---


## Preflight and acceptance

Record songsee --version and --help, the audio decoder and chosen flags; pin the validated release before reproducible batch use. Verify input duration/channels/sample rate with a decoder. Run to a new output file, preserve stderr/exit status, reopen/decode the image/video and check dimensions, time axis, waveform/spectrum content and correspondence to non-silent source intervals. Empty or flat output on non-silent audio is a failure to investigate; file existence alone is insufficient.

Unless a dated check is stated, service/CLI examples below are **unverified (2026-10-28)** on this host. Discover the installed help/schema, pin the validated release/environment, and record skipped checks instead of reporting success.

# songsee

Generate spectrograms and multi-panel audio feature visualizations from audio files.

## Prerequisites

Requires [Go](https://go.dev/doc/install):
```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

Optional: `ffmpeg` for formats beyond WAV/MP3.

## Quick Start

```bash
# Basic spectrogram
songsee track.mp3

# Save to specific file
songsee track.mp3 -o spectrogram.png

# Multi-panel visualization grid
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux

# Time slice (start at 12.5s, 8s duration)
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg

# From stdin
cat track.mp3 | songsee - --format png -o out.png
```

## Visualization Types

Use `--viz` with comma-separated values:

| Type | Description |
|------|-------------|
| `spectrogram` | Standard frequency spectrogram |
| `mel` | Mel-scaled spectrogram |
| `chroma` | Pitch class distribution |
| `hpss` | Harmonic/percussive separation |
| `selfsim` | Self-similarity matrix |
| `loudness` | Loudness over time |
| `tempogram` | Tempo estimation |
| `mfcc` | Mel-frequency cepstral coefficients |
| `flux` | Spectral flux (onset detection) |

Multiple `--viz` types render as a grid in a single image.

## Common Flags

| Flag | Description |
|------|-------------|
| `--viz` | Visualization types (comma-separated) |
| `--style` | Color palette: `classic`, `magma`, `inferno`, `viridis`, `gray` |
| `--width` / `--height` | Output image dimensions |
| `--window` / `--hop` | FFT window and hop size |
| `--min-freq` / `--max-freq` | Frequency range filter |
| `--start` / `--duration` | Time slice of the audio |
| `--format` | Output format: `jpg` or `png` |
| `-o` | Output file path |

## Notes

- WAV and MP3 are decoded natively; other formats require `ffmpeg`
- Output images can be inspected with `vision_analyze` for automated audio analysis
- Useful for comparing audio outputs, debugging synthesis, or documenting audio processing pipelines
