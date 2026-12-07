---
name: github-code-review
description: Use when reviewing a GitHub pull request.
version: 1.1.0
author: Hermes Agent
license: MIT
platforms:
- linux
- macos
- windows
metadata:
  hermes:
    tags:
    - GitHub
    - Code-Review
    - Pull-Requests
    - Git
    - Quality
    related_skills:
    - github-auth
    - github-change-delivery
---


## Scope and verification contract

Record git/gh versions and PR repository, actual base/head SHAs and changed-file list; pin tooling in the project. CLI/API posting remains unverified (2026-10-28) without credentials here. Set BASE_SHA and HEAD_SHA from PR metadata; never assume the base is main. Fetch and inspect untrusted PR code in an isolated worktree before executing its scripts. Run configured checks preserving exit status and report coverage gaps. Default review requests produce a local report; publish comments/reviews only when the user requested posting. Capture `REVIEWED_SHA="$HEAD_SHA"` once before inspecting the pinned diff, and preserve it with the findings. Before any authorized post compare the current PR head to that reviewed SHA: unchanged → validate diff lines and post; changed → stop, fetch and re-review the new revision, or report that the findings are stale. Never relabel old findings with a fresh head SHA. Read back review/comment IDs, commit IDs and body after posting. Avoid duplicate summary comments. Cleanup only disposable worktrees/branches created by this run; preserve user work.

# GitHub Code Review

Perform code reviews on local changes before pushing, or review open PRs on GitHub. Most of this skill uses plain `git` — the `gh`/`curl` split only matters for PR-level interactions.

## Prerequisites

- Authenticated with GitHub (see `github-auth` skill)
- Inside a git repository

### Setup (for PR interactions)

Use the `github-auth` skill for identity, repository read access and operation-specific permissions. Reuse the authorized gh account or supplied token; do not scrape unrelated credential stores.

---

## 1. Reviewing Local Changes (Pre-Push)

This is pure `git` — works everywhere, no API needed.

### Get the Diff

```bash
# Staged changes (what would be committed)
git diff --staged

# All changes vs main (what a PR would contain)
git diff "$BASE_SHA"..."$HEAD_SHA"

# File names only
git diff "$BASE_SHA"..."$HEAD_SHA" --name-only

# Stat summary (insertions/deletions per file)
git diff "$BASE_SHA"..."$HEAD_SHA" --stat
```

### Review Strategy

1. **Get the big picture first:**

```bash
git diff "$BASE_SHA"..."$HEAD_SHA" --stat
git log "$BASE_SHA".."$HEAD_SHA" --oneline
```

2. **Review file by file** — use `read_file` on changed files for full context, and the diff to see what changed:

```bash
git diff "$BASE_SHA"..."$HEAD_SHA" -- src/auth/login.py
```

3. **Check for common issues:**

```bash
# Debug statements, TODOs, console.logs left behind
git diff "$BASE_SHA"..."$HEAD_SHA" | grep -n "print(\|console\.log\|TODO\|FIXME\|HACK\|XXX\|debugger"

# Large files accidentally staged
git diff "$BASE_SHA"..."$HEAD_SHA" --stat | sort -t'|' -k2 -rn | head -10

# Secrets or credential patterns
git diff "$BASE_SHA"..."$HEAD_SHA" | grep -in "password\|secret\|api_key\|token.*=\|private_key"

# Merge conflict markers
git diff "$BASE_SHA"..."$HEAD_SHA" | grep -n "<<<<<<\|>>>>>>\|======="
```

4. **Present structured feedback** to the user.

### Review Output Format

When reviewing local changes, present findings in this structure:

```
## Code Review Summary

### Critical
- **src/auth.py:45** — SQL injection: user input passed directly to query.
  Suggestion: Use parameterized queries.

### Warnings
- **src/models/user.py:23** — Password stored in plaintext. Use bcrypt or argon2.
- **src/api/routes.py:112** — No rate limiting on login endpoint.

### Suggestions
- **src/utils/helpers.py:8** — Duplicates logic in `src/core/utils.py:34`. Consolidate.
- **tests/test_auth.py** — Missing edge case: expired token test.

### Looks Good
- Clean separation of concerns in the middleware layer
- Good test coverage for the happy path
```

---

## 2. Reviewing a Pull Request on GitHub

### View PR Details

**With gh:**

```bash
gh pr view 123
gh pr diff 123
gh pr diff 123 --name-only
```

**With git + curl:**

