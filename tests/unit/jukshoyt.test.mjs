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
  S.target = keep;
}
