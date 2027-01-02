// ===== the tackle shops and the yards along the coast: the other two places of trade (07.10.2026) =====
// Jonas 07.10.2026: «Utstyrsbutikken, fiskemottaket og verftet blir egne steder med egen kai», each with its own quay, and the shop and
// the yard «spres utover hele landet på strategiske områder», real where there is data and made up where the plants are far from one
// (docs/handelssteder.md). The places are src/data/steder.json (tools/steder/steder.py): [x, y, the normal's angle, length, depth, kind
// (0 shop, 1 yard), postal town] on a quay face of the vector packs, set down as the coast's plants are (06b-coastports.js): a quay in
// COASTQ, a harbour unit in UNITS (the looks 's' shop and 'y' yard, harbour-unit-s/y; the plant's look until they are drawn) and a harbour
// in PORTS. They carry no firm's name: a place is its town. What each place offers is portServices below.
// Two kinds of yard (steg 326, 29.12.2026; Jonas: «alle opp til 21m. Da må det gjøres mer intuitivt hva som er småbåtverft og hva som er storbåterft for
// spillerne»): the small yard takes boats of up to YARD_SMALL m, the big one every boat. The real quay says which a place is: YARD_QUAY m of it or
// more is a big yard, and YARD_UP are the five with a shorter quay made big all the same, so an ocean vessel never has more than 90 km from a plant
// that takes her to a big yard she gets in to, and Svalbard has one (tests/unit/verft.test.mjs). Finnsnes, set by hand, goes by its quay as before (placeWhy).
const YARD_SMALL = 21, YARD_QUAY = 45;
const YARD_UP = new Set(['sv1307392_207983', 'sv1147500_174505', 'sv976778_272362', 'sv234348_1140404', 'sv762463_-634964']);
const yardSmall = (pt, type) => !!pt && pt.stor === false && (VESSELS[type] || {len:0}).len > YARD_SMALL;   // (a small yard, and a boat too long for it)
// (STEDER_D, the places' data, is read in 06b-coastports.js, so the ocean fleet's plants can keep their distance to them)
onCoast(() => {
  if (!STEDER_D || !STEDER_D.r) return;
  // Senja's own plants (01-world.js UNITS and PORTS, set by hand there) moved to a real quay with water enough (step 289, tools/steder/
  // kaiflytt.py): {id: [x, y, the normal's angle, length, depth]}, set down as the coast's plants are (06b-coastports.js)
  for (const [id, [x, y, a, len]] of Object.entries(STEDER_D.senja || {})){
    const U = UNITS[id], pt = PORTS.find(q => q.id === id); if (!U || !pt) continue;
    const nx = Math.cos(a), nz = Math.sin(a), cx = x * 1000, cz = y * 1000, hl = Math.max(8, len / 2), g = ugeo(U);
    COASTQ[id] = {main:{a:[cx + nz * hl, cz - nx * hl], b:[cx - nz * hl, cz + nx * hl], n:[nx, nz]}};
    U.o = [cx, cz]; U.u = [nz, -nx]; U.n = [nx, nz]; U.f = [g.E, -g.B, g.E, -g.B - 4, -g.E, -g.B - 4, -g.E, -g.B];
    pt.xy = [x, y]; pt.shore = [x, y]; pt.coast = {x:(cx - nx * 30) / 1000, y:(cz - nz * 30) / 1000}; pt.p = {x:Math.round(cx + nx * 15) / 1000, y:Math.round(cz + nz * 15) / 1000};
  }
  const used = {}, nearTown = (x, y) => { let best = null, bd = Infinity; for (const q of PORTS) if (q.mottak && !q.sted && q.xy){ const d = Math.hypot(q.xy[0] - x, q.xy[1] - y); if (d < bd){ bd = d; best = q; } } return best ? best.name : ''; };
  for (const r of STEDER_D.r){
    const [x, y, a, len, depth, kind, town] = r;
    // (a place moved to another face keeps the id it had, which saves hold as the boat's port, home and waypoints: steder.json's «was»,
    // tools/steder/lukkflytt.py, 13.11.2026)
    const key = (kind ? 'sv' : 'sb') + Math.round(x * 1000) + '_' + Math.round(y * 1000), id = (STEDER_D.was && STEDER_D.was[key]) || key, stor = !!kind && (len >= YARD_QUAY || YARD_UP.has(id));
    const k = !kind ? 'utstyrsbutikk' : stor ? 'storbåtverft' : 'småbåtverft';
    // a place with no postal town in Kartverket's register (one yard on the Varanger peninsula, 12.11.2026: «Verft verft», against
    // «navn etter stedet»): the town of the nearest plant, whose names come from the same register (06b-coastports.js, before this)
    let name = (town || nearTown(x, y) || (kind ? 'Verft' : 'Butikk')) + ' ' + k;
    // a second one of the same kind in one town: by the side of the first it lies on (the grid's x east, y south)
    if (used[name]){ const f = used[name], dx = x - f[0], dy = y - f[1]; name += Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? ' øst' : ' vest') : (dy > 0 ? ' sør' : ' nord'); for (let n = 2; used[name]; n++) name = name.replace(/ \d+$/, '') + ' ' + n; }
    used[name] = [x, y];
    const nx = Math.cos(a), nz = Math.sin(a), cx = x * 1000, cz = y * 1000, hl = Math.max(8, len / 2), ux = -nz, uz = nx;
    COASTQ[id] = {main:{a:[cx - ux * hl, cz - uz * hl], b:[cx + ux * hl, cz + uz * hl], n:[nx, nz]}};
    // a big yard's unit is the big one (UNIT_Y, 01-world.js): the biggest vessels lie on its lift; a small yard's is UNIT_V
    const g = stor ? UNIT_Y : kind ? UNIT_V : UNIT, U = {id, o:[cx, cz], u:[nz, -nx], n:[nx, nz], f:[g.E, -g.B, g.E, -g.B - 4, -g.E, -g.B - 4, -g.E, -g.B], v:kind ? 'y' : 's', coastal:true, sted:true};
    if (stor) U.y = true; else if (kind) U.vs = 1; else U.sb = 1;
    UNITS[id] = U; UNITA.push(U);
    PORTS.push({id, name, xy:[x, y], shore:[x, y], pier:true, fuel:!!kind, ice:false, mottak:false, pf:1, coast:{x:(cx - nx * 30) / 1000, y:(cz - nz * 30) / 1000},
      p:{x:Math.round(cx + nx * 15) / 1000, y:Math.round(cz + nz * 15) / 1000}, i:PORTS.length, coastal:true, sted:kind ? 'verft' : 'butikk', ...(kind ? {stor} : null)});
  }
  // the looks along the coast. The small yards' two: v the old boatbuilder's with a slipway, w the newer one with a boat hoist. The shops' three
  // (tools/harbour/butikker.py): t the old trading place, u the red sea house, s the hall of today. By the id, and never the same as the nearest
  // one's of its kind within 60 km that has its look already; c the walls' colour
  for (const [k, L] of [['vs', ['v', 'w']], ['sb', ['t', 'u', 's']]]){
    const V = [];
    for (const p of PORTS){ const U = UNITS[p.id]; if (!U || !U[k]) continue; let h = 7; for (const ch of p.id) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
      U.v = L[Math.floor(h % 7 / 7 * L.length)]; U.c = (h >>> 3) % 4; let n = null, bd = 60; for (const q of V){ const d = dist(p.p, q.p); if (d < bd){ bd = d; n = q; } }
      if (n && UNITS[n.id].v === U.v) U.v = L[(L.indexOf(U.v) + 1) % L.length]; if (n && UNITS[n.id].c === U.c) U.c = (U.c + 1) % 4; V.push(p); }
  }
});
// What a place offers, as {mottak, butikk, verft, bunker}: the plant takes the catch and sells ice, bait and fuel; the tackle shop sells
// gear and electronics; the yard sells and mends boats and sells fuel; Finnsnes has the shop and the boat hall in one. Father's naust
// (berth 'naust') and the rorbuer sell nothing, they are homes (Jonas 07.10.2026).
function portServices(pt, berth){
  if (!pt || pt.rorbu || berth === 'naust') return {};
  // (an ocean fleet's plant is a plant only for an ocean vessel: havOnly, 06b-coastports.js, havsteget H0)
  const s = pt.sted || '', v = {mottak:!!pt.mottak || (!!pt.havOnly && (VESSELS[S && S.boat && S.boat.type] || {}).cls === 'hav'), butikk:/butikk/.test(s), verft:/verft/.test(s)};
  v.bunker = !!pt.fuel && (v.mottak || v.verft);
  return v;
}
// the places of a kind nearest p (km), nearest first: [{pt, d}]; kind is 'mottak', 'butikk' or 'verft'
function placesNear(p, kind, n = 3){
  const out = [], b = SJO.on && S && S.boat, b0 = S && S.boat;   // (by the chart's own depths: not one she cannot lie at, innWhy, but the one she lies at)
  for (const pt of PORTS){ if (!portServices(pt)[kind] || (b && b.port !== pt.id && innWhy(pt, b.type)) || (b0 && b0.port !== pt.id && yardSmall(pt, b0.type))) continue; out.push({pt, d:dist(pt.p, p)}); }
  return out.sort((a, b) => a.d - b.d).slice(0, n);
}
// what a yard says of itself where it is shown, in both languages, or null where the place is none: how long a boat it takes, or every one
function yardLine(pt){
  if (!pt || pt.stor === undefined) return null; const L = Object.keys(VESSELS).filter(k => !placeWhy(pt, k)).map(k => VESSELS[k].len), m = pt.stor ? Math.ceil(Math.max(0, ...L)) : YARD_SMALL;
  return m >= Math.max(...Object.values(VESSELS).map(V => V.len)) ? ['Tar alle båter', 'Takes every boat'] : ['Tar båter opp til ' + m + ' m', 'Takes boats up to ' + m + ' m'];
}
// A place that takes no boat of this type: a small yard too short for her, or, with the chart's own depths on, one where it is too shallow or narrow for her (innWhy). A boat
// that lay there when they came on had no way out again (steg 146: every sixteenth quay with a player's boat at it), so she is put where she fits, as at a small yard (steg 326)
// (a rorbu by its own rule, siteFits: a route, an operations plan or a boat bought there went to one she does not get in to, steg 146)
const placeShut = (pt, type) => !!pt && (pt.rorbu ? SJO.on && !siteFits(type, pt.id) : yardSmall(pt, type) || SJO.on && !!innWhy(pt, type));
const naustAt = (type, pid) => !!(S && S.naust && S.naust.port === pid) && siteFits(type, pid) && !!quayFace(pid, 'naust');   // (Father's naust by it: a quay of its own)
// the harbour a boat of a type is set down at when she comes to pid (bought, delivered, towed): pid itself, but from a place that does not take her the
// nearest that does: a yard for a yard, a plant for a plant (the catch aboard), else any. yardMove: the boat bound now moved there when she lies at such a place; the place, or null
function yardFor(type, pid, berth){ const pt = portById(pid); if (!placeShut(pt, type) || berth === 'naust' && naustAt(type, pid)) return pid; const k = portKind(pt); let y = k === 'verft' ? nearestYard(pt.p, type) : null;
  if (k !== 'verft'){ let bd = 1e9; for (const q of PORTS){ if (q === pt || k === 'mottak' && !q.mottak || placeWhy(q, type)) continue; const d = dist(pt.p, q.p); if (d < bd){ bd = d; y = q; } } }
  return y ? y.id : pid; }
