#!/usr/bin/env python3
"""Turn a folder with report.json and CSV files into dashboard documents.

  build.py FOLDER --check                      print the three tests (needs node)
  build.py FOLDER --out DIR --asset id=/_blob/ID ...   write documents to publish
"""
import argparse, csv, datetime, html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YARDS = {"fwd_pe": "Forward P/E", "ev_ebitda": "EV/EBITDA", "p_tbv": "Price / tangible book", "pe": "Trailing P/E"}
FORMATS = {"x", "n1", "n2", "p", "p0", "s", "m", "m0", "c"}
REQUIRED = "ticker name group currency price market_cap ev growth eps_last eps_e1 eps_e2 ocf capex op_margin debt_ebitda roe_now roic_now change_52w fwd_pe ev_ebitda p_fcf".split()


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load(folder):
    report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    companies, history = rows(folder / "companies.csv"), rows(folder / "history.csv")
    facts = rows(folder / "facts.csv") if (folder / "facts.csv").exists() else []
    yard, problems = report["yardstick"], []
    if yard not in YARDS:
        problems.append(f"yardstick must be one of {', '.join(YARDS)}")
    problems += [f"companies.csv: no column {c}" for c in [*REQUIRED, yard] if c not in companies[0]]
    problems += [f"history.csv: no column {c}" for c in ("ticker", "year", "roe", "eps", yard) if c not in history[0]]
    known = {c["ticker"] for c in companies}
    problems += [f"focus {t} is not in companies.csv" for t in report["focus"] if t not in known]
    problems += [f"history.csv: unknown ticker {h['ticker']}" for h in history if h["ticker"] not in known]
    if problems:
        sys.exit("\n".join(dict.fromkeys(problems)))
    return report, companies, history, facts


