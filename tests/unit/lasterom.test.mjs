// The room the catch takes in the hold, one rule for every boat (Magnus 14.12.2026): the fish as it will lie, gutted and headed by its
// conversion factor (SPECIES uh) once it is gutted or the deck will gut it, and in a hold with ice the ice on it (0.3 kg per kg of fish).
// Frozen fish and the RSW tanks take no ice. The kilos stay round weight for the quota, the price and the orders (holdTotal).
export default function (t){
  const K = t.K, {VESSELS, SPECIES} = K;
  const S = K.newState(); K.set('S', S);
  const B = K.BOAT; const boat = type => { for (const k in B) delete B[k]; Object.assign(B, VESSELS[type]); S.boat.type = type; };
  const lot = (o) => Object.assign({sp:'torsk', kg:1500, n:1, cls:0, fresh:100, bled:true, hr:0, hook:true}, o);
  const uh = SPECIES.torsk.uh;

  // a sjark that guts aboard: 1 500 kg round cod gutted and iced lies as 1 000 kg of fish and 300 kg of ice
  boat('sjark'); S.boat.gutAboard = undefined; S.boat.ice = 1000; S.settings.ice = true; S.settings.gut = true;
  S.hold = [lot({gut:true, iced:true})];
  t.near(K.holdTotal(), 1500, 1e-9, 'lasten i rund vekt er som før (kvoten, prisen, bestillingene)');
  t.near(K.holdIce(), 1500 / uh * 0.3, 1e-6, 'isen på sløyd torsk: 0,3 kg per kg sløyd vekt');
  t.near(K.holdLoad(), 1500 / uh * 1.3, 1e-6, 'sløyd og iset torsk fyller rommet med sløyd vekt og isen');

  // landed round: the same 1 500 kg iced round fills 1 950 kg of room
  S.boat.gutAboard = false; S.hold = [lot({gut:false, iced:true})];
  t.near(K.holdLoad(), 1500 * 1.3, 1e-6, 'rund og iset torsk fyller rommet med rund vekt og isen');

  // what lies in the bleeding tub counts as it will lie: gutted and iced when the deck guts and has ice
  S.boat.gutAboard = undefined; S.hold = [lot({gut:false, iced:false})];
  t.near(K.holdLoad(), 1500 / uh * 1.3, 1e-6, 'fisken i bløggekaret regnes som den blir liggende');
  S.boat.ice = 0;
  t.near(K.holdLoad(), 1500 / uh, 1e-6, 'uten is om bord tar fisken som venter, ingen is');
  S.boat.ice = 1000;

  // a kilo coming over the rail: the room it will take (landFish caps the catch by it, so a round boat does not fill past the room)
  t.near(K.roomPerKg('torsk'), 1.3 / uh, 1e-9, 'en kilo torsk tar 0,87 kg rom på en båt som sløyer');
  S.boat.gutAboard = false; t.near(K.roomPerKg('torsk'), 1.3, 1e-9, 'og 1,3 kg på en båt som leverer rundt'); S.boat.gutAboard = undefined;
  t.near(K.roomPerKg('makrell'), 1.3, 1e-9, 'makrellen sløyes ikke');

  // the ice the deck puts on goes from the ice room into the hold, kilo for kilo
  const wt = K.workTeam; K.set('workTeam', () => ({n:4, sum:4, eff:1, crew:[], me:false}));
  S.boat.status = 'fishing'; S.boat.trip = {t0:0, fuelL:0, iceKg:0, baitKr:0};
  S.hold = [lot({gut:true, iced:false, kg:600})];
  const i0 = S.boat.ice, t0 = K.boatTons(); for (let m = 0; m < 30; m++) K.deckMinute();
  t.near(K.boatTons(), t0, 1e-9, 'båtens vekt er den samme før og etter isingen: isen flytter seg fra islageret til rommet');
  t.ok(S.hold.every(x => x.iced), 'dekket iser det sløyde');
  t.near(i0 - S.boat.ice, 600 / uh * 0.3, 1e-6, 'isen som går med, er 0,3 kg per kg sløyd vekt');
  t.near(K.holdIce(), i0 - S.boat.ice, 1e-6, 'og den samme isen ligger i rommet');
  K.set('workTeam', wt);

  // the RSW tanks chill without ice, and a freezer hold freezes without it
  boat('ringnot38'); t.eq(B.hold.kind, 'rsw', 'kystnotbåten har RSW-tanker');
  S.hold = [lot({gut:false, iced:true})]; t.near(K.holdLoad(), 1500, 1e-6, 'RSW: ingen is i rommet, fisken rund');
  boat('autoliner'); S.hold = [lot({gut:true, iced:true, frozen:true}), lot({gut:false, iced:false, kg:300})];
  t.near(K.holdIce(), 0, 1e-9, 'fryseriet: ingen is');
  t.near(K.holdLoad(), (1500 + 300) / uh, 1e-6, 'fryseriet: det fryste og det som venter, i sløyd vekt');
}
