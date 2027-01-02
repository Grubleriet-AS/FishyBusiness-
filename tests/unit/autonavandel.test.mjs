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
  // a guest: drawn once, and kept when the share goes up
  { const B = browser(), K = B.open(); K.planShareTold({p:10, b:null}); const b = kept(B).b; t.ok(Number.isInteger(b) && b >= 0 && b < 100, 'en gjest trekker en plass', b);
    for (const p of [10, 50, 100, 0]){ B.open().planShareTold({p, b:null}); t.eq(kept(B), {b, p}, 'og beholder den på ' + p + ' %'); } B.open().planShareTold({p:10, b:(b + 1) % 100}); t.eq(kept(B).b, (b + 1) % 100, 'logget inn er plassen kontoens'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); for (const r of [null, undefined, {}, {p:20, b:1}, {p:'10', b:1}, 'x']) t.eq(K.planShareTold(r), false, 'et svar som ikke er et svar'); t.eq(kept(B), {b:4, p:10}, 'rører ikke det som sto'); }
  { const B = browser({}, true), K = B.open(); K.planOn(); K.planShareTold({p:100, b:1}); t.eq(B.open().planOn(), false, 'en full lagring: dagens Autonav'); }

  // taken back: out at once for the next way, but never in the middle of one
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); t.eq(K.planOn(), true, 'med'); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), false, 'andelen tas tilbake mens spillet er åpent: ute med en gang'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(), job = {}; K.planOn(); K.STYR_PENDING.set(job, {pl:null, ms:Date.now()}); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), true, 'mens en vei søkes, har hun den hun søkte med'); K.STYR_PENDING.delete(job); K.planShareSet(); t.eq(K.planOn(), false, 'ute når den er funnet'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}), K = B.open(); K.planOn(); K.planShareTold({p:0, b:4}); K.planShareTold({p:50, b:4}); t.eq(K.planOn(), false, 'inn igjen først på neste start'); t.eq(B.open().planOn(), true, 'og da er hun med'); }
  { const B = browser({dsb_autonav:'{"b":4,"p":10}'}, true), K = B.open(); K.planOn(); K.planShareTold({p:0, b:4}); t.eq(K.planOn(), false, 'en full lagring stopper ikke veien ut'); t.eq(B.open().planOn(), false, 'og det gamle svaret står ikke igjen til neste start'); }

  // never in the save
  const src = readFileSync(new URL('../../src/js/core/17c-plan.js', import.meta.url), 'utf8'); t.ok(/key:'dsb_autonav'/.test(src) && !/kystfiske_v2/.test(src), 'nøkkelen er sin egen, ikke spillagringens');
}
