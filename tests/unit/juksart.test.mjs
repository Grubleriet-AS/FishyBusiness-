// What the jig takes of each species (AR4, steg 176, 30.11.2026; Jonas: «Ja, kjør justering»). The landing notes for the jig are cod and
// saithe in every area (haddock 0-1 %, ling and tusk none), and the game's jig took 5-16 % haddock and up to 15 % ling. The bank line's
// ling and tusk were weighed towards the notes' line south of Lofoten the same day.
export default function (t){
  const K = t.K, J = sp => K.SPECIES[sp].jig != null ? K.SPECIES[sp].jig : 1;
  t.eq([J('torsk'), J('sei'), J('lyr'), J('hyse'), J('lange'), J('brosme'), J('uer'), J('kveite'), J('blakveite')].join(' '), '1.12 1.12 1.12 0.5 0.4 0.4 1 1 0.03', 'juksas artsfaktorer');
  t.near(K.jigTake('hyse', 1000, 'mark') / K.jigTake('torsk', 1000, 'mark'), 0.5 / 1.12, 1e-9, 'jigTake leser dem: hysa tar under halvparten så ofte som torsken');
  t.ok(K.jigTake('lange', 1000, 'mark') < 0.5 && K.jigTake('sei', 1000, 'mark') > 1.1, 'lange under halvparten, seien litt mer');
  const B = K.SELQ['line:bank']; t.eq(B.lange + ' ' + B.brosme, '2 3.8', 'banklina: lange 2,0 og brosme 3,8'); t.ok(B.brosme / B.lange > 1.8, 'brosmen veier mest på banklina');
}
