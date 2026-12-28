---
name: eisman-stock-check
description: Evaluate whether a listed company is worth buying using Steve Eisman's method (cheap on the sector's own yardstick, a real moat, earnings that will hold), and publish the result as a dashboard artifact with charts, tables and sources. Use this whenever the user asks to evaluate, analyse, value or compare stocks or companies, asks "is X cheap", "should I buy X", "is X a trap", wants P/E or EV/EBITDA against peers, asks for a buy price, or mentions Eisman, even if they do not ask for a dashboard. Works for any exchange and for loss-making companies. Not for funds, bonds, options or whole-portfolio reviews.
---

# Eisman stock check

Judge one or more companies the way Steve Eisman describes, then publish a dashboard.
His rule: a good cheap stock is cheap on the yardstick its sector uses, has a real moat,
and has earnings likely to hold. Miss one and it is a trap.

Read `references/method.md` before choosing peers or writing a verdict, and
`references/data.md` before collecting numbers.

## 1. Scope

- Focus companies: the ones the user named. Peers: 2 to 6 listed companies in the same
  business. Follow any limit the user set (for example "only S&P 500"). If the home market
  has no real peers, use foreign ones and say so on the page.
- Pick the yardstick with the table in `references/method.md`, and be ready to say why.
- Do not ask about things you can decide sensibly. State the choice on the page.

## 2. Collect

Fetch every number today; prices and estimates from memory are out of date. Also look for
news that changes the earnings base or the share count: mergers, share issues, guidance
cuts, lawsuits, regulators. This is where the answer to "cheap for a reason" is found.
Fetch pages for several companies in parallel. If a site refuses, use another source.

Work in a folder of its own, such as `analysis/<name>/`, and write:

- `companies.csv` and `history.csv`: columns in `references/data.md`. Leave a cell empty
  when a number is missing. Never fill a gap with a guess.
- `facts.csv` (optional): `key,value,label,source` for single figures used in the text.
- `report.json`: the words. Copy `evals/sample/report.json` and rewrite it.

## 3. Calculate, then write

```
python3 <skill>/scripts/build.py <folder> --check
```

This prints the three tests for every company and runs every chart and table once. Write the verdicts only after reading it,
because the numbers often disagree with the first impression. In `report.json`:

- The title is the conclusion, in plain words, including when the answer is "no".
- Numbers inside text are references, so they always match the data and show their source:
  `{{UNP.fwd_pe:x}}`, `{{facts.organic:p}}`. Formats are listed in `references/data.md`.
- Explain a comparison that flatters or punishes a company: a peer that is a takeover
  target, a depressed earnings year, one-off items, high debt.
- "Why is it cheap?" and "why is it expensive?" need a real answer, not a restated ratio.
- End with "I own this because..." and one or two numbers that would prove it wrong.
- Mark what is your judgement. Eisman gives no numeric cut-offs; the 5% band is this skill's.

## 4. Publish

The page is a dashboard made from the "Data" artifact type (slug
`7dfcf06e-b15d-4b48-aeaf-1d6edfc6d7a0`), through the claude-artifacts tools.

1. `create_from_type` with that slug and a title. Skip it when updating an existing one.
2. `upload_asset` with the CSV files. Note the `/_blob/...` url of each.
3. Build the documents:
   ```
   python3 <skill>/scripts/build.py <folder> --out <folder>/.publish \
     --asset companies=/_blob/... --asset history=/_blob/... --asset facts=/_blob/...
   ```
4. `db_write_files` with the entries the script prints. On an update, read each document
   first and pass its `ifVersion`; if the page was edited by hand, carry the edits over.
5. Read `data/users/<id from db_whoami>/check` and `runs`. Fix what they report. If
   neither exists, nobody has the page open: say the page has not been checked.
6. Delete the `.publish` folder.

If these tools are missing, give the same content as a Markdown report with tables, and
say that no dashboard could be published.

## 5. Answer

Lead with the verdict, then a small table of the numbers behind it, then what would change
it. Link the dashboard and list sources. Say that it is analysis, not investment advice.

Keep the user's holdings, account sizes and other personal details off the dashboard unless
they ask for them there: dashboards get shared, and the evaluation does not depend on them.
