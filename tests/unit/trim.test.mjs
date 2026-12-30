// The boat in the sea with a load: trim, list and the crew's weight (OB15, 09.11.2026; docs/planer/om-bord.md kap. 5, S1–S3;
// core/03c-stability.js STAB_AT, stabLoad, stabOf, hullRest). The load has its place aboard, read off the models' anchors: the hold or
// the boxes on the floor, the nets, the line tubs and the pots on deck, the tubs waiting at the table, the hauler, and the people at their
// stations (90 kg each). Checked: nothing aboard in still water lies level and upright; a full hold aft trims her by the stern and one
// forward by the head; the nets on the stern press the stern down; the line in the hauler heels her towards it; a person at the rail of
// a small boat heels her a little; and the 3D hull (hullRest, hullStep) lies at the trim the core reckons.
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
// a boat model's anchors (vessel3d.js glbLoad: the GLB's scenes[0].extras.anchors), read from the exported src/data/<file>.b64
function anchorsOf(file){
  const b = Buffer.from(readFileSync(join(ROOT, 'src', 'data', file), 'utf8').trim(), 'base64'), n = b.readUInt32LE(12);
  return JSON.parse(b.subarray(20, 20 + n).toString('utf8')).scenes[0].extras.anchors;
}
export default function (t){
  const K = t.K, DEG = 180 / Math.PI;
  const KYST = ['skiff', 'trebat', 'snekke', 'plastsjark', 'sjark', 'hurtigsjark', 'sjarkny', 'breisjark', 'snurrevad11', 'kyst15', 'snurrevad15', 'kyst21'];
  const empty = {hold:0, deck:0, gear:0};
  const full = type => ({hold:K.VESSELS[type].holdCap, deck:0, gear:0});

  // ---- nothing aboard, still water: on an even keel and upright ----
  for (const type of KYST){
    const St = K.stabOf(type, empty);
    t.near((St.trim || 0) * DEG, 0, 0.05, type + ': tom båt ligger på rett kjøl (trim i grader)');
    t.near((St.list || 0) * DEG, 0, 0.05, type + ': tom båt ligger uten slagside (grader)');
  }

  // ---- the hold has its place: aft on the havsjark (the hatch abaft the wheelhouse), forward on the trebåt (the boxes in the fore part) ----
  { const St = K.stabOf('sjark', full('sjark'));
    t.ok(St.trim > 0.5 / DEG && St.trim < 6 / DEG, 'sjark med fullt rom akter: tung akter, 0,5–6° (' + (St.trim * DEG).toFixed(2) + '°)'); }
  { const St = K.stabOf('trebat', full('trebat'));
    t.ok(St.trim < -0.2 / DEG && St.trim > -6 / DEG, 'trebåt med fulle kasser forut: tung forut (' + (St.trim * DEG).toFixed(2) + '°)'); }
  // more in the hold, more trim (and the same way)
  { const a = K.stabOf('sjark', {hold:2000, deck:0, gear:0}).trim, b = K.stabOf('sjark', full('sjark')).trim;
    t.ok(a > 0 && b > a, 'sjark: mer i rommet gir mer trim akter (' + (a * DEG).toFixed(2) + '° → ' + (b * DEG).toFixed(2) + '°)'); }

  // ---- the plastsjark's hold is aft of the wheelhouse (OB7, 09.11.2026: the house forward, «stort lasterom akter»): a full hold trims her by the stern ----
  { const St = K.stabOf('plastsjark', {hold:3000, deck:0, gear:0});
    t.ok(St.trim > 0.1 / DEG, 'plastsjark med 3 t i rommet akter: hekken ned (' + (St.trim * DEG).toFixed(2) + '°)'); }

  // ---- 30 nets on the stern press the stern down (the den nye hurtigsjarken's net place is on the stern) ----
  { const St = K.stabOf('hurtigsjark', {hold:0, deck:0, gear:30 * 9, gp:{net:30 * 9}});
    t.ok(St.trim > 0.1 / DEG, 'hurtigsjark med 30 garn på hekken: hekken ned (' + (St.trim * DEG).toFixed(2) + '°)'); }

  // ---- the havsjark's nets and line tubs stand to port abreast of the hatch since steg 125d (15.11.2026: the starboard rail aft is the
  // tub's and the bench's; OB8 had them in the starboard gangway aft): 30 nets heel her to port and trim her a little by the stern ----
  { const St = K.stabOf('sjark', {hold:0, deck:0, gear:30 * 9, gp:{net:30 * 9}});
    t.ok(St.trim > 0, 'sjark med 30 garn tvers av luka: hekken litt ned (' + (St.trim * DEG).toFixed(2) + '°)');
    t.ok(St.list < 0, 'sjark med 30 garn om babord: slagside mot babord (' + (St.list * DEG).toFixed(2) + '°)'); }

  // ---- the line in the hauler heels her towards it (the hauler on the starboard rail) ----
  for (const type of ['sjark', 'plastsjark', 'kyst15']){
    const St = K.stabOf(type, {hold:0, deck:0, gear:0, pull:200, crew:['haling']});
    t.ok(St.list > 0.3 / DEG && St.list < St.deckEdge, type + ': 200 kg i haleren om styrbord gir krengning mot styrbord (' + (St.list * DEG).toFixed(2) + '°)');
  }
  // the heavier the pull, the more she heels
  { const a = K.stabOf('sjark', {hold:0, deck:0, gear:0, pull:100}).list, b = K.stabOf('sjark', {hold:0, deck:0, gear:0, pull:300}).list;
    t.ok(b > a && a > 0, 'sjark: tyngre trekk, mer krengning (' + (a * DEG).toFixed(2) + '° → ' + (b * DEG).toFixed(2) + '°)'); }

  // ---- the people weigh 90 kg each: one at the rail of the trebåt and the skiff heels her a little ----
  for (const type of ['trebat', 'skiff']){
    const St0 = K.stabOf(type, empty), St = K.stabOf(type, {hold:0, deck:0, gear:0, crew:['fiske']});
    t.ok(St.D > St0.D + 0.08, type + ': en om bord veier 90 kg (' + ((St.D - St0.D) * 1000).toFixed(0) + ' kg)');
    t.ok(St.list > 0.3 / DEG && St.list < 8 / DEG, type + ': en ved ripa om styrbord krenger henne litt (' + (St.list * DEG).toFixed(2) + '°)');
  }
  // the skiff (stiff, GM 2 m) heels less than the trebåt for the same person
  { const a = K.stabOf('skiff', {hold:0, deck:0, gear:0, crew:['fiske']}).list, b = K.stabOf('trebat', {hold:0, deck:0, gear:0, crew:['fiske']}).list;
    t.ok(a < b, 'skiffen (GM 2 m) krenger mindre enn trebåten for samme person (' + (a * DEG).toFixed(2) + '° mot ' + (b * DEG).toFixed(2) + '°)'); }

  // ---- water in the hull alone (it has no place: a level layer) sinks her without trimming her ----
  { const St = K.stabOf('sjark', {hold:1000, deck:0, gear:0, water:1000});
    t.near(St.trim * DEG, 0, 0.02, 'sjark med 1 t vann i skroget: dypere, men ingen trim'); }

  // ---- the 3D hull lies at the core's trim: hullRest at the load's centre of gravity, and hullStep keeps her there in still water ----
  for (const type of ['sjark', 'trebat', 'skiff']){
    const A = K.stabPlaces(type), H = K.hullSections(type, A.bow, A.stern), St = K.stabOf(type, full(type)), R = K.hullRest(H, St.D, K.hullRest(H, St.D).zG + St.dzG);
    t.near(R.th0 * DEG, St.trim * DEG, 0.01, type + ': skroget i 3D ligger med kjernens trim');
    const X = K.hullX(R), eta = new Float64Array(H.n); for (let i = 0; i < 120 * 10; i++) K.hullStep(H, R, X, eta, null, 1 / 120, {});
    t.near(X.th * DEG, St.trim * DEG, 0.05, type + ': og blir liggende slik i stille vann (10 s)');
    t.near(X.y, R.y0, 0.01, type + ': på samme høyde');
  }

  // ---- steg 125d (15.11.2026): the decks laid out after the work moved the table, the tub, the line tubs and the nets on the three
  // smallest too; their STAB_AT is read off the models the same way (the kontroll found them unread) ----
  for (const [vt, f] of [['snekke', 'boat-snekke26.b64'], ['plastsjark', 'boat-plast31.b64'], ['sjark', 'boat-havsjark35.b64']]){ const A = anchorsOf(f), T = K.STAB_AT[vt], xz = p => [p[0], p[2]];
    const pairs = {table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)]};
    if (A.hatch) pairs.hatch = [T.hatch, A.hatch[2]];
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, vt + ': STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); } }
  // ---- the starter boat (28.12.2026, the wooden boat built again): since OB1 (09.11.2026) her net tub and line tubs stand on the floor aft,
  // between the skipper's thwart and the engine box, but the table still had them forward by the fish, so six nets trimmed her by the head ----
  { const A = anchorsOf('boat-snekke23.b64'), T = K.STAB_AT.trebat, xz = p => [p[0], p[2]], SKF = A.skiff;
    const pairs = {dy:[T.dy, A.deck.y], hold:[T.hold, xz(A.kit.tubs[0])], net:[T.net, xz(A.kit.garn.at)], tub:[T.tub, xz(A.kit.stamps.at)], deck:[T.deck, xz(A.work.tub)], table:[T.table, xz(A.work.table)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], fish:[T.fish, xz(SKF.fisher)], rest:[T.rest, xz(SKF.seat)], stern:[T.stern, A.stern], bow:[T.bow, A.bow]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'trebat: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); }
    const St = K.stabOf('trebat', {hold:0, deck:0, gear:6 * 9, gp:{net:6 * 9}});
    t.ok(St.trim > 0, 'trebat med seks garn på dørken akter: hekken litt ned (' + (St.trim * DEG).toFixed(2) + '°)'); }
  // ---- the boats made for certain species (steg 272, 22.12.2026): their STAB_AT against the exported anchors, within 2 cm; the pot
  // catamaran carries her fish in three tubs on deck (hold: their middle), the juksebåt and the garnsjark have a hatch ----
  for (const [vt, f] of [['teinekat', 'boat-teinekat.b64'], ['juksebat', 'boat-juksebat.b64'], ['garnsjark', 'boat-garnsjark.b64']]){ const A = anchorsOf(f), T = K.STAB_AT[vt] || {}, xz = p => [p[0], p[2]], mid = L => [0, 2].map(i => L.reduce((a, q) => a + q[i], 0) / L.length);
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], stern:[T.stern, A.stern], bow:[T.bow, A.bow]};
    if (A.hatch) pairs.hatch = [T.hatch, A.hatch[2]]; else pairs.hold = [T.hold, mid(A.kit.tubs)];
    if (A.kit.pots) pairs.pots = [T.pots, mid(A.kit.pots.at)];
    for (const k in pairs){ const [a, b] = pairs[k], d = a == null ? 9 : Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, vt + ': STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); } }
  // ---- STAB_AT is read off the model (OB9, 10.11.2026, the used hurtigsjark): the bench moved aft abreast the hatch, the line tubs forward
  // under the shelter, and the game's waterline the empty boat's (WLE, 5 cm under the drawn one), so the deck stands 5 cm higher. Each
  // place the table holds for her against the exported anchors, within 2 cm ----
  { const A = anchorsOf('boat-hurtig11.b64'), T = K.STAB_AT.hurtigsjark, xz = p => [p[0], p[2]];
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, (A.hatchCover || A.hatch)[2]], stern:[T.stern, A.stern]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'hurtigsjark: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); } }
  // ---- the same for the new hurtigsjark (OB10, 10.11.2026): the game's waterline is the empty boat's (WLE, 0.665 m under the drawing's
  // largest, which carries 45 t), so the deck stands 1.6 m over the water; the bench to port abreast the hatch, the line tubs along the
  // hatch's starboard side aft, the pots in the starboard quarter and on the hatch ----
  { const A = anchorsOf('boat-hs11.b64'), T = K.STAB_AT.sjarkny, xz = p => [p[0], p[2]], P = A.kit.pots.at;
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, (A.hatchCover || A.hatch)[2]], stern:[T.stern, A.stern],
      pots:[T.pots, [P.reduce((a, q) => a + q[0], 0) / P.length, P.reduce((a, q) => a + q[2], 0) / P.length]]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'sjarkny: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); } }
  // ---- and for the breisjark (OB11, 10.11.2026): the game's waterline is the empty boat's (WLE, 6 cm under the drawing's, which carries
  // 21.8 t), so the deck stands 0.94 m over the water; the net tub and the line tubs aft of the hatch under the roof's after end (they
  // stood under the shelter to port), the pots' stack on the open aft deck (OB16's place) by the middle ----
  { const A = anchorsOf('boat-malo36.b64'), T = K.STAB_AT.breisjark, xz = p => [p[0], p[2]], P = A.kit.pots.at;
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, (A.hatchCover || A.hatch)[2]], stern:[T.stern, A.stern],
      pots:[T.pots, [P.reduce((a, q) => a + q[0], 0) / P.length, P.reduce((a, q) => a + q[2], 0) / P.length]]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'breisjark: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); } }
  // ---- and for the kyst15 (OB12, 11.11.2026; valg 19): the net tub and the line tubs stand on the working deck aft, inside the setting
  // port in the stern (they stood on the shelter deck, a storey over the hauler); fish is the middle of her four jigging places on the
  // sills. The model weighs 75.1 t at the drawn waterline, so the game's waterline is the drawing's ----
  { const A = anchorsOf('boat-kyst15.b64'), T = K.STAB_AT.kyst15, xz = p => [p[0], p[2]], J = A.jigZ;
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, (A.hatchCover || A.hatch)[2]], stern:[T.stern, A.stern],
      fish:[T.fish || [0, 0], [A.haulerFoot[0], J.reduce((a, q) => a + q[1], 0) / J.length]]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'kyst15: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); }
    // (the gear stands on the working deck, not a storey up: within 5 cm of the deck's height)
    t.ok(Math.abs(A.kit.garn.at[1] - A.deck.y) < 0.05 && Math.abs(A.kit.stamps.at[1] - A.deck.y) < 0.05, 'kyst15: garnkaret og stampene står på arbeidsdekket (' + A.kit.garn.at[1] + ' og ' + A.kit.stamps.at[1] + ' mot dekket ' + A.deck.y + ')');
    // (the setting place is the port's sill in the stern, under the shelter deck and over the working deck)
    t.ok(Array.isArray(A.kit.setter) && Math.abs(A.kit.setter[2] - A.stern) < 0.02 && A.kit.setter[1] > A.deck.y + 0.4 && A.kit.setter[1] < A.gw, 'kyst15: setteplassen er terskelen i porten i hekken (' + JSON.stringify(A.kit.setter) + ')'); }
  // ---- and for the two Danish seiners (steg 285a and 285b, 23.12.2026): net and tub are the net drum aft (she carries no nets and no line tubs), haul
  // where the bag is lifted in over the starboard side (anchors.seine.side), fish the middle of her jigging places on the port rail,
  // and the bin where the bag is emptied stands on the working deck between that place and the hatch ----
  for (const v of ['snurrevad11', 'snurrevad15']){ const A = anchorsOf('boat-' + v + '.b64'), T = K.STAB_AT[v] || {}, xz = p => [p[0], p[2]], J = A.jigZ;
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.drum)], net:[T.net, xz(A.drum)],
      haul:[T.haul, xz(A.seine.side)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, A.hatch[2]], stern:[T.stern, A.stern], bow:[T.bow, A.bow],
      fish:[(T.fish || [])[1], J.reduce((a, q) => a + q[1], 0) / J.length]};
    for (const k in pairs){ const [a, b] = pairs[k], d = a == null ? 9 : Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, v + ': STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); }
    t.ok(J.every(q => q[0] === -1) && T.fish[0] < 0.2 - A.side * 0.9 && T.fish[0] > -A.side, v + ': juksaplassene er på babord ripe, klar av bingen og sekken på styrbord');
    t.ok(A.ropes.length === 2 && A.ropes[0][0] < A.ropes[1][0] && A.ropes[0][1] === A.ropes[1][1] && A.ropes[0][2] === A.ropes[1][2] && (v === 'snurrevad11' || A.ropes[0][0] === -A.ropes[1][0]) && A.drum[1] > A.deck.y + 1.5 && A.drum[2] > A.hatch[2], v + ': to tautromler ved siden av hverandre (den store: speilvendt om midtlinja), nettrommelen akter for luka og over arbeidsdekket'); }
  // ---- and for the kyst21 (OB13, 11.11.2026; kyst21.py rebuilt after the pilot's way of working): the nets stand on the after deck
  // behind the deckhouse, inside the roller in the stern's bulwark (they stood on the hatch, and the gear went out through the house,
  // F20); the hauler, the tub and her own table along the starboard rail of the working deck, the line tubs to port of the hatch, the
  // pots' stacks forward of it; fish is the first of her eight jigging places (to port: the machines are bolted on a side in turn).
  // The model weighs 190.1 t at the drawn waterline, so the game's waterline is the drawing's ----
  { const A = anchorsOf('boat-kyst21.b64'), T = K.STAB_AT.kyst21, xz = p => [p[0], p[2]], J = A.jigZ || [[0, 0, 0, 0]], P = A.kit.pots.at;
    const pairs = {dy:[T.dy, A.deck.y], table:[T.table, xz(A.work.table)], deck:[T.deck, xz(A.work.tub)], tub:[T.tub, xz(A.kit.stamps.at)], net:[T.net, xz(A.kit.garn.at)],
      haul:[T.haul, xz(A.hauler)], helm:[T.helm, xz(A.skipperAt)], hatch:[T.hatch, (A.hatchCover || A.hatch)[2]], stern:[T.stern, A.stern], bow:[T.bow, A.bow],
      fish:[T.fish || [0, 0], [J[0][2], J[0][1]]],
      pots:[T.pots, [P.reduce((a, q) => a + q[0], 0) / P.length, P.reduce((a, q) => a + q[2], 0) / P.length]]};
    for (const k in pairs){ const [a, b] = pairs[k], d = Array.isArray(a) ? Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) : Math.abs(a - b);
      t.ok(d < 0.02, 'kyst21: STAB_AT.' + k + ' er modellens (' + JSON.stringify(a) + ' mot ' + JSON.stringify(b) + ')'); }
    // (the nets on the after deck, aft of the house and on the deck's height; the setting place the roller in the stern's bulwark, a
    // rail's height over the after deck; and the table vessel3d.js SETTERS has no place for her: the model carries it, F20)
    const door = A.doors[0].at;
    t.ok(A.kit.garn.at[2] > door[2] + 4 && A.kit.garn.at[2] < A.stern - 1 && Math.abs(A.kit.garn.at[1] - A.deck.y) < 0.35, 'kyst21: garnkaret står på akterdekket bak huset (' + JSON.stringify(A.kit.garn.at) + ')');
    t.ok(Array.isArray(A.kit.setter) && Math.abs(A.kit.setter[2] - A.stern) < 0.05 && A.kit.setter[1] > A.kit.garn.at[1] + 0.6 && A.kit.setter[1] < A.kit.garn.at[1] + 1.5 && Math.abs(A.kit.setter[0] - A.kit.garn.at[0]) < 0.05,
      'kyst21: setteplassen er rullen i hekkens skansekledning, rett akter for garnkaret (' + JSON.stringify(A.kit.setter) + ')');
    const ST = (readFileSync(join(ROOT, 'src', 'js', 'vessel3d.js'), 'utf8').match(/const SETTERS = \{[\s\S]*?\};/) || [''])[0];
    t.ok(ST.length > 100 && !/^\s*kyst21:/m.test(ST), 'kyst21: ingen plass i tabellen SETTERS i vessel3d.js (modellen har kit.setter selv)');
    // (her own gutting table is long enough for the three who gut to stand side by side, F19: kyst21.py TABLE, 2.0 m)
    // (steg 125d, Jonas 15.11.2026: nobody ices on deck on a boat with a hold; the fish go down the open part of the hatch, work.nopack)
    t.ok(A.work.own === true && A.work.nopack === true && !A.work.pack, 'kyst21: ingen iser på dekk, fisken går ned den åpne luka (work.nopack)'); }
}
