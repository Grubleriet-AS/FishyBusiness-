// klynge:0ed1278b (regresjon #915, stamper3d 21.12.2026: «haling: de fulle står i stabelen»: slot 4, work 1, coil 4): the haul is over and the
// crew's work is inside at the same moment (she heads home, nothing left to gut). The last tub, just coiled full, stood by the hauler and
// nobody carried it to the stack: the only one on that part of the deck was already sent in when the carry was looked for. It hung on which
// tick of the crew's second the haul ended (deckcrew.js sync, once a second, before tubWork), so every tick of it is played here.
// Seen red 24.12.2026 against tubCarrier before the fix.
// The second part (the control of PR #998): with fish left to gut some stay at work on deck, and one of them on that part of the deck still
// goes before the one sent in, as before the fix. Seen red against the first version of the fix, where the one on his way to the helm took it.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {CREW3D, applyVessel, genCrew, GROUNDS, LEMMER, newPGear} = K, b = S.boat, g0 = GROUNDS[2].p;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3); S.tut = 0; S.me = S.cur; S.settings.gut = S.settings.ice = true; S.equip = {linehaler:true, garnhaler:true};
  // (the same crew and whims every run: the core's Math is a copy that inherits this one's random, run.mjs fresh)
  let a = 0; const R0 = Math.random; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let q = Math.imul(a ^ a >>> 15, 1 | a); q = q + Math.imul(q ^ q >>> 7, 61 | q) ^ q; return ((q ^ q >>> 14) >>> 0) / 4294967296; };
  // one string of three tubs hauled at 10 ticks a second, `phase` ticks into the crew's second, and she heads home as it is over
  function haul(type, phase, gut){
    b.type = type; applyVessel(); S.crew = [0, 1, 2].map(() => Object.assign(genCrew(), {bi:false, off:false, fatigue:5, morale:70}));
    S.pgear = newPGear(); S.pgear.lines.hyse.n = 2; S.pgear.lines.hyse.baited = 1; S.jobs = []; S.sets = []; S.hold = [{sp:'torsk', kg:220, gut:false, iced:false}];
    b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.rig = 'line';
    const g = b.gop = {op:'haul', kind:'line', n:3, done:0, prog:0, sub:0, sl:6, hooksPer:600, a:{...g0}, b:{x:g0.x + 0.6, y:g0.y}, lead:0, kg:0, rel:0, dead:0};
    CREW3D.reset(); for (let i = 0; i < phase; i++) CREW3D.tick(0.1);
    while (g.done < g.n){ g.prog += 1 / 300; if (g.prog >= 1){ g.prog -= 1; g.done++; } if (g.done < g.n) CREW3D.tick(0.1); }
    // (the hauled tubs by name: each of the three stands in the stack, coiled. 29.12.2026, steg 308: before, any tub in somebody's hands counted as left,
    // also a baited one on its way from the stack to the next set, which is what a longer walk on the new kyst21 showed; and a hauled one left standing by
    // the hauler was not seen when it was taken for a baited one)
    const own = (CREW3D.tubAccount().op || {ids:[]}).ids.slice();
    b.gop = null; S.pgear.lines.hyse.n += 3; b.status = 'sailing'; if (!gut) S.hold = [];
    const L = CREW3D.tubAccount(), snap = L.n.snap, left = () => 3 - own.filter(id => L.T.some(q => q.id === id && q.at === 'slot' && q.k === 'coil')).length;
    // (who takes the first carry off the hauler's spot: one sent in, past one at work on the same part of the deck and with his hands free?)
    let first = null; const see = () => { if (first || !L.job || L.job.from.at !== 'work') return; const M = CREW3D._st.M, C = K.deckComp(M), A = CREW3D.agents(), on = x => C[M.cellOf(x.x, x.z)], w = A.find(x => x.id === L.job.who);
      const y = w.goal.inside ? A.find(x => x !== w && x.goal && !x.goal.inside && (x.mode === 'at' || x.mode === 'walk') && !x.sub && !x.put && !x.relief && on(x) === on(w)) : null; first = {past:y ? w.st + ' foran ' + y.st : null}; };
    let i = 0; do { CREW3D.tick(0.1); i++; see(); } while (i < 300 && (L.job || left()));
    // (and the errand holds nobody on deck: with it done they go in)
    for (let k = 0; k < 300; k++) CREW3D.tick(0.1);
    return {type, phase, past:first && first.past, seen:!!first, s:i / 10, left:left(), snap:L.n.snap - snap, out:CREW3D.agents().filter(a => a.goal && a.goal.inside && a.mode !== 'in' && a.mode !== 'helm').length}; }
  for (const type of ['sjark', 'hurtigsjark', 'sjarkny', 'kyst21']){ a = 13;
    const R = []; for (let p = 0; p < 33; p++) R.push(haul(type, p % 11));
    const bad = R.filter(r => r.left || r.snap), out = R.filter(r => r.out);
    t.ok(!bad.length, type + ': halingen er over og alle skal inn: den siste kveilede stampen bæres til stabelen (' + (bad.length ? 'står igjen: ' + JSON.stringify(bad) : 'lengst ' + Math.max(...R.map(r => r.s)) + ' s') + ')');
    t.ok(!out.length, type + ': og så går de inn (' + JSON.stringify(out) + ')'); }
  for (const type of ['hurtigsjark', 'sjarkny', 'kyst21']){ a = 13;
    const R = []; for (let p = 0; p < 33; p++) R.push(haul(type, p % 11, true));
    const past = R.filter(r => r.past), left = R.filter(r => r.left);
    t.ok(R.every(r => r.seen) && !past.length && !left.length, type + ': fisk igjen å sløye: den som arbeider på dekk, bærer stampen før den som er på vei inn (' + (past.length ? past.length + ' av 33: ' + past[0].past : 'alle 33') + ', igjen ' + left.length + ')'); }
  Math.random = R0;
}
