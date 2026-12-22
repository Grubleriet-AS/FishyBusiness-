// Round the clock with the owner on another boat (feedback #1710): a boat with room for three crew needs the owner as the fourth, so
// «hire 1 more» asked for what the boat cannot take. The reason must say that the owner has to be aboard.
export default function (t){
  const {plan2WatchWhy, plan2Check, plan2New, newState, applyVessel, genCrew, VESSELS} = t.K, set = t.K.set, get = t.K.get;
  set('S', newState()); const S = get('S');
  const st = (crewMax, bunks, me) => ({house:true, bunks, crewMax, me:{aboard:me}});
  for (const short of [true, false]) for (const n of [2, 3]){
    const w = plan2WatchWhy(st(3, 4, false), n, short), s = String(w);
    t.ok(w && w.k === 'me' && !/ansett/.test(s) && /om bord selv/.test(s), 'plass til tre, eieren på en annen båt, ' + n + ' om bord: eieren må være med, ikke «ansett» (' + s + ')'); }
  t.ok(/ansett 1 til/.test(plan2WatchWhy(st(3, 4, true), 3, true)), 'plass til tre, eieren og to om bord: «ansett 1 til» som før');
  t.ok(/ansett 1 til/.test(plan2WatchWhy(st(4, 4, false), 3, true)), 'plass til fire, eieren borte, tre om bord: «ansett 1 til» går an og står');
  t.ok(plan2WatchWhy(st(4, 4, false), 4) === null && plan2WatchWhy(st(3, 4, true), 4) === null, 'fire om bord, med eller uten eieren: døgndrift går');
  // the plan's own check, from the state of the game: the boat full, the owner on another
  const ty = Object.keys(VESSELS).find(k => VESSELS[k].crewMax === 3 && VESSELS[k].berths >= 4 && VESSELS[k].watch);
  S.fleet = []; S.boat.type = ty; applyVessel(); S.crew = [0, 1, 2].map(() => genCrew()); S.crew[0].sk = true; S.crew[1].mate = true;
  const errs = me => { S.me = me; const o = plan2New({rig:'juksa'}); o.rhythm = 'watch'; const r = plan2Check(o); return r.errors.map((m, i) => [String(m), r.go[i]]).filter(x => /^Døgndrift/.test(x[0])); };
  const away = errs('annen'); t.ok(away.length === 1 && /om bord selv/.test(away[0][0]) && away[0][1] === 'rhythm', ty + ', full, eieren på en annen båt: grunnen i planens sjekk (' + JSON.stringify(away) + ')');
  t.ok(errs(S.cur).length === 0, ty + ', full, eieren om bord: ingen feil om døgndrift');
}
