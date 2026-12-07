---
name: hermes-model-routing
description: Use when inspecting or changing Hermes model routing.
version: 2.0.0
category: hermes-internal
---



# Hermes model routing — internal only

Category: hermes-internal. Configure the actual Hermes runtime, not an equivalent imagined on another agent. Preflight installed `hermes --version`, config/model/delegation help and current provider registry. Pin runtime and exact provider/model identifiers in a dated task record. Provider availability, retirement dates, price and global/per-task routing support are **unverified (2026-10-28)** until checked.

Use a local worker plus independent checker where useful and authorized. Local inference still consumes hardware/time; it is not universally free. Confirm permitted data destinations before a cloud call. Never change global routing merely to run one check without accounting for other concurrent tasks.

1. Read effective profile/session/global routing and save the specific settings to be changed. Obtain credentials through the supported secret mechanism; never append duplicate keys to a generic .env or show tokens.
2. Use the installed supported configuration API to select the intended provider/model and scope. Inspect capability for tool use, image input and reasoning fields; no fixed model names or guessed provider absence claims.
3. Test with a minimal authorized task. Verify **request/response metadata or provider logs** (actual provider/model ID, endpoint and session), not the model's self-report of who it is. If metadata is unavailable, route verification is incomplete.
4. For two reviewers prefer supported per-task routing. If only global settings exist, serialize task-owned configuration changes, avoid other active users/tasks and restore prior settings/read them back. Audit outcomes use artifact-review's evidence contract; different models alone do not prove correctness.
5. Verify fallback and mixture/aggregation behavior only if requested and supported. Record actual errors, costs and final effective config; no silent provider substitution.
