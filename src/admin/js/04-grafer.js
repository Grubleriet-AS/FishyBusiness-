// ---------- the charts: lines with a crosshair and one tooltip for every series, the period before as a grey line, the numbers behind
// as a table. Drawn as SVG strings (the page's policy runs only its own script); the hover reads CH by the chart's id ----------
const CH = {}; let CHN = 0;
const dm = d => { const p = String(d).slice(5, 10).split('-'); return +p[1] + '.' + +p[0] + '.'; };
const cmp = v => { v = +v || 0; const a = Math.abs(v); return a >= 1e6 ? nf(v / 1e6, 1) + ' mill.' : a >= 1e4 ? nf(v / 1e3, 0) + 'k' : nf(v, a < 10 && v % 1 ? 1 : 0); };
function ticks(max){ if (!(max > 0)) return [0, 1]; const raw = max / 4, p = Math.pow(10, Math.floor(Math.log10(raw))), st = [1, 2, 2.5, 5, 10].map(x => x * p).find(x => x >= raw) || p * 10;
  const t = []; for (let v = 0; v <= max + st * 0.001; v += st) t.push(+v.toFixed(6)); if (t[t.length - 1] < max) t.push(+(t[t.length - 1] + st).toFixed(6)); return t; }
// S: [{name, cls ('s1'|'s2'|'s3'), v:[number|null], ghost?}], X: labels (dates or weeks), ghost: the period before (same length) or null,
// fmt for values. With two series, each may carry its own period before (S[k].ghost, issue #1010): a faint dashed line in its colour.
// o.bars: one series as bars (uneven days, such as the revenue, many at 0 and a few large), the period before still a grey line
function lineChart(S, X, o){ o = o || {}; if (!X.length) return '<p class="note">Ingen data ennå.</p>'; const id = 'ch' + (++CHN), W = 640, H = 214, PL = 52, PR = 40, PT = 10, PB = 34, pw = W - PL - PR, ph = H - PT - PB, n = X.length, fmt = o.fmt || cmp;
  const all = S.flatMap(s => s.v.concat(s.ghost || [])).concat(o.ghost || []).filter(v => v != null && isFinite(v)), tk = ticks(Math.max(o.min || 0, ...all, 0)), top = tk[tk.length - 1] || 1;
  const bars = !!o.bars, bw = pw / n, xp = i => bars ? PL + bw * (i + 0.5) : PL + (n <= 1 ? pw / 2 : pw * i / (n - 1)), yp = v => PT + ph - ph * v / top;
  const path = v => { let d = '', pen = false; v.forEach((y, i) => { if (y == null || !isFinite(y)){ pen = false; return; } d += (pen ? 'L' : 'M') + xp(i).toFixed(1) + ' ' + yp(y).toFixed(1); pen = true; }); return d; };
  const lone = (v, st) => v.map((y, i) => y != null && isFinite(y) && (i === 0 || v[i - 1] == null) && (i === n - 1 || v[i + 1] == null) ? '<circle cx="' + xp(i).toFixed(1) + '" cy="' + yp(y).toFixed(1) + '" r="2.5" style="' + st + '"/>' : '').join('');
  let s = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(o.label || S.map(x => x.name).join(', ')) + '">';
  tk.forEach(t => { s += '<line class="gl" x1="' + PL + '" x2="' + (W - PR) + '" y1="' + yp(t) + '" y2="' + yp(t) + '"/><text x="' + (PL - 8) + '" y="' + (yp(t) + 3.5) + '" text-anchor="end">' + esc(fmt(t)) + '</text>'; });
  s += '<line class="ax" x1="' + PL + '" x2="' + (W - PR) + '" y1="' + (PT + ph) + '" y2="' + (PT + ph) + '"/>';
  const lb = Math.max(1, Math.ceil(n / (o.xn || 6))); for (let i = 0; i < n; i += lb){ if (n - 1 - i < lb * 0.5 && i !== n - 1 && n > 2) continue; s += '<text x="' + xp(i) + '" y="' + (H - 8) + '" text-anchor="middle">' + esc(o.xl ? o.xl(X[i]) : dm(X[i])) + '</text>'; }
  if (n > 2 && (n - 1) % lb) s += '<text x="' + xp(n - 1) + '" y="' + (H - 8) + '" text-anchor="middle">' + esc(o.xl ? o.xl(X[n - 1]) : dm(X[n - 1])) + '</text>';
  if (bars) S[0].v.forEach((y, i) => { if (y == null || !isFinite(y) || y <= 0) return; const h = Math.max(1, ph * y / top);
    s += '<rect class="br" x="' + (xp(i) - bw * 0.36).toFixed(1) + '" y="' + (PT + ph - h).toFixed(1) + '" width="' + (bw * 0.72).toFixed(1) + '" height="' + h.toFixed(1) + '" style="fill:var(--' + S[0].cls + ')"/>'; });
  S.forEach(x => { if (x.ghost) s += '<path class="gs" style="stroke:var(--' + x.cls + ')" d="' + path(x.ghost) + '"/>'; });
  if (o.ghost) s += '<path class="gh" d="' + path(o.ghost) + '"/>' + lone(o.ghost, 'fill:var(--ghost)');
  if (S.length === 1 && o.area !== false && !bars && !S[0].v.some(y => y == null || !isFinite(y))){ const v = S[0].v, f = v.map((y, i) => y == null ? null : i).filter(i => i != null);
    if (f.length > 1) s += '<path d="' + path(v) + 'L' + xp(f[f.length - 1]).toFixed(1) + ' ' + (PT + ph) + 'L' + xp(f[0]).toFixed(1) + ' ' + (PT + ph) + 'Z" style="fill:var(--' + S[0].cls + ');opacity:.1"/>'; }
  S.forEach((x, k) => { if (!(bars && k === 0)) s += '<path class="ln" style="stroke:var(--' + x.cls + ')" d="' + path(x.v) + '"/>' + lone(x.v, 'fill:var(--' + x.cls + ')'); });
  // the end: a dot on each line and its value beside it (only when the lines' ends stand apart)
  const ends = bars ? [] : S.map(x => { let i = x.v.length - 1; while (i >= 0 && (x.v[i] == null || !isFinite(x.v[i]))) i--; return i < 0 ? null : {i, v:x.v[i], cls:x.cls}; }).filter(Boolean);
  const apart = ends.length < 2 || Math.abs(yp(ends[0].v) - yp(ends[1].v)) > 14;
  ends.forEach(e => { s += '<circle class="ed" cx="' + xp(e.i) + '" cy="' + yp(e.v) + '" r="4" style="fill:var(--' + e.cls + ')"/>'; if (apart) s += '<text class="el" x="' + (xp(e.i) + 7) + '" y="' + (yp(e.v) + 4) + '">' + esc(fmt(e.v)) + '</text>'; });
  s += '<line class="xh" x1="0" x2="0" y1="' + PT + '" y2="' + (PT + ph) + '"/>' + S.map((x, k) => '<circle class="hd" data-k="' + k + '" r="4" cx="-9" cy="-9" style="fill:var(--' + x.cls + ')"/>').join('') + '</svg>';
  CH[id] = {S, X, ghost:o.ghost, gx:o.gx, fmt:o.tfmt || fmt, xl:o.xll || o.xl, W, PL, pw, n, xp, yp, bars, gname:o.gname || 'Perioden før'};
  const sg = S.some(x => x.ghost), lg = S.length > 1 || o.ghost ? '<div class="lg">' + S.map(x => '<span><i style="background:var(--' + x.cls + ')"></i>' + esc(x.name) + '</span>').join('') + (o.ghost ? '<span><i style="background:var(--ghost)"></i>' + esc(o.gname || 'Perioden før') + '</span>' : '') + (sg ? '<span><i class="gsk"></i>Stiplet: ' + esc((o.gname || 'Perioden før').toLowerCase()) + '</span>' : '') + '</div>' : '';
  const tv = '<details class="tvw"><summary>Vis tallene</summary><div class="scroll"><table><tr><th>' + (o.xh || 'Dag') + '</th>' + S.map(x => '<th>' + esc(x.name) + '</th>' + (x.ghost ? '<th>' + esc(x.name) + ', før</th>' : '')).join('') + (o.ghost ? '<th>' + esc(o.gname || 'Perioden før') + '</th>' : '') + '</tr>' +
    X.map((d, i) => '<tr><td>' + esc(o.xll ? o.xll(d) : o.xl ? o.xl(d) : d) + '</td>' + S.map(x => '<td>' + (x.v[i] == null ? '–' : esc((o.tfmt || fmt)(x.v[i]))) + '</td>' + (x.ghost ? '<td>' + (x.ghost[i] == null ? '–' : esc((o.tfmt || fmt)(x.ghost[i]))) + '</td>' : '')).join('') + (o.ghost ? '<td>' + (o.ghost[i] == null ? '–' : esc((o.tfmt || fmt)(o.ghost[i]))) + '</td>' : '') + '</tr>').reverse().join('') + '</table></div></details>';
  return lg + '<div class="ch" data-ch="' + id + '">' + s + '<div class="tip"></div></div>' + tv; }
