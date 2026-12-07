---
name: huggingface-hub
description: Use when finding or transferring Hugging Face artifacts.
version: 2.0.0
---


# Hugging Face Hub

Preflight Python 3.10+ and pin `huggingface_hub==1.27.0` in a venv; local Python signatures were checked on 2026-10-28. Probe `hf --help` and relevant subcommand help if using the CLI; older/newer distributions differ. Authentication uses the approved credential store or `HF_TOKEN` environment, never a token in a command/history. Verify repo type (model/dataset/space), namespace, access and storage before transfer. Network/account operations remain unverified (2026-10-28) until performed.

## Download and verify

1. Find the exact repo and inspect its card/license, files, sizes and revision. Resolve a mutable branch/tag to a full commit SHA with `HfApi().repo_info(repo_id, repo_type=..., revision=...)`; save that SHA. Avoid executing downloaded code to inspect it.
2. Use `hf_hub_download(repo_id=..., filename=..., repo_type=..., revision=SHA, local_dir=...)` for a file, or `snapshot_download(..., revision=SHA, allow_patterns=[...])` for a scoped snapshot. [Official download contract](https://huggingface.co/docs/huggingface_hub/en/guides/download) checked 2026-10-28. Do not edit a shared cache object in place.
3. Read back filenames, sizes and SHA-256 manifest, compare to publisher checksums/LFS SHA-256 where available and parse the expected config/data structure. A local hash records identity; without a trusted upstream digest it does not alone prove authenticity. Confirm the pinned revision and that files are actual bytes, not LFS pointer text. Test offline reopening of the required files.
4. HTTP 401/403, gated access, missing revision/file, checksum mismatch or partial downloads are explicit failures. Retry only transient failures within a bounded budget; do not silently fall back to `main` or an older local cache.

## Authorized upload and readback

Confirm target repo/type/branch, visibility and explicit path allowlist; inspect diff and exclude secrets/caches. Use `HfApi().upload_file(path_or_fileobj=..., path_in_repo=..., repo_id=..., repo_type=..., revision=..., parent_commit=BASE_SHA)` for a file; use the installed folder-upload contract for a scoped directory. Capture returned commit OID. Download the uploaded path at that exact OID into a separate verification directory and byte/hash-compare. On timeout inspect repo commits/files before retrying. Report destination, commit and verification; a success string is insufficient.

## Other capability routes

Model/dataset search/info, repository create/branch/tag, discussions/PRs, Spaces, inference endpoints, jobs, buckets, cache verification, webhooks and collections remain discoverable through the installed `hf --help` and Python API. Select the actual supported subcommand and pin version before use; storage sync/bucket features and upload-large-folder deprecation are **not asserted as timeless facts**. Scope destructive repo/file/cache changes and paid compute separately; inspect planned changes and read back actual status/output after any authorized action. Extension/skill installation requires an explicitly selected trusted source/version.
