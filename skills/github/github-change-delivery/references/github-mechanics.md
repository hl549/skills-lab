# GitHub mechanics

Preferred commands, after version/help/auth preflight:

- `gh issue view N --comments`; `gh pr list --state all --search QUERY`.
- `git fetch origin`; create a new worktree/branch from the resolved remote default branch.
- `git add -- path1 path2`; inspect staged diff before an authorized commit; `git push -u origin HEAD`.
- `gh pr create --draft --base BASE --head BRANCH --title TITLE --body-file BODY_FILE` (omit draft when ready/requested).
- `gh pr view N --json headRefOid,baseRefName,title,url,state,files`; `gh pr checks N`; `gh run view RUN_ID --log-failed`.
- `gh pr comment N --body-file COMMENT_FILE`, `gh pr edit N --add-reviewer USER`, `gh pr close N`: only within communication/change scope.
- `gh pr merge N --squash` or `--auto --squash`: only when authorized; re-read merged state afterward.

REST fallback uses structured JSON files and checked HTTP errors (`curl --fail-with-body` only if supported), API headers and credentials from the approved credential mechanism. Verify the installed/current API contract before mutation; unverified (2026-10-28): create POST `/repos/{owner}/{repo}/pulls`; update PATCH `/pulls/{number}`; comments POST `/issues/{number}/comments`; reviewers POST `/pulls/{number}/requested_reviewers`; merge PUT `/pulls/{number}/merge` with expected `sha` and selected method. Auto-merge uses GraphQL, not that REST merge call. Read every result back.

For CI read both `/commits/{sha}/status` and `/commits/{sha}/check-runs`, with pagination and expected required checks. A bounded poll must not stop at one successful legacy status while Actions is still running. Parse structured JSON and HTTP status before trusting it. Logs may contain secrets; keep output scoped. No blanket `git add .` or unconditional pull/reset/branch deletion.
