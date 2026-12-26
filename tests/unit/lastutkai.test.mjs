// The page loaded again just after she cast off (tilbakemelding #520; core/16b-dyn.js dynAuto): the berth she left, DYN.dep, is only in the
// page's memory. Without it the line went straight from her, still backing off with her bow to the shore, and the model turned her round
// in a circle over the land by the quay. The game's own autopilot, line and boat model run here; the map is a made-up shore (land north
// of the quay's face, 6 m ahead of her), and the berth and the way out from it are given. «The page loaded again» is a second core that
// has nothing but the save (JSON). tests/lastut.py does the same in the built game at four real harbours.
export default function (t){
  const X0 = 300000, Z0 = 1300000, km = (x, z) => ({x:(X0 + x) / 1000, y:(Z0 + z) / 1000}), none = () => {}, PID = 'pTest';   // (metres from the berth: x east, z south)
  const LAND = -6, OUT = [[0, 12], [0, 60]];   // the shore; astern off the berth, and to the harbour point
  const page = save => { const K = save ? t.fresh() : t.K, asked = [];
    for (const [k, v] of Object.entries({dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}), isLand:p => p.y * 1000 - Z0 < LAND, coastSegHit:() => false, groundCheck:() => null, rockOnLeg:() => null, gridScale:() => 1, dynAvoid:() => null,
      dynGroundAhead:() => null, sjvAuto:() => null, dynTight:() => false, dynLineHarb:() => ({out:null}), dynLineNudge:none, dynShallowF:() => 1, depthNav:() => 200, curBoat:() => ({x:0, y:0, m:0, tx:0, ty:0}), windAt:() => 0, windDir:() => 90,
      gridGamma:() => 0, seaDirF:() => 1, seaPartsNear:() => ({w:0.05, tp:4.5, dir:135, sw:0, swTp:0, swDir:0}), berthClear:() => false, quayFace:() => ({}), 
      berthPose:(pid, type, kind) => { asked.push(pid + ' ' + kind); return pid === PID ? {...km(0, 0), hd:0, Lb:7, Bb:2.3, kind:kind || 'main'} : null; }, berthPath:(from, bp) => [km(...OUT[1]), km(...OUT[0]), {x:bp.x, y:bp.y}]})) K.set(k, v);
    if (!K.PORTS.some(q => q.id === PID)) K.PORTS.push({id:PID, name:'Prøvehavna', p:km(...OUT[1])});
    const S = save ? JSON.parse(save) : K.newState(); K.set('S', S); if (!save) S.boat.type = 'trebat'; K.applyVessel(); K.DYN.on = true; return {K, S, b:S.boat, asked}; };
  // she has just cast off, as core/05-vessels.js vesselStep leaves her; the route goes north-east, past the shore's end
  const castOff = berth => { const g = page(), {K, S, b} = g; S.t = 600; b.status = 'sailing'; b.port = null; b.berth = berth; b.pos = km(0, 0); b.heading = 0; b.v = 0; b.dyn = null; b.castT = 600; S.trail = [{...km(...OUT[1]), port:PID}];
    S.plan = {wps:[{...km(300, 160), port:null, fish:0}, {...km(900, 400), port:null, fish:0}], idx:0, speed:6, unsafe:[false, true]};
    K.DYN.line = null; K.DYN.dep = {bp:K.get('berthPose')(PID, b.type, berth), pid:PID, naust:berth === 'naust'}; return g; };
  // sails on for `secs` game seconds: her places, how much she turns, and how much of it over the land
  const sail = ({K, b}, secs) => { const r = {way:[], turn:0, land:0}; let h = b.heading;
    for (let T = 0; T < secs; T += 0.2){ K.dynAuto(K.dynState(b), 0.2); r.turn += Math.abs(K.dynAng(h, b.heading)) * 180 / Math.PI; h = b.heading; if (b.pos.y * 1000 - Z0 < LAND) r.land++; r.way.push([b.pos.x * 1000 - X0, b.pos.y * 1000 - Z0]); }
    return r; };
  const saved = g => JSON.stringify(g.S), off = (a, c) => Math.max(...a.way.map(p => Math.min(...c.way.map(q => Math.hypot(p[0] - q[0], p[1] - q[1])))));
  const line = g => g.K.DYN.line.P.map(q => [Math.round(q[0] - X0), Math.round(q[1] - Z0)]), here = b => [Math.round(b.pos.x * 1000 - X0), Math.round(b.pos.y * 1000 - Z0)];

  // loaded again 2 and 8 seconds out, from the plant's quay and from Father's naust: on along the way she was on
  for (const berth of ['main', 'naust']) for (const secs of [2, 8]){ const what = (berth === 'naust' ? 'fars naust' : 'kaia') + ', lastet på nytt etter ' + secs + ' s: ';
    const a = castOff(berth); sail(a, secs); const save = saved(a), ref = sail(a, 120), g = page(save), r = sail(g, 120);
    t.ok(ref.land === 0, what + 'uten omlasting går hun ikke over land', ref.land);
    t.ok(off(r, ref) < 1, what + 'hun følger veien hun var på (' + off(r, ref).toFixed(1) + ' m fra den på det meste)');
    t.ok(r.land === 0 && r.turn < ref.turn + 20, what + 'ikke over land, og ikke mer sving enn uten omlasting (svinger ' + Math.round(r.turn) + '°, uten omlasting ' + Math.round(ref.turn) + '°, ' + (r.land * 0.2).toFixed(0) + ' s over land)');
    t.eq(g.asked.slice(0, 1), [PID + ' ' + berth], what + 'plassen er spurt etter fra lagringen');
    t.eq(line(g).slice(0, 3), [[0, 0], ...OUT], what + 'linja begynner ved kaiplassen'); }

  // the points a minute with the model off put in round a pier go out again, with their part of unsafe
  { const a = castOff('main'); sail(a, 8); a.S.plan.wps.unshift({...km(5, 130), port:null, fish:0, obs:true}); a.S.plan.unsafe.unshift(false); const g = page(saved(a)); sail(g, 0.2);
    t.eq([g.S.plan.wps.length, g.S.plan.wps.some(w => w.obs), g.S.plan.unsafe], [2, false, [false, true]], 'omveispunktet rundt en brygge er tatt ut når veien ut er funnet igjen'); }

  // anywhere else the line is from her and the route is left as it is, as before
  const asBefore = (what, f) => { const a = castOff('main'); sail(a, 8); a.S.plan.wps.unshift({...km(5, 130), port:null, fish:0, obs:true}); a.S.plan.unsafe.unshift(false); f(a.S, a.b); const g = page(saved(a)), h = here(g.b); sail(g, 0.2);
    t.eq([line(g), g.K.DYN.line.dep, g.S.plan.wps.length, g.S.plan.unsafe], [[h, [5, 130], [300, 160], [900, 400]], null, 3, [false, false, true]], what + ': linja går rett fra henne, og ruta er urørt'); };
  asBefore('30 m fra veien ut', (S, b) => { b.pos = km(30, 40); b.dyn = null; });
  asBefore('langt ute på ruta', (S, b) => { b.pos = km(200, 130); b.dyn = null; });
  asBefore('kastet loss for 15 minutter siden', S => { S.t += 15; });
  asBefore('ingen avgang i lagringen', (S, b) => { b.castT = null; });
  asBefore('sporet begynner ikke i en havn', S => { S.trail = [{...km(0, 60), port:null}]; });

  // the piers' map not in yet: she lies still where she is, and goes on along the way out once it is in, or after twenty seconds
  for (const how of ['kommer', 'uteblir']){ const a = castOff('main'); sail(a, 8); const g = page(saved(a)), {K, b} = g, man = K.MAPD.man, byTile = K.MAPD.byTile; let inn = false; K.MAPD.man = {tile:25}; K.MAPD.byTile = {get:() => ({})}; K.set('vecTile', () => inn ? {} : null);
    const h = here(b), w = sail(g, 10); t.eq([here(b), b.v, !!K.DYN.line, w.turn], [h, 0, false, 0], 'kartet med bryggene ' + how + ': hun ligger stille så lenge');
    if (how === 'kommer') inn = true; else K.DYN.holdAt -= 21000; sail(g, 0.2); t.eq(K.DYN.line && line(g).slice(0, 3), [[0, 0], ...OUT], 'kartet med bryggene ' + how + ': så videre langs veien ut'); Object.assign(K.MAPD, {man, byTile}); }
}