function yardMove(){
  const b = S.boat; if (b.status !== 'port' || b.land && SJO.on || !b.port) return null; const id = yardFor(b.type, b.port, berthKind(b)); if (id === b.port) return null; const q = portById(id);
  b.port = id; b.berth = 'main'; b.pos = {x:q.p.x, y:q.p.y}; b.dyn = null; b.shift = b.fueling = null; S.trail = [{x:q.p.x, y:q.p.y, port:id}]; return q;
}
// The boat bound now where the chart's own depths shut a place she has to do with: she is moved from it, a route that goes there goes to the nearest that takes her (alt: with a way
// of her own or not at all, 17d-styr.js styrAlt), and so does her standing plan, which makes itself again (plan2Made), each told in the log. At the start of the game
// (ui/11-boot.js), and every hour for one that was landing or casting off then
function shallowOut(){
  if (!SJO.on) return null; const b = S.boat, ty = b.type, nm = S.boatName || '', to = (pid, berth) => { const id = pid ? yardFor(ty, pid, berth) : pid; return id === pid ? null : portById(id); };
  const say = (pid, no, en) => { const pt = portById(pid), w = placeWhy(pt, ty) || ['', '']; const at = pt.rorbu ? '' : pt.name + ': '; log(at + w[0] + ' ' + no, at + w[1] + ' ' + en); };
  const from = b.port, q = yardMove(); if (q){ if (b.landWait) b.landWait = q.mottak ? q.id : null; say(from, '«' + nm + '» er flyttet til ' + q.name + '.', '«' + nm + '» was moved to ' + q.name + '.'); }
  const turn = (e, told) => { const z = e && e.port && to(e.port, e.berth), was = e && e.port; if (!z) return false; e.port = z.id; e.x = z.p.x; e.y = z.p.y; delete e.berth; if (told) say(was, 'Ruta går til ' + z.name + ' i stedet.', 'The route goes to ' + z.name + ' instead.'); return true; };
  for (const e of S.draft || []) turn(e, false);
  const pl = S.plan, n = pl && !pl.halt ? pl.wps.filter((e, i) => i >= pl.idx && turn(e, true)).length : 0; if (n){ if (pl.b2) styrBare(pl); pl.alt = true; }
  // (what you have promised to bring or fetch there, with the boat you are aboard: Kystposten's missions and the customers' orders)
  if (meAboard()){ for (const m of S.turer && S.turer.act || []) for (const k of ['from', 'to']){ const was = m[k] && portById(m[k]), z = was && !(k === 'from' && m.stage !== 'pick') && to(was.id); if (!z) continue;
      say(was.id, k === 'to' ? 'Oppdraget går til ' + z.name + ' i stedet.' : 'Lasta til oppdraget hentes i ' + z.name + ' i stedet.', k === 'to' ? 'The mission goes to ' + z.name + ' instead.' : 'The freight for the mission is fetched at ' + z.name + ' instead.');
      m[k] = z.id; if (k === 'to' && m.p && dist(m.p, was.p) < 0.01) m.p = z.p; if (k === 'from' && b.status === 'port' && b.port === z.id) turLoad(m); }
    for (const r of S.orders ? S.orders.offers.concat(S.orders.active) : []){ const z = to(r.port); if (z) r.port = z.id; } }
  const o = S.ops; if (o){ const h = to(o.home, naustAt(ty, o.home) ? 'naust' : 'main'), M = to(o.M), l = o.land && to(o.land.port);
    if (h){ say(o.home, 'Driftsplanen har ' + h.name + ' som hjem i stedet.', 'The operations plan has ' + h.name + ' as home instead.'); o.home = h.id; }
    if (M){ say(o.M, 'Driftsplanen leverer på ' + M.name + ' i stedet.', 'The operations plan lands at ' + M.name + ' instead.'); o.M = M.id; }
    if (l) o.land.port = l.id; if ((h || M || l) && o.made) o.made.key = null; }
  return q;
}
