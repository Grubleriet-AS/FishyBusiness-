// Driftsplan 3 with two rings, and the jig place that is searched again (core/06k-plan3.js; 07.12.2026, Jonas: «To ringer per plan», after
// a player on Discord: «ser at det blir tomt for fisk, så har de ingen annen plass å gå»). Without a map: the sea, the depth and the rules
// are stubbed (open water of 80 m everywhere, or land in a strip between the rings).
export default function (t){
  const K = t.K, {newState, DRP3, NM, HEAT, plan2Pause, plan2Step, plan3RingKm, plan3New, plan3Spots, plan3Places, plan3SokPrep, plan3Search, plan3Derive, plan3Ring2Why, plan3Ring2Ok, plan3JigWatch, plan3SokNeed, plan2State, kmTrue} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.gear = true;
  let land = () => false;
  K.set('isLand', p => land(p)); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0);
  const r = plan3RingKm('juksa'), C1 = {x:500, y:300}, C2 = {x:500 + 3 * r, y:300};
  const mk = two => { const o = plan3New(C1, 'juksa', {tackle:'mark'}); if (two) o.ring2 = {x:C2.x, y:C2.y, r}; return o; };
  const inR = (q, c) => Math.hypot(q.x - c.x, q.y - c.y) <= r + 1e-6;

  // the second ring: not on top of the first, not too far, not for the ocean vessels' gear
  { const o = mk(false);
    t.ok(plan3Ring2Why(o, C2) === null, 'ring 2 tre radier unna: lov');
    t.ok(/nesten oppå/.test(plan3Ring2Why(o, {x:500 + 0.5 * r, y:300})), 'ring 2 nesten oppå den første: avvist med grunnen');
    t.ok(/for langt/.test(plan3Ring2Why(o, {x:500 + (DRP3.ring2.max + 1) * r, y:300})), 'ring 2 for langt unna: avvist med grunnen');
    t.ok(plan3Ring2Ok(o), 'juksa kan ha to ringer');
    const g = plan3New(C1, 'garn'); t.ok(!plan3Ring2Ok(g) && /juksa/.test(plan3Ring2Why(g, C2)), 'garn, line og teiner har én ring foreløpig, og sier det'); }
  // one ring is as it was: no spot tagged, no rg in the search
  { const o = mk(false), sp = plan3Spots(o); o.places = plan3Places(o, sp); const k = plan3SokPrep(o, sp);
    t.ok(sp.length > 20 && sp.every(q => q.g === undefined && inR(q, C1)), 'én ring: stedene ligger i ringen og er ikke merket (' + sp.length + ')');
    t.ok(k && k.rg === undefined && k.cand.length <= DRP3.sok.cand + o.places.length, 'én ring: søket er som før, uten ringmerke'); }
  // two rings: spots in both, a place in each, candidates from both, and the pattern sees both
  const o = mk(true), sp = plan3Spots(o);
  t.ok(sp.some(q => !q.g && inR(q, C1)) && sp.some(q => q.g === 1 && inR(q, C2)) && sp.every(q => q.g === 1 ? inR(q, C2) : inR(q, C1)), 'to ringer: steder i begge, merket med ringen de ligger i');
  t.eq(plan3Derive(o, sp), null, 'planen lar seg lage med åpent vann mellom ringene');
  { const P = o.places; t.ok(P.length === DRP3.jigPlaces && inR(P[0], C1) && inR(P[1], C2), 'en juksplass i hver ring, den første ringens først', P.map(q => [+q.x.toFixed(2), +q.y.toFixed(2)]));
    const k = o.sok, n0 = k.rg.filter(g => g === 0).length, n1 = k.rg.filter(g => g === 1).length, sb = new Set(k.seen.basic.map(i => k.rg[i]));
    t.ok(n0 > 5 && n1 > 5 && n0 <= DRP3.sok.cand + 2 && n1 <= DRP3.sok.cand + 2, 'søket har kandidater fra begge ringene (' + n0 + ' og ' + n1 + ')');
    t.ok(sb.has(0) && sb.has(1), 'mønsteret til det enkleste ekkoloddet ser inn i begge ringene');
    t.ok(k.km.basic > kmTrue(C1, C2), 'og er lengre enn avstanden mellom dem (' + k.km.basic.toFixed(1) + ' km)'); }
  // the fish stands in ring 2: the search puts the jig places there (the truth read without noise: experience 5, the seed fixed)
  { const den = (sp2, p) => inR(p, C2) ? 1 : 0.05, ids = o.places.map(q => q.id), got = plan3Search(o, ids, S.t / 60, {den, tier:'chirp', erf:5, seed:7});
    t.ok(got.length === 2 && got.every(g => g.at && inR(g.at, C2)), 'fisken står i ring 2: søket setter begge juksplassene der', got.map(g => g.at && [+g.at.x.toFixed(2), +g.at.y.toFixed(2)]));
    const got2 = plan3Search(o, ids, S.t / 60, {den:(sp2, p) => inR(p, C1) ? 1 : 0.05, tier:'chirp', erf:5, seed:7});
    t.ok(got2.every(g => g.at && inR(g.at, C1)), 'og tilbake i ring 1 når fisken står der'); }
  // a skerry by the first place, the rings five radii apart (the independent check 07.12.2026): the CHIRP and the sonar see the whole first
  // ring from the first place and had no clean hop on, so their pattern was nothing and they never looked into ring 2. They sail the
  // simplest sounder's pattern then, and with the fish in ring 2 every sounder puts the jig places there
  { const C5 = {x:500 + 5 * r, y:300}; land = p => p.x > C1.x - r + 0.25 && p.x < C1.x - r + 0.35 && Math.abs(p.y - 300) < 0.25;
    const o5 = plan3New(C1, 'juksa', {tackle:'mark'}); o5.ring2 = {x:C5.x, y:C5.y, r}; const why = plan3Derive(o5, plan3Spots(o5)); land = () => false;
    t.eq(why, null, 'skjær ved første plass: planen lages');
    if (!why){ const k = o5.sok, both = tier => { const g = new Set(k.seen[tier].map(i => k.rg[i])); return g.has(0) && g.has(1); };
      t.ok(Object.keys(HEAT.tiers).every(both), 'alle ekkoloddene ser inn i begge ringene', Object.keys(HEAT.tiers).map(x => [x, k.km[x], both(x)]));
      const ids = o5.places.map(q => q.id), den5 = (sp2, p) => inR(p, C5) ? 1 : 0.05;
      // (the first place has the skerry between it and ring 2, so it keeps to what it reaches in a straight hop; the second, ring 2's own, is put there)
      const put = Object.keys(HEAT.tiers).map(tier => { for (const q of o5.places){ q.at = null; q.sokT = null; } const got = plan3Search(o5, ids, S.t / 60, {den:den5, tier, erf:5, seed:7}); return got.map(g => g.at ? (inR(g.at, C5) ? 2 : 1) : 0); });
      t.ok(put.every(x => x.includes(2)) && put.every(x => String(x) === String(put[0])), 'og med fisken i ring 2 jukser hvert ekkolodd der, likt for alle', put); } }
  // a ring whose waters are not loaded (the far one, after a reload in the middle of the search): its candidates are not seen, nothing throws
  { const den = (sp2, p) => { if (inR(p, C2)) throw new Error('block not loaded'); return 1; }; let got = null, err = null;
    try { got = plan3Search(o, o.places.map(q => q.id), S.t / 60, {den, tier:'chirp', erf:5, seed:7}); } catch (e){ err = String(e); }
    t.ok(!err && got && got.every(g => !g.at || inR(g.at, C1)), 'vannet rundt ring 2 er ikke lastet: søket leser ring 1 og kaster ikke', err || (got && got.map(g => !!g.at))); }
  // land between the rings: no straight way in clean water, and the plan is not made
  { land = p => p.x > C1.x + r + 0.05 && p.x < C2.x - r - 0.05; const o2 = mk(true), why = plan3Derive(o2, plan3Spots(o2)); land = () => false;
    t.ok(typeof why === 'string' && /mellom de to ringene/.test(why) && !o2.places.length, 'land mellom ringene: planen lages ikke, og sier hvorfor', why); }

  // ---- the jig place that is searched again when its catch falls
  const J = o.places, st = plan2State(o);
  for (const q of J){ q.sokT = S.t; q.move = false; q.q1 = null; }
  t.eq(plan3SokNeed(o, st), [], 'juksplassene er søkt: ingen søk trengs');
  const jig = (i, q) => { const at = J[i].at || J[i]; b.pos = {x:at.x, y:at.y}; S.plan = {ops:true, wps:[{x:at.x, y:at.y, fish:6, jc:i + 1}], idx:1}; b.status = 'fishing'; plan3JigWatch(o);
    S.t += 360; S.marks.push({x:at.x, y:at.y, t:S.t, kgph:Math.round(20 * q), q}); S.plan = null; b.status = 'idle'; return plan3JigWatch(o); };
  S.marks = [];
  t.eq([jig(0, 1.2), J[0].q1, !!J[0].move], [false, 1.2, false], 'første juksing på plass 1: fangsten huskes');
  t.eq([jig(0, 0.9), !!J[0].move], [false, false], 'tre firedeler av den første: plassen står');
  t.eq([jig(0, 0.5), !!J[0].move], [true, true], 'under halvparten av den første: plassen merkes for nytt søk');
  t.eq(plan3SokNeed(o, plan2State(o)), [J[0].id], 'og søket tar den plassen før neste juksing');
  { const bad = J[0].at || J[0], got = plan3Search(o, [J[0].id], S.t / 60, {den:() => 1, tier:'chirp', erf:5, seed:9}), at = got[0].at;
    t.ok(at && kmTrue(at, bad) >= DRP3.spaceKm - 1e-9 && J[0].move === false && J[0].q1 === null, 'søket flytter plassen bort fra der fangsten falt, og den nye plassen måles fra start', [bad, at]); }
  // a jigging you take over, or pause, is not the plan's to judge (the independent check 07.12.2026: your own jigging nearby set the yardstick)
  { const at = J[1].at || J[1]; S.ops = o; o.on = true; o.held = null; S.plan = {ops:true, wps:[{x:at.x, y:at.y, fish:6, jc:2}], idx:1}; b.status = 'fishing'; plan3JigWatch(o);
    t.ok(o.p3j && o.p3j.id === J[1].id, '(planen jukser på plass 2)');
    S.plan = {wps:[{x:at.x + 1, y:at.y, port:null, fish:0}], idx:0, speed:6, returning:false}; b.status = 'sailing'; plan2Step(S.t / 60);
    t.eq([!!o.held, o.p3j], [true, null], 'du tar over midt i juksingen: vakten slipper den');
    o.held = null; S.plan = {ops:true, wps:[{x:at.x, y:at.y, fish:6, jc:2}], idx:1}; b.status = 'fishing'; plan3JigWatch(o); K.set('anchorSpot', () => ({ok:false, why:'deep'})); plan2Pause(o);
    t.eq(o.p3j, null, 'pause midt i juksingen: vakten slipper den'); S.plan = null; b.status = 'idle'; }
  // a plan with gear in fields is not watched here (plan3HaulWatch has it)
  { const f = plan3New(C1, 'garn'); f.places = [{id:'f1', k:'felt', x:500, y:300, n:2}]; t.eq(plan3JigWatch(f), false, 'en garnplan følges av trekket, ikke av juksevakten'); }
}