```bash
PR_NUMBER=123

# Get PR details
curl --fail-with-body -sS \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER \
  | python -c "
import sys, json
pr = json.load(sys.stdin)
print(f\"Title: {pr['title']}\")
print(f\"Author: {pr['user']['login']}\")
print(f\"Branch: {pr['head']['ref']} -> {pr['base']['ref']}\")
print(f\"State: {pr['state']}\")
print(f\"Body:\n{pr['body']}\")"

# List changed files
curl --fail-with-body -sS \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/files \
  | python -c "
import sys, json
for f in json.load(sys.stdin):
    print(f\"{f['status']:10} +{f['additions']:-4} -{f['deletions']:-4}  {f['filename']}\")"
```

### Check Out PR Locally for Full Review

This works with plain `git` — no `gh` needed:

```bash
# Fetch the PR branch and check it out
git fetch origin pull/123/head:pr-123
git checkout pr-123
REVIEWED_SHA="$HEAD_SHA"
test "$(git rev-parse HEAD)" = "$REVIEWED_SHA" || { echo "Fetched head changed; refresh metadata and re-review." >&2; exit 1; }

# Now you can use read_file, search_files, run tests, etc.

# View diff against the base branch
git diff "$BASE_SHA"...pr-123
```

**With gh (shortcut):**

```bash
gh pr checkout 123
```

### Bind every post to the reviewed revision

Set `GH_OWNER`, `GH_REPO` and `PR_NUMBER` to the reviewed repository/PR. Before reading its diff, capture the metadata SHA with `REVIEWED_SHA="$HEAD_SHA"`; verify the review worktree is at that SHA (`test "$(git rev-parse HEAD)" = "$REVIEWED_SHA"`). Keep this value unchanged for the entire review and save it with the findings.

Define this gate once in the posting shell and invoke it immediately before **every** review, inline comment or summary post below. The gate uses a fresh variable and fails closed on a lookup error or changed head:

```bash
require_reviewed_head() {
  : "${REVIEWED_SHA:?Set the SHA actually reviewed, not the latest PR head}"
  : "${GH_OWNER:?}" "${GH_REPO:?}" "${PR_NUMBER:?}"
  if command -v gh >/dev/null 2>&1; then
    CURRENT_HEAD_SHA=$(gh pr view "$PR_NUMBER" --repo "$GH_OWNER/$GH_REPO" \
      --json headRefOid --jq '.headRefOid') || return 1
  else
    CURRENT_HEAD_SHA=$(set -o pipefail; curl --fail-with-body -sS \
      -H "Authorization: token $GITHUB_TOKEN" \
      "https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin)["head"]["sha"])') || return 1
  fi
  if [ -z "$CURRENT_HEAD_SHA" ] || [ "$CURRENT_HEAD_SHA" != "$REVIEWED_SHA" ]; then
    echo "PR head changed or is unavailable; re-review before posting." >&2
    return 1
  fi
}
```

Unchanged head: post the validated findings with `commit_id="$REVIEWED_SHA"`. Changed head: do not post; fetch and review the new diff, rerun relevant checks and rebuild findings before starting a new posting attempt, or return the local report labeled with its reviewed SHA. The head can still move after this check, so every review/inline payload must carry the reviewed commit ID. Use `gh api` for formal reviews to bind that ID explicitly. A plain summary comment has no commit field; identify the reviewed SHA in its body and keep the same gate.

### Leave Comments on a PR

**General PR comment — with gh:**

```bash
require_reviewed_head || exit 1
gh pr comment "$PR_NUMBER" --repo "$GH_OWNER/$GH_REPO" --body "Reviewed commit $REVIEWED_SHA. Overall looks good, a few suggestions below."
```

**General PR comment — with curl:**

```bash
require_reviewed_head || exit 1
curl --fail-with-body -sS -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/issues/$PR_NUMBER/comments \
  -d "{\"body\": \"Reviewed commit $REVIEWED_SHA. Overall looks good, a few suggestions below.\"}"
```

### Leave Inline Review Comments

**Single inline comment — with gh (via API):**

```bash
require_reviewed_head || exit 1
gh api repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/comments \
  --method POST \
  -f body="This could be simplified with a list comprehension." \
  -f path="src/auth/login.py" \
  -f commit_id="$REVIEWED_SHA" \
  -F line=45 \
  -f side="RIGHT"
```

**Single inline comment — with curl:**