def render(folder):
    report, companies, history, facts = load(folder)
    tickers, keys = {c["ticker"] for c in companies}, {f["key"] for f in facts}

    def reference(m):
        name, field, fmt = m[1], m[2], m[3]
        if fmt not in FORMATS:
            sys.exit(f"Unknown format in {m[0]}")
        if name == "facts":
            if field not in keys:
                sys.exit(f"{m[0]}: not in facts.csv")
            src, col, where = "facts", "value", f"key={field}"
        else:
            if name not in tickers:
                sys.exit(f"{m[0]}: unknown ticker")
            src, col, where = "tests", field, f"ticker={name}"
        return f'<span data-draw="n" data-source="{src}" data-field="{col}" data-where="{html.escape(where)}" data-f="{fmt}">—</span>'

    def text(s):
        s = html.escape(s, quote=True)
        s = re.sub(r"\{\{([\w.\-]+)\.(\w+):(\w+)\}\}", reference, s)
        if "{{" in s:
            sys.exit(f"Bad reference in: {s[:120]}")
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        return re.sub(r"\[([^\]]+)\]\((https://[^\s)]+)\)", r'<a href="\2">\1</a>', s)

    def stat(label, ticker, field, fmt):
        return f"<dt>{label}</dt><dd>{reference(re.match(r'(.+)[.](.+):(.+)', f'{ticker}.{field}:{fmt}'))}</dd>"

    yard, label = report["yardstick"], report.get("yardstick_label") or YARDS[report["yardstick"]]
    names = {c["ticker"]: c["name"] for c in companies}
    second = ("Trailing P/E", "pe") if yard == "fwd_pe" else ("Forward P/E", "fwd_pe")
    cards = []
    for c in report["cards"]:
        t = c["ticker"]
        tests = "".join(f"<li><b>{q} {text(c[k]['verdict'])}.</b> {text(c[k]['text'])}</li>" for q, k in
                        (("Cheap?", "cheap"), ("Moat?", "moat"), ("Will earnings hold?", "earnings")))
        cards.append(
            f'<div class="card" id="card-{t.lower()}" data-embeddable><h3>{html.escape(names[t])} ({html.escape(t)})</h3>'
            f'<div class="big">{reference(re.match(r"(.+)[.](.+):(.+)", f"{t}.yard:x"))}</div><div class="mut">{html.escape(label)}</div>'
            f'<dl class="stats">{stat(second[0], t, second[1], "x")}{stat("Against peers’ median", t, "vs_peers", "s")}'
            f'{stat("Against its own average", t, "vs_history", "s")}{stat("Price now", t, "price", "m")}'
            f'{stat("Price that would pass as cheap", t, "cheap_price", "m")}</dl><ul class="tests">{tests}</ul></div>')
    s = report["sections"]
    extra = "".join(f'<section id="{html.escape(x["id"])}"><h2>{text(x["heading"])}</h2>' + "".join(f"<p>{text(p)}</p>" for p in x["text"]) + "</section>"
                    for x in report.get("extra", []))
    theses = "".join(
        f'<div class="card" id="thesis-{t["ticker"].lower()}"><h3>{html.escape(names[t["ticker"]])}</h3><p>{text(t["own"])}</p>'
        f'<p class="mut last"><b>{text(t.get("label", "Sell if"))}</b> {text(t["sell"])}</p></div>' for t in report["theses"])
    fill = {
        "TITLE": text(report["title"]), "INTRO": text(report["intro"]), "ASOF": text(report["asof"]),
        "CARDS": "".join(cards), "EXTRA": extra, "THESES": theses,
        "YARD": html.escape(label), "GROWTH": html.escape(report["growth_label"]),
        "SECOND": second[0], "SECOND_FIELD": second[1],
        "NOTES": "".join(f"<li>{text(n)}</li>" for n in report["notes"]),
        **{f"{k.upper()}_{p}": text(s[k].get(q, "")) for k in ("now", "history", "cheap", "moat", "earnings", "cash") for p, q in (("H", "heading"), ("P", "text"), ("N", "note"))},
    }
    page = (ROOT / "assets/dashboard.html").read_text(encoding="utf-8")
    page = re.sub(r"%%(\w+)%%", lambda m: fill[m[1]], page)
    years = sorted({int(h["year"]) for h in history})
    config = {"yard": yard, "focus": report["focus"], "label": label, "second": second[1]}
    page = page.replace("/*CONFIG*/{}", json.dumps(config)).replace("'/*YARD*/'", json.dumps(yard))
    return page.replace("@@YEARS@@", f"{years[0]} to {years[-1]}"), report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--asset", action="append", default=[], metavar="ID=URL")
    a = ap.parse_args()
    page, report = render(a.folder)
    if a.check:
        sys.exit(subprocess.run(["node", ROOT / "scripts/check.mjs", a.folder], input=page, text=True).returncode)
    if not a.out:
        ap.error("give --check or --out")
    assets = dict(x.split("=", 1) for x in a.asset)
    wanted = ["companies", "history"] + (["facts"] if (a.folder / "facts.csv").exists() else [])
    for w in wanted:
        if not re.fullmatch(r"/_blob/\w+", assets.get(w, "")):
            ap.error(f"--asset {w}=/_blob/... is missing or wrong")
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    titles = {"companies": "Valuation and estimates", "history": "Yearly valuation, returns and EPS", "facts": "Single figures from reports"}
    docs = {"dash/meta": {"title": report["short_title"], "lang": report.get("lang", "en")}, "files/index.html": {"text": page}}
    for w in wanted:
        docs[f"datasets/{w}"] = {"title": titles[w], "description": report["data_note"], "updated": {"at": now, "by": "Claude"},
                                 "source": {"kind": "file", "url": assets[w], "name": f"{w}.csv", "format": "csv"}}
    a.out.mkdir(parents=True, exist_ok=True)
    entries = []
    for path, doc in docs.items():
        f = a.out / (path.replace("/", "_") + ".json")
        f.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        entries.append({"op": "set", "path": path, "file_path": str(f.resolve())})
    print(json.dumps(entries, indent=1))


if __name__ == "__main__":
    main()
