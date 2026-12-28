// Runs the page's own calculation on the CSV files, so the check cannot drift from the page.
// Usage: build.py FOLDER --check (which pipes the page in)
import fs from 'node:fs';
const dir = process.argv[2], page = fs.readFileSync(0, 'utf8');
function csv(file) {
  const out = []; let row = [], cell = '', q = false;
  const s = fs.readFileSync(`${dir}/${file}`, 'utf8').replace(/\r/g, '').trimEnd() + '\n';
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === '"' && s[i + 1] === '"') { cell += c; i++; } else if (c === '"') q = false; else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',' || c === '\n') { row.push(cell); cell = ''; if (c === '\n') { out.push(row); row = []; } }
    else cell += c;
  }
  const head = out.shift();
  return out.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] === '' || r[i] == null ? null : r[i]])));
}
// A minimal stand-in for the page, enough to run every chart and table once.
class El {
  constructor(tag) { this.tag = tag; this.kids = []; this.dataset = {}; this.attrs = {}; this.text = ''; this.style = { setProperty() {} }; this.clientWidth = 700; this.offsetWidth = 200; this.offsetTop = 0; this.offsetHeight = 36; }
  set textContent(v) { this.text = String(v); this.kids = []; }
  get textContent() { return this.text + this.kids.map((k) => k.textContent).join(' '); }
  append(...k) { this.kids.push(...k); }
  replaceChildren(...k) { this.text = ''; this.kids = k; }
  setAttribute(k, v) { this.attrs[k] = v; }
}
const d3 = {
  range: (a, b) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i),
  tickStep: (a, b, n) => { const raw = (b - a) / n, p = 10 ** Math.floor(Math.log10(raw)), e = raw / p; return p * (e >= 7.07 ? 10 : e >= 3.16 ? 5 : e >= 1.41 ? 2 : 1); },
};
const data = { companies: csv('companies.csv'), history: csv('history.csv'), facts: fs.existsSync(`${dir}/facts.csv`) ? csv('facts.csv') : [] };
const draws = {};
let calc;
const dash = { onData: (fn) => fn(), calc: (id, o) => { calc = o.fn; data[id] = calc(...o.inputs.map((i) => data[i])); }, draw: (n, fn) => { draws[n] = fn; }, data: (id) => ({ status: 'ok', data: data[id] }), colors: ['x'] };
new Function('dash', 'd3', 'document', page.match(/<script>([\s\S]*)<\/script>/)[1])(dash, d3, { createElement: (t) => new El(t), querySelectorAll: () => [] });
const t = data.tests;
const problems = [], values = [];
for (const m of page.matchAll(/<(\w+)[^>]*data-draw="(\w+)"([^>]*)>/g)) {
  const e = new El(m[1]); for (const a of m[0].matchAll(/data-(\w+)="([^"]*)"/g)) e.dataset[a[1]] = a[2];
  try { draws[m[2]](e); } catch (err) { problems.push(`${m[2]}: ${err.message}`); continue; }
  const out = e.textContent;
  if (/NaN|undefined|Infinity/.test(out) || !out || out === '—') problems.push(`${m[2]} ${e.dataset.field || ''}: shows "${out.slice(0, 80)}"`);
  if (m[2] === 'n') values.push(`${e.dataset.where} ${e.dataset.field}: ${out}`);
}
const fields = new Set(Object.keys(t[0])), bad = [...page.matchAll(/data-source="tests" data-field="(\w+)" data-where="ticker=/g)].map((m) => m[1]).filter((f) => !fields.has(f));
if (bad.length) { console.error('Unknown fields in the text: ' + [...new Set(bad)].join(', ')); process.exit(1); }
const show = (title, cols) => { console.log('\n' + title); console.table(Object.fromEntries(t.map((r) => [r.ticker, Object.fromEntries(cols.map((c) => [c, r[c]]))]))); };
show('Test 1: cheap? (% against peers, own average, growth)', ['yard', 'peer_median', 'vs_peers', 'hist_avg', 'vs_history', 'per_growth', 'vs_growth', 'cheap_count', 'price', 'cheap_price']);
show('Test 2: moat?', ['roe_now', 'roe_avg', 'roe_low', 'roic_now', 'op_margin', 'debt_ebitda']);
show('Test 3: earnings and cash', ['g1', 'g2', 'worst', 'change_52w', 'capex_share', 'p_fcf']);
console.log('\nNumbers in the text\n' + [...new Set(values)].join('\n'));
if (problems.length) { console.error('\nProblems\n' + problems.join('\n')); process.exit(1); }
console.log('\nAll charts, tables and numbers were drawn.');
