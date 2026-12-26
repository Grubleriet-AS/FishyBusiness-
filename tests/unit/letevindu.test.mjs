// The windows Autonav's search looks in (leiaFind, core/11-route.js): from Dyfjord to Skjånes the way goes round Kinnarodden, just outside the
// second window, and the third is so wide its cells are too coarse and find none (steg 289, 26.12.2026: the quay in Skjånes moved 318 m nearer,
// and tests/allpairs.py went red). One more window between the two, only where all three found none, so a way found before is the same.
export default async function (t){
  const K = t.K, find1 = K.get('leiaFind1'), LEIA = K.get('LEIA'), a = {x:1194, y:139}, b = {x:1227, y:142}, d = Math.hypot(b.x - a.x, b.y - a.y), pad = Math.max(LEIA.pad, d * LEIA.padK);
  try {
    // a search that finds its way only in the windows `ok` says; what it was asked for, as times the first window
    const run = async ok => { const f = []; K.set('leiaFind1', async (p, q, sd, st, w) => { const x = +(w / pad).toFixed(2); f.push(x); return ok(x) ? [{x:1200, y:110, w:x}] : null; });
      const r = await K.get('leiaFind')(a, b, 3, {slices:0, maxSlice:0, expanded:0, ms:0}); return {r, f}; };
    const A = await run(x => x > 2.55 && x < 5); t.ok(A.r && A.r.length === 1, 'veien går rett utenfor det andre vinduet, og det videste er for grovt: den finnes likevel', A);
    const B = await run(x => x > 2.55); t.eq([B.r && B.r[0].w, B.f], [6, [1, 2.5, 6]], 'finner det videste vinduet en vei, er det den som før, og det letes ikke mer');
    const C = await run(x => x === 1); t.eq(C.f, [1], 'finner det første vinduet en vei, letes det bare der');
    const D = await run(() => false); t.ok(D.r === null && D.f.length === 4, 'finnes det ingen vei, gir den opp etter fire vinduer', D.f);
    // a short way through a sound the 100 m cells shut: the 50 m grid, close round the line first (Halden from Sponvika, 7.9 km, goes outside it)
    const c = {x:532.5, y:1491.5}, e = {x:540.3, y:1491.3}, mi = K.get('mapSimAt'); K.set('mapSimAt', () => true);
    const fine = async ok => { const f = []; K.set('leiaFind1', async (p, q, sd, st, w, c0) => { if (!c0) return null; f.push(+w.toFixed(1)); return ok(w) ? [{x:536, y:1493}] : null; }); const r = await K.get('leiaFind')(c, e, 3, {}); return {r, f}; };
    try { const F = await fine(w => w > 3); t.eq([!!F.r, F.f], [true, [2.3, 5]], 'veien går utenfor det første fine vinduet: den finnes i det bredere');
      const G = await fine(w => w < 3); t.eq(G.f, [2.3], 'finner det første fine vinduet veien, letes det ikke mer'); } finally { K.set('mapSimAt', mi); }
  } finally { K.set('leiaFind1', find1); }
}
