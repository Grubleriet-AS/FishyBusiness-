// The jig fished high in the water (AR2, steg 173, 30.11.2026; Jonas: «Fisk høyt, gratis»): the same fly hooks and pilk held off the
// bottom, chosen where the halibut pilk is (S.target 'hoyt'). What it takes of a species is how high the species stands (VERT, as the
// floating net reads it) against the saithe's own mean: the saithe as before over a day and a night, the cod a third, the haddock a
// seventh, ling and tusk next to nothing. The game's own estimate; no source gives a number.
export default function (t){
  const K = t.K;
  t.ok(typeof K.jigHighF === 'function' && typeof K.jigHigh === 'function', 'jigHighF og jigHigh finnes');
  if (typeof K.jigHighF !== 'function') return;
  const m = sp => K.jigHighF(sp, null, 0);
  t.near(m('sei'), 1, 1e-9, 'seien: som vanlig juksa i snitt over døgnet');
  t.ok(m('torsk') > 0.25 && m('torsk') < 0.4, 'torsk: rundt en tredel (' + m('torsk').toFixed(2) + ')');
  t.ok(m('hyse') > 0.1 && m('hyse') < 0.2, 'hyse: rundt en sjuendedel (' + m('hyse').toFixed(2) + ')');
  t.ok(m('lyr') > 0.55 && m('lyr') < 0.8 && m('lange') < 0.1 && m('brosme') < 0.1, 'lyr rundt to tredeler, lange og brosme nesten ingenting');
  // the choice: beside the plain jig and the halibut pilk, and the plain jig's take is untouched when it is not chosen
  K.set('S', K.newState()); const S = K.get('S'), keep = S.target, H = 1000;
  S.target = 'mix'; const plain = K.jigTake('torsk', H); t.ok(!K.jigHigh() && plain === K.jigTake('torsk', H, 'mark'), 'vanlig juksa: som før');
  t.eq(K.jigChoose('hoyt'), null, 'jigChoose tar «hoyt»'); t.eq(S.target, 'hoyt', 'og S.target er hoyt');
  t.ok(K.jigHigh() && K.jigTake('torsk', H) < 0.6 * plain && K.jigKind() === 'mark', 'høyt: mindre torsk, og det er markkrokene som slites');
  t.near(K.jigTake('sei', H, 'hoyt') / K.jigTake('sei', H, 'mark'), 1, 1e-9, 'spurt ved navn: døgnets snitt, seien 1');
  t.near(K.targetF('torsk', H), 1, 1e-9, 'kveitepilkens faktor er ikke på');
  K.jigChoose('mark'); t.eq(S.target, 'mix', 'tilbake til markkroker');
  // the Driftsplan's «Markkroker» is the plain jig: a boat left on «høyt» goes back to it when the plan is made (its search weighs the
  // places for the plain jig), and the halibut pilk is as before
  if (typeof K.plan3Apply === 'function'){ S.target = 'hoyt'; S.boat.gear = true; K.plan3Apply({home:null, rig:'juksa', tackle:'mark'}); t.eq(S.target, 'mix', 'planen med markkroker setter båten tilbake til vanlig juksa'); }
  // #340: the plan fishes with the tackle chosen for it. Before, the plan's jig offered only the mark hooks and the halibut pilk, and
  // plan3Apply put «høyt i sjøen» and the mackerel harp back to the plain jig: a plan made for saithe came home with cod
  if (typeof K.plan3Apply === 'function'){
    { const lic = S.lic; S.lic = {id:'t'};   // (the mackerel is kept: a right, you aboard; the plan without it, below)
      for (const k of ['hoyt', 'makrell']){ S.target = 'mix'; K.plan3Apply({home:null, rig:'juksa', tackle:k}); t.eq(S.target, k, 'planen med «' + k + '» fisker med ' + k); }
      S.lic = lic; }
    const G = (K.plan3Gear() || []).find(g => g.rig === 'juksa');
    t.ok(G && G.tackle.includes('hoyt') && G.tackle.includes('makrell'), 'planens juksa tilbyr høyt i sjøen og makrellharp', G && G.tackle.join(','));
    // every trip: the engine set the halibut pilk when the skipper was ashore with the halibut gear aboard, over the plan's own choice
    t.ok(typeof K.plan3Target === 'function', 'plan3Target finnes');
    if (typeof K.plan3Target === 'function'){ S.boat.kgear = true;
      t.eq(K.plan3Target({v:K.get('DRV3'), rig:'juksa', tackle:'hoyt'}), 'hoyt', 'hver tur: planens «høyt i sjøen» står, også med kveiteutstyr om bord');
      t.eq(K.plan3Target({v:K.get('DRV3'), rig:'juksa', tackle:'mark'}), 'mix', 'hver tur: markkroker er vanlig juksa');
      t.eq(K.plan3Target({v:K.get('DRV3'), rig:'juksa', tackle:'kveite'}), 'kveite', 'hver tur: kveitepilk med kveiteutstyr');
      t.eq(K.plan3Target({v:2, rig:'juksa'}), null, 'en gammel plan uten utstyr: ingen mening (som før)');
      S.boat.kgear = false; }
    // the mackerel harp in a plan (the control of #340): the open group's mackerel is the owner's, aboard, on a boat under 13 m (J-191-2026
    // § 17, deltakerforskriften § 20; makLimit). A plan that leaves without you fishes the plain jig instead of bringing home mackerel that is
    // confiscated; a boat of 13 m and over is not offered the harp; a halibut-pilk plan whose halibut gear went ashore searches as it fishes
    if (typeof K.plan3Target === 'function'){
      const me = S.me, cur = S.cur, lic = S.lic, mk = {v:K.get('DRV3'), rig:'juksa', tackle:'makrell'};
      S.lic = {id:'t'}; S.me = S.cur;
      t.eq(K.plan3Target(mk), 'makrell', 'makrellharpa med deg om bord på en liten båt');
      S.me = 'ikke-' + S.cur; t.eq(K.plan3Target(mk), 'mix', 'makrellharpa uten deg om bord: vanlig juksa, ikke makrell som inndras');
      S.me = me; S.lic = lic;
      const B = K.get('BOAT'), len = B.len; B.len = 15;
      const G15 = (K.plan3Gear() || []).find(g => g.rig === 'juksa'); t.ok(G15 && !G15.tackle.includes('makrell') && G15.tackle.includes('hoyt'), 'en båt på 13 m og over får ikke makrellharpa', G15 && G15.tackle.join(','));
      S.me = S.cur; S.lic = {id:'t'}; t.eq(K.plan3Target(mk), 'mix', 'og en gammel harpeplan på en stor båt fisker vanlig juksa'); S.me = me; S.lic = lic; S.cur = cur;
      B.len = len;
      S.boat.kgear = false; const HJ = H + 60 * 24, kv = K.plan3Take({v:K.get('DRV3'), rig:'juksa', tackle:'kveite'}, HJ), mt = K.plan3Take({v:K.get('DRV3'), rig:'juksa', tackle:'mark'}, HJ);   // (June: the halibut open)
      t.near(kv.kveite || 0, mt.kveite || 0, 1e-9, 'kveitepilk uten kveiteutstyr: søket veier som markkroker, slik fisket går');
      // the simple sounder sees all the fish together, the mackerel only when the plan fishes the harp
      const p = {x:500, y:300}, den = sp => sp === 'makrell' ? 10 : 1, nOther = K.get('SP').filter(sp => !K.get('SPECIES')[sp].ocean).length;
      t.near(K.plan3See(p, H, 'basic', {}, den, 0, false), nOther, 1e-9, 'det enkle ekkoloddet uten harpa: bunnfisken');
      t.near(K.plan3See(p, H, 'basic', {}, den, 0, true), nOther + 10, 1e-9, 'det enkle ekkoloddet med harpa: makrellen også');
    }
  }
  S.target = keep;
}