// the axis text the same size on the screen whatever the chart's width (the SVG scales with its column)
function chFont(){ document.querySelectorAll('.ch[data-ch] svg').forEach(v => { const w = v.getBoundingClientRect().width; if (w) v.style.setProperty('--fs', (11.5 * 640 / w).toFixed(2) + 'px'); }); }
addEventListener('resize', () => chFont());
function chWire(){ chFont(); document.querySelectorAll('.ch[data-ch]').forEach(el => { const c = CH[el.dataset.ch]; if (!c) return; const svg = el.querySelector('svg'), tip = el.querySelector('.tip'), xh = el.querySelector('.xh'), hd = el.querySelectorAll('.hd');
  const at = e => { const r = svg.getBoundingClientRect(); if (!r.width) return; const fx = (e.clientX - r.left) / r.width * c.W, i = Math.max(0, Math.min(c.n - 1, c.bars ? Math.floor((fx - c.PL) / c.pw * c.n) : Math.round((fx - c.PL) / c.pw * (c.n - 1))));
    el.classList.add('hov'); const x = c.xp(i); xh.setAttribute('x1', x); xh.setAttribute('x2', x);
    hd.forEach(h => { const v = c.S[+h.dataset.k].v[i]; if (v == null){ h.setAttribute('cx', -9); h.setAttribute('cy', -9); return; } h.setAttribute('cx', x); h.setAttribute('cy', c.yp(v)); });
    tip.textContent = ''; const t = document.createElement('div'); t.className = 'td'; t.textContent = c.xl ? c.xl(c.X[i]) : new Date(c.X[i] + 'T12:00:00').toLocaleDateString('nb-NO', {weekday:'short', day:'numeric', month:'short'}); tip.appendChild(t);
    const row = (cls, v, name) => { const r2 = document.createElement('div'); r2.className = 'tr'; const k = document.createElement('i'); k.style.background = 'var(--' + cls + ')'; const b = document.createElement('b'); b.textContent = v == null ? '–' : c.fmt(v); const sp = document.createElement('span'); sp.textContent = name; r2.append(k, b, sp); tip.appendChild(r2); };
    c.S.forEach(s => { row(s.cls, s.v[i], s.name); if (s.ghost) row(s.cls, s.ghost[i], s.name + ', ' + c.gname.toLowerCase() + (c.gx ? ' (' + dm(c.gx[i]) + ')' : '')); }); if (c.ghost) row('ghost', c.ghost[i], c.gname + (c.gx ? ' (' + dm(c.gx[i]) + ')' : ''));
    const tw = tip.offsetWidth, px = x / c.W * r.width; tip.style.transform = 'translate(' + Math.round(px + 14 + tw > r.width ? px - tw - 14 : px + 14) + 'px,6px)'; };
  el.onpointermove = at; el.onpointerdown = at; el.onpointerleave = () => el.classList.remove('hov'); }); }
function spark(v, cls){ const f = v.filter(x => x != null); if (f.length < 2) return ''; const W = 200, H = 34, m = Math.max(...f, 1e-9), mn = Math.min(...f, 0), n = v.length;
  const xp = i => 2 + (W - 4) * i / (n - 1), yp = y => H - 3 - (H - 6) * (y - mn) / ((m - mn) || 1); let d = '';
  v.forEach((y, i) => { if (y != null) d += (d ? 'L' : 'M') + xp(i).toFixed(1) + ' ' + yp(y).toFixed(1); });
  return '<svg class="spk" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none" aria-hidden="true"><path d="' + d + '" fill="none" style="stroke:var(--' + (cls || 's1') + ')" stroke-width="1.5" vector-effect="non-scaling-stroke"/></svg>'; }

