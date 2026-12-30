// The registration mark, the call sign and the name are written white on dark paint and black on light (FOR-2002-06-27-754 § 9). Here each
// boat is painted black and white by turns, the hull, the superstructure, the brims' stripe colour, the stripe under the sheer and the
// second colour, and the paint is read off the painted model under every strip. (29.12.2026, from the check of #1124: the call sign asked
// only for the hull's paint, so it stayed black on a superstructure painted black on the plastic sjark and both coastal boats; and none of
// the three knew the designs, so a black mark stood on a black stripe on seven types.) Seen red against that code: 61 strips on 13 types.
// Where the letters stand across two paints, no ink reads on both, and they must have an edge (inkEdge).
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, vesselSpec, glbHas, glbLoad, glbModel, markStrips, callStrips, namePlaces, stripPaint, crossPaint, facingTris, markRGB, callRGB, placeRGB, nameInk, contrastOf, NAMEMIN, HULLPAL} = t.K;
  const inkEdge = t.K.inkEdge || (() => false), pal = k => HULLPAL.find(p => p[0] === k)[3], S = pal('sort'), H = pal('hvit'), lum = c => 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];
  const BLACK = [0.067, 0.071, 0.078], WHITE = [0.969, 0.969, 0.957];
  const L = {'svart skrog':{hull:S}, 'hvitt skrog':{hull:H}, 'svart overbygg':{house:S}, 'hvitt overbygg':{house:H}, 'hvitt skrog, svart overbygg':{hull:H, house:S}, 'svart skrog, hvitt overbygg':{hull:S, house:H},
    'svart stripefarge':{hull:H, stripe:S}, 'hvit stripefarge':{hull:S, stripe:H}, 'svart ripestripe':{hull:H, ripe:S}, 'hvit ripestripe':{hull:S, ripe:H}, 'svart nederst':{hull:H, totone:S}, 'hvit nederst':{hull:S, totone:H}};
  const zs = p => p.B.concat(p.T).map(q => q[2]); let strips = 0, edged = 0; const allBad = [];
  for (const k of Object.keys(VESSELS).filter(k => vesselSpec(k) && glbHas(k))){ const G = glbLoad(k), keep = G.parts, W = [], bad = [];
    for (const [n, st, f] of [['merket', markStrips(k), markRGB], ['kallesignalet', callStrips(k), callRGB]]) if (st) for (const s of st) W.push([n, 0, s, liv => f(k, liv), c => lum(c) < 0.5 ? WHITE : BLACK]);
    for (const p of namePlaces(k)) W.push([(p.line === 'port' ? 'hjemhavna ' : 'navnet ') + p.kind, p.kind === 'quarter' ? 0 : p.kind === 'stern' ? 1 : -1, [p.B, p.T], liv => placeRGB(k, p, liv), c => nameInk(c, 'auto')]);
    // the paint under each strip on a painted model, by the same readers as found the places. White all over (no design) gives the shade there
    const read = liv => { const o = glbModel(k, 2, liv).o, m = o.p.length / 3, P = {p:o.p, n:o.n, c:o.c, ao:new Float32Array(m).fill(1), zone:new Uint8Array(m)}, T = {};
      return W.map(([, dir, st]) => { let p; if (!dir){ G.parts = {lod0:P}; try { p = stripPaint(k, st); } finally { G.parts = keep; } }
        else { const F = T[dir] || (T[dir] = facingTris(P, dir)), B = st[0], z = zs({B, T:st[1]}); p = crossPaint(F, B[0][0], B[B.length - 1][0], B[0][1], st[1][0][1], dir, Math.min(...z) - 0.06, Math.max(...z) + 0.06); }
        return p && p.rgb; }); };
    const shade = read({hull:H, house:H, stripe:H}).map(c => c ? Math.min(1, lum(c) / 0.93) : 1);
    for (const [ln, liv] of Object.entries(L)) read(liv).forEach((c, q) => { if (!c) return; strips++; const [n, , , col, ink] = W[q], u = col(liv), i = ink(u), e = inkEdge(u, i); if (e) edged++;
      // (an ink fails when it is under 3:1 against the paint and the other of the two is better, with the shade in it and without)
      const wrong = p => { const r = contrastOf(i, p); return r < NAMEMIN && contrastOf(lum(i) < 0.5 ? WHITE : BLACK, p) > r; }; if (!e && wrong(c) && wrong(c.map(v => Math.min(1, v / shade[q])))) bad.push(`${n} (${ln}: ${lum(c).toFixed(2)})`); });
    allBad.push(...bad); t.ok(!bad.length, `${k}: merket, kallesignalet og navnet kan leses på svart og hvit maling i alle sonene` + (bad.length ? ': ' + bad.join(', ') : '')); }
  t.ok(strips > 1000 && edged > 10, `målt ${strips} felt på malte modeller; ${edged} står over to farger og har kant` + (allBad.length ? `; ${allBad.length} feil` : ''));
}
