# Data files

Decimal points, no thousands separators, no currency signs. Empty cell means missing.

## companies.csv, one row per company, focus companies included

| Column | Meaning |
|---|---|
| `ticker,name,group` | Peers are compared within `group` |
| `currency` | Currency of the share price, such as USD |
| `price,market_cap,ev` | Market cap and enterprise value in the same unit |
| `pe,fwd_pe,ev_ebitda,p_tbv,p_fcf` | Current multiples. Empty when negative |
| `growth` | Yearly growth forecast in %, the same measure for every company |
| `eps_last,eps_e1,eps_e2` | Last full year, this year and next year estimates, same basis |
| `eps_thin` | 1 when EPS is so close to zero that percentages mislead |
| `ocf,capex` | Last 12 months, both positive, same unit |
| `op_margin,debt_ebitda,roe_now,roic_now,change_52w` | In %, except the debt multiple |

`growth` should be EPS growth with `fwd_pe`. If EPS starts near zero for any company, use
revenue growth for all of them and set `growth_label` accordingly.

## history.csv, one row per company and fiscal year, five years if possible

`ticker,year,fwd_pe,ev_ebitda,p_tbv,roe,roic,eps`. The chosen yardstick's column is required.

## Text references in report.json

`{{TICKER.field:format}}` or `{{facts.key:format}}`. Also `**bold**` and `[text](https://...)`.

Fields: every number in companies.csv, plus `yard, vs_peers, vs_history, vs_growth, per_growth,
peer_median, hist_avg, hist_low, hist_high, cheap_count, cheap_price, roe_avg, roe_low, g1, g2,
worst, capex_share`.

Formats: `x` 20.6×, `n1` 20.6, `n2` 20.61, `p` 8.4%, `p0` 8%, `s` signed percent, `m` money,
`m0` money rounded, `c` "1 of 3".

## Sources and traps

- stockanalysis.com has `/stocks/<ticker>/` for US and `/quote/<exchange>/<ticker>/` for other
  markets (`bvb` Bucharest, `wse` Warsaw, `sto` Stockholm, `hel` Helsinki), each with
  `statistics/`, `forecast/`, `financials/`, `financials/ratios/` and
  `financials/cash-flow-statement/`. Read them with a page-reading tool, politely.
- Forecast pages use adjusted EPS, statements use reported EPS. Do not mix them in one row.
- Price and statements can be in different currencies. Multiples are safe to compare; EPS and
  prices across companies are not.
- Check index membership against a current list, not memory.
- Company releases (SEC, exchange websites) beat aggregators when they disagree. Note it.
- Record the date of the price. Do not mix prices from different days without saying so.
