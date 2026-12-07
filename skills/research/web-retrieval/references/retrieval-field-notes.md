# Retrieval field notes (added 2026-10-02, Azul tournament-research session)

Extensions to the main SKILL.md, pending curator merge into the doc.

## DuckDuckGo Lite rate-limiting
Works reliably at moderate pace, but 5+ rapid queries within a session
(e.g. looping over several team names in quick succession) starts returning
the "bots use DuckDuckGo too — select all squares containing a duck"
CAPTCHA. When CAPTCHA'd: stop hammering it, fall back to GitHub API repo
search, direct site navigation, or another engine. Space queries out; one
CAPTCHA does not mean permanent block.

## GitHub API repo search (find open-source projects by name)
Unauthenticated, ~10 req/min, reliable headless:

```bash
curl -s "https://api.github.com/search/repositories?q=<terms>&per_page=20" \
  -H "Accept: application/vnd.github+json"
```

Use to establish "team X has no public repo": search each candidate name
(`404Error azul`, `Mark I azul`, ...). `/search/code` needs a token (401) —
do not rely on code search unauthenticated.

## JS-heavy / SPA tournament sites (e.g. play.toornament.com)
- Snapshot click-through frequently no-ops (click reports success, page
  unchanged). Extract hrefs via `browser_console`:
  `Array.from(document.querySelectorAll('a')).filter(a=>/NAME/.test(a.textContent)).map(a=>({t:a.textContent.trim().slice(0,40),h:a.href}))`
  then `browser_navigate` to the href.
- For dense result lists, `browser_console` with
  `document.body.innerText.slice(0, N)` is faster and cleaner than snapshot.
- Tournament platforms rarely link participant repos; participant pages
  usually show only bot display names.
