// A standing plan's kept leg (core/06h-plan2-engine.js plan2LegOk): with the old Autonav she sails by it, so it has to hold at the fortnight's lowest water; with the new one each trip is
// searched for its own hour, and the leg says only that there is a way (steg 146: Hammerfest's plan was refused, tests/driftsplan2kyst.py M, 02.01.2027).
export default async function (t){
  const K = t.K, PLAN = K.get('PLAN'), names = ['isLand', 'inHarbour', 'depthF', 'tideH', 'tidePlace'], was = names.map(n => [n, K.get(n)]), on = PLAN.on, S0 = K.get('S'); K.set('S', K.newState()); const S = K.get('S'); S.boat.type = 'sjark'; K.applyVessel();
  const a = {x:100, y:100}, b = {x:102, y:100}, draft = K.get('BOAT').draft, o = {legs:{}}, key = K.get('drLK')(a, null, b, null); let bar = draft - 0.3;
  try {
    for (const [n, f] of Object.entries({isLand:() => false, inHarbour:() => false, depthF:p => p.x > 100.9 && p.x < 101.1 ? bar : 30, tideH:() => 0, tidePlace:() => ({zc:0})})) K.set(n, f);
    const ok = () => K.plan2LegOk(o, a, null, b, null); o.legs[key] = {w:[], d:2, t:0};
    PLAN.on = false; t.eq(ok(), false, 'dagens Autonav: en etappe som er for grunn ved laveste vann, avvises'); bar = draft + 0.3; t.eq(ok(), true, 'og en som holder, godtas'); bar = draft - 0.3;
    PLAN.on = true; t.eq(ok(), true, 'den nye: veien søkes for timen hun går, så etappen godtas');
    o.legs[key] = {none:true, t:0}; t.eq(ok(), false, 'men ikke når det ikke er noen vei'); delete o.legs[key]; t.eq(ok(), false, 'eller ingen er funnet ennå');
  } finally { PLAN.on = on; for (const [n, f] of was) K.set(n, f); K.set('S', S0); }
}
