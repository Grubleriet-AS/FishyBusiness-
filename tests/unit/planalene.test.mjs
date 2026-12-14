// Driftsplan with you alone aboard, out of energy at sea (core/06h-plan2-engine.js plan2Cut; tilbakemelding #1245, 14.12.2026: a plan
// with line and jig ran for hours while the player was away, the skipper fell asleep at the helm and the sjark drifted almost ashore).
// At 15 % (DRP2.enMin) the day is cut. With crew aboard the hauls due within three hours are still done: whoever is awake takes the helm
// when you fall asleep. Alone there is nobody: 15 % is about 3.6 h, a wait of up to three hours by the gear and the haul itself ran it
// to 0 while she lay still, and asleep alone a boat that is not sailing on a route drifts (05-vessels.js, sleepAlone). So alone the
// gear stands until tomorrow and she goes straight in: on a route she sails on with the autopilot even if you fall asleep on the way.
export default function (t){
  const K = t.K, {newState, PORTS, plan2Cut, DRP2} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel();
  const M = PORTS.find(p => p.mottak), H0 = 100;
  const setUp = crew => {
    S.t = H0 * 60; S.me = S.cur; S.energy = DRP2.enMin; S.lag = null;
    S.crew = crew ? [Object.assign(K.genCrew(), {off:false, bi:false})] : [];
    b.status = 'fishing'; b.gop = null; b.fishUntil = S.t + 90; b.pos = {x:M.p.x + 4, y:M.p.y};
    // jigging now, then a wait for the line, the haul due in two hours, and home
    S.plan = {wps:[{x:M.p.x + 4, y:M.p.y, port:null, fish:1.5}, {x:M.p.x + 4.2, y:M.p.y, port:null, fish:0, leia:true}, {x:M.p.x + 4.5, y:M.p.y, port:null, fish:0, act:{op:'cycle', only:'haul', due:H0 + 2}},
      {x:M.p.x + 2, y:M.p.y, port:null, fish:0, leia:true}, {x:M.p.x, y:M.p.y, port:M.id, fish:0}], idx:0, ops:true, opsK:'fish', returning:false, unsafe:[false, false, false, false, false]};
    return {M:M.id, home:M.id, places:[], run:null};
  };
  const hauls = () => S.plan.wps.filter(w => w.act && w.act.only === 'haul').length, waits = () => S.plan.wps.filter(w => !w.port && w.fish > 0).length;

  // with a hand aboard: the haul due within three hours is done, waiting by the gear without the jig (as before)
  { const o = setUp(true); plan2Cut(o, 'energy');
    t.ok(S.plan.cut === 'energy' && hauls() === 1 && waits() === 1 && S.plan.noJig, 'med mannskap om bord: halingen om to timer gjøres likevel (' + hauls() + ' haling)');
    t.ok(b.fishUntil === S.t, 'med mannskap: juksinga stopper nå'); }

  // alone: no haul and no wait by the gear, straight in to the port the plan goes home to
  { const o = setUp(false); plan2Cut(o, 'energy');
    t.ok(S.plan.cut === 'energy' && hauls() === 0, 'alene om bord: ingen haling holdes igjen, redskapet står til i morgen (' + hauls() + ' haling)');
    t.ok(waits() === 0, 'alene om bord: ingen venting ved redskapet (' + waits() + ' ventinger)');
    const last = S.plan.wps[S.plan.wps.length - 1]; t.ok(last && last.port === M.id, 'alene om bord: ruta ender i havna');
    t.ok(b.fishUntil === S.t, 'alene: juksinga stopper nå'); }

  // the crew tired (not your energy): the haul is kept, as before
  { const o = setUp(false); plan2Cut(o, 'tired'); t.ok(hauls() === 1, 'mannskapet slitne: halingen gjøres som før'); }
}
