// Feedback #1080 (11.12.2026): while she set a new string, the game said the boat had drifted a nautical mile from the buoy. The alarm
// (gearWatch, 16b-dyn.js; spilltest 3, U2) goes once when she comes more than a mile off her own gear lying still or adrift, not when
// she sails off. Setting is status 'fishing' too, but the engine runs her along the new string (gearOpMinute, 10-gear.js), and a
// string that leads her away from gear already in the sea passed the mile with nobody drifting. Gear work is the boat going on purpose.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, NM = K.get('NM'), hooks = K.get('hooks');
  const keep = {onGearFar:hooks.onGearFar};
  try {
    let rang = 0; hooks.onGearFar = () => { rang++; };
    S.lang = 'no'; S.tut = 0; S.me = S.cur;
    const buoy = {x:500, y:500};
    S.sets = [{id:'g1', vid:S.cur, kind:'garn', n:10, a:{...buoy}, b:{x:500, y:500.3}}];
    const said = () => S.log.filter(l => /drevet .* nm fra blåsa/.test(l.no || '')).length;

    // 1. setting a new string that runs from 0.8 nm off the nets to 1.4 nm off: the engine takes her past the mile, nobody drifted
    b.status = 'fishing'; b.pos = {x:buoy.x + 0.8 * NM, y:buoy.y}; b.gearFar = false; S.log = [];
    b.gop = {op:'set', kind:'line', n:4, done:0, prog:0, a:{...b.pos}, b:{x:buoy.x + 1.4 * NM, y:buoy.y}};
    for (let i = 0; i <= 6; i++){ b.pos = {x:buoy.x + (0.8 + 0.1 * i) * NM, y:buoy.y}; K.gearWatch(b); }
    t.eq(said(), 0, 'setter ny lenke forbi milen: loggen sier ikke at båten har drevet fra blåsa');
    t.eq(rang, 0, 'setter ny lenke forbi milen: alarmen går ikke');

    // 2. hauling a long string, the same: she is run along it
    b.gop = {op:'haul', kind:'line', n:4, done:0, prog:0}; b.gearFar = false; S.log = []; rang = 0; b.pos = {x:buoy.x + 1.2 * NM, y:buoy.y}; K.gearWatch(b);
    t.eq(said() + rang, 0, 'trekker forbi milen: ingen alarm');

    // 3. as before: lying still with no gear work, drifted past the mile, the alarm goes once
    b.gop = null; b.status = 'idle'; S.log = []; b.pos = {x:buoy.x + 0.9 * NM, y:buoy.y}; K.gearWatch(b); b.pos = {x:buoy.x + 1.1 * NM, y:buoy.y}; K.gearWatch(b); K.gearWatch(b);
    t.eq(said(), 1, 'ligger stille og driver forbi milen: loggen sier det én gang');
  } finally { hooks.onGearFar = keep.onGearFar; S.sets = []; }
}
