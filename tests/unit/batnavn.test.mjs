// Another player's boat name as the game shows it (CB5, steg 250, Jonas 14.12.2026): the server gives '' for a name the word filter
// refuses (boat_show, supabase/migrations/20261215120000_cb5_batnavn.sql), and peerBoat (core/05-vessels.js) shows «Ukjent båt» /
// «Unknown boat» for it; a name that passes stays as it is, cleaned as peerName cleans a name. Seen red before peerBoat was there.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  t.ok(typeof K.peerBoat === 'function', 'peerBoat finnes');
  S.lang = 'no';
  t.eq(K.peerBoat(''), 'Ukjent båt', 'et tomt navn (vasket av serveren) vises som «Ukjent båt»');
  t.eq(K.peerBoat(null), 'Ukjent båt', 'et navn som mangler, vises som «Ukjent båt»');
  t.eq(K.peerBoat('  '), 'Ukjent båt', 'bare mellomrom vises som «Ukjent båt»');
  t.eq(K.peerBoat('Havbris'), 'Havbris', 'et vanlig navn står');
  t.eq(K.peerBoat('Sea <b>Spray'), 'Sea bSpray', 'tegnene peerName tar bort, tas bort her også');
  S.lang = 'en';
  t.eq(K.peerBoat(''), 'Unknown boat', 'på engelsk: «Unknown boat»');
  t.eq(K.peerBoat('Sea Spray'), 'Sea Spray', 'et vanlig navn står på engelsk også');
}
