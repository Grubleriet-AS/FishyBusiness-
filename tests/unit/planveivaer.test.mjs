// The sea on the way out (tilbakemelding #1237, 13.12.2026: a kyst21 on the plan in Finnmark went from the quay to the harbour mouth and
// back, again and again, and the pots stood past their soak). The departure read the sea only at the port and where the trip works and
// ends (plan2Trip pts), while under way the coast's turn-back reads it where she is (05-vessels.js, the plan's own limit, plan2Wx). With a
// sheltered quay and ring and a rougher stretch between them she cast off, met the sea over the limit outside, went back to the quay on
// the kept legs (plan2Shelter), was armed again in the basin, and the plan sent her out once more. From port the way is read too now:
// the departure waits for the weather at the quay and says so, rather than going out to turn back.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'hsAt', 'plan2CrewWhy', 'plan2JobsHold', 'plan2RulesWhy']) keep[n] = K.get(n);
  const hadFmt = 'fmt' in globalThis; if (!hadFmt) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the page's number format is in ui/)
  try {
    S.lang = 'no'; S.me = S.cur; b.type = 'sjark'; K.applyVessel(); S.plan = null; S.tut = 0;
    const home = K.portById('husoy'), hp = home.p;
    // the ring 6 km east of the quay; the way out bends north round a point, and the rough water is half way along the long leg, at no
    // point of the route (the turn-back reads her position every minute, so a stretch between two points of the route counts as much)
    const A = {x:hp.x + 0.5, y:hp.y - 2}, B = {x:hp.x + 5.5, y:hp.y - 2}, rough = {x:(A.x + B.x) / 2, y:A.y};
    const o = K.plan2New({v:K.get('DRV3'), home:'husoy', rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:hp.x + 6, y:hp.y}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}});
    S.ops = o; o.on = true;
    K.set('drLeg', (oo, a, ap, p, pp) => ap ? {w:[[A.x, A.y], [B.x, B.y]], h:0.6, d:7} : pp ? {w:[[B.x, B.y], [A.x, A.y]], h:0.6, d:7} : {w:[], h:0.1, d:1});
    K.set('hsAt', (p, H) => K.dist(p, rough) < 0.6 ? 3.4 : 0.8);
    b.status = 'port'; b.port = 'husoy'; b.pos = {x:hp.x, y:hp.y};
    const D = {steps:[{k:'avgang'}, {k:'juks', pid:'a', h:2}, {k:'hjem'}], auto:false, t0:S.t / 60, home:S.t / 60 + 4};
    o.run = {day:D, i:0, trip:null, wait:null, t0:S.t / 60};
    const T = K.plan2Trip(o, D, 1), H = S.t / 60;
    t.ok(T && T.wps && T.wps.some(w => w.leia), '(turen fra kaia går på leia, ' + (T && T.wps.length) + ' punkter)');
    const wx = K.plan2WxAhead(o, H, 1, T.pts);
    t.ok(!wx.ok && wx.h > 3, 'fra kaia: sjøen leses langs veien ut også, ikke bare ved kaia og der turen jukser (' + JSON.stringify({ok:wx.ok, h:wx.h, n:T.pts.length}) + ')');
    // the engine: she waits for the weather at the quay and says why, rather than casting off to turn back at the harbour mouth
    let dep = 0; K.set('depart', () => { dep++; b.status = 'sailing'; b.port = null; return true; });
    K.set('plan2CrewWhy', () => null); K.set('plan2JobsHold', () => false); K.set('plan2RulesWhy', () => null);
    o.rig = K.rigOf(); K.plan2Go(o, H, 1);
    t.ok(dep === 0 && !S.plan && o.run.wait && o.run.wait.k === 'wx' && /sjøen blir 3,4 m/.test(o.run.wait.no), 'planen venter på været ved kaia og sier hvorfor, i stedet for å gå ut og snu ved havneutløpet', {dep, wait:o.run.wait});
    // calm along the way: she goes as before
    K.set('hsAt', () => 0.8); dep = 0; o.run = {day:D, i:0, trip:null, wait:null, t0:H}; S.plan = null; b.status = 'port'; b.port = 'husoy'; b.pos = {x:hp.x, y:hp.y};
    K.plan2Go(o, H, 1);
    t.ok(dep === 1 && S.plan && S.plan.ops, 'rolig langs veien: hun går ut som før', {dep});
    // out at sea the way from where she lies is not read (17.11.2026, vaerhjem.test.mjs: a ring in shelter lets her go in to it)
    K.set('hsAt', (p, H2) => K.dist(p, rough) < 0.6 ? 3.4 : 0.8); S.plan = null; b.status = 'idle'; b.port = null; b.pos = {x:rough.x, y:rough.y}; o.seaFrom = null;
    const T3 = K.plan2Trip(o, {steps:[{k:'juks', pid:'a', h:2}, {k:'hjem'}], auto:false}, 0);
    t.ok(T3 && !T3.pts.some(p => K.dist(p, rough) < 0.6), 'ute på sjøen: været leses der turen jukser og ender, ikke der hun ligger, som før', T3 && T3.pts);
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; if (!hadFmt) delete globalThis.fmt; }
}
