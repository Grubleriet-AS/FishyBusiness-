// Land thinner than the samples of the route check (leiaLegFail, core/11-route.js), and the choice between the fairway net's way and the
// grid's (steg 289, 26.12.2026). The boat stopped for good at a tongue of land a metre wide in Rørvik's harbour, and off Seløy at a skerry
// thinner than 5 m, on legs the check had passed. And Samuelsberg to Havnnes went 41 nm by the net where the grid's way was 16.
export default async function (t){
  const K = t.K, put = {}, set = (n, v) => { const o = K.get(n); K.set(n, v); if (!(n in put)) put[n] = o; };
  K.set('S', K.newState());
  try {
    // a strip of land across the leg, w metres wide at x = at (km): the mask and the exact coast see the same strip
    let at = 0, w = 0, harb = () => false, own = () => false;
    const land = p => p.x >= at && p.x < at + w / 1000;
    set('isLand', land); set('coastSegHit', (a, b) => { const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x); return w > 0 && (x0 < at) !== (x1 < at) || w > 0 && (x0 < at + w / 1000) !== (x1 < at + w / 1000); });
    set('inHarbour', p => harb(p)); set('quayLand', p => own(p)); set('mapSimAt', () => true); set('coastDist', () => 3); set('depthF', () => 80); set('harbDeep', () => true);
    set('rocksAlong', () => []); set('leiaIceLeg', () => null);
    const leg = async (L, eB = false) => { K.get('LEGRUNS').clear(); const f = await K.get('leiaLegFail')({x:0, y:0}, {x:L, y:0}, null, false, eB, false); return f && +f.x.toFixed(4); };
    // in to a harbour: 1 m of land between two samples (every 2 m)
    harb = p => p.x > 0.1; at = 0.3006; w = 1; const h = await leg(0.32); t.ok(h !== null && Math.abs(h - at) < 0.001, 'en landtunge på 1 m i havna stopper etappen', h);
    own = () => true; t.eq(await leg(0.32), null, 'men ikke når det er kaias eget land'); own = () => false;
    at = 0.3126; t.eq(await leg(0.32, true), null, 'og ikke de siste 20 m inn til båtens egen kaiplass');
    w = 0; t.eq(await leg(0.32), null, 'uten land går etappen');
    // on a long leg over open sea: a skerry 2 m wide the distance to the shore does not know of (coastDist 3 km all the way)
    harb = () => false; at = 2.2013; w = 2; const s = await leg(4.4); t.ok(s !== null && Math.abs(s - at) < 0.11, 'et skjær på 2 m midt i en lang etappe stopper den', s);
    w = 0; t.eq(await leg(4.4), null, 'uten skjæret er den åpen');
    // a way taken for its length alone keeps 20 m off the shore outside the harbours: a sound 30 m wide on the second leg
    let gap = 15; set('coastDistM', p => p.x > 1.5 && p.x < 1.6 ? gap : -1); const way = [{x:1, y:0}, {x:2, y:0}], wide = () => K.get('leiaWide')({x:0, y:0}, way);
    t.eq(wide(), false, 'en kortere vei gjennom et sund på 30 m tas ikke for lengdens skyld'); gap = 25; t.eq(wide(), true, 'et sund på 50 m er bredt nok');
    gap = 15; harb = () => true; t.eq(wide(), true, 'i havna gjelder det ikke');
  } finally { for (const n in put) K.set(n, put[n]); K.get('LEGRUNS').clear(); }
  // a boat waiting in the sea for her way to shelter does not wait for the shorter way too (06-services.js shelterReturn)
  { const lr = K.get('leiaRoute'), S = K.get('S'), b = S.boat, P = K.PORTS[0].p; let opt = null; S.fleet = S.fleet || []; b.status = 'idle'; b.port = null; b.v = 0; b.pos = {x:P.x + 0.6, y:P.y + 0.4}; S.plan = null; S.trail = [];
    try { K.set('leiaRoute', async (from, to, pa, pb, o) => { opt = o || {}; return {wps:[to]}; }); K.shelterReturn(25, 0); for (let i = 0; i < 5; i++) await new Promise(r => setTimeout(r, 2)); t.eq(opt && opt.quick, true, 'veien i ly letes opp uten det ekstra søket'); } finally { K.set('leiaRoute', lr); } }
  // the choice
  const T = K.get('leiaTakes'), R = K.get('leiaRound');
  t.ok(T(1, 50, 2, 40), 'færre usikre etapper vinner, også om veien er lengre');
  t.ok(T(0, 16, 0, 41) && !T(0, 36, 0, 41), 'like mange: den tydelig korteste, ellers farleden');
  t.ok(T(3, 15, 2, 32) && !T(3, 22, 2, 32), 'én mer: bare når veien er rundt halvparten');
  t.ok(!T(4, 5, 2, 32), 'to flere: aldri');
  t.ok(R(75, 25) && !R(30, 25) && !R(400, 200), 'rutenettet spørres når farleden går langt rundt, på turer det rekker over');
}
