---
name: a-share-market-data
description: Use when retrieving Chinese A-share market data.
version: 1
author: hermes-agent
license: MIT
metadata:
  hermes:
    tags:
    - finance
    - china
    - a-share
    - screening
    - kline
---


# A-Share Market Data (CN stocks: quotes, K-lines, sectors, screening)

## When to Use

Use when the user asks about Chinese A-share stocks (600xxx/000xxx/300xxx/688xxx...): single-stock trend analysis, 涨停/跌停 stats, sector (板块) rotation, limit-up ladder (连板梯队), or the user's daily short-term Top-10 screener. Not for HK/US markets or non-market tasks.

## Preflight and schedule

This export provides the reusable feed/screening procedure; the former private screener and cron ID are not bundled or presumed active. Discover an authorized scheduler and data client before activation; record client versions, feed schema and trading calendar. Feed endpoints and screening performance are **unverified (2026-10-28)**; historical observations below are diagnostics, not current service guarantees.

If delivery should occur at 18:00 Beijing, configure `18:00 Asia/Shanghai` on trading days. In 2026, 09:00 Europe/London is 17:00 Beijing in winter and 16:00 during British summer time. Test both dates with Python zoneinfo; inspect the scheduler's returned timezone and next-run timestamps. Weekdays alone do not establish a trading day.

For each run retain source, exchange/code identity, as-of timestamp, price/volume units, adjustment basis, fetch success counts and rejection reasons. Validate a representative quote/K-line against another source, paginate until completion and treat missing feeds as incomplete, never zero passing stocks. Write dated JSON and a readable report to a chosen output directory; reopen both and compare counts/values to the fetched records.

## Historical data-source candidates (2026-09; revalidate before use)

| Need | Primary | Fallback |
|---|---|---|
| Full-market snapshot (~5552 rows: price, %, amount, 换手, 流通市值) | Sina `Market_Center.getHQNodeData` paged, `node=hs_a` | — |
| Industry (板块) membership + per-sector 涨停 counts | Sina 49 industry nodes from `newSinaHy.php` | — |
| Sector gain rank + main-fund flow (主力净流入) | Tencent `rank/pt/getRank` board_type=hy | — |
| Daily K-line (80 bars, OHLCV) | Sina `CN_MarketDataService.getKLineData` | Tencent `fqkline` (rate-limits easily) |
| Index K-line | Tencent `ifzq.gtimg.cn` (sh000001/sz399006) | — |
| Eastmoney push2/push2his | last-resort probe only — mostly 502/RemoteDisconnected here | |

Exact endpoint URLs + parameter strings + field meanings: `references/endpoints.md`.

## Optional configurable screening example (not validated investment advice)

1. **Gate (空仓 rule):** market 涨停 > 25 AND 跌停 ≤ 10 (fail if > 30) AND index not on consecutive big red days. Fail → "空仓，不做个股", do not pick stocks.
2. **主线板块:** industry nodes with ≥3 涨停; cross-check Tencent sector rank (今日涨幅 + 5日 + 主力净流入).
3. **Stock filters (all must pass):** 流通市值 30–120亿; 成交额 ≥ 3亿; 换手 5–18% best, hard-reject > 25%; MA5 > MA10 > MA20 with price ≥ MA5 & MA10 (多头); mid-low position (within 25% of 60d high, 60d gain < 120% — reject already-doubled stocks); 量比 (today vol / 5d avg) ≥ 1.5.
4. **Pattern (must hit A or B):** A 平台突破 (14d box, close > box high, volume up) / B 龙回头 (prior >30% 60d run, volume-shrinking pullback to MA10 not breaking MA20, now small green candle re-expanding). Score: pattern + 连板 count + 首板 bonus; top 10 by score.
5. **Historical risk-rule example**, only include when explicitly selected and label as user-configurable/unvalidated: 竞价量比>2、高开2–5%才接力; 跌破10日线离场; 止损 −3~−5%; 单只仓位 ≤ 20–30%; 不构成投资建议.

## Pitfalls (learned the hard way)

- **Sina returns numeric fields as strings** (`"changepercent": "10.01"`, `nmc`, `amount`, ...). Wrap every read in a safe `fnum()` that handles `""`/`"-"` → `None`. A bare float() crashes the whole pipeline.
- **`newSinaHy.php` is GBK-encoded** → decode with `.decode("gbk", "replace")`; regex out `"new_xxx":"csv"` pairs.
- **Silent empty results = upstream fetch failure, not "nothing passed".** When Tencent kline got rate-limited, every stock silently dropped (`if not kl: continue`) and the run returned "0 passed" — a false negative. Always log per-source fetch success counts; the result JSON carries `kl_fetch_fail` and `reject_log` for this reason. Verify `K线获取: N/M 成功` before trusting an empty top-10.
- **Tencent `web.ifzq.gtimg.cn` rate-limits with HTTP 501** after bursts of probing. Stagger kline requests (~0.12 s), back off on 501/403/429, and prefer Sina kline as primary.
- **Limit-up rules depend on board, security status, listing stage and date.** Fetch the applicable exchange rule and reference price; historical percentage heuristics are not authoritative limit prices. Use exchange-provided limit fields where validated.
- **B-shares & delisted stocks pollute counts** (esp. the 其它行业 node: "神城B退" etc.). Filter codes starting 200/900 and names containing "退" before counting 涨停.
- **Tencent `getRank` only accepts `sort_type=price`** — zdf/hsl/ltsz all error (code 1619377101). Fetch by price then sort client-side.
- Sina pagination caps at 100 rows/page; hs_a ≈ 5552 rows → ~56 pages, ~30 s total.
- Sina snapshot `ticktime` (e.g. `15:36`) tells you whether data is intraday or post-close — say which in the reply.
- Check Sina K-line adjustment basis. Corporate actions can distort moving averages and returns; do not assume unadjusted prices are suitable.

## Verify

Check full pagination, K-line coverage, missing-field and rejection distributions, as-of/trading date and units. Read back every generated quote/screening row; preserve unknown values. A zero-result report requires successful source coverage, otherwise report incomplete. Live feed, exchange-rule and scheduler validation are required before enabling the optional scheduled workflow.
