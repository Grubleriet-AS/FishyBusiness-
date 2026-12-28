// Where the wrasse pots stand on deck (23.12.2026): vessel3d.js potSpots on every boat model against the room the core counts
// (core/10-gear.js lepStacks, lepHigh, lepDeck): enough stacks, each on a floor, none in another, in a tub, or on the people's places.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, vesselModel, deckMap, glbHas, potSpots, potRail, lepCap, lepDeck, lepStacks, lepHigh, tillerSit} = t.K, few = [];
  const types = Object.keys(VESSELS).filter(k => lepCap(k) && glbHas(k)); t.ok(types.length >= 12, 'båttypene med plass til leppefiskteiner: ' + types.length);
  for (const k of types){
    const V = VESSELS[k], h = lepHigh(V), at = potSpots(k, h + 1, lepStacks(V)), G = vesselModel(k).geo, M = deckMap(k), half = q => q[3] ? [0.2, 0.4] : [0.4, 0.2], bad = [];
    // (two more on each stack at the most, as the 3D view stacks what is over the room, view3d/10-gear.js lepSlot)
    if (at.length < lepStacks(V)) few.push(k + ' ' + at.length + '/' + lepStacks(V));
    if (at.length * (h + 2) < lepDeck(k)) bad.push('for få stabler: ' + at.length);
    at.forEach((q, i) => { const [hx, hz] = half(q);
      for (let j = 0; j < i; j++){ const p = at[j], [px, pz] = half(p); if (Math.abs(p[0] - q[0]) < hx + px - 1e-3 && Math.abs(p[2] - q[2]) < hz + pz - 1e-3) bad.push('stabel ' + i + ' i ' + j); }
      if (!G.hand && !(Math.abs(M.floorAt(q[0], q[2]) - q[1]) < 0.1)) bad.push('stabel ' + i + ' står ikke på dekk');
      if (Math.abs(q[0]) + hx > V.beam / 2) bad.push('stabel ' + i + ' over ripa');
      const men = (G.hand ? [] : G.crewSpots || []).concat(G.hand && G.skiff ? [G.skiff.fisher, G.skiff.skipper].filter(Boolean) : []); for (const c of men) if (Math.abs(c[0] - q[0]) < hx + 0.1 && Math.abs(c[2] - q[2]) < hz + 0.1) bad.push('stabel ' + i + ' der en står');
      for (const b of (G.kit || {}).tubs || []) if (Math.abs(b[0] - q[0]) < hx + 0.4 && Math.abs(b[2] - q[2]) < hz + 0.4) bad.push('stabel ' + i + ' i karet'); });
    // (28.12.2026) the skipper at a tiller sits turned to it: his knees, 40 cm ahead of him, stand in no stack (they went into the third one)
    { const A = G.skiff || {}; if (A.sit && A.skipper && A.tiller && !A.wheel){ const th = tillerSit(A.skipper, A.tiller.grip), kx = A.skipper[0] - Math.sin(th) * 0.4, kz = A.skipper[2] - Math.cos(th) * 0.4;
      at.forEach((q, i) => { const [hx, hz] = half(q); if (Math.hypot(Math.max(0, Math.abs(kx - q[0]) - hx), Math.max(0, Math.abs(kz - q[2]) - hz)) < 0.2) bad.push('stabel ' + i + ' i knærne til skipperen'); }); } }
    // (28.12.2026) nothing of the boat stands in a stack: rays down through it 4 cm apart (the oars lying along the wooden boat went through
    // one, the havsjark's gear through another; a ray or three at the very edge is the pot's soft netting against a frame)
    at.forEach((q, i) => { const L = 0.95 * 0.41, B = 0.95 * 0.21; let n = 0;
      for (let a = -10; a <= 10; a++) for (let c = -5; c <= 5; c++){ const u = a / 10 * L, w = c / 5 * B, x = q[0] + (q[3] ? w : u), z = q[2] + (q[3] ? u : w); if (M.hit([x, q[1] + (h + 1) * 0.292, z], [x, q[1] + 0.09, z]) >= 0) n++; }
      if (n > 3) bad.push('noe av båten inne i stabel ' + i + ' (' + n + ' av 231 stråler)'); });
    // the pot on the rail as it is worked: at the rail, and in none of the stacks
    { const r = potRail(k, at); if (!r || Math.abs(r[0]) > V.beam / 2 || Math.abs(r[0]) < V.beam / 2 - 0.5) bad.push('teina på ripa: ' + JSON.stringify(r)); else at.forEach((q, i) => { const [hx, hz] = half(q); if (Math.abs(q[0] - r[0]) < 0.2 + hx - 1e-6 && Math.abs(q[2] - r[2]) < 0.4 + hz - 1e-6) bad.push('teina på ripa i stabel ' + i); }); }
    t.eq(bad, [], `${k}: ${at.length} stabler à ${h}, plass til ${lepDeck(k)}`);
  }
  t.eq(few, ['snekke 2/3'], 'færre stabler enn regnet bare på snekka, der de står høyere');
}
