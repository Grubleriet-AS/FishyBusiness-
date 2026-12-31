// Driftsplan 4, D4-1b no. 1 (docs/planer/driftsplan-4.md, 31.12.2026): the crew alone aboard, all worn out, with the bleeding tub full while
// they haul. sloytrett.test.mjs sends you to the table then; with you ashore nobody went, so the haul stood for good (the hurtigsjark with
// line locked in 17 of 18 weeks on the plan). Now the least tired goes, one of them, at a worn-out hand's pace.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands, deckPending, tubCap} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  S.lang = 'no'; S.tut = 0; b.type = 'hurtigsjark'; applyVessel(); S.me = 'v9';   // (you are on another boat)
  const calls = []; K.get('hooks').onDeck = k => calls.push(k);
  const hand = fat => Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:fat, morale:62, traits:[]});
  const full = (crew, gop) => { b.status = 'fishing'; b.port = null; b.gop = gop || null; b.deckStop = true; b.deckEnd = null; b.gear = true; b.anch = false; S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; W.jigActive = false; S.crew = crew; b.fishUntil = null; calls.length = 0;
    S.hold = [{sp:'torsk', cls:K.get('SPECIES').torsk.ref, kg:tubCap() + 10, n:50, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}]; };
  const haul = () => ({op:'haul', kind:'line', lk:'hyse', n:4, done:1, prog:0.5, sub:0, sl:6, lead:0, a:{...b.pos}, b:{x:b.pos.x + 1, y:b.pos.y}, set:{kind:'line', lk:'hyse', n:4, tSet:S.t - 600, acc:{}}});
  const at = () => workAssign().map(p => p.st + ' ' + p.why + ' ' + Math.round(p.c.fatigue)).join(', ');
  for (const [fs, g] of [[[100, 100], 0], [[100, 100, 100], 0], [[99, 92, 97], 0], [[100, 100, 100], 1], [[88], 0]]){
    const what = fs.length + ' leide, ' + fs.join('/') + ' % slitne' + (g ? ', lina halvveis inne' : ''); full(fs.map(hand), g ? haul() : null); const kg0 = deckPending();
    t.ok(!workAssign().some(p => !p.c), what + ': du er ikke om bord', at());
    for (let m = 0; m < 20; m++){ S.t++; K.fish(0, 5, 0.5); K.deckMinute(); }
    t.ok(deckHands() > 0 || deckPending() < 0.5, what + ': noen står ved bordet', at());
    t.ok(deckPending() < kg0 - 1, what + ': karet tømmes (' + kg0.toFixed(0) + ' kg → ' + deckPending().toFixed(0) + ' kg på 20 minutter)', deckPending());
    t.ok(!calls.includes('go') && calls.filter(k => k === 'stop').length === 0, what + ': ikke «ferdig på dekk» og «karet er fullt» om igjen', calls.join(','));
  }
  // the least tired goes, and one alone: the others keep their break
  full([hand(99), hand(92), hand(97)]); S.t++; const A = workAssign(), at1 = A.filter(p => p.st === 'sloy' || p.st === 'is');
  t.ok(at1.length === 1 && at1[0].c.fatigue === 92 && at1[0].why === 'stop', 'den minst slitne går, og bare én', at());
  // one resting on your order is not sent, while another can go
  full([hand(90), hand(99)]); S.crew[0].ord = {k:'hvil', til:S.t + 600}; S.t++; const B = workAssign().filter(p => p.st === 'sloy' || p.st === 'is');
  t.ok(B.length === 1 && B[0].c === S.crew[1], 'den som hviler på ordre, får hvile', at());
  // not all worn out: as before, those under 85 % go and the worn out rest
  full([hand(50), hand(95)]); S.t++; const C = workAssign();
  t.ok(C.find(p => p.c === S.crew[0]).st === 'sloy' && C.find(p => p.c === S.crew[1]).st === 'pause', 'med en uthvilt om bord hviler den utslitte som før', at());
}
