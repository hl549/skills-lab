---
name: youtube-content
description: Use when extracting or summarizing a video transcript.
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms:
- linux
- macos
- windows
metadata:
  hermes:
    tags:
    - YouTube
    - Video
    - Transcripts
    - Media
    related_skills: []
---


## Preflight and acceptance

Helper API contract source-checked against youtube-transcript-api 1.2.4 on 2026-10-28 (wheel SHA256 03878759356da5caf5edac77431780b91448fb3d8c21d4496015bdc8a7bc43ff). The API defaults to English; selected language/generated status and complete segments are retained. Covered transcript time is not necessarily video duration. Live YouTube access remains unverified.

Use a project environment, not an assumed Hermes interpreter. Pin youtube-transcript-api and helper dependencies after checking the bundled helper against the installed API. Preserve distinct states: successful transcript, absent captions, unavailable/private video, language mismatch, blocked/rate-limited network and parse failure. Empty stdout cannot identify the cause. Read back transcript segment counts, language, start/end timestamps and representative source passages; summaries/quotes must retain timestamps and coverage limitations.

Unless a dated check is stated, service/CLI examples below are **unverified (2026-10-28)** on this host. Discover the installed help/schema, pin the validated release/environment, and record skipped checks instead of reporting success.

# YouTube Content Tool

## When to use

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any YouTube video. Transforms transcripts into structured content (chapters, summaries, threads, blog posts).

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

Use `uv` so the dependency is installed into the same Hermes-managed environment
that runs the helper script:

```bash
python -m pip install youtube-transcript-api==1.2.4
```

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
uv run python SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
uv run python SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
uv run python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
uv run python SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Workflow

1. **Choose a language and fetch**: list available tracks with `yt-dlp --list-subs --skip-download "VIDEO_URL"` (or `YouTubeTranscriptApi().list(video_id)`), then pass the selected code using `--language CODE --text-only --timestamps` via `uv run python`. The helper defaults to English (`en`); non-English-only videos need an available language code explicitly.
2. **Validate**: confirm the output is non-empty and in the expected language. If empty, inspect stderr/status and available language tracks. Retry only the diagnosed transient/language issue; report unavailable captions separately from network/auth/parser errors.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language**: list available languages with `yt-dlp --list-subs --skip-download "VIDEO_URL"` or the API, choose an available code, and retry with `--language CODE`. Omitting `--language` selects English again; it does not select any available transcript. Report the actual returned language.
- **Dependency missing**: run `python -m pip install youtube-transcript-api==1.2.4` and retry.
