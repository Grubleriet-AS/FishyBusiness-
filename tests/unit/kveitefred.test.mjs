// Tilbakemelding #327 and #291: in the halibut's closed season (20 December-20 April, kveiteClosed) a boat left on the halibut pilk
// (S.target 'kveite') caught as with the fly hooks (targetF, jigInUse), so the fly hooks showed as «i bruk» and no button chose them,
// while the rules asked for halibut (ruCtx, the fishing's own check), so the chart's rule layer stood red everywhere. The phone's jig
// card offered «Bruk kveitepilk» in the closed season too (jigChoose took it). The same with no halibut gear aboard (#291): S.target
// stayed 'kveite' and the rules asked for halibut. Now the choice is refused while the halibut is closed, and a boat left on it (or
// on it without the gear) goes back to the fly hooks on its next minute (plan2Step, which vesselStep calls every minute).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  S.lang = 'no'; S.tut = 0; b.gear = true; b.kgear = true;
  // the local calendar starts 1 March 2027: day 10 is in the closed season, day 60 (30 April) is open
  const closed = 10 * 1440 + 12 * 60, open = 60 * 1440 + 12 * 60;
  S.t = closed; t.ok(K.kveiteClosed(S.t / 60), 'dag 10 er i fredningstida'); S.t = open; t.ok(!K.kveiteClosed(S.t / 60), 'dag 60 er åpen');

  // 1. the choice: refused while the halibut is closed, taken when it is open
  S.t = closed; S.target = 'mix'; const why = K.jigChoose('kveite');
  t.ok(Array.isArray(why) && why.length > 0, 'fredet: jigChoose avviser kveitepilken med en grunn');
  t.eq(S.target, 'mix', 'fredet: båten står på markkrokene');
  S.t = open; t.eq(K.jigChoose('kveite'), null, 'åpen: jigChoose tar kveitepilken'); t.eq(S.target, 'kveite', 'åpen: S.target er kveite');
  t.eq(K.jigChoose('mark'), null, 'og tilbake til markkrokene'); t.eq(S.target, 'mix', 'S.target er mix');

  const minute = () => { let err = null; try { K.vesselStep(S.t / 60); } catch (e){ err = e; } return err && String(err.message || err); };
  // 2. a boat left on the halibut pilk when the season closes (or a save from before): on its next minute it fishes the fly hooks,
  // the fly hooks wear, and the rules ask for no species of their own (the chart's layer is not red for halibut)
  S.t = closed; S.target = 'kveite'; b.status = 'port';
  t.eq(minute(), null, 'vesselStep går uten feil i havn');
  t.eq(S.target, 'mix', 'fredet: en båt som stod på kveitepilken, går over til markkrokene');
  t.eq(K.jigKind(), 'mark', 'det er markkrokene som slites');
  t.eq(K.ruCtx().sp, null, 'reglene spør ikke etter kveite (kartet er ikke rødt)');
  // 3. #291: on the halibut pilk with no halibut gear aboard, in the open season: the same
  S.t = open; S.target = 'kveite'; b.kgear = false;
  t.eq(minute(), null, 'vesselStep går uten feil uten kveiteutstyr');
  t.eq([S.target, K.ruCtx().sp], ['mix', null], 'uten kveiteutstyr: markkrokene, og reglene spør ikke etter kveite');
  // 4. in the open season with the gear aboard the choice stands
  b.kgear = true; S.target = 'kveite';
  t.eq(minute(), null, 'vesselStep går uten feil i åpen sesong');
  t.eq([S.target, K.jigKind(), K.ruCtx().sp], ['kveite', 'kveite', 'kveite'], 'åpen: kveitepilken står, den slites, og reglene gjelder kveite');
}
