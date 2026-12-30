// The harbour buildings' surfaces and thin layers as they lie in the files (steg 320; tools/harbour/byggkit.py and lagrang.py, view3d/07b-byggflater.js):
// COLOR_0.r of a part's twin is the surface (0-16) and, in the two top bits, how many layers are close under the triangle, so a sign's letters are drawn
// before the sign however far off it is. A model exported without them flickers from 150 m.
export const scripts = ['js/vessel3d.js'];
export const data = true;
export default function (t){
  const K = t.K, T = ['harbour', 'harbour-b', 'harbour-c', 'harbour-d', 'harbour-e', 'harbour-f', 'harbour-s', 'harbour-t', 'harbour-u', 'harbour-v', 'harbour-w', 'harbour-y', 'naust', 'rorbu', 'rorbu-d', 'rorbu-g', 'rorbu-h', 'shop'];
  const flat = [], bad = [], glass = [];
  for (const u of T){ const P = (K.glbLoad(u) || {}).parts || {}, F = P['lod0.fl'], G = P['glass.fl']; if (!F){ bad.push(u); continue; }
    let up = 0, over = 0; const n = F.c.length / 4; for (let i = 0; i < n; i++){ const b = Math.round(F.c[i * 4] * 255); if (b >> 6) up++; if ((b & 63) > 16) over++; }
    if (up < n * 0.008) flat.push(u + ' ' + up); if (over || n !== P.lod0.p.length / 3) bad.push(u + ' ' + over); if (!P.glass || !G || G.c.length / 4 !== P.glass.p.length / 3) glass.push(u); }
  t.ok(!bad.length, 'alle ' + T.length + ' nære modellene har en overflate fra 0 til 16 i hvert hjørne', bad);
  t.ok(!flat.length, 'og sier hvilke tynne lag som ligger ytterst (skiltets bokstaver, portens lameller)', flat);
  t.ok(!glass.length, 'og det samme for vinduene', glass);
}
