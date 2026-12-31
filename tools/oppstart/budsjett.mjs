// O4 of docs/planer/oppstart.md: the start's sizes against the limits in tools/oppstart/budsjett.json. build.mjs stops when one is
// over; raising a limit is a change of its own in that file. Raw bytes, so every build measures the same (the page's brotli only in
// the app's build, KYST_PWA=1, which compresses it).
//   side          the page itself
//   for_brevet    the page and the data the start waits for before Father's letter (ui/11-boot.js dataEarly: the pictures but the
//                 items' and the tattoos', the figures, the grounds' shapes, the speed limits, the starter boat, the coast's two packs)
//   for_3d        and the data the 3D view waits for (ui/11-boot.js dataLate: all but the other boat types' models; a boat type is a
//                 model with a picture of its own for the yard, pic-<type>). Not the ones the page marks data-ask (ask: 1): they are
//                 fetched when their reader asks for them (the net of fairways, the near models of the harbour buildings, the surfaces)
// Not the map's packs: which ones a start fetches depends on where it starts (tools/oppstart/maal.py measures them).
const EARLY = id => /^kyst-/.test(id) || (/^pic-/.test(id) && id !== 'pic-items' && id !== 'pic-tat') || ['glb-worker', 'felt-s', 'fart-r', 'glb-trebat'].includes(id);

export function sizes(dataFiles, pageBytes, pageBr){
  const ids = new Set(dataFiles.map(f => f.id)), boat = id => /^glb-/.test(id) && id !== 'glb-trebat' && ids.has('pic-' + id.slice(4));
  const sum = pick => dataFiles.filter(f => !f.ask && pick(f.id)).reduce((a, f) => a + f.bytes, 0);
  const early = sum(EARLY);
  return {side:pageBytes, side_br:pageBr == null ? null : pageBr, for_brevet:pageBytes + early, for_3d:pageBytes + sum(id => !boat(id))};
}

// the sizes over their limits, as lines to print (none: all within); a limit left out of the file is not checked
export function over(sz, limits){
  const out = [];
  for (const k of Object.keys(sz)){ const lim = limits[k + '_mb']; if (lim == null || sz[k] == null) continue;
    if (sz[k] / 1e6 > lim) out.push(`${k}: ${(sz[k] / 1e6).toFixed(2)} MB, over the limit of ${lim} MB`); }
  return out;
}
