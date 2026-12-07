---
name: github-auth
description: Use when configuring or diagnosing GitHub auth.
version: 2.0.0
---


# GitHub authentication

Triggers: GitHub login, git credentials, HTTPS token, SSH key, gh auth, account switching.

1. Discover `git --version`, optional `gh --version`, configured remote host and local repository identity. Inspect credential helper names without dumping credential files. `gh auth status` identifies available accounts but does not certify every repository operation. Installed-command and live-account workflow is unverified (2026-10-28) on this host without gh/credentials; follow installed help and [official authentication docs](https://cli.github.com/manual/gh_auth_login).
2. Reuse authorized credentials. For interactive login use the installed gh browser/device flow. Headless automation can use a least-privileged token through the supported environment/secret mechanism; avoid printing it, shell history, process-argument literals and credential-bearing remote URLs. Fine-grained tokens need the selected repository and operation-specific permissions plus any organization approval/SSO. Classic tokens have broader scopes; do not default to full repo/workflow for a read task.
3. For HTTPS git, use the user's approved OS credential manager or gh's supported git setup after inspecting scope. Do not unconditionally replace global helpers or write internal hosts.yml. Git's plaintext store is an explicit storage choice, not a prerequisite. For SSH reuse an appropriate key or generate a new named key without overwriting existing keys; add only the public key to the account. Preserve the user's passphrase/agent choice. Set remote URLs per repository; avoid global HTTPS-to-SSH rewriting.
4. Verify identity separately: authenticated API `/user` or SSH greeting. SSH's successful greeting may use a nonzero exit because shell access is unavailable; inspect the documented message. Verify repository **read** with `git ls-remote REMOTE`. Public read access may succeed anonymously. Inspect API/token repository permissions for required writes, recognizing branch rules/SSO can still prevent them. A read test does not prove push access.
5. Verify **write** through the actual user-authorized operation and read back its result (commit SHA/ref, issue or PR). A dry-run provides partial diagnostics, not proof of a completed write. Do not create a test branch merely to certify login without that scope.
6. Keep commit author identity separate from authentication identity. Use repository-local name/email if configuration is required. Recheck intended host/account after switching credentials; validate final remote URL has no secret.

## Troubleshooting and optional adapters

- HTTP 401: expired/revoked/wrong-host credential; re-authenticate through the supported flow. HTTP 403: inspect permissions, organization approval, SSO, rate limits and branch rules before changing scopes.
- Multiple accounts: explicit gh host/account or SSH host aliases with separate named keys; bind the repository remote to the intended identity.
- Blocked SSH port 22: verify GitHub's current SSH-over-443 instructions and configure an explicit host alias if appropriate.
- PTY/device login: preserve returned expiry and polling interval, stop on denial/expiry, and bound retries. Do not hand-code an undocumented client credential or display token-bearing responses.
- No gh: git supports read/push and a configured credential helper; REST can use the already supplied secret with HTTP error checks, pagination and readback. Never scrape unrelated .env files or print stored tokens.

The bundled legacy credential helper is an optional local compatibility utility; inspect it before use, never run it to stdout in logs, and prefer the supported manager/API route above.
