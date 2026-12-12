// A pot plan round the clock at the plant (core/06g-plan2.js planDay, core/06h-plan2-engine.js plan2Decide; tilbakemelding #1146,
// 12.12.2026): a kyst21 on Driftsplan with pots in Finnmark cast off from the plant's quay and moored there again, over and over, instead
// of going out to fish. The day round the clock always ended with a landing at the plant, also a day with nothing to set or haul and
// nothing aboard, so she sailed from the plant's quay to the same quay and laid the day again at once; and it never bought bait, so
// pots without bait stayed aboard for good. Without a map: the sea, the depth and the rules are stubbed.
export default function (t){
  const K = t.K, {newState, PORTS, plan2New, planDay, plan2State, plan2NewDay, DRV3, GPRICE} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'kyst21'; K.applyVessel();
  K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1);
  const had = 'fmt' in globalThis, kr0 = globalThis.kr; if (!had) globalThis.fmt = (x, d2) => (+x).toFixed(d2).replace('.', ',');   // (fmt and kr are the UI's, ui/02-format-state.js)
  globalThis.kr = x => Math.round(x) + ' kr';
  S.equip.teinehaler = true; S.pgear.kits.n = 6; S.pgear.baitPref = 'makrell';
  const M = PORTS.find(p => p.mottak && !p.rorbu); b.status = 'port'; b.port = M.id; b.pos = {x:M.p.x, y:M.p.y}; b.berth = 'main'; S.me = 'nobody';
  const F = [{id:'f1', k:'felt', x:M.p.x + 3, y:M.p.y, n:15, soak:48}, {id:'f2', k:'felt', x:M.p.x + 3, y:M.p.y + 1.5, n:15, soak:48}];
  const o = plan2New({v:DRV3, rig:'teiner', jig:false, home:M.id, places:F.map(q => ({...q})), rhythm:'watch', land:{mode:'port', port:M.id, when:'full', days:3}});
  o.M = M.id; o.legs = {}; S.ops = o; b.rig = 'teiner';
  const H = S.t / 60, sail = d => d.steps.filter(s => ['sett', 'trekk', 'juks', 'vent', 'sok', 'lever', 'agn'].includes(s.k)).map(s => s.k + (s.pid ? ':' + s.pid : ''));
  const sea = (n, tSet) => { S.sets = F.map((q, i) => ({vid:S.cur, kind:'teine', n:q.n, fid:q.id, id:'s' + i, a:{x:q.x, y:q.y}, b:{x:q.x + 0.3, y:q.y}, tSet})); S.pgear.pots.big = n; };

  // (1) the pots in the sea and not due for two days, nothing aboard, bait for the next round: nothing to sail today, so no landing step
  // (before: «lever» at the plant, a trip from its quay to its quay, and the day again at once)
  { sea(0, S.t - 60); S.pgear.bait = {makrell:60}; S.hold = [];
    const d = planDay(o, H, plan2State(o));
    t.eq(sail(d), [], 'døgndrift ved mottaket, teinene står i to døgn til, ingenting i rommet: dagen har ingenting å seile til (' + d.steps.map(s => s.k).join(' ') + ')'); }

  // (2) the pots aboard and no bait: the day buys bait at the plant (before: never round the clock, so the pots stayed aboard for good)
  { sea(30, 0); S.sets = []; S.pgear.bait = {};
    const d = planDay(o, H, plan2State(o)), ag = d.steps.find(s => s.k === 'agn');
    t.ok(ag && ag.port === M.id && ag.kg >= 30 * GPRICE.potBait, 'døgndrift, 30 teiner om bord og ikke noe agn: dagen kjøper agn på mottaket (' + sail(d).join(' ') + (ag ? ', ' + ag.kg + ' kg' : '') + ')');
    t.ok(d.skipped.some(x => /agn/.test(x.no)), 'feltene står over i dag med grunnen: ikke nok agn'); }

  // (3) the engine at the plant's quay: the landing and the bait where she lies, no trip from the quay to itself, and the next day sets
  { sea(30, 0); S.sets = []; S.pgear.bait = {}; S.cash = 1e6; S.plan = null; o.on = true; o.made = null; o.run = null; o.hold = 0;
    plan2NewDay(o, H); const kg = Object.values(S.pgear.bait || {}).reduce((a, v) => a + v, 0);
    t.ok(!(S.plan && S.plan.wps && S.plan.wps.length && S.plan.wps.every(w => w.port === M.id)), 'ingen tur fra mottakskaia til den samme kaia (' + (S.plan ? S.plan.wps.map(w => w.port || '·').join(' ') : 'ingen tur') + ')');
    t.ok(kg >= 30 * GPRICE.potBait * 2 - 1e-6, 'agnet er kjøpt der hun ligger: ' + kg + ' kg');
    t.ok(b.status === 'port' && b.port === M.id, 'båten ligger fortsatt ved mottaket'); }

  // (4) the day after: the pots go out, and the trip ends at the plant as before round the clock
  { const d = planDay(o, H, plan2State(o)), k = sail(d);
    t.ok(k.includes('sett:f1') && k.includes('sett:f2') && k[k.length - 1] === 'lever', 'med agn om bord setter dagen begge feltene og ender ved mottaket (' + k.join(' ') + ')'); }
  // (5) no money for the bait: the plan waits an hour at the quay and says why, not a new day every minute
  { sea(30, 0); S.sets = []; S.pgear.bait = {}; S.cash = 0; S.plan = null; o.run = null; o.hold = 0;
    plan2NewDay(o, H); const w = o.run && o.run.wait;
    t.ok(w && w.k === 'bait' && Math.abs(o.hold - (H + 1)) < 1e-6 && !S.plan && b.status === 'port', 'uten penger til agn: planen venter en time ved kaia og sier hvorfor (' + (w ? w.k + ': ' + w.no : 'ingen venting') + ')'); }
  if (!had) delete globalThis.fmt; if (kr0 === undefined) delete globalThis.kr; else globalThis.kr = kr0;
}
