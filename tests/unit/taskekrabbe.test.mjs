// The brown crab in the crab pots (MK2, steg 179, 01.12.2026; Jonas: «Ja, samme teine»; docs/planer/arter-i-sor.md S2). The same pots as
// the king crab, and the place decides which: the brown crab where the landing notes have it (taskeAv, by main area and month), none in
// Troms and Finnmark; the minimum size by the carapace (høstingsforskriften § 47 nr. 28-29: 13 cm, 11 cm from Rogaland to Sweden).
export default function (t){
  const K = t.K, P = K.P, H = (m, d) => (Date.UTC(2028, m, d, 12) - K.EPOCH) / 3.6e6;
  K.set('S', K.newState()); t.ok(K.fkBuild(), 'fiske.json leses');
  const T = K.SPECIES.taskekrabbe; t.ok(T && T.shell && T.live && T.tail, 'taskekrabben er et skalldyr som landes levende, og står sist i ALLSP');
  t.ok(K.get('SHELL').includes('taskekrabbe') && K.get('PLAYSP').includes('taskekrabbe'), 'den er spillerens');
  const at = (lat, lon, h) => K.taskeAv(K.lokOfCell(P(lat, lon)), h);
  const TRO = [64.9, 11.2], ROG = [58.45, 5.95], FIN = [70.98, 25.97], SEN = [69.5, 17.3];
  t.ok(at(...TRO, H(7, 15)) > 0.5 && at(...TRO, H(2, 15)) < 0.15 * at(...TRO, H(7, 15)), `Helgeland/Trøndelag: mye i august (${at(...TRO, H(7, 15)).toFixed(2)}), lite i mars (${at(...TRO, H(2, 15)).toFixed(2)})`);
  t.ok(at(...ROG, H(0, 15)) > 0.3 && at(...ROG, H(7, 15)) > 0.3, `Rogaland: hele året (januar ${at(...ROG, H(0, 15)).toFixed(2)}, august ${at(...ROG, H(7, 15)).toFixed(2)})`);
  t.ok(at(...FIN, H(7, 15)) === 0 && at(...SEN, H(7, 15)) < 0.05, `ingen i Finnmark (${at(...FIN, H(7, 15))}), nesten ingen ved Senja (${at(...SEN, H(7, 15)).toFixed(3)})`);
  // the king crab's place is its own, and the brown crab's density does not use it
  t.ok(K.kingArea(P(...FIN)) > 0.5 && K.kingArea(P(...ROG)) < 0.01, 'kongekrabben er i Finnmark, ikke i Rogaland');
  // the minimum size: 13 cm north of Rogaland, 11 cm from Rogaland to Sweden
  t.ok(K.minKgAt('taskekrabbe', P(...ROG)) < K.minKgAt('taskekrabbe', P(...TRO)) && K.letGo('taskekrabbe', 0.25, P(...TRO), H(7, 15)) && !K.letGo('taskekrabbe', 0.25, P(...ROG), H(7, 15)),
    'minstemålet: en krabbe på 0,25 kg slippes ut i Trøndelag (13 cm), men holdes i Rogaland (11 cm)');
  // the pots: a brown crab takes the room of 0.37 king crabs
  t.ok(K.TK.q > 0 && Math.abs(K.TK.room - 0.25) < 1e-9, 'TK.q og plassen i teina (en taskekrabbe tar en firedel av en kongekrabbes plass)');
  // the season (the independent control: a quarter of the neighbouring months gave Helgeland full crab in May and December)
  t.ok(at(...TRO, H(4, 15)) < 0.35 && at(...TRO, H(11, 15)) < 0.35, `Helgeland: lite i mai (${at(...TRO, H(4, 15)).toFixed(2)}) og desember (${at(...TRO, H(11, 15)).toFixed(2)})`);
}
