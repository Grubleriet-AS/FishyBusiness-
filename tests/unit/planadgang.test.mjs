// What a boat without access to cod, haddock and saithe is told on the plan's page (Driftsplan 4 D4-1b, 31.12.2026): the rest over the
// bycatch goes back alive from the jig and mostly from the line, and is confiscated from the nets (relLive, #341). The warning said
// «inndratt» whatever the gear, and came only once the places were found: a boat fished 137 hours in 14 days, let 23 tonnes go and kept 19 kg.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat; S.tut = 0; S.lang = 'no'; b.type = 'sjark'; K.applyVessel(); S.lic = null; b.kgear = false;
  const had = ['fmt'].filter(n => !(n in globalThis)); if (had.length) globalThis.fmt = (x, d) => (+x).toFixed(d || 0);
  try {
    t.ok(typeof K.plan2AccessWarn === 'function', 'planen har én funksjon for advarselen'); if (typeof K.plan2AccessWarn !== 'function') return;
    const W = (rig, me, v = {}) => { const o = K.plan2New({v:K.get('DRV3'), rig, jig:rig === 'juksa', places:[], home:'botnhamn'}); Object.assign(o, v); const w = K.plan2AccessWarn(o, me); return w && w[0]; }, own = S.cur;
    // your own boat in the open group: nothing with you aboard; without you the word goes by the gear
    t.ok(W('juksa', true) === null && W('garn', true) === null, 'åpen gruppe med deg om bord: ingen advarsel');
    t.ok(/må du være om bord/.test(W('juksa', false)) && /slippes levende ut/.test(W('juksa', false)) && !/inndratt/.test(W('juksa', false)), 'juksa uten deg: resten slippes ut, ikke inndratt', W('juksa', false));
    // a second boat without a right
    const v2 = K.newVesselObj('plastsjark', 'botnhamn', null); S.cur = 'annen';
    const J = W('juksa', true), L = W('line', true), G = W('garn', true);
    t.ok(/ikke adgang/.test(J) && /slippes levende ut/.test(J) && !/inndratt/.test(J), 'båt nummer to, juksa: slippes ut', J);
    t.ok(/det meste .* slippes levende ut/.test(L) && /dødt, blir inndratt/.test(L), 'line: det meste slippes ut, det døde inndras', L);
    t.ok(/resten blir inndratt/.test(G) && !/slippes/.test(G), 'garn: inndras', G);
    t.ok([J, L, G].every(x => /lange, brosme og breiflabb/.test(x)), 'og hva hun kan levere uten kvote');
    t.ok(W('teiner', true) === null && W(null, true) === null, 'teiner, eller ikke noe redskap valgt: ingen advarsel');
    // the gear's word is the one the catch follows
    const R = K.get('RELEASE'); t.ok(R.juksa === 1 && R.line > 0.5 && R.line < 1 && R.garn == null, 'det samme som fangsten gjør', R);
    S.lic = {hl:9}; t.ok(W('garn', true) === null, 'med kvoterett: ingen advarsel'); S.lic = null; b.kgear = true; S.t = 60 * 24 * 100; t.ok(K.kveiteClosed(S.t / 60) || W('juksa', true) === null, 'med kveiteutstyr i sesongen: ingen advarsel'); S.cur = own;
    // the page says it before the places are found
    const src = readFileSync(new URL('../../src/js/ui/05d-plan2.js', import.meta.url), 'utf8'), c3 = src.slice(src.indexOf('function check3(o)'), src.indexOf('function redo(o)')); t.ok((c3.match(/plan2AccessWarn\(o, meAboard\(\)\)/g) || []).length === 2, 'siden sier det så snart redskapet er valgt');
  } finally { for (const n of had) delete globalThis[n]; }
}