```bash
require_reviewed_head || exit 1
curl --fail-with-body -sS -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/comments \
  -d "{
    \"body\": \"This could be simplified with a list comprehension.\",
    \"path\": \"src/auth/login.py\",
    \"commit_id\": \"$REVIEWED_SHA\",
    \"line\": 45,
    \"side\": \"RIGHT\"
  }"
```

### Submit a Formal Review (Approve / Request Changes)

**With gh:**

```bash
require_reviewed_head || exit 1
gh api "repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews" --method POST -f commit_id="$REVIEWED_SHA" -f event=APPROVE -f body="LGTM!"
require_reviewed_head || exit 1
gh api "repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews" --method POST -f commit_id="$REVIEWED_SHA" -f event=REQUEST_CHANGES -f body="See inline comments."
require_reviewed_head || exit 1
gh api "repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews" --method POST -f commit_id="$REVIEWED_SHA" -f event=COMMENT -f body="Some suggestions, nothing blocking."
```

**With curl — multi-comment review submitted atomically:**

```bash
require_reviewed_head || exit 1
curl --fail-with-body -sS -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews \
  -d "{
    \"commit_id\": \"$REVIEWED_SHA\",
    \"event\": \"COMMENT\",
    \"body\": \"Code review from Hermes Agent\",
    \"comments\": [
      {\"path\": \"src/auth.py\", \"line\": 45, \"body\": \"Use parameterized queries to prevent SQL injection.\"},
      {\"path\": \"src/models/user.py\", \"line\": 23, \"body\": \"Hash passwords with bcrypt before storing.\"},
      {\"path\": \"tests/test_auth.py\", \"line\": 1, \"body\": \"Add test for expired token edge case.\"}
    ]
  }"
```

Event values: `"APPROVE"`, `"REQUEST_CHANGES"`, `"COMMENT"`

The `line` field refers to the line number in the *new* version of the file. For deleted lines, use `"side": "LEFT"`.

---

## 3. Review Checklist

When performing a code review (local or PR), systematically check:

### Correctness
- Does the code do what it claims?
- Edge cases handled (empty inputs, nulls, large data, concurrent access)?
- Error paths handled gracefully?

### Security
- No hardcoded secrets, credentials, or API keys
- Input validation on user-facing inputs
- No SQL injection, XSS, or path traversal
- Auth/authz checks where needed

### Code Quality
- Clear naming (variables, functions, classes)
- No unnecessary complexity or premature abstraction
- DRY — no duplicated logic that should be extracted
- Functions are focused (single responsibility)

### Testing
- New code paths tested?
- Happy path and error cases covered?
- Tests readable and maintainable?

### Performance
- No N+1 queries or unnecessary loops
- Appropriate caching where beneficial
- No blocking operations in async code paths

### Documentation
- Public APIs documented
- Non-obvious logic has comments explaining "why"
- README updated if behavior changed

---

## 4. Pre-Push Review Workflow

When the user asks you to "review the code" or "check before pushing":

1. `git diff "$BASE_SHA"..."$HEAD_SHA" --stat` — see scope of changes
2. `git diff "$BASE_SHA"..."$HEAD_SHA"` — read the full diff
3. For each changed file, use `read_file` if you need more context
4. Apply the checklist above
5. Present findings in the structured format (Critical / Warnings / Suggestions / Looks Good)
6. If critical issues found, offer to fix them before the user pushes

---

## 5. PR Review Workflow (End-to-End)

When the user asks you to "review PR #N", "look at this PR", or gives you a PR URL, follow this recipe:

### Step 1: Set up environment

```bash
# Complete github-auth preflight using the installed supported client.
```

### Step 2: Gather PR context

Get the PR metadata, description, and list of changed files to understand scope before diving into code.

**With gh:**
```bash
gh pr view 123
gh pr diff 123 --name-only
gh pr checks 123
```

**With curl:**
```bash
PR_NUMBER=123

# PR details (title, author, description, branch)
curl --fail-with-body -sS -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER

# Changed files with line counts
curl --fail-with-body -sS -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/files
```

### Step 3: Check out the PR locally

This gives you full access to `read_file`, `search_files`, and the ability to run tests.

```bash
git fetch origin pull/$PR_NUMBER/head:pr-$PR_NUMBER
git checkout pr-$PR_NUMBER
REVIEWED_SHA="$HEAD_SHA"
test "$(git rev-parse HEAD)" = "$REVIEWED_SHA" || { echo "Fetched head changed; refresh metadata and re-review." >&2; exit 1; }
```

