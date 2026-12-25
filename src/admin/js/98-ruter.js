// ---------- the address (issue #1009, 24.12.2026): the tab and what is picked in it stand in the hash, so a reload, a copied link and
// the browser's back and forward show the same view, e.g. admin/#trakt?dager=7&adresse=no. The hash never goes to the server: nginx,
// the releases and the page's CSP are as before. Only what says what is looked at goes in it; the personal settings stay in
// localStorage (lys/mørk, «Bare hele dager»), and nothing a player wrote or who a player is (the inbox's search, a player's id): an
// address lands in the browser's history. A value the page does not know falls back to the default, and a default is left out ----------
const RUTE_DAGER = [1, 7, 30, 90, 365], RUTE_DAGER0 = 30;
// per tab: [name in the address, the value now, put a value back, the values allowed (a list or a test), the default]
const RUTE = {
  trakt:[['adresse', () => FN_F.site, v => { FN_F.site = v; }, () => FN_SITE.map(x => x[0]), ''],
         ['sprak', () => FN_F.lang, v => { FN_F.lang = v; }, () => FN_LANG.map(x => x[0]), '']],
  tilbake:[['emne', () => FBF.topic, v => { FBF.topic = v; }, () => ['', ...Object.keys(FBT)], ''],
           ['status', () => FBF.status, v => { FBF.status = v; }, () => ['', ...Object.keys(FBS)], 'new'],
           ['type', () => INB.f.kind, v => { INB.f.kind = v; }, () => ['', ...Object.keys(INB_KIND)], ''],
           ['omrade', () => INB.f.area, v => { INB.f.area = v; }, () => ['', ...INB_AREA], ''],
           ['github', () => INB.f.gh, v => { INB.f.gh = v; }, () => ['', ...Object.keys(INB_GH)], ''],
           ['jonas', () => INB.f.jonas ? '1' : '', v => { INB.f.jonas = v === '1'; }, () => ['', '1'], ''],
           ['side', () => String(INB.pg + 1), v => { INB.pg = +v - 1; }, v => /^[1-9]\d{0,3}$/.test(v), '1']],
  discord:[['vis', () => DCF, v => { DCF = v; }, () => DC_VIS.map(x => x[0]), 'open']]
};
// '' is a real pick where the default is not '' («Alle statuser»): it is written as «alle»
const ruteUt = (v, def) => v === '' && def !== '' ? 'alle' : v;
function ruteHash(){ const q = [];
  if (DAYS !== RUTE_DAGER0) q.push('dager=' + DAYS);
  (RUTE[TAB] || []).forEach(([k, get, , , def]) => { const v = get(); if (v !== def) q.push(k + '=' + encodeURIComponent(ruteUt(v, def))); });
  return '#' + TAB + (q.length ? '?' + q.join('&') : ''); }
// read the address into the page; says what changed (days, the tab's picks), or null for an address that is not a tab
function ruteLes(){ const m = /^#([a-z0-9]+)(?:\?(.*))?$/.exec(location.hash); if (!m || !TABS.some(x => x[0] === m[1])) return null;
  const p = new URLSearchParams(m[2] || ''), d = +p.get('dager'), nd = RUTE_DAGER.includes(d) ? d : RUTE_DAGER0, ch = {tab:m[1] !== TAB, days:nd !== DAYS, picks:false};
  TAB = m[1]; DAYS = nd;
  (RUTE[TAB] || []).forEach(([k, get, set, ok, def]) => { let v = p.has(k) ? p.get(k) : def; if (v === 'alle' && def !== '') v = '';
    const fine = typeof ok === 'function' && ok.length ? ok(v) : ok().includes(v); if (!fine) v = def; if (v !== get()){ set(v); ch.picks = true; } });
  return ch; }
// write the address after each drawing, only when it changed: a new tab is a new step in the history (back goes to the tab before),
// a new pick on the same tab replaces the step (back does not walk through every pick). The refresh every minute changes nothing
let RUTE_TAB = null;
function ruteSkriv(){ const h = ruteHash(); if (h !== location.hash){ const u = location.pathname + location.search + h;
    if (RUTE_TAB && RUTE_TAB !== TAB) history.pushState(null, '', u); else history.replaceState(null, '', u); } RUTE_TAB = TAB; }
// back, forward, or an address typed or pasted: read it, and fetch again what the change needs
addEventListener('hashchange', () => { if (location.hash === ruteHash()) return; const ch = ruteLes(); if (!ch) return; RUTE_TAB = TAB;
  if (ch.days){ DATA = null; TR = null; }
  if (ch.picks && TAB === 'trakt') FNF = null;
  if (ch.picks && TAB === 'tilbake'){ FB = null; INB.d = null; INB.seq++; INB.busy = false; }
  render(); if (ch.tab) scrollTo(0, 0); });
