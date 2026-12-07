# A-share data endpoints (validated 2026-09 from this host)

All requests: `User-Agent: Mozilla/5.0 ... Chrome/126` header. Sina calls also need
`Referer: https://finance.sina.com.cn/` (kline) or `https://gu.qq.com/` (Tencent).

## Sina — full-market snapshot (primary)
Paged, 100 rows/page, `node=hs_a` ≈ 5552 rows (~56 pages, ~30 s).
```
GET https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData
    ?page={p}&num=100&sort=code&asc=1&node=hs_a&symbol=
```
Row fields (ALL NUMERIC VALUES ARE STRINGS — use fnum()):
`symbol` (sh600371 / sz000713), `code` (600371), `name`, `trade` (现价),
`pricechange`, `changepercent` (今日%), `open/high/low/settlement`,
`volume` (手), `amount` (成交额, 元), `per` (PE), `pb`, `mktcap` (总市值, 万元),
`nmc` (流通市值, 万元), `turnoverratio` (换手%, 字符串), `ticktime` (快照时刻).

Industry node counts: `.../Market_Center.getHQNodeStockCount?node=hs_a` → `"5552"`.

## Sina — 49 industry (板块) nodes
```
GET https://vip.stock.finance.sina.com.cn/q/view/newSinaHy.php
```
Response is **GBK** JS: `var S_Finance_bankuai_sinaindustry = {"new_blhy":"new_blhy,玻璃行业,19,...",...}`.
Regex `"?(new_[a-z0-9]+)"?\s*:\s*"?([^",]+)` → key, CSV (col1=行业名, col2=股票数).
Then per-node member pages: `Market_Center.getHQNodeData?...&node={node}`
(sort=changepercent&asc=0 gives 涨停家 first). 49 nodes ≈ 49 requests.

## Sina — daily K-line (primary kline source)
```
GET https://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData
    ?symbol=sh600371&scale=240&ma=no&datalen=80
```
Rows: `day/open/high/low/close/volume` (OHLC strings, volume=股). **Unadjusted (不复权).**
Stable under load; Tencent kline is the fallback.

## Tencent — sector (板块) gain rank + main-fund flow
```
GET https://proxy.finance.qq.com/cgi/cgi-bin/rank/pt/getRank
    ?board_type=hy&sort_type=price&direct=down&offset=0&length=150
```
**`sort_type` only accepts `price`** (zdf/hsl/ltsz → error code 1619377101).
So fetch by price, then sort client-side on `zdf`. Entry fields (strings):
`name` (板块名), `zdf` (今日%), `zdf_d5/d20/d60`, `zljlr` (主力净流入, 万元),
`lzg` = leader stock {name,zdf,zxj}. ~31 industry sectors returned.

## Tencent — index K-line
```
GET https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sh000001,day,,,12,qfq
```
`data.sh000001.qfqday` → `[[date,open,close,high,low,vol],...]` (note: close at index 2,
NOT the Sina order). Works for `sz399006` (创业板指) too.

## Tencent — stock daily K-line (fallback only, rate-limits)
```
GET https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sz300750,day,,,80,qfq
```
`qfqday` = forward-adjusted bars. Returns **HTTP 501 Not Implemented** when rate-limited
after bursts — back off 2.5–5 s, and prefer the Sina kline above.

## Eastmoney (last resort)
`push2.eastmoney.com/api/qt/clist/get`, `push2his.../kline/get`, `push2ex.../getTopicZTPool`.
From this host these intermittently 502 / drop the connection (RemoteDisconnected) even
for small pages; the numbered mirrors (17./90./36.push2...) don't reliably fix it.
Use only if Sina+Tencent both fail; treat any partial result with suspicion.

## Board-specific limit-up thresholds (for counting 涨停/连板)
| Board | 代码前缀 | 涨停% |
|---|---|---|
| 主板 | 60xxxx, 00xxxx | 9.8 |
| 创业板 | 300/301/302 | 19.8 |
| 科创板 | 688xxx | 19.8 |
| ST/*ST | (name-based) | 4.8 |
Filter out B-shares (code 200/900 prefix) and any name containing `退` before counting.
