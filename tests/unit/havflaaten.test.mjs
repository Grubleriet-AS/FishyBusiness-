// The ocean fleet's five models (tools/boats/krabbe50, al45, tral60, not75, ringnot38; 24.12.2026), measured on the exported files: what the
// eye found on the pictures and the review found in the numbers, so an export cannot bring it back.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, SPEC3D, glbLoad, geoOf, namePlaces, logoStrips, nameStrips, markStrips, callStrips, npcKit, npcModel, vesselModel, deckMap} = t.K;
  const FIVE = Object.keys(VESSELS).filter(k => VESSELS[k].cls === 'hav');
  t.eq(FIVE.slice().sort(), ['autoliner', 'bunntral', 'pelagisk', 'ringnot38', 'snokrabbe'], 'havflåten er de fem typene');
  // the models are fetched when one is in sight, wanted or owned (ui/11-boot.js askOnly), never by everyone in the background: together
  // they are 41 MB in memory
  t.eq(FIVE.filter(k => SPEC3D[k].npc !== false), [], 'modellene hentes først når en av båtene trengs (npc:false i SPEC3D)');
  t.ok(!FIVE.includes(npcKit(38, 9.5)) && !FIVE.includes(npcKit(75, 15.5)), 'den lokale flåten kler seg aldri ut som havflåten');

  for (const k of FIVE){
    const P = glbLoad(k).parts.lod0, p = P.p, n = p.length / 9, G = geoOf(k), V = VESSELS[k];
    t.ok(n >= 119588, `${k}: nærmodellen har minst 119 588 trekanter`, n);

    // the shade baked into the corners: a plate beside a weld rim or a rail's foot had its corner black and drew the dark out over the
    // side (Jonas 24.12.2026: «den mørke "bleedingen" mange steder på båtene»). The area of the plates
    // of the ship's side (the outermost skin, at 0.85 or more of her breadth at that station) with a corner in the dark
    let dark = 0, all = 0;
    for (let i = 0; i < n; i++){ const o = i * 9, nx = (P.n[o] + P.n[o + 3] + P.n[o + 6]) / 3, cx = (p[o] + p[o + 3] + p[o + 6]) / 3; if (cx * nx <= 0 || Math.abs(nx) < 0.6) continue;
      const cy = (p[o + 1] + p[o + 4] + p[o + 7]) / 3, cz = (p[o + 2] + p[o + 5] + p[o + 8]) / 3, s = side(k, cy, cz); if (!(s > 0) || Math.abs(Math.abs(cx) - s) > 0.06 || Math.abs(cx) < 0.85 * side(k, null, cz)) continue;
      const u = [p[o + 3] - p[o], p[o + 4] - p[o + 1], p[o + 5] - p[o + 2]], v = [p[o + 6] - p[o], p[o + 7] - p[o + 1], p[o + 8] - p[o + 2]], a = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2;
      const A = [P.ao[i * 3], P.ao[i * 3 + 1], P.ao[i * 3 + 2]]; all += a; if (Math.min(...A) < 0.5) dark += a; }
    t.ok(all > 50 && dark / all < 0.02, `${k}: ingen mørke felt på utsiden av skroget (${dark.toFixed(2)} av ${all.toFixed(0)} m²)`);

    // what the game draws stands clear of the model
    const hid = strip => { const [B, T] = strip; let h = 0, m = 0; for (let i = 0; i < B.length; i += 2) for (const f of [0.15, 0.5, 0.85]){ const q = [0, 1, 2].map(c => B[i][c] + (T[i][c] - B[i][c]) * f), d = strip.dir || [Math.sign(q[0]), 0, 0]; m++; if (hit(q, [q[0] + d[0] * 0.6, q[1], q[2] + d[2] * 0.6])) h++; } return h / m; };
    const hit = (a, b) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], lo = [0, 1, 2].map(c => Math.min(a[c], b[c])), hi = [0, 1, 2].map(c => Math.max(a[c], b[c]));
      for (let o = 0; o < p.length; o += 9){ let out = false; for (let c = 0; c < 3 && !out; c++) out = Math.max(p[o + c], p[o + 3 + c], p[o + 6 + c]) < lo[c] || Math.min(p[o + c], p[o + 3 + c], p[o + 6 + c]) > hi[c]; if (out) continue;
        const e = [p[o + 3] - p[o], p[o + 4] - p[o + 1], p[o + 5] - p[o + 2]], g = [p[o + 6] - p[o], p[o + 7] - p[o + 1], p[o + 8] - p[o + 2]], h = [d[1] * g[2] - d[2] * g[1], d[2] * g[0] - d[0] * g[2], d[0] * g[1] - d[1] * g[0]], det = e[0] * h[0] + e[1] * h[1] + e[2] * h[2]; if (Math.abs(det) < 1e-12) continue;
        const s = [a[0] - p[o], a[1] - p[o + 1], a[2] - p[o + 2]], u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det; if (u < 0 || u > 1) continue; const q = [s[1] * e[2] - s[2] * e[1], s[2] * e[0] - s[0] * e[2], s[0] * e[1] - s[1] * e[0]], v = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (v < 0 || u + v > 1) continue;
        const w = (g[0] * q[0] + g[1] * q[1] + g[2] * q[2]) / det; if (w > 0 && w < 1) return true; } return false; };
    const house = namePlaces(k).find(q => q.kind === 'house'), HB = house && Object.assign([house.B, house.T], {dir:[0, 0, -1]});
    t.ok(house && hid(HB) < 0.05, `${k}: navnet på styrhuset står fritt, ikke inne i takbremmen`, HB && hid(HB));
    const L = logoStrips(k), box = s => { const Q = s[0].concat(s[1]); return [2, 1].map(c => [Math.min(...Q.map(q => q[c])), Math.max(...Q.map(q => q[c]))]); };
    t.ok(L && L.every(s => hid(s) < 0.02), `${k}: rederilogoen skjules ikke av lister eller utstyr`, L && L.map(hid));
    t.ok(L && [0, 1].every(i => [nameStrips(k), markStrips(k), callStrips(k)].filter(Boolean).every(S => { const a = box(L[i]), b = box(S[i]); return a[0][0] > b[0][1] || a[0][1] < b[0][0] || a[1][0] > b[1][1] || a[1][1] < b[1][0]; })), `${k}: logoen dekker ikke navnet, merket eller kallesignalet`);

    // the gutting bench and the bleeding tub (view3d/09-landing-deck.js drawDeck) stand in no winch: the model's surface inside their boxes
    const d = G.deck, W = G.work, tb = W ? W.table : [-(G.beam / 2 - 0.42), d.y, d.z], ub = W ? W.tub : [G.beam / 2 - 0.62, d.y, d.z + 0.35];
    const inside = (c, hx, h, hz) => { let a = 0; for (let o = 0; o < p.length; o += 9){ const x = (p[o] + p[o + 3] + p[o + 6]) / 3, y = (p[o + 1] + p[o + 4] + p[o + 7]) / 3, z = (p[o + 2] + p[o + 5] + p[o + 8]) / 3; if (Math.abs(x - c[0]) > hx || Math.abs(z - c[2]) > hz || y < d.y + 0.25 || y > d.y + h) continue;
      const u = [p[o + 3] - p[o], p[o + 4] - p[o + 1], p[o + 5] - p[o + 2]], v = [p[o + 6] - p[o], p[o + 7] - p[o + 1], p[o + 8] - p[o + 2]]; a += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2; } return a; };
    const ab = inside(tb, 0.36, 1.4, 0.82), au = inside(ub, 0.36, 0.9, 0.54);
    t.ok(ab < 0.3 && au < 0.4, `${k}: sløyebenken og blødekaret står fritt på dekk`, [ab, au].map(v => +v.toFixed(2)));

    // another's ship near by wears the middle model with simple rafts, lifebuoys and rescue boat in her cradles (npcModel, the part lsa of
    // tools/boats/havkit.py; the real ones are 39 000-87 000 triangles), and she keeps the limit for a ship near by
    const Q = npcModel(k, 1, 0).o.p, near = (q, r, h) => { let m = 0; for (let o = 0; o < Q.length; o += 9){ const x = (Q[o] + Q[o + 3] + Q[o + 6]) / 3 - q[0], y = (Q[o + 1] + Q[o + 4] + Q[o + 7]) / 3 - q[1], z = (Q[o + 2] + Q[o + 5] + Q[o + 8]) / 3 - q[2]; if ((r.length ? Math.abs(x) < r[0] && Math.abs(z) < r[1] : Math.hypot(x, z) < r) && y > h[0] && y < h[1]) m++; } return m; };
    const KT = G.kit, tomme = [...(KT.raft || []).map(q => ['flåte', near(q, 0.75, [0.15, 0.7]), 20]), ...(KT.buoys || []).map(q => ['bøye', near([q[0] + 0.12 * Math.sin(q[3]), q[1], q[2] + 0.12 * Math.cos(q[3])], 0.29, [-0.32, 0.32]), 12]), ...(KT.mob ? [['mannskapsbåt', near(KT.mob, [1.0, 2.4], [0.6, 2.0]), 20]] : [])].filter(q => q[1] < q[2]);
    t.eq(tomme, [], `${k}: flåtene, bøyene${KT.mob ? ' og mannskapsbåten' : ''} står i krybbene på avstand også`);
    t.ok(Q.length / 9 <= 40000, `${k}: et annet skip nær ved er høyst 40 000 trekanter med redningsutstyret`, Q.length / 9);
    // but on your own deck they are no floor and no wall: the middle model is also what the crew's deck is worked out from (deckMap), and
    // with them in it the trawler was moored from the bridge deck and the crab boat's rescue boat had a floor on her roof
    const mid = vesselModel(k).o.p, own = glbLoad(k).parts.lodm.p; t.ok(mid.length === own.length && Q.length > mid.length, `${k}: dekket mannskapet går på, er uten det enkle redningsutstyret`, [own.length, mid.length, Q.length].map(v => v / 9));
    const D = deckMap(k), opp = D.links.map(([a, b, dy]) => Math.max(Math.abs(D.h[a] - D.h[b]), Math.abs(dy))), tak = (KT.mob ? [KT.mob] : []).concat(KT.raft || []).filter(q => { const f = D.floorAt(q[0], q[2]); return f > q[1] + 0.5 && f < q[1] + 2.2; });
    t.ok(!opp.some(v => v > 3.2), `${k}: ingen vei på dekk går mer enn én dekkshøyde rett opp`, opp.map(v => +v.toFixed(2)).filter(v => v > 3.2));
    t.eq(tak, [], `${k}: ingen går på taket av flåtene eller mannskapsbåten`);
    // a stair counts only where the map's floor at its foot is the one it names (vessel3d.js deckMap): with the trawler's stair to the
    // bridge deck reckoned from the trawl deck under it, the strip along the after wall of her house was no floor
    if (k === 'bunntral') t.ok(D.floorAt(0.1, -2.5) > 8, `${k}: dekket går helt inn til akterveggen på huset`, D.floorAt(0.1, -2.5));
    // the bow line is made fast forward, so there is a way from the work deck to the foredeck. (The autoliner's decks are closed: all her
    // lines go out through the hauling port, docs/planer/koen.md step 121)
    let fram = 9; for (let q = 0; q < D.nx * D.nz; q++) if (D.ok(q)) fram = Math.min(fram, D.at(q)[2]);
    if (k !== 'autoliner') t.ok(fram < -0.38 * VESSELS[k].len, `${k}: mannskapet når bakken fra arbeidsdekket`, fram);

    // the trawlers' warps from the winch to the door's block (view3d/20-trawl-seine.js drawTrawl) go through no gantry
    if (G.trawl) for (const sg of [1, -1]){ const D = G.trawl.door, N = G.trawl.winch, a = [sg * Math.abs(N[0]), N[1] + 1.2, N[2] + 1], b = [sg * Math.abs(D[0]), D[1] + 0.55, D[2] - 0.55];
      const f = (z => (z - N[2]) / (D[2] + 0.2 - N[2])), at = z => [sg * (Math.abs(N[0]) + (Math.abs(D[0]) - Math.abs(N[0])) * f(z)), N[1] + 0.7 + (D[1] + 0.55 - N[1] - 0.7) * f(z), z];
      t.ok(!hit(at(N[2] + 1.5), at(D[2] - 0.6)), `${k}: tråldørens vaier går fritt fra vinsjen til galgen ${sg > 0 ? 'styrbord' : 'babord'}`); }
  }

  // the outermost skin at a height and a station (y null: the breadth there at any height): the largest |x| in a 0.25 m grid
  function side(k, y, z){ const S = side[k] || (side[k] = (() => { const P = glbLoad(k).parts.lod0, p = P.p, M = new Map(); for (let o = 0; o < p.length; o += 9){ const y = (p[o + 1] + p[o + 4] + p[o + 7]) / 3, z = (p[o + 2] + p[o + 5] + p[o + 8]) / 3, x = Math.abs(p[o] + p[o + 3] + p[o + 6]) / 3;
      const q = Math.round(y / 0.25) + '|' + Math.round(z / 0.25); const w = 'null|' + Math.round(z / 0.25); if (!(M.get(q) > x)) M.set(q, x); if (!(M.get(w) > x)) M.set(w, x); } return M; })()); return S.get((y == null ? 'null' : Math.round(y / 0.25)) + '|' + Math.round(z / 0.25)); }
}