### Step 4: Read the diff and understand changes

```bash
# Full diff against the base branch
git diff "$BASE_SHA"..."$HEAD_SHA"

# Or file-by-file for large PRs
git diff "$BASE_SHA"..."$HEAD_SHA" --name-only
# Then for each file:
git diff "$BASE_SHA"..."$HEAD_SHA" -- path/to/file.py
```

For each changed file, use `read_file` to see full context around the changes — diffs alone can miss issues visible only with surrounding code.

### Step 5: Run automated checks locally (if applicable)

```bash
# Run tests if there's a test suite
python -m pytest > review-tests.log 2>&1
review_test_status=$?
tail -20 review-tests.log
# Record review_test_status; nonzero remains a failure.
# or: npm test, cargo test, go test ./..., etc.

# Run linter if configured
ruff check . > review-lint.log 2>&1
review_lint_status=$?
head -30 review-lint.log
# or: eslint, clippy, etc.
```

### Step 6: Apply the review checklist (Section 3)

Go through each category: Correctness, Security, Code Quality, Testing, Performance, Documentation.

### Step 7: Publish only when posting was requested

Return the local review by default. For requested posting, use the revision gate in Section 2: current head unchanged → submit the findings bound to REVIEWED_SHA; changed → re-review or report stale findings without posting. Define `require_reviewed_head` from that section in this shell. Build a concrete findings body and submit once. Examples below are payload shapes, not findings to copy.

**With gh:**
```bash
# If no issues — approve
require_reviewed_head || exit 1
gh api "repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews" --method POST -f commit_id="$REVIEWED_SHA" -f event=APPROVE -f body="Reviewed by Hermes Agent. Code looks clean — good test coverage, no security concerns."

# If issues found — request changes with inline comments
require_reviewed_head || exit 1
gh api "repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews" --method POST -f commit_id="$REVIEWED_SHA" -f event=REQUEST_CHANGES -f body="Found a few issues — see inline comments."
```

**With curl — atomic review with multiple inline comments:**
```bash

# Build the review JSON — event is APPROVE, REQUEST_CHANGES, or COMMENT
require_reviewed_head || exit 1
curl --fail-with-body -sS -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/pulls/$PR_NUMBER/reviews \
  -d "{
    \"commit_id\": \"$REVIEWED_SHA\",
    \"event\": \"REQUEST_CHANGES\",
    \"body\": \"## Hermes Agent Review\n\nFound 2 issues, 1 suggestion. See inline comments.\",
    \"comments\": [
      {\"path\": \"src/auth.py\", \"line\": 45, \"body\": \"🔴 **Critical:** User input passed directly to SQL query — use parameterized queries.\"},
      {\"path\": \"src/models.py\", \"line\": 23, \"body\": \"⚠️ **Warning:** Password stored without hashing.\"},
      {\"path\": \"src/utils.py\", \"line\": 8, \"body\": \"💡 **Suggestion:** This duplicates logic in core/utils.py:34.\"}
    ]
  }"
```

### Step 8: Optional summary in the requested publication scope

Prefer the review body as the summary; do not automatically post a duplicate comment. Use the review output format from `references/review-output-template.md`.

**With gh:**
```bash
require_reviewed_head || exit 1
gh pr comment "$PR_NUMBER" --repo "$GH_OWNER/$GH_REPO" --body "Reviewed commit $REVIEWED_SHA.
$(cat <<'EOF'
## Code Review Summary

**Verdict: Changes Requested** (2 issues, 1 suggestion)

### 🔴 Critical
- **src/auth.py:45** — SQL injection vulnerability

### ⚠️ Warnings
- **src/models.py:23** — Plaintext password storage

### 💡 Suggestions
- **src/utils.py:8** — Duplicated logic, consider consolidating

### ✅ Looks Good
- Clean API design
- Good error handling in the middleware layer

---
*Reviewed by Hermes Agent*
EOF
)"
```

### Step 9: Clean up

```bash
# Remove only the disposable review worktree after checking it has no unpreserved changes.
# Never force-delete a pre-existing user branch.
```

### Decision: Approve vs Request Changes vs Comment

- **Approve** — no critical or warning-level issues, only minor suggestions or all clear
- **Request Changes** — any critical or warning-level issue that should be fixed before merge
- **Comment** — observations and suggestions, but nothing blocking (use when you're unsure or the PR is a draft)
