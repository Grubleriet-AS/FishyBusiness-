// The players' share of Autonav 2.0 (steg 146, core/17c-plan.js «the players' share»): which of the two a browser has, kept outside the save, and a trip
// begun with the new one sailed to its end when the share is taken back. The lock on the address is autonavlaas.test.mjs.
import {readFileSync} from 'node:fs';

export default async function (t){
  // a browser with its own storage, opened again with the same one. One core for them all (a fresh one is over a second): a page opened is the core as it
  // stands when nothing has asked it yet which one sails; the first below is a page of its own
  let now = null; const ls = {getItem:k => now.M.has(k) ? now.M.get(k) : null, setItem:(k, v) => { if (now.broken) throw new Error('full'); now.M.set(k, String(v)); }, removeItem:k => now.M.delete(k)};
  const core = t.fresh({localStorage:ls}), browser = (init, broken) => { const B = {M:new Map(Object.entries(init || {})), broken, core};
    B.open = () => { now = B; B.core.PLAN.on = null; Object.assign(B.core.ANDEL, {on:false, out:false}); B.core.STYR_PENDING.clear(); return B.core; }; return B; };
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}); now = B; t.eq([t.fresh({localStorage:ls}).planOn(), core.planOn()], [true, true], 'en side for seg selv leser nøkkelen på starten'); }
  const kept = B => JSON.parse(B.M.get('dsb_autonav') || 'null');

  { const B = browser(); t.eq(B.open().planOn(), false, 'ingenting lagret: dagens Autonav'); t.eq([...B.M.keys()], [], 'og ingenting skrives før serveren har svart'); }
  for (const bad of ['', '{', 'null', '7', '[]', '{"b":3}', '{"p":100}', '{"b":"3","p":100}', '{"b":-1,"p":100}', '{"b":100,"p":100}', '{"b":3.5,"p":100}', '{"b":3,"p":99}', '{"b":3,"p":"100"}'])
    t.eq(browser({dsb_autonav:bad}).open().planOn(), false, 'noe annet enn et svar i nøkkelen (' + bad + '): dagens');
  t.eq([0, 9, 10, 49, 50, 99].map(b => [0, 10, 50, 100].map(p => +browser({dsb_autonav:JSON.stringify({b, p})}).open().planOn()).join('')), ['0111', '0111', '0011', '0011', '0001', '0001'], 'plassen mot andelen: 0 % er ingen, 100 % er alle, og den som er med på 10 %, er med på 50 %');

  // the server's word: in from the next start, the same answer each time
  { const B = browser(), K = B.open(); K.planOn(); t.eq(K.planShareTold({p:10, b:4}), true, 'svaret tas imot'); t.eq(K.planOn(), false, 'hun som spiller nå, har den hun startet med'); t.eq(kept(B), {b:4, p:10}, 'og svaret ligger i sin egen nøkkel');
    t.eq([1, 2, 3].map(() => B.open().planOn()), [true, true, true], 'samme nettleser får samme svar hver gang'); }
  { const B = browser(), K = B.open(); K.planShareTold({p:0, b:4}); t.eq(B.open().planOn(), false, 'andelen 0: dagens, også på neste start'); }
  // not signed in: drawn once, and kept when the share goes up
  { const B = browser(), K = B.open(); K.planShareTold({p:10, b:null}); const b = kept(B).b; t.ok(Number.isInteger(b) && b >= 0 && b < 100, 'uten innlogging trekkes en plass', b);
    for (const p of [10, 50, 100, 0]){ B.open().planShareTold({p, b:null}); t.eq(kept(B), {b, p}, 'og beholder den på ' + p + ' %'); } B.open().planShareTold({p:10, b:(b + 1) % 100}); t.eq(kept(B).b, (b + 1) % 100, 'logget inn er plassen kontoens'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); for (const r of [null, undefined, {}, {p:20, b:1}, {p:'10', b:1}, 'x']) t.eq(K.planShareTold(r), false, 'et svar som ikke er et svar'); t.eq(kept(B), {b:4, p:10}, 'rører ikke det som sto'); }
  { const B = browser({}, true), K = B.open(); K.planOn(); K.planShareTold({p:100, b:1}); t.eq(B.open().planOn(), false, 'en full lagring: dagens Autonav'); }

  // taken back: out at once for the next way, but never in the middle of one
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); t.eq(K.planOn(), true, 'med'); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), false, 'andelen tas tilbake mens spillet er åpent: ute med en gang'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(), job = {}; K.planOn(); K.STYR_PENDING.set(job, {pl:null, ms:Date.now()}); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), true, 'mens en vei søkes, har hun den hun søkte med'); K.STYR_PENDING.delete(job); K.planShareSet(); t.eq(K.planOn(), false, 'ute når den er funnet'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); K.planOn(); K.planShareTold({p:0, b:4}); K.planShareTold({p:50, b:4}); t.eq(K.planOn(), false, 'inn igjen først på neste start'); t.eq(B.open().planOn(), true, 'og da er hun med'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}, true), K = B.open(); K.planOn(); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), false, 'en full lagring stopper ikke veien ut'); t.eq(B.open().planOn(), false, 'og det gamle svaret står ikke igjen til neste start'); }

  // the catch says which of the two had her (core/16e-anvtreff.js): at the start, and at the end also where the way was found after she began; a trip with no
  // bane, whatever the share, was the old one's
  { const ev = [], K = t.fresh(), had = globalThis.cloudEv; globalThis.cloudEv = (k, d) => ev.push([k, d.ph, d.a, d.how]); const {newState} = K, S = newState(); K.set('S', S); K.ensureFleet(); const b = S.boat, at = (x, z, r) => [9e6 + x, 9e6 + z, r || 0], km = q => ({x:q[0] / 1000, y:q[1] / 1000});
    b.type = 'sjark'; K.applyVessel(); const B = K.baneBuild([at(0, 0), at(900, 0), at(900, 700)], Object.assign({}, K.baneBoat('sjark', 8), {end:true}));
    const trip = bane => { const pl = {wps:[Object.assign(km(at(900, 700)), {port:null, fish:0, leia:true})], idx:0, speed:8}; if (bane) K.planInto(pl, {pts:K.banePts(B), bane:B}, 0, 1); S.plan = pl; b.pos = km(at(0, 0)); b.status = 'sailing'; b.port = null; return pl; }, over = () => { b.status = 'idle'; S.plan = null; K.anvTick(); return ev.splice(0); };
    trip(true); K.anvTick(); t.eq(over(), [['anv_trip', 'start', 'ny', 'autonav'], ['anv_trip', 'end', 'ny', 'autonav']], 'en tur på en bane: den nye');
    trip(false); K.anvTick(); t.eq(over(), [['anv_trip', 'start', 'gml', 'autonav'], ['anv_trip', 'end', 'gml', 'autonav']], 'en tur uten bane: dagens');
    { const pl = trip(false); K.anvTick(); K.planInto(pl, {pts:K.banePts(B), bane:B}, 0, 1); for (let i = 0; i < 4; i++) K.anvTick(); t.eq(over().map(q => [q[1], q[2]]), [['start', 'gml'], ['bytte', 'ny'], ['end', 'ny']], 'den andre tar over underveis: turen telles for begge, og slutten sier den nye'); }
    // a trip that begins at sea with the new one on: she lies still while the way is searched, and the trip is told when it is known who has her. And never a touch without a trip for the one that had her
    { const PLAN = K.get('PLAN'), on = PLAN.on; PLAN.on = true; try { const pl = trip(false); K.anvTick(); t.eq(ev.length, 0, 'til sjøs med den nye: turen meldes ikke før veien er søkt'); pl.b2w = {id:1, t:S.t}; for (let i = 0; i < 9; i++) K.anvTick(); t.eq(ev.length, 0, 'heller ikke mens den søkes');
      delete pl.b2w; K.planInto(pl, {pts:K.banePts(B), bane:B}, 0, 1); for (let i = 0; i < 9; i++) K.anvTick(); t.eq(over().map(q => [q[1], q[2]]), [['start', 'ny'], ['end', 'ny']], 'så er den den nyes');
      const p2 = trip(false); K.STYR.asks.set(p2, {n:K.STYR.ask[0], t:S.t}); for (let i = 0; i < 5; i++) K.anvTick(); t.eq(over().map(q => [q[1], q[2]]), [['start', 'gml'], ['end', 'gml']], 'fant den ingen vei, er turen dagens'); } finally { PLAN.on = on; } }
    { const pl = trip(false); pl.b2w = {id:1, t:S.t}; t.eq(K.anvMotor(pl), 'ny', 'mens hun venter på banen: den nye'); } if (had) globalThis.cloudEv = had; else delete globalThis.cloudEv; }

  // a game opened again on the way: the route's berth stays where the bane ends, and only where the harbour still is where it was (core/17b-bane.js baneBerth)
  { const S = core.newState(), pt = core.PORTS[0], e = [pt.p.x * 1000 + 6, pt.p.y * 1000 - 3], B = core.baneBuild([[e[0] - 900, e[1] - 700, 0], [e[0], e[1] - 700, 0], [e[0], e[1], 0]], Object.assign({}, core.baneBoat('sjark', 8), {end:true})), was = core.S; core.set('S', S);
    const make = () => { const pl = {wps:[{x:e[0] / 1000, y:e[1] / 1000, port:pt.id, fish:0}], idx:0, speed:8}; core.planInto(pl, {pts:core.banePts(B), bane:B}, 0, 1); return JSON.parse(JSON.stringify(pl)); };
    const moved = (f) => { const pl = make(), w = pl.wps[pl.wps.length - 1]; w.x = pt.p.x; w.y = pt.p.y; if (f) f(pl, w); const g = core.baneLeg(pl); return [!!g, Math.round(w.x * 1000 - e[0]), Math.round(w.y * 1000 - e[1])]; };
    t.ok(!!core.baneLeg(make()), 'banen er turens'); t.eq(moved(), [true, 0, 0], 'endepunktet på kartnåla: kaiplassen legges tilbake, og hun er på banen');
    t.eq(moved(pl => { pl.b2.legs[0].pin[0] += 0.05; })[0], false, 'havna er flyttet: banen er ikke turens'); t.eq(moved(pl => { delete pl.b2.legs[0].pin; })[0], false, 'en bane fra før merket: som før');
    t.eq(moved((pl, w) => { w.x += 0.2; })[0], false, 'et punkt satt et annet sted: heller ikke'); t.eq(moved((pl, w) => { w.port = null; })[0], false, 'et punkt som ikke er en havn: heller ikke'); core.set('S', was); }

  // never in the save
  const src = readFileSync(new URL('../../src/js/core/17c-plan.js', import.meta.url), 'utf8'); t.ok(/key:'dsb_autonav'/.test(src) && !/kystfiske_v2/.test(src), 'nøkkelen er sin egen, ikke spillagringens');
}
