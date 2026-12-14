// Tilbakemelding #1248: the line haul stopped for good when the bleeding tub was full. On the snekke with you and one hand, both worn
// out, the boat stopped to gut (b.deckStop), but nobody went to the table or the ice: the tired took their break (restScore over the
// deck's want), so no hands were on deck, fish() let the stop go («Ferdig på dekk») and the tub, still full, stopped it again the same
// minute. The haul never came on, and nothing was gutted. Now the stop is all hands on deck: while she is stopped to gut and nobody
// works the deck, the least tired of those on a break takes it (not one resting on your order).
// Seen red 14.12.2026 against the working branch before the fix: nobody on deck, 160 kg left in the tub after 60 minutes, and the stop
// let go and taken again every minute.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  K.ensureFleet(); K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const G = K.get('globalThis'); if (typeof G.fmt !== 'function') G.fmt = (x, n) => Number(x).toFixed(n);
  let hauled = 0; const keep = K.get('gearOpMinute'); K.set('gearOpMinute', () => { hauled++; });   // (the haul itself is tried elsewhere: here, only whether it goes on)
  const hand = (f, id) => Object.assign(K.genCrew(), {id, bi:false, off:false, sleepW:false, fatigue:f, morale:62, traits:[], known:[true, true], st:'haling', hab:{}, hiredT:0});
  // the snekke hauling line, the tub full of round cod, ice aboard; you with the given energy, one hand with the given fatigue
  const sea = (energy, fat, ord) => { S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = 'snekke'; K.applyVessel(); S.crew = fat == null ? [] : [hand(fat, 'k1')];
    if (ord) S.crew[0].ord = {k:'hvil', til:null};
    b.status = 'fishing'; b.port = null; b.anch = false; b.gutAboard = undefined; S.plan = null; S.ops = null; S.jobs = []; S.meal = null; S.rest = null; S.sleep = null;
    S.t = 30 * 1440 + 12 * 60; S.energy = energy; b.ice = 200; b.fishUntil = null; b.deckEnd = null;
    b.gop = {op:'haul', kind:'line', n:10, done:3, prog:0.2, a:{x:0, y:0}, b:{x:1, y:0}, lead:0};
    S.hold = [{sp:'torsk', cls:1, kg:160, n:45, bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}]; b.deckStop = false; hauled = 0; S.log = []; };
  // n minutes as vesselStep runs them: who works, the deck work, then the fishing minute
  const run = n => { let flips = 0, onDeck = 0; for (let m = 0; m < n; m++){ K.workMinute(); K.deckMinute(); if (K.deckHands() > 0) onDeck++; K.fish(S.t / 60, {}, 0.3); S.t++; }
    flips = S.log.filter(l => /Ferdig på dekk/.test(l.no)).length; return {flips, onDeck, pend:K.deckPending()}; };
  try {
    // #1248: you and the hand both worn out
    sea(10, 92); const r = run(120);
    t.ok(r.onDeck > 0, '#1248: begge slitne, karet fullt: noen sløyer og iser likevel', r);
    t.ok(r.pend < 0.5 && !b.deckStop, 'karet er tatt unna og fisket går videre', [r, b.deckStop]);
    t.ok(hauled > 0, 'trekket går videre etterpå', hauled);
    t.ok(r.flips <= 1, 'stoppen slippes ikke og tas igjen hvert minutt', r);
    // alone and worn out
    sea(5, null); const a = run(150);
    t.ok(a.pend < 0.5 && hauled > 0, 'alene og utslitt: du sløyer selv, og trekket går videre', [a, hauled]);
    // the hand rested: he works the deck and you rest (the least tired one takes it)
    sea(10, 30); K.workMinute(); b.deckStop = true; { const A = K.workAssign(), me = A.find(p => !p.c), c = A.find(p => p.c);
      t.ok(c.st === 'sloy' || c.st === 'is', 'den uthvilte tar dekket', A.map(p => p.st)); t.eq(me.st, 'pause', 'du hviler', A.map(p => p.st)); }
    // a rest on your order is kept: you, tired, take the deck
    sea(10, 92, true); b.deckStop = true; { const A = K.workAssign(), me = A.find(p => !p.c), c = A.find(p => p.c);
      t.ok(me.st === 'sloy' || me.st === 'is', 'han hviler på ordre: du tar dekket', A.map(p => p.st + '/' + p.why)); t.eq(c.st, 'pause', 'ordren står', A.map(p => p.st + '/' + p.why)); }
    // not stopped to gut: the tired may rest as before
    sea(10, 92); { const A = K.workAssign(); t.ok(A.every(p => p.st !== 'sloy' && p.st !== 'is'), 'uten stopp: de slitne hviler som før', A.map(p => p.st + '/' + p.why)); }
  } finally { K.set('gearOpMinute', keep); b.gop = null; S.hold = []; b.deckStop = false; }
}
