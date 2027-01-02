// What the hands do on their break goes by what is round their own boat (D4-1c, 02.01.2027): idleEnv (core/13-work.js) was kept for the
// minute alone, so in a company every boat had the first boat's wind, sea and cold that minute, and her house, bunks and galley. An open
// boat first, and those on a sjark off Hammerfest sat on deck in a gale they should have been inside from; the danger of falling over
// board goes by who is on deck. tests/unit/rydding.test.mjs has what each break is
export const scripts = [];
export const data = true;

export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'); S.tut = 0;
  const A = S.fleet[0], B = K.newVesselObj('sjark', K.get('HOME0'), null); if (!S.fleet.includes(B)) S.fleet.push(B);
  // the weather by the place: calm where the open boat lies, a gale and cold where the sjark is
  const calm = {x:600, y:900}, gale = {x:700, y:400}, near = p => Math.abs(p.y - gale.y) < 1;
  K.set('windAt', (H, p) => near(p) ? 19 : 3); K.set('hsWork', p => near(p) ? 4 : 0.3); K.set('coldPen', (H, hs) => hs > 1 ? 0.2 : 0);
  const put = (v, type, p) => K.withVessel(v, () => { S.boat.type = type; K.applyVessel(); Object.assign(S.boat, {pos:{x:p.x, y:p.y}, status:'idle', port:null, berth:null}); });
  put(A, 'skiff', calm); put(B, 'sjark', gale); S.t = 600000 + 12 * 60;
  const ask = () => { const o = {}; K.eachVessel(() => { const E = K.idleEnv(); o[S.cur] = [E.W, E.hs, E.cold, E.open]; }); return o; };
  const o1 = ask(); t.eq(o1[A.id], [3, 0.3, 0, true], 'den åpne båten i stilla har sitt eget vær og dekk');
  t.eq(o1[B.id], [19, 4, 0.2, false], 'sjarken i kulingen har sitt, samme minutt, også når den andre er spurt først');
  S.fleet.reverse(); S.t++; const o2 = ask(); t.eq([o2[A.id], o2[B.id]], [o1[A.id], o1[B.id]], 'og det samme når de spørres i motsatt rekkefølge'); S.fleet.reverse();
  // (kept for the minute for the boat that asks: the waves are measured once for her, not once for each hand)
  let n = 0; K.set('hsWork', p => { n++; return near(p) ? 4 : 0.3; }); S.t++; K.eachVessel(() => { K.idleEnv(); K.idleEnv(); K.idleEnv(); }); t.eq(n, 2, 'sjøen måles én gang per båt i minuttet');
  // what comes of it: who is out on deck on a break, over six hours
  const inside = v => { let i = 0, d = 0; for (let k = 0; k < 360; k++){ S.t++; K.eachVessel(() => { const L = K.workAssign().filter(p => p.st === 'pause'); if (S.cur === v.id) for (const p of L){ if (p.idle === 'inside' || p.idle === 'sleep') i++; else d++; } }); } return [i, d]; };
  const people = () => K.withVessel(B, () => { S.crew = [0, 1, 2].map(i => Object.assign(K.genCrew(), {id:'pb-' + i, age:40, vice:null, off:false, sleepW:false, fatigue:10, morale:62, traits:[]})); });
  people(); const f = inside(B), F = S.fleet.length; S.fleet = [B]; S.cur = B.id; K.bindVessel(B); people(); S.t -= 360; const alone = inside(B); S.fleet = [A, B];
  t.ok(F === 2 && f[0] > 0 && f[0] === alone[0] && f[1] === alone[1], 'mannskapet på sjarken er like mye inne i et rederi som når hun er alene', [f, alone]);
}
