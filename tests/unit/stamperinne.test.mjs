// klynge:0ed1278b (regresjon #915, stamper3d 21.12.2026: «haling: de fulle står i stabelen»: slot 4, work 1, coil 4): the haul is over and the
// crew's work is inside at the same moment (she heads home, nothing left to gut). The last tub, just coiled full, stood by the hauler and
// nobody carried it to the stack: the only one on that part of the deck was already sent in when the carry was looked for. It hung on which
// tick of the crew's second the haul ended (deckcrew.js sync, once a second, before tubWork), so every tick of it is played here.
// Seen red 24.12.2026 against tubCarrier before the fix.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {CREW3D, applyVessel, genCrew, GROUNDS, LEMMER, newPGear} = K, b = S.boat, g0 = GROUNDS[2].p;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3); LEMMER.on = true; S.tut = 0; S.me = S.cur; S.settings.gut = S.settings.ice = true; S.equip = {linehaler:true, garnhaler:true};
  // (the same crew and whims every run: the core's Math is a copy that inherits this one's random, run.mjs fresh)
  let a = 13; const R0 = Math.random; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let q = Math.imul(a ^ a >>> 15, 1 | a); q = q + Math.imul(q ^ q >>> 7, 61 | q) ^ q; return ((q ^ q >>> 14) >>> 0) / 4294967296; };
  // one string of three tubs hauled at 10 ticks a second, `phase` ticks into the crew's second, and she heads home as it is over
  function haul(type, phase){
    b.type = type; applyVessel(); S.crew = [0, 1, 2].map(() => Object.assign(genCrew(), {bi:false, off:false, fatigue:5, morale:70}));
    S.pgear = newPGear(); S.pgear.lines.hyse.n = 2; S.pgear.lines.hyse.baited = 1; S.jobs = []; S.sets = []; S.hold = [{sp:'torsk', kg:220, gut:false, iced:false}];
    b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.rig = 'line';
    const g = b.gop = {op:'haul', kind:'line', n:3, done:0, prog:0, sub:0, sl:6, hooksPer:600, a:{...g0}, b:{x:g0.x + 0.6, y:g0.y}, lead:0, kg:0, rel:0, dead:0};
    CREW3D.reset(); for (let i = 0; i < phase; i++) CREW3D.tick(0.1);
    while (g.done < g.n){ g.prog += 1 / 300; if (g.prog >= 1){ g.prog -= 1; g.done++; } if (g.done < g.n) CREW3D.tick(0.1); }
    b.gop = null; S.pgear.lines.hyse.n += 3; b.status = 'sailing'; S.hold = [];
    const L = CREW3D.tubAccount(), snap = L.n.snap, left = () => L.T.filter(q => q.at === 'hand' || (q.at === 'work' && q.k !== 'full')).length;
    let i = 0; do { CREW3D.tick(0.1); i++; } while (i < 300 && (L.job || left()));
    // (and the errand holds nobody on deck: with it done they go in)
    for (let k = 0; k < 300; k++) CREW3D.tick(0.1);
    return {type, phase, s:i / 10, left:left(), snap:L.n.snap - snap, out:CREW3D.agents().filter(a => a.goal && a.goal.inside && a.mode !== 'in' && a.mode !== 'helm').length}; }
  for (const type of ['sjark', 'hurtigsjark', 'sjarkny']){
    const R = []; for (let p = 0; p < 33; p++) R.push(haul(type, p % 11));
    const bad = R.filter(r => r.left || r.snap), out = R.filter(r => r.out);
    t.ok(!bad.length, type + ': halingen er over og alle skal inn: den siste kveilede stampen bæres til stabelen (' + (bad.length ? 'står igjen: ' + JSON.stringify(bad) : 'lengst ' + Math.max(...R.map(r => r.s)) + ' s') + ')');
    t.ok(!out.length, type + ': og så går de inn (' + JSON.stringify(out) + ')'); }
  Math.random = R0;
}
