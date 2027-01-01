// ===== THE COAST'S DATA (VK2, steg 341, 29.12.2026, docs/planer/verden.md) =====
// Everything the game knows about one coast from a file, gathered in one pack, so another coast is another pack and not another game.
// COAST_PACK is the coast's own (Norway's: the only place in the core that says which), FRAME_PACK what is the same whatever coast is
// played (the sea ice, the ocean fleet's grounds). A name that is null is something the coast has none of; a name left out stops the start.
// A file that reads the pack, or works a table out of it, does so in onCoast: the blocks run once, in the files' order, when the pack is
// in (coastStart, called last in the core, 18-fakta.js). Until then the tables are null, so nothing at the top level of a core file may
// read them outside onCoast. tests/unit/kystpakka.test.mjs holds all of this.
// The files marked text are strings, parsed the first time they are asked for (feltData, fkBuild, flaateData, havData, trwTab).
const FRAME_PACK = {
  is:/*@include(data/is.json)*/null,
  havflaate:/*@text(data/havflaate.json)*/null
};
const COAST_PACK = {id:'norge',
  piers:/*@include(data/piers.json)*/null,
  seamarks:/*@include(data/seamarks.json)*/null,
  flyte:/*@include(data/flyte.json)*/null,
  vind:/*@include(data/vind.json)*/null,
  marina:/*@include(data/marina.json)*/null,
  felt:/*@text(data/felt.json)*/null,
  climate:/*@include(data/climate.json)*/null,
  tide:/*@include(data/tide.json)*/null,
  rules:/*@include(data/rules.json)*/null,
  fiske:/*@text(data/fiske.json)*/null,
  fiskeArter:/*@text(data/fiske-arter.json)*/null,
  flaate:/*@text(data/flaate.json)*/null,
  ferje:/*@include(data/ferje.json)*/null,
  fart:/*@include(data/fart.json)*/null,
  mottak:/*@include(data/mottak.json)*/null,
  regmerke:/*@include(data/regmerke.json)*/null,
  steder:/*@include(data/steder.json)*/null,
  innseiling:/*@include(data/innseiling.json)*/null,
  strom:/*@include(data/strom.json)*/null,
  siteout:/*@include(data/siteout.json)*/null,
  rorbuer:/*@include(data/rorbuer.json)*/null,
  fyr:/*@include(data/fyr.json)*/null,
  tral:/*@text(data/tral.json)*/null,
  leinett:/*@include(data/leinett.json)*/null,
  fuglefjell:/*@include(data/fuglefjell.json)*/null
};
const COAST_KEYS = Object.keys(COAST_PACK), FRAME_KEYS = Object.keys(FRAME_PACK);
const COAST_IN = {id:'', d:null, q:[]};   // the coast that is in, its data with the frame's, and the blocks that wait for it
function onCoast(f){ if (COAST_IN.d) f(COAST_IN.d); else COAST_IN.q.push(f); }
function coastStart(coast, frame){
  if (COAST_IN.d) throw new Error('coastStart: ' + COAST_IN.id + ' is in already');
  for (const [o, keys] of [[coast, COAST_KEYS], [frame, FRAME_KEYS]]) for (const k of keys) if (!o || o[k] === undefined) throw new Error('coastStart: the pack has no ' + k);
  COAST_IN.id = coast.id; COAST_IN.d = {...frame, ...coast};
  for (const f of COAST_IN.q.splice(0)) f(COAST_IN.d);
}

const WCLOCK = {off:0, on:typeof location === 'undefined' ? false : !/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) || /(^#|[#,])world\b/.test(location.hash)};
// The calendar (16.11.2026, docs/planer/kalender-2026.md; Jonas: «jeg vil at spillet starter fra 1.januar fra nå», so new players
// come in at the start of 2026 and play the year with its real quotas and rules, «slik at de ikke kommer rett inn i 2027»). The
// game's minutes are untouched: only the date a minute is called moves. On the shared clock game minute 0 is 21 April 2025 06:00
// (EPOCH_WORLD), which makes it 1 January 2026 06:00 at 17.11.2026 03:00 UTC in real time (255 game days after WORLD_T0); before, it
// was 1 March 2027 06:00, and that is still the calendar of a local build and of the tests (EPOCH_LOCAL), which keep their own clock
// from 0. The hour of the day is the same in both (06:00 at minute 0), so day and night did not move. The years a save has stored
// follow once (calMigrate below), and the server's year the same way (the migration 20261117000000_kalender_2026.sql).
const EPOCH_LOCAL = Date.UTC(2027, 2, 1, 6, 0, 0), EPOCH_WORLD = Date.UTC(2025, 3, 21, 6, 0, 0), CAL_YEARS = -2;   // (every year stored before the move: 2027 is 2025)
const calEpoch = world => world ? EPOCH_WORLD : EPOCH_LOCAL;
const EPOCH = calEpoch(WCLOCK.on);
// The years a save has stored, moved with the calendar, once (o.cal says it is done; a new game is born with it, newState). Every
// year from before the move goes back by two: all that was played until then lay in 2027, which is 2025 now, the year that ended when
// the calendar reached 1 January 2026. So the year closes as at any new year when the save is next played: the quota year is new, the
// tax year 2025 is closed and settled on its days in 2026, the books keep 2025 as the year before. What is in minutes and hours (the
// gear's soak, the yard's jobs, the crew's agreements, the loan) is not touched. The fields: the quota year and the open group's
// catch, the books, the tax year and the years closed, the right's years (since, the structure quotas, the cooperation, the snow
// crab's flex, the last landing, the free right), the rights not on a boat and the goods waiting for one, the open group's years,
// the festival's best cod, and what is marked as seen or won «for the year» (the seasons, the event badges, the first skrei).
const CAL_NOW = 2026;
function calMigrate(o){
  if (!o || typeof o !== 'object') return o;
  // (moved already, unless a page from before the move has played it since and written its years again: the tax year is then ahead
  // of the date of the save's own minute on the new calendar, which the game itself never writes; the kontroll 17.11.2026)
  if (o.cal === CAL_NOW && !(o.tx && typeof o.tx.y === 'number' && typeof o.t === 'number' && o.tx.y > new Date(EPOCH_WORLD + o.t * 60000).getUTCFullYear())) return o;
  const yr = v => typeof v === 'number' && v >= 2026 && v < 2200 ? v + CAL_YEARS : v, seen = new Set();
  const once = x => !!x && typeof x === 'object' && !seen.has(x) && !!seen.add(x);
  const fy = (x, k) => { if (x && x[k] != null) x[k] = yr(x[k]); };
  const rekey = (m, re) => { if (!once(m)) return; const ks = Object.keys(m), out = {};
    for (const k of ks){ const q = re.exec(k), y = q ? +q[1] : NaN, k2 = q && yr(y) !== y ? k.slice(0, q.index) + k.slice(q.index).replace(q[1], String(yr(y))) : k; out[k2] = m[k]; delete m[k]; }
    Object.assign(m, out); };
  const st = a => { for (const s of Array.isArray(a) ? a : []) if (once(s)){ fy(s, 'from'); fy(s, 'until'); } };
  const lic = l => { if (!once(l)) return; fy(l, 'since'); fy(l, 'landY'); st(l.st); for (const k of ['coop', 'flex', 'fu']) if (once(l[k])) fy(l[k], 'y'); };
  const good = it => { if (!once(it)) return; fy(it, 'y'); fy(it, 'landY'); fy(it, 'since'); fy(it, 'from'); fy(it, 'until'); st(it.st); lic(it.lic); if (once(it.quota)) fy(it.quota, 'y'); };
  for (const v of [o].concat(Array.isArray(o.fleet) ? o.fleet : [])){ if (!v) continue; lic(v.lic); if (once(v.quota)) fy(v.quota, 'y'); }
  if (once(o.openUsed)) fy(o.openUsed, 'y');
  if (o.stats) rekey(o.stats.y, /^(\d{4})$/);
  if (once(o.tx)) fy(o.tx, 'y');
  rekey(o.txY, /^(\d{4})$/);
  if (once(o.taxLast)) fy(o.taxLast, 'y');
  for (const f of Array.isArray(o.licFree) ? o.licFree : []) if (once(f)){ fy(f, 'y'); fy(f, 'landY'); st(f.st); }   // (its until and H0 are game hours)
  { const W = o.mkt && o.mkt.km && o.mkt.km.wait; if (W && typeof W === 'object') for (const k in W) if (W[k]) good(W[k].item); }
  rekey(o.qy, /^(\d{4})$/);
  if (once(o.fest)) fy(o.fest, 'y');
  rekey(o.seasonSeen, /(\d{4})[xa]?$/);
  for (const e of Array.isArray(o.evPending) ? o.evPending : []) if (once(e)) fy(e, 'y');
  // an event the player took part in that was still running at the move (the crab harvest, to 30 November) ended with its year: it is
  // closed now, with its prizes and badge, as the game closes one that has run out (core/09c-seasons.js seasonDay). Its closing days
  // on the new calendar (in December 2025) are never played, so nothing else would close it (the kontroll 17.11.2026)
  if (o.seasonSeen && typeof o.seasonSeen === 'object') for (const k of Object.keys(o.seasonSeen)){ const q = /^ev(.+?)(\d{4})$/.exec(k);
    if (q && +q[2] === 2027 + CAL_YEARS && !o.seasonSeen[k + 'x']){ o.seasonSeen[k + 'x'] = 1; o.evPending = (Array.isArray(o.evPending) ? o.evPending : []).concat([{id:q[1], y:+q[2]}]); } }
  if (o.ach) rekey(o.ach.ev, /(\d{4})$/);
  if (o.press) rekey(o.press.told, /^s(\d{4})$/);
  if (once(o.bkq)) fy(o.bkq, 'y');
  if (typeof o.qyY === 'number') o.qyY = yr(o.qyY);
  o.cal = CAL_NOW; o.calTell = true;
  return o;
}
// the wall clock as the 3D frame being drawn sees it (tilbakemelding #106, 01.11.2026: «litt hakkete» in Firefox on a 240 Hz screen):
// Date.now() moves in whole milliseconds, so at 4.2 ms a frame the boat's pose between the model's steps (dynPose) and the game time
// between the minutes (currentFrac) moved 4 or 5 ms a frame, a judder of a fifth. While a 3D frame is drawn (view3d/24-cinema.js frame)
// WALLF holds the frame's smoothed time on the same scale; outside it, the plain clock.
let WALLF = 0;
const wallNow = () => WALLF || Date.now();
// game minutes per real minute: 6 makes a fishing trip one evening, the skrei season two real weeks and a year about two months
const GAME_RATE = 6;
// ---------- one clock for everyone (05.10.2026, the shared world V1) ----------
// Jonas: «det er viktig at alle har en delt klokke fordi dette er et online-spill». Game minute 0, 1 March 2027 06:00 (EPOCH), was at
// WORLD_T0 in real time, and the world's minute now is (now − WORLD_T0) × GAME_RATE / 60 000 on the server's clock (WCLOCK.off, from
// the Date of the page's own server: ui/10f-cloud.js worldSync). Every game runs on it, on every device and host, so all players have
// the same date and hour, and nothing can move one player's clock on (no fast forward, no admin pace). The tests on a local server
// keep their own clock from 0, unless the address has #world. The world's quota years, stocks, fresh-fish plans and sellers come from
// one seed (WORLD_SEED) instead of one per player. The game itself steps on to the world's minute (ui/08-actions.js tick), plays the
// time away when it is behind, and goes at half pace when a save from before is ahead, until the world has caught up with it.
const WORLD_T0 = Date.UTC(2026, 9, 5, 15, 0, 0), WORLD_SEED = 20270301;
// #seed=N in the address (tests/_env.py puts it there, KYST_SEED) swaps Math.random for a seeded generator (mulberry32, the one the tests
// used inside their own evaluate blocks), so a test run repeats: the weather, the catch, the crew, the orders and S.qseed come out the
// same every time, and a red test is a bug and not a bad roll (29.10.2026). Nothing in the game sets it; a player's address never has it.
// It works only on a local test server: on the game's sites a player could foretell the rare catches and events with it (Ø6 funn 14).
{ const m = typeof location !== 'undefined' && /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) && /(^#|[#,])seed=(\d+)/.exec(location.hash || '');
  if (m){ let a = (+m[2] || 1) | 0; Math.random = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; } }
const worldNow = () => Date.now() + WCLOCK.off;
const worldTf = () => Math.max(0, (worldNow() - WORLD_T0) * GAME_RATE / 60000);
const worldT = () => Math.floor(worldTf());
// the game minute a bought boost starts from (07.11.2026): the world's while the time the game was closed or a tab slept is still being
// played in (S.t behind it: a catch-up held for a map pack, a tab waking), so the catch-up does not eat the hours bought; measured: a
// game closed 24 h lost all 48 h of a Skippertak and 72 h of a trim given in that window. S.t without the world clock
const boostT = () => WCLOCK.on ? Math.max(S.t, worldT()) : S.t;
const NM = 1.852;
// The game's frame is the national one (phase K4 of the coast plan): UTM zone 33 in km, x = (E + 250 km) / 1000 east and
// y = (8 050 km - N) / 1000 south (00-proj.js). Senja lies at x 810-892, y 311-397. Grid north is not true north: a true bearing is
// the grid bearing + gamma (gridGamma), 1.4 degrees at the west edge of Senja's map and 3.3 at the east.
const P = (lat, lon) => natP(lat, lon);
const LL = p => natLL(p);
// The Senja data in data/ and the hand-placed content (harbours, quays, grounds, routes) were made in the legacy frame: flat at
// 69.35 N, km east and south of 69.72 N 16.55 E (79 x 82 km). LG takes legacy km into the game's frame and LGI back; LGa and LGm
// do the same for [x, y] in km and [x, z] in metres, LGu turns a direction at a legacy point (metres), and LGrot is the angle
// (radians, clockwise on the map) the legacy frame turns by there, about -gamma. The rasters were moved into the national frame
// when the map packs were built (tools/mappack.mjs, which has the same legacy frame).
const LEGF = {KY:111.32, KX:111.32 * Math.cos(69.35 * Math.PI / 180), lat0:69.72, lon0:16.55, W:2 * 111.32 * Math.cos(69.35 * Math.PI / 180), H:0.74 * 111.32};
const LG = (x, y) => natP(LEGF.lat0 - y / LEGF.KY, LEGF.lon0 + x / LEGF.KX);
const LGI = p => { const l = natLL(p); return {x:(l.lon - LEGF.lon0) * LEGF.KX, y:(LEGF.lat0 - l.lat) * LEGF.KY}; };
const LGa = a => { const q = LG(a[0], a[1]); return [q.x, q.y]; };
const LGm = a => { const q = LG(a[0] / 1000, a[1] / 1000); return [q.x * 1000, q.y * 1000]; };
const LGu = (o, u) => { const a = LGm(o), b = LGm([o[0] + u[0] * 10, o[1] + u[1] * 10]), l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
const LGrot = (x, y) => { const a = LG(x, y), b = LG(x + 0.01, y); return Math.atan2(b.y - a.y, b.x - a.x); };
// the meridian convergence (degrees) at p, by the km cell: true bearing = grid bearing + gridGamma(p)
const GAMMA_C = new Map();
// a heading on the grid (radians, clockwise from grid north) as a true bearing in degrees, 0-360, for what the crew reads
const trueDeg = (r, p) => ((r * 180 / Math.PI + gridGamma(p)) % 360 + 360) % 360;
// the scale of the grid at p (UTM's k, by the km cell, H1b of the ocean step): a true km is k grid km. On the coast k is 0.9996-1.0042;
// out where the ocean fleet fishes (Iceland, the Pechora Sea) it is up to 1.04, so what moves goes its true speed times k on the grid,
// and a distance shown is the grid's over k (kmTrue). The last cell is kept at hand: the manoeuvring model asks every step.
const KSC = {k:-1, v:1}, KSCALE_C = new Map();
function gridScale(p){ const k = gridKey(Math.floor(p.x), Math.floor(p.y)); if (k === KSC.k) return KSC.v; let g = KSCALE_C.get(k);
  if (g === undefined){ const l = natLL({x:Math.floor(p.x) + 0.5, y:Math.floor(p.y) + 0.5}); g = utm33(l.lat, l.lon).k; KSCALE_C.set(k, g); } KSC.k = k; KSC.v = g; return g; }
// true km between two points: the grid's distance over the scale at the middle (k changes by under 0.1 % in 100 km)
const kmTrue = (a, b) => dist(a, b) / gridScale({x:(a.x + b.x) / 2, y:(a.y + b.y) / 2});
function gridGamma(p){ const k = gridKey(Math.floor(p.x), Math.floor(p.y)); let g = GAMMA_C.get(k); if (g === undefined){ const l = natLL({x:Math.floor(p.x) + 0.5, y:Math.floor(p.y) + 0.5}); g = utm33(l.lat, l.lon).gamma; GAMMA_C.set(k, g); } return g; }
// HOME is Senja's map, the box round the legacy square (km; its edges bow by millimetres): where the game starts, the 2D zoom's
// measure (MAP_W, MAP_H) and the 3D view's wide meshes. MAPB is the frame the map covers since phase K6 of the coast plan: the whole
// coast, coarse from the national core everywhere and in detail where the tiles have it (01b-mapdata.js).
const HOME = (() => { const b = {x0:1e9, y0:1e9, x1:-1e9, y1:-1e9}, W = LEGF.W, H = LEGF.H;
  for (let i = 0; i <= 32; i++) for (const [x, y] of [[W * i / 32, 0], [W * i / 32, H], [0, H * i / 32], [W, H * i / 32]]){ const q = LG(x, y); b.x0 = Math.min(b.x0, q.x); b.y0 = Math.min(b.y0, q.y); b.x1 = Math.max(b.x1, q.x); b.y1 = Math.max(b.y1, q.y); }
  return b; })();
const MAP_W = HOME.x1 - HOME.x0, MAP_H = HOME.y1 - HOME.y0;
// From H1b of the ocean step (docs/planer/havsteget-h1b-rammen.md, Jonas 03.11.2026: V1 B) the frame takes in the seas the ocean fleet
// fishes: East Greenland and the Denmark Strait, Iceland, Jan Mayen, all Svalbard and the Russian zone to Novaya Zemlya. The origin is
// where it was, so the saves keep their places; the frame grows to negative x and y and to the east. Where no layer has data it is land,
// as off the frame was before (farL).
const MAPB = {x0:-1100, y0:-1250, x1:2500, y1:1720};
// The layers for what looks far, by what covers p: the national core's fine ones (200 m land and distance, 500 m openness) where they
// are (the old frame, 0-1450 x 0-1720 km), else the wide frame's coarse ones (1 km, 2 km) that the core has over the rest from H1b.
// Both are always loaded with the core, and which one is read follows from p alone, so the simulation is the same whatever else is
// in. No layer at p: no data (land for a boat, the open sea for a fetch ray, as off the frame before).
const FARL = {land:['land200', 'land1k'], dc:['dc200', 'dc1k'], expo:['expo', 'expo2k']}, DCSTEP = {dc200:0.1, dc1k:0.5};
function farL(kind, p){ const n = FARL[kind], A = MAPD.L[n[0]]; if (A && mapCellIn(A, p)) return A; const B = MAPD.L[n[1]]; return B && mapCellIn(B, p) ? B : null; }
const mapCellIn = (L, p) => { const ix = Math.floor(p.x / L.c), iy = Math.floor(p.y / L.c); return ix >= L.ix0 && iy >= L.iy0 && ix < L.ix0 + L.nx && iy < L.iy0 + L.ny; };
// whether the map has anything at p (the screens draw off-map where it has not)
const inFrame = p => p.x >= MAPB.x0 && p.y >= MAPB.y0 && p.x < MAPB.x1 && p.y < MAPB.y1 && !!farL('land', p);
// the same under a second name for the 3D view, where inFrame is a hand's frame (view3d/09-landing-deck.js) and hides this one: the
// skiff's live plotter asked that one and threw «reading '0'» every half second (view3d/13-instruments.js paintPlotter, Ø7)
const inMapFrame = inFrame;
// the openness (0-255) for what looks far; 0 where there is none
function expoFar(p){ const L = farL('expo', p); return L ? rbil(L, p) : 0; }
// the land at x, z (metres) between the four nearest cells (0-1), for the 3D view's ground off the tiles; 0 where there is none (the 3D
// view drew the sea off the frame, and still does where the map has no data)
// Off the old frame the far packs carry the land at 200 m (land200x, H1b R2: Svalbard, Iceland, Greenland, Russia), which the view
// reads where the blocks of all four cells are in, else the coarse 1 km (the 3D view only; the simulation reads farL alone)
function landFracM(x, z){
  const p = {x:x / 1000, y:z / 1000}, X = MAPD.L.land200x, L = farL('land', p);
  if (X && L && L.name !== 'land200' && landXIn(X, x, z)) return rbilM(X, x, z);
  return L ? rbilM(L, x, z) : 0;
}
function landXIn(X, x, z){
  const cm = X.c * 1000, gx = x / cm - 0.5, gz = z / cm - 0.5, n = X.n, bx0 = Math.floor(Math.floor(gx) / n), bx1 = Math.floor((Math.floor(gx) + 1) / n), by0 = Math.floor(Math.floor(gz) / n), by1 = Math.floor((Math.floor(gz) + 1) / n);
  return mapHasBlock(X, bx0, by0) && (bx1 === bx0 || mapHasBlock(X, bx1, by0)) && (by1 === by0 || mapHasBlock(X, bx0, by1)) && (bx1 === bx0 || by1 === by0 || mapHasBlock(X, bx1, by1));
}
// the far distance to the shore of p's own cell (km), as the route's coarse grids read it
function dcCellFar(p){ const L = farL('dc', p); return L ? rcell(L, Math.floor(p.x / L.c), Math.floor(p.y / L.c)) * DCSTEP[L.name] : 0; }
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const gDate = H => new Date(EPOCH + H * 3600000);

// Real coastline for Senja from OpenStreetMap (ODbL), rasterised to a 25 m land mask. The rasters (land, depth, distance to the
// shore, openness, heights, forest) come in blocks from map/ (01b-mapdata.js), in the national frame.
function b64bytes(s){ const bin = atob(s), a = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i); return a; }
function varints(b){ let i = 0; return () => { let v = 0, s = 0, x; do { x = b[i++]; v += (x & 127) * Math.pow(2, s); s += 7; } while (x & 128); return v; }; }
// the chart's coast and names come from the map packs (ui/03a-chart.js, phase K7 of the coast plan)
// roads (deflated), forest raster, piers/breakwaters and seamarks from OpenStreetMap (ODbL)
const GEO_ROADS = '@include(data/geo-roads.b64)';
// fine land polygons (smoothed 12.5 m trace of the OSM coastline, metres) and bridges from OSM
const GEO_FINE = '@include(data/geo-fine.b64)';
const BRIDGES = [[1,25,"Flakstadveien","yes",23456,52195,23432,52187],[1,41,"Tranøyveien","yes",33723,61648,33702,61684],[2,57,"Hofsøyveien","yes",19695,75432,19702,75488],[1,57,"Finnesveien","yes",24207,48272,24189,48218],[0,139,"Trongstraumen bru","suspension",29259,35257,29120,35253],[0,320,"Gryllefjordbrua","beam",22631,40195,22601,40287,22562,40405,22531,40499],[0,39,"Kjerkesteinen bru","yes",34476,27200,34467,27183,34458,27165],[0,27,"Krokelv bru","yes",33569,37066,33592,37080],[1,539,"Sommarøybrua","beam",58903,10946,58888,10941,58878,10938,58870,10935,58861,10932,58852,10928,58842,10924,58834,10920,58823,10914,58814,10908,58804,10901,58793,10892,58785,10884,58777,10877,58769,10868,58761,10857,58754,10848,58747,10837,58738,10823,58730,10809,58723,10797,58694,10745,58664,10692,58616,10609,58605,10592,58596,10578,58587,10566,58576,10552,58568,10544],[2,75,"Hillesøybrua","beam",56996,9329,56927,9299],[2,104,"Bukkemoveien","beam",49923,37418,49845,37350],[1,45,"Sultindvikveien","yes",69230,39692,69262,39724],[0,48,"Lysnesveien","yes",54813,33235,54838,33194],[0,26,"Synnøvjordvegen","yes",71705,10583,71687,10602],[0,32,"Fossmobrua","yes",77186,73049,77197,73079],[0,1141,"Gisundbrua","beam",55167,52904,55186,52911,55209,52921,55232,52932,55248,52940,55264,52949,55288,52963,55315,52982,55400,53043,55458,53084,55573,53166,55687,53248,55743,53288,56063,53516,56082,53530,56094,53539,56105,53549],[1,602,"Dyrøybrua","beam",41287,70193,41271,70195,41249,70196,41227,70196,41203,70195,41170,70193,40955,70177,40687,70156],[1,52,"Islandsbotnveien","yes",50936,54780,50916,54828],[0,39,"Krokbekkbrua","yes",78227,71999,78255,71973],[4,52,"Lasse Olsens vei","yes",77778,72252,77799,72256,77830,72261],[2,40,"Fagerlidal","yes",78006,71743,78014,71736,78022,71730,78028,71725,78038,71718],[0,30,"Fagerfjellveien","yes",63588,52213,63582,52204,63575,52195,63570,52190],[1,44,"Brygghaugveien","yes",41036,52325,41024,52282],[0,105,"Brandmo bru","truss",77316,79366,77366,79356,77419,79345],[1,90,"Dalembrua","yes",77019,73100,77012,73088,77008,73081,77004,73070,77001,73059,76999,73048,76998,73041,76997,73030,76998,73019,76998,73014],[0,70,"Sundliveien","yes",76058,78905,76022,78845],[0,28,"Bjørkebakkveien","yes",46500,73347,46515,73324],[0,32,"Lundeveien","yes",45468,71686,45462,71683,45456,71678,45448,71674,45441,71670],[0,33,"Skøelvdal bru","truss",56849,68787,56855,68755],[0,29,"Tangen bru","yes",54495,74605,54512,74581],[0,34,"Andselvbrua sør","yes",76809,73079,76842,73072],[0,30,"Andselv bru","yes",76259,73476,76264,73447],[0,27,"Andselvbrua nord","yes",76938,73052,76964,73047],[4,34,"","yes",78171,73424,78200,73442],[1,33,"Bjelma bru","yes",75344,54950,75337,54946,75321,54937,75315,54934],[0,38,"Nordstraumen bru","yes",62796,64120,62813,64087],[0,27,"Mortenelv bru","yes",75284,57385,75280,57378,75273,57361],[4,38,"","yes",50948,54797,50939,54834],[1,48,"Bjorelvnesveien","yes",60198,42292,60198,42268,60196,42244],[4,61,"","yes",57452,47900,57509,47878]];
let ROADS = null, FINE = null;
// (the bytes are written straight into the DecompressionStream: iOS Safari can fail to read a Blob's stream, NotReadableError, klynge:8dead4b1)
async function loadFine(){
  if (typeof DecompressionStream === 'undefined') return [];
  const ds = new DecompressionStream('deflate'), w = ds.writable.getWriter(); w.write(b64bytes(GEO_FINE)).catch(() => {}); w.close().catch(() => {});
  const buf = new Uint8Array(await new Response(ds.readable).arrayBuffer());
  const next = varints(buf), zz = v => (v % 2 ? -(v + 1) / 2 : v / 2), n = next(), out = [];
  for (let k = 0; k < n; k++){ const len = next(), xs = new Float64Array(len), zs = new Float64Array(len); let x = 0, z = 0, a = 1e9, b = 1e9, e = -1e9, f = -1e9;
    for (let j = 0; j < len; j++){ x += zz(next()); z += zz(next()); const q = LGm([x, z]); xs[j] = q[0]; zs[j] = q[1]; if (q[0] < a) a = q[0]; if (q[1] < b) b = q[1]; if (q[0] > e) e = q[0]; if (q[1] > f) f = q[1]; } out.push({xs, zs, bb:[a, b, e, f]}); }
  return out;
}
async function loadRoads(){
  if (typeof DecompressionStream === 'undefined') return [];
  const ds = new DecompressionStream('deflate'), w = ds.writable.getWriter(); w.write(b64bytes(GEO_ROADS)).catch(() => {}); w.close().catch(() => {});
  const buf = new Uint8Array(await new Response(ds.readable).arrayBuffer());
  const next = varints(buf), zz = v => (v % 2 ? -(v + 1) / 2 : v / 2), n = next(), out = [];
  for (let k = 0; k < n; k++){
    const c = next(), len = next(), xs = new Float64Array(len), zs = new Float64Array(len); let x = 0, z = 0, a = 1e9, b = 1e9, e = -1e9, f = -1e9;
    for (let j = 0; j < len; j++){ x += zz(next()); z += zz(next()); const q = LGm([x, z]); xs[j] = q[0]; zs[j] = q[1]; if (q[0] < a) a = q[0]; if (q[1] < b) b = q[1]; if (q[0] > e) e = q[0]; if (q[1] > f) f = q[1]; }
    out.push({c, xs, zs, bb:[a, b, e, f]});
  }
  return out;
}
// rocks awash and underwater (skjær/båer): route warnings and chart symbols
// harbour areas are dredged and buoyed: no depth hazards there, so every vessel can land its catch
// (looked up in 1 km cells: with the coast's receivers there are 160 harbours, and Autonav asks this every 30 m of every leg it tries;
// a harbour's way in, set later by approachPath, makes the cells be built again)
let PCELL = null;
function inHarbour(p){
  if (!PCELL){ PCELL = new Map(); const add = (q, pt) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++){ const k = (Math.floor(q.x) + a) * 65536 + Math.floor(q.y) + b; let L = PCELL.get(k); if (!L) PCELL.set(k, L = []); if (!L.includes(pt)) L.push(pt); } };
    for (const pt of PORTS){ add(pt.p, pt); if (pt.app) add(pt.app, pt); } }
  const L = PCELL.get(Math.floor(p.x) * 65536 + Math.floor(p.y)); if (!L) return false;
  for (const pt of L){ if (dist(p, pt.p) < 0.6) return true; if (pt.app && dist(p, pt.app) < 0.35) return true; } return false;
}
const safeDepth = () => S.settings.safeDepth || Math.max(2, Math.ceil(BOAT.draft + 1.5));
function legHazard(a, c, sd){
  const L = dist(a, c), n = Math.max(1, Math.ceil(L / 0.03)); let minD = 1e9;
  // (a long leg: every 30 m only on its pieces near the shore or over shallow water, 11-route.js legRuns, and every 1 km between them;
  // the open sea there is LEGOPEN.deep m deeper than sd by its 100 m samples, H1b R6)
  const runs = L > 1 && typeof legRuns === 'function' ? legRuns(a, c, sd) : null, at = runs ? new Set(legIdx(runs, L, n)) : null, every = Math.max(1, Math.round(1 / 0.03));
  for (let i = 0; i <= n; i++){ if (at && i && i < n && !at.has(i) && i % every) continue; const p = {x:a.x + (c.x - a.x) * i / n, y:a.y + (c.y - a.y) * i / n}; if (harbDeep(p) || isLand(p)) continue; const d = depthNav(p); if (d < minD) minD = d; }
  let rk = 0; if (!(inHarbour(a) && inHarbour(c))){ const x0 = Math.min(a.x, c.x) - 0.03, x1 = Math.max(a.x, c.x) + 0.03, y0 = Math.min(a.y, c.y) - 0.03, y1 = Math.max(a.y, c.y) + 0.03, dx = c.x - a.x, dy = c.y - a.y, L2 = dx * dx + dy * dy || 1e-9;
    for (const q of rocksAlong(a, c, 0.03)){ if (q[0] < x0 || q[0] > x1 || q[1] < y0 || q[1] > y1 || inHarbour({x:q[0], y:q[1]})) continue; const u = clamp(((q[0] - a.x) * dx + (q[1] - a.y) * dy) / L2, 0, 1); if (Math.hypot(a.x + dx * u - q[0], a.y + dy * u - q[1]) < 0.025) rk++; } }
  return {minD, rocks:rk, unsafe:minD < sd || rk > 0};
}
let hzCache = {k:'', v:[]};
// each leg is remembered by its ends, so moving one point only works out the two legs it touches
const hzLegs = new Map();
function legHazardMemo(a, c, sd){
  const k = sd + '|' + a.x.toFixed(4) + ',' + a.y.toFixed(4) + '|' + c.x.toFixed(4) + ',' + c.y.toFixed(4); let h = hzLegs.get(k);
  if (!h){ h = legHazard(a, c, sd); if (hzLegs.size > 600) hzLegs.clear(); hzLegs.set(k, h); }
  return h;
}
function draftHazards(){
  // (a route Autonav 2.0 has plotted and checked, #autonav2, has the water she needs for all of her hull, all the way: nothing of it is yellow. ui/03b-route.js)
  if (planOn() && typeof draftPlotCurrent === 'function' && draftPlotCurrent()) return S.draft.map(() => ({minD:1e9, rocks:0, unsafe:false}));
  const sd = safeDepth(), k = sd + '|' + S.boat.pos.x.toFixed(3) + ',' + S.boat.pos.y.toFixed(3) + '|' + S.draft.map(w => w.x.toFixed(3) + ',' + w.y.toFixed(3)).join(';');
  if (hzCache.k === k || hzCache.k === 'wait|' + k || hzCache.k === 'fail|' + k) return hzCache.v;
  // a drawn leg can cross tiles whose packs are not in yet (08.10.2026: «mask block … is not loaded» from the route editor stopped
  // the game): such a leg is left unflagged while its packs are fetched, and the chart is drawn again when they are in
  let a = S.boat.pos, wait = null; const v = S.draft.map(w => { const p = a; a = w; if (!legReady(p, w)){ (wait = wait || []).push([p, w]); return {minD:1e9, rocks:0, unsafe:false}; } return legHazardMemo(p, w, sd); });
  // (drawn again only when the wait brought the packs: a leg still not ready would start the same wait over, and with every pack along
  // it in already the chain of resolved promises ran as microtasks for ever, with nothing else on the thread: the page froze on the
  // draft of a long route, four times for one player 06.11.2026, Bodø–Husøy among them; the save of the draft then froze every start)
  if (wait){ const kw = 'wait|' + k; hzCache = {k:kw, v}; Promise.all(wait.map(lnetLoad)).then(() => { if (hzCache.k !== kw || typeof routeChanged !== 'function') return; if (wait.some(([p, w]) => !legReady(p, w))){ hzCache.k = 'fail|' + k; return; } routeChanged(); }, e => { if (hzCache.k === kw) hzCache.k = 'fail|' + k; console.error(e); }); return v; }
  hzCache = {k, v}; return v;
}
// whether the packs legHazard reads are in along a leg: the same pieces lnetLoad fetches (11c-leinett.js, from 05.11.2026: 5 km of the
// leg at a time with half a kilometre round each, not the leg's whole box). The whole box held packs off the line of a long diagonal leg
// that lnetLoad never fetched, so such a leg was never ready (draftHazards above)
function legReady(a, c){
  const m = Math.max(1, Math.ceil(dist(a, c) / 5));
  for (let u = 0; u < m; u++){ const p = {x:a.x + (c.x - a.x) * u / m, y:a.y + (c.y - a.y) * u / m}, q = {x:a.x + (c.x - a.x) * (u + 1) / m, y:a.y + (c.y - a.y) * (u + 1) / m};
    const x0 = Math.min(p.x, q.x) - 0.5, y0 = Math.min(p.y, q.y) - 0.5, x1 = Math.max(p.x, q.x) + 0.5, y1 = Math.max(p.y, q.y) + 0.5;
    for (const pk of mapPacksIn('sim', x0, y0, x1, y1)) if (!pk.buf) return false;
    for (const pk of mapPacksIn('chart', x0, y0, x1, y1)) if (!pk.buf || !pk.coast) return false;
    for (const pk of mapPacksIn('sjo', x0, y0, x1, y1)) if (!sjoReady(pk)) return false; }
  return true;
}
// ===== THE NAMES OF THE FISHING GROUNDS IN THE TEXTS (Ø14 F3 of docs/planer/fangstfelt.md, 11.11.2026) =====
// Jonas 08.11.2026: «Senja sine felt skal fungere akkurat likt som alle de andre fiskefeltene i landet og ikke være en fast sirkel.» The
// texts name Fiskeridirektoratet's fishing grounds (felt.json, k = f, read through core/03j-felt.js) along the whole coast, and Senja's six
// names of the game's own (GROUNDS, which are only points for the calibration and the tests now) are in no text. A text never says how
// much fish stands on a ground (V4).
//   feltName(f)        the ground's name for a text: the chart's name, or the whole name when the chart's was cut («…»)
//   feltNameAt(p, lim) the named ground the point lies on (inside its outline: feltAt's mask over 0.5; of several the smallest), else the
//                      nearest whose outline is within lim km (1.5 nm): {f, n, d (km outside the outline, 0 on it), on}, or null
//   placeAt(p)         the place a text names: the ground when the point lies on one (unless within half a mile of a harbour) or by one
//                      nearer than the nearest harbour, else the nearest harbour: {n, d (km), felt (the ground or null), on}
//   feltNear(p, R)     the named grounds with their label point within R km of p, the nearest first: [{g (feltGeo's), f, n, d, p (a
//                      point inside the outline)}]
//   feltPa(n)          the name with its preposition: {no:'på Bjørnvika', en:'at Bjørnvika'}
//   feltLawful(sp, p, H) whether the rules let the species be fished there then
const feltName = f => (f.n && !f.n.endsWith('…') ? f.n : f.nf || f.n);
// a name that is a description and no place name («Sør av Vallosen», «Utenfor Mefjorden») takes no «på» or «ved» before it
const FELT_DESC = /^((nord|sør|øst|vest|nordøst|nordvest|sørøst|sørvest|nnø|nnv|ssø|ssv)\s+(av|for|om)|utenfor|utfor|innenfor|mellom|ved|fra|rundt|langs|bak|innerst i|ytterst i|indre del av|ytre del av)\s/i;
const feltDesc = n => FELT_DESC.test(n), lcFirst = n => n.charAt(0).toLowerCase() + n.slice(1);
// «på Bjørnvika» / «at Bjørnvika»; a description stands by itself in Norwegian («sør av Vallosen»)
const feltPa = n => ({no:feltDesc(n) ? lcFirst(n) : 'på ' + n, en:'at ' + n});
function feltNameAt(p, lim = 1.5 * NM){
  if (typeof feltAt !== 'function' || !p) return null;
  const fl = feltAt(p); let best = null;
  if (fl) for (let i = 0; i < fl.F.length; i++){ const f = fl.F[i].f; if (fl.m[i] > 0.5 && f.n && (!best || f.r < best.r)) best = f; }
  if (best) return {f:best, n:feltName(best), d:0, on:true};
  if (!feltGeo() || !FELTW.idx) return null;
  let bd = lim; const seen = new Set();
  for (let gy = Math.floor((p.y - lim) / 10); gy <= Math.floor((p.y + lim) / 10); gy++) for (let gx = Math.floor((p.x - lim) / 10); gx <= Math.floor((p.x + lim) / 10); gx++){
    const a = FELTW.idx.get(gridKey(gx, gy)); if (!a) continue;
    for (const g of a){ if (!g.f.n || seen.has(g) || g.b[0] > p.x + bd || g.b[2] < p.x - bd || g.b[1] > p.y + bd || g.b[3] < p.y - bd) continue; seen.add(g);
      const d = -feltSd(g, p.x, p.y); if (d < bd){ bd = d; best = g.f; } } }
  return best ? {f:best, n:feltName(best), d:Math.max(0, bd), on:bd <= 0} : null;
}
function placeAt(p){
  let n = '', d = Infinity; for (const pt of PORTS){ if (pt.sted && pt.coastal && !pt.mottak) continue; const q = dist(p, pt.p);   // (a harbour or a plant, not a shop or a yard of 06c-steder.js: «4,4 nm fra Kongsfjord utstyrsbutikk»)
    if (q < d){ d = q; n = pt.name; } }
  const fg = feltNameAt(p);
  // (a harbour within half a mile is where she is, on a ground or by one; and nothing lies «ved» a description)
  if (fg && !(d < Math.max(0.5 * NM, fg.d)) && (fg.on || !feltDesc(fg.n))) return {n:fg.n, d:fg.d, felt:fg.f, on:fg.on};
  return {n, d, felt:null, on:false};
}
const FELT_NEAR = new Map();   // the last few lists (the paper asks for the home harbour's on every reading)
function feltNear(p, R){
  const G = typeof feltGeo === 'function' && feltGeo(), out = []; if (!G) return out;
  const key = p.x + ',' + p.y + ',' + R + ',' + FELTW.gen; if (FELT_NEAR.has(key)) return FELT_NEAR.get(key);
  for (const g of G){ const f = g.f; if (!f.n || Math.abs(f.x - p.x) > R || Math.abs(f.y - p.y) > R) continue; const d = Math.hypot(f.x - p.x, f.y - p.y); if (d > R) continue;
    // a point inside the outline: the label point (inside on 97 % of the grounds), else the first of some spread over the box that is
    let q = {x:f.x, y:f.y}; if (feltSd(g, q.x, q.y) <= 0) for (let k = 0; k < 40; k++){ const c = {x:g.b[0] + (g.b[2] - g.b[0]) * h2(f.i, 7300 + k), y:g.b[1] + (g.b[3] - g.b[1]) * h2(f.i, 7400 + k)}; if (feltSd(g, c.x, c.y) > 0){ q = c; break; } }
    out.push({g, f, n:feltName(f), d, p:q}); }
  out.sort((a, b) => a.d - b.d || a.f.i - b.f.i); if (FELT_NEAR.size > 8) FELT_NEAR.clear(); FELT_NEAR.set(key, out); return out;
}
// whether the game's rules let the species be fished there then (a small boat with the jig; rulesAt in 03e-rules.js): the texts name no
// ground for a species that is closed (the halibut in its closed season, the redfish outside the summer, the cod where it is forbidden)
function feltLawful(sp, p, H){ try { return rulesAt({p, H, len:10, gear:'juksa', sp}).v !== 'no'; } catch (e){ return true; } }
// running aground, the press, the old hand at the bar: «på Bjørnvika» on a ground, «ved» a ground or a harbour within 1.5 nm, else the
// miles from the nearest harbour
function nearestPlace(p){
  const q = placeAt(p); if (q.felt) return q.on ? feltPa(q.n) : {no:'ved ' + q.n, en:'near ' + q.n};
  const nm = q.d / NM; return nm < 1.5 ? {no:'ved ' + q.n, en:'near ' + q.n} : {no:fmt(nm, 1) + ' nm fra ' + q.n, en:fmt(nm, 1) + ' nm from ' + q.n};
}
// sq: her squat (m) at the way she has (16b-dyn.js dynSquat, Ø9 F5): under way she draws that much more; 0 for a plan or a leg checked
// ahead of time
function groundCheck(a, c, sq = 0){
  // (every 5 m: land as thin as an islet is caught; the depth every 20 m as before)
  const L = dist(a, c), n = Math.max(1, Math.ceil(L / 0.005));
  const tl = tideCD(S.t / 60);
  // land counts too, not only shallow water (08.10.2026: a leg over an islet had deep water on both sides, and the boat sailed
  // through it); the harbours' quays and fills are left out, as before
  // the sea ice (H1b R5, 03h-is.js): shut to a boat without an ice class over 4/10, with one over her class' limit, every 50 m; the point is marked ice, so the sailing stops
  // short of it and finds a way round instead of running aground. A boat already in the ice (it came over her) may go only towards
  // thinner ice, so she can get out and never deeper in
  // (an ice class goes up to the limit of her class, seaIceLim, H3c)
  const iceOn = typeof SEA_ICE !== 'undefined' && !!SEA_ICE, iceL = iceOn ? seaIceLim() : 0; let ic0 = iceOn ? seaIceAt(a) : 0;
  // (in a harbour the depth is not asked, it is dredged, but the coast's own land is, isLandHarbour; not on a sealed harbour's own fill,
  // which its way out crosses, quayLandLeg in 07-harbours.js, asked once, at the first such point)
  // (nor within NAUST_FREE of Father's naust: its berth lies at the shore by the plant, and the way in to it, the route's last leg and
  // berthPath along the shore, was laid on the harbour's leave and crossed the shore's points before it; allesteder 17.11.2026: the way
  // in to the naust at Averøy, Hidrasund and Flatanger stopped 80 m short of the berth)
  // (the quays of a harbour unit, onUnitGround: the part she starts on is her berth; and on a leg longer than 2 qEnd, the first and last
  // qEnd of it, where the berth's face is (a port's point lies in the water before it). A short check, the step or the hands' scan, sees the quay as any land; the independent
  // check 18.11.2026)
  let sealed = null, nf; const qEnd = Math.max(0.012, (BOAT.len || 10) * 1.5 / 1000); let uA = onUnitGround(a), iA = n;
  const nearNaust = q => { if (nf === undefined){ nf = null; try { const f = typeof quayFace === 'function' && quayFace(S.home || HOME0, 'naust'); if (f) nf = {x:f.x / 1000, y:f.z / 1000}; } catch (e){} }
    return !!nf && dist(q, nf) < NAUST_FREE; };
  // (the foreshore that stands dry, as the 3D view draws it: 6 m and more out from the coast's line, so an islet of a few metres is seen
  // 15 m wide. Only the line itself stopped her, and a pot catamaran drawing half a metre went through what was seen, Åkrehamn,
  // tilbakemelding #2205. farbDepth has the ramp, and not in a berth's pit or where the chart has its own depths. Where she starts on it, she may leave it)
  const shoreDry = p => { if (!MAPD.man || !mapSimAt(p)) return false; const m = coastDistM(p, 12); return m >= 0 && m < 12 && farbDepth(p.x * 1000, p.y * 1000) + tideCD(S.t / 60, p) < 0; }; let offDry = false;
  for (let i = 1; i <= n; i++){ const p = {x:a.x + (c.x - a.x) * i / n, y:a.y + (c.y - a.y) * i / n};
    // (and a harbour unit's quay and fill, onUnitGround, but not within a length and a half of the leg's ends, where her berth is: she
    // left the plant's quay at Myre straight into the quay ahead, unseen, tilbakemelding #138 and #103, 17.11.2026)
    if (inHarbour(p)){ if (isLandHarbour(p) && !nearNaust(p) && !(sealed === null ? (sealed = typeof quayLandLeg === 'function' && !!quayLandLeg(a, c)) : sealed)) return p;
      if (onUnitGround(p)){ if (uA && i <= iA) continue; uA = false;   // (still on the quay she starts on: her berth)
        if (!(L > 2 * qEnd && (dist(p, a) <= qEnd || dist(p, c) <= qEnd))) return p; }
      else if (uA && i > iA) uA = false;
      if (harbDeep(p)) continue;   // (dredged: the depth is not asked. Where the chart's own depths hold it is, steg 288)
      if (((i & 3) === 0 || i === n) && depthNav(p) + tl < BOAT.draft + sq) return p;
      continue; }
    if (isLand(p) || ((i & 3) === 0 || i === n) && depthF(p) + tl < BOAT.draft + sq) return p;
    if (!shoreDry(p)) offDry = true; else if (offDry || !shoreDry(a)) return {x:p.x, y:p.y, shore:true};
    if (iceOn && (i % 10 === 0 || i === n)){ const ic = seaIceAt(p); if (ic >= iceL && ic > ic0 + 0.01) return {x:p.x, y:p.y, ice:true}; ic0 = ic; } }
  if (!inHarbour(c) && coastSegHit(a, c)) return c;   // a breakwater or a skerry thinner than the 20 m steps (01d-coast.js)
  // (a rock behind her, or abeam where the leg begins, is not ahead: the leg goes away from it, u0 <= 0; the leg before this one had it
  // ahead at its end. Tussøy utstyrsbutikk 15.11.2026: she stopped 9 m from a rock and every way from there, round it too, was called
  // ahead of a rock, and she lay still)
  if (!inHarbour(c)){ const dx = c.x - a.x, dy = c.y - a.y, L2 = dx * dx + dy * dy || 1e-9; for (const q of rocksIn(c.x - L - 0.02, c.y - L - 0.02, c.x + L + 0.02, c.y + L + 0.02)){ if (Math.abs(q[0] - c.x) > L + 0.02 || Math.abs(q[1] - c.y) > L + 0.02) continue; const u0 = ((q[0] - a.x) * dx + (q[1] - a.y) * dy) / L2; if (u0 <= 0) continue; const u = Math.min(1, u0); if (Math.hypot(a.x + dx * u - q[0], a.y + dy * u - q[1]) < 0.012 && Math.random() < 0.5) return {x:q[0], y:q[1]}; } }
  return null;
}
function runAground(p){
  const b = S.boat, pl = nearestPlace(p), v0 = Math.round((b.v || 0) * 10) / 10;
  // how she came to be there, for the telemetry (ui/10f-cloud.js; before 08.10.2026 the speed went up as 0, zeroed first): on an
  // Autonav leg, on a drawn route, turning back, on the standing plan, by hand, asleep, or drifting
  const w = S.plan && S.plan.wps[S.plan.idx], how = S.plan ? (w && (w.leia || w.obs || w.auto) ? 'leia' : S.plan.returning ? 'return' : S.plan.ops ? 'ops' : 'route') : (typeof helmOn === 'function' && helmOn()) ? 'helm' : (typeof asleep === 'function' && asleep()) ? 'sleep' : 'drift';
  // what it did to the hull, by the speed and the bottom (Fysikk 3, 16c-hull.js): sand or rock, scratches, damage, a leak
  // the hull and the moment as they were (Jonas 16.11.2026, the first weeks: the player may move her out with no damage, agFree in
  // 05-vessels.js, and what happened goes to us whatever the player answers, ui/06e-feedback.js aground): b.agSnap the hull before,
  // S.agQ the reports, kept in the save until they are sent
  const ll = q => { try { const g = natLL(q); return [Math.round(g.lat * 1e5) / 1e5, Math.round(g.lon * 1e5) / 1e5]; } catch (e){ return null; } };
  const dep = q => { try { return Math.round(depthF(q) * 10) / 10; } catch (e){ return null; } };
  // (the hull on the boat itself, so each vessel of the fleet has her own; the reports in a queue, so a second grounding before the first
  // has gone loses nothing; the dialog only where the player is aboard)
  b.agSnap = {t:S.t, dmg:b.dmg ? JSON.parse(JSON.stringify(b.dmg)) : null, tripBad:!!b.tripBad};
  const R = {id:S.cur + ':' + Math.round(S.t), vid:S.cur, boatName:S.boatName || '', me:meAboard(), wall:Date.now(), t:Math.round(S.t), at:ll(p), from:b.pos ? ll(b.pos) : null, hd:Math.round(((b.heading || 0) * 180 / Math.PI + 360) % 360), v:v0, how, type:b.type,
    draft:BOAT.draft, dAt:dep(p), dFrom:b.pos ? dep(b.pos) : null, wp:S.plan ? S.plan.idx : null,
    wps:S.plan ? S.plan.wps.slice(Math.max(0, S.plan.idx - 1), S.plan.idx + 3).map(q => [...(ll(q) || []), q.leia ? 1 : q.obs ? 2 : q.auto ? 3 : 0]) : null,
    trail:(S.trail || []).slice(-4).map(q => ll(q)), ans:null};
  const g = typeof hullGround === 'function' ? hullGround(p, v0, b) : {rock:true, dh:1, dA:0};
  R.rock = !!g.rock; R.dh = Math.round((g.dh || 0) * 1000) / 1000; R.dA = Math.round(g.dA || 0);
  S.agQ = (S.agQ || []).concat([R]).slice(-10);
  b.pos = {x:p.x, y:p.y}; b.status = 'aground'; b.v = 0; b.tripBad = true; if (typeof hullGround !== 'function') b.damage = 1;
  const bed = g.rock ? ['på fjell', 'on rock'] : ['på sandbunn', 'on a sandy bottom'], what = g.dA > 0 ? ['Skroget er slått inn, og det lekker.', 'The hull is stove in, and she is leaking.'] : g.dh > 0 && !g.rock ? ['Skroget fikk skrammer, og roret og propellen tok skade.', 'The hull got scratches, and the rudder and the propeller were damaged.'] : g.dh > 0 ? ['Skroget er skadet.', 'The hull is damaged.'] : ['Skroget fikk skrammer.', 'The hull got scratches.'];
  log('Gikk på grunn ' + bed[0] + ' ' + pl.no + (v0 >= 1 ? ' i ' + fmt(v0, 1) + ' knop' : '') + '. ' + what[0], 'Ran aground ' + bed[1] + ' ' + pl.en + (v0 >= 1 ? ' at ' + fmt(v0, 1) + ' knots' : '') + '. ' + what[1], 'nav');
  if (typeof FEEDBACK !== 'undefined' && R.me) setTimeout(() => FEEDBACK.aground(R.id), 1500);   // was it the game's fault? and the way out (ui/06e-feedback.js)
  S.incidents = S.incidents || []; S.incidents.push({t:S.t, k:'aground', boat:S.boatName || 'Havbris', no:pl.no, en:pl.en, v:v0, how}); if (S.incidents.length > 60) S.incidents.shift();
  pressPut('aground', {type:b.type});   // Kystposten (09h-press.js; Jonas: «Uhell burde havne i avisen»)
  if (hooks.onAground) hooks.onAground();
}
function rocksNear(a, b, r){ let n = 0; const x0 = Math.min(a.x, b.x) - r, x1 = Math.max(a.x, b.x) + r, y0 = Math.min(a.y, b.y) - r, y1 = Math.max(a.y, b.y) + r, dx = b.x - a.x, dy = b.y - a.y, L2 = dx * dx + dy * dy || 1e-9;
  for (const q of rocksAlong(a, b, r)){ if (q[0] < x0 || q[0] > x1 || q[1] < y0 || q[1] > y1) continue; const u = clamp(((q[0] - a.x) * dx + (q[1] - a.y) * dy) / L2, 0, 1); if (Math.hypot(a.x + dx * u - q[0], a.y + dy * u - q[1]) < r) n++; } return n; }
let PIERS = null, SEAMARKS = null;
onCoast(D => { PIERS = D.piers; SEAMARKS = D.seamarks;
// into the game's frame: piers are [type, x, y, x, y, ...], lights, marks and rocks start with x, y (km); bridges are [class, length, name, type, x, z, x, z, ...] (m)
for (const q of PIERS) for (let i = 1; i + 1 < q.length; i += 2){ const g = LG(q[i], q[i + 1]); q[i] = g.x; q[i + 1] = g.y; }
for (const k of ['lights', 'marks', 'rocks']) for (const q of SEAMARKS[k]){ const g = LG(q[0], q[1]); q[0] = g.x; q[1] = g.y; } });
// the rocks by 1 km cell, so a search looks only at the cells its box touches (and in the order of SEAMARKS.rocks, as before)
const ROCKIDX = new Map();
onCoast(() => SEAMARKS.rocks.forEach((q, i) => { const k = gridKey(Math.floor(q[0]), Math.floor(q[1])); let a = ROCKIDX.get(k); if (!a) ROCKIDX.set(k, a = []); a.push(i); }));
function rocksIn(x0, y0, x1, y1){
  const out = [];
  for (let gy = Math.floor(y0); gy <= Math.floor(y1); gy++) for (let gx = Math.floor(x0); gx <= Math.floor(x1); gx++){ const a = ROCKIDX.get(gridKey(gx, gy)); if (a) for (const i of a) out.push(i); }
  out.sort((a, b) => a - b); const r = out.map(i => SEAMARKS.rocks[i]), m = marksRocksIn(x0, y0, x1, y1);   // and the coast's (01e-marks.js)
  return m && m.length ? r.concat(m) : r;
}
// the rocks within r km of the leg a-b's box, piece by piece along it (2 km pieces): a long leg over open sea asked rocksIn for a box of
// hundreds of km a side, a million empty cells (H1b R6, 05.11.2026). A leg up to 2 km is one box, as before
function rocksAlong(a, b, r){
  const L = dist(a, b); if (L <= 2) return rocksIn(Math.min(a.x, b.x) - r, Math.min(a.y, b.y) - r, Math.max(a.x, b.x) + r, Math.max(a.y, b.y) + r);
  const m = Math.ceil(L / 2), out = [], seen = new Set();
  for (let u = 0; u < m; u++){ const x0 = a.x + (b.x - a.x) * u / m, y0 = a.y + (b.y - a.y) * u / m, x1 = a.x + (b.x - a.x) * (u + 1) / m, y1 = a.y + (b.y - a.y) * (u + 1) / m;
    for (const q of rocksIn(Math.min(x0, x1) - r, Math.min(y0, y1) - r, Math.max(x0, x1) + r, Math.max(y0, y1) + r)) if (!seen.has(q)){ seen.add(q); out.push(q); } }
  return out;
}
for (const q of BRIDGES) for (let i = 4; i + 1 < q.length; i += 2){ const g = LGm([q[i], q[i + 1]]); q[i] = g[0]; q[i + 1] = g[1]; }
// distance from open water to the nearest shore (km): on the tiles' 100 m grid near the boats, else the national core's 200 m grid
// (100 m steps to 25.5 km); coastDistFar is the core's alone, for what looks far. DC is the 100 m layer's extent (cells numbered from
// the frame's origin; mapStart fills it in), which the route's grid (11-route.js) covers: its cell v is (ix0 + v % nx, iy0 + floor(v / nx))
const DC = {nx:0, ny:0, ix0:0, iy0:0};
// (a block no pack has, at a tile's seaward edge, is open sea: the core's word then, as depthF and leiaShore have it; a block a pack has
// but is not loaded still throws, as it should; CI check of all plant pairs 08.10.2026: «dc block has no pack» on a 2 000 km route)
function coastDist(p){ if (!mapSimAt(p)) return coastDistFar(p); try { return rbil(MAPD.L.dc, p); } catch (e){ if (/has no pack/.test(e.message)) return coastDistFar(p); throw e; } }
function coastDistFar(p){ const L = farL('dc', p); return L ? rbil(L, p) * DCSTEP[L.name] : 0; }
const dcCell = v => rcell(MAPD.L.dc, DC.ix0 + v % DC.nx, DC.iy0 + Math.floor(v / DC.nx));
// Real depths: Kartverket 50 m depth model (open data), resampled to 100 m; gaps near land filled smoothly
const GEO_CONTOURS = '@include(data/geo-contours.b64)', CONTOUR_LEVELS = [5,10,20,30,50,100,150,200,300,500,800];
// true once the depth blocks are in (they are before the clock runs)
let DEPTH = null;
function decodeContours(){
  const next = varints(b64bytes(GEO_CONTOURS)), zz = v => (v % 2 ? -(v + 1) / 2 : v / 2), n = next(), out = CONTOUR_LEVELS.map(() => []);
  for (let k = 0; k < n; k++){ const li = next(), len = next(); let x = 0, y = 0; const q = []; for (let i = 0; i < len; i++){ x += zz(next()); y += zz(next()); const g = LG(x / 100, y / 100); q.push(g.x.toFixed(2) + ',' + g.y.toFixed(2)); } out[li].push('M' + q.join('L')); }
  return out.map(a => a.join(''));
}
// Land or water at p, for what is near the boats: the fine coast with its breakwaters (01d-coast.js, the chart packs' coast2, the
// truth since 04.10.2026) where a tile has it, else the 25 m mask (the packs must be in and the coast indexed, as they are round every
// boat and set: simAreaReady), and a harbour unit's block and fill; off the tiles with detail the national core's 200 m. Off the
// frame is land, so nothing sails off it.
function isLand(p){
  if (!(p.x >= MAPB.x0 && p.y >= MAPB.y0 && p.x < MAPB.x1 && p.y < MAPB.y1)) return true;
  if (!mapSimAt(p)) return isLandFar(p);
  return (landNat0(p) || onUnitGround(p)) && !inHarbourPocket(p);
}
// the coast's own land at p on a tile with detail: the fine coast, else the 25 m mask
function landNat0(p){ const c = coastAt(p); if (c >= 0) return c > 0; const L = MAPD.L.mask; return rcell(L, Math.floor(p.x / L.c), Math.floor(p.y / L.c)) === 1; }
// The land a boat cannot sail over in a harbour either (tilbakemelding #133 and #137, 17.11.2026): the coast's own land and its
// breakwaters, without a harbour unit's block and fill and the pockets in front of the quays (the berths and the way out lie there).
// groundCheck skipped everything within 600 m of a harbour point (inHarbour: the harbours are dredged), the land too, so a boat off
// her line there sailed over an island or through a mole and was stopped only on the first land outside, 600 m out. Off the tiles
// with detail (the national core's 200 m) nothing: too coarse for a harbour
const NAUST_FREE = 0.4;   // km round Father's naust where the harbour's land is left to the way in, as before (groundCheck)
function isLandHarbour(p){
  if (!(p.x >= MAPB.x0 && p.y >= MAPB.y0 && p.x < MAPB.x1 && p.y < MAPB.y1) || !mapSimAt(p)) return false;
  return landNat0(p) && !inHarbourPocket(p);
}
// for what looks far (the fetch rays, the local fleet, the grounds' stock): the national core only, land at 200 m
function isLandFar(p){
  if (!(p.x >= MAPB.x0 && p.y >= MAPB.y0 && p.x < MAPB.x1 && p.y < MAPB.y1)) return true;
  const L = farL('land', p); return !L || rcell(L, Math.floor(p.x / L.c), Math.floor(p.y / L.c)) === 1;
}
// for the screens (a tap on the chart, the route editor): the 25 m mask if its pack is in, else the core's 200 m and the pack is
// asked for; never part of the simulation
function isLandUI(p){ if (mapSimAt(p) && !mapReadyAt(p, 0)){ mapNeed(p, 0).catch(e => console.error(e)); return isLandFar(p); } return isLand(p); }
// The water in front of a quay is water, whatever the 25 m mask makes of it: a harbour unit's dredged basin, and 50 m out from a
// designer's quay face (QUAYS, 07-harbours.js), which the coastline of the map data may have moved (Finnsnes: OpenStreetMap's
// coast of 2026 lies 30-45 m out from the face drawn from the pictures, phase K5 of the coast plan)
const POCKET = 50;
let QPOCK = null;
function inHarbourPocket(p){ const x = p.x * 1000, z = p.y * 1000; if (!harbourNear(x, z)) return false; const c = HCELL.get(Math.floor(x / 200) * 65536 + Math.floor(z / 200)); return !!c && pocketHit(c.U, c.Q, x, z); }
// the units and quay pockets within 200 m of each 200 m cell (harbourNear builds it): with the coast's receivers there are some 160 faces,
// and a point near one harbour looked at all of them
// whether x, z (m) lies within 200 m of a harbour unit or a quay pocket: a set of 200 m cells, so the ground and the sea far from the
// harbours skip the loops over them (the 3D view asks for every point of its meshes and every step of the shadows)
let HNEAR = null; const HCELL = new Map();
function harbourNear(x, z){
  if (!HNEAR){ HNEAR = new Set(); const add = (cx, cz, o, k) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++){ const key = (Math.floor(cx / 200) + a) * 65536 + Math.floor(cz / 200) + b; HNEAR.add(key);
      let c = HCELL.get(key); if (!c) HCELL.set(key, c = {U:[], Q:[]}); c[k].push(o); } };
    for (const U of UNITA) add(U.o[0], U.o[1], U, 'U'); for (const f of qPockets()) add(f.x, f.z, f, 'Q'); }
  return HNEAR.has(Math.floor(x / 200) * 65536 + Math.floor(z / 200));
}
function qPockets(){ if (!QPOCK){ QPOCK = []; for (const pid in QUAYS) for (const kind in QUAYS[pid]) if (!UNITS[pid]) QPOCK.push(quayFace(pid, kind)); } return QPOCK; }
function pocketHit(US, QS, x, z){
  for (const U of US){ const R = U.y ? 140 : 60; if (Math.abs(x - U.o[0]) > R || Math.abs(z - U.o[1]) > R) continue; const [lx, lz] = unitL(U, x, z), g = ugeo(U); if (lz > 0 && lz <= g.basinZ && Math.abs(lx) <= g.basinX) return true; }
  for (const f of QS){ const dx = x - f.x, dz = z - f.z, s = dx * f.ux + dz * f.uz, t = dx * f.nx + dz * f.nz; if (t > 0 && t <= POCKET && Math.abs(s) <= f.hl + 4) return true; }
  return false;
}
// the same for the pockets near a box of km only (the chart asks for every pixel): null when there are none, else 1 in a pocket, 2 on
// a unit's block or fill (land on the chart), 0 elsewhere
function pocketsIn(x0, y0, x1, y1){
  const m = 0.2, near = (x, z) => x / 1000 > x0 - m && x / 1000 < x1 + m && z / 1000 > y0 - m && z / 1000 < y1 + m;
  if (!UNITA.some(U => near(U.o[0], U.o[1])) && !qPockets().some(f => near(f.x, f.z))) return null;
  // per point only the units and pockets of its 200 m cell (HCELL): with the coast's 160 units a chart tile of the whole country
  // looked at all of them for every pixel (05.10.2026)
  return (x, y) => { const X = x * 1000, Z = y * 1000; if (!harbourNear(X, Z)) return 0; const c = HCELL.get(Math.floor(X / 200) * 65536 + Math.floor(Z / 200)); if (!c) return 0;
    if (pocketHit(c.U, c.Q, X, Z)) return 1;
    for (const U of c.U){ if (Math.abs(X - U.o[0]) > 120 || Math.abs(Z - U.o[1]) > 120) continue; const [lx, lz] = unitL(U, X, Z); if (groundOut(U, lx, lz) === 0) return 2; } return 0; };
}
function legClear(a, b){
  const d = dist(a, b), n = Math.max(1, Math.ceil(d / 0.04));
  for (let i = 1; i < n; i++){
    const t = i / n;
    if (isLand({x:a.x + (b.x - a.x) * t, y:a.y + (b.y - a.y) * t})) return false;
  }
  return !coastSegHit(a, b);   // and nothing thinner than the samples' step in between (01d-coast.js)
}
// legClear remembered per leg, for what draws the draft at every frame (ui/03-map.js renderDyn, five times a second, and the route
// panel's estimate, ui/04-panels-instruments.js; 07.11.2026: Bodø–Husøy, 37 legs, was some 8 500 isLand a frame on a phone). The
// answer stands while the map under it is the same: it is forgotten when a pack comes in (the leg may be read there now), a tile's fine
// coast is indexed (isLand reads the 25 m mask until then) or the vec tiles change (the harbour units). A leg whose pack is not in
// throws as before and is not remembered
const LCM = {v:'', m:new Map()};
function legClearMemo(a, b){
  const v = COAST.built + '|' + (MAPD.fetched + MAPD.cached) + '|' + (typeof VEC !== 'undefined' ? VEC.ver : 0);
  if (LCM.v !== v){ LCM.v = v; LCM.m.clear(); }
  const k = a.x.toFixed(5) + ',' + a.y.toFixed(5) + '|' + b.x.toFixed(5) + ',' + b.y.toFixed(5);
  let r = LCM.m.get(k); if (r !== undefined) return r;
  // (or over a sealed harbour's own fill, which its way out crosses: 07-harbours.js quayLandLeg, 08.11.2026)
  r = legClear(a, b) || (typeof quayLandLeg === 'function' && quayLandLeg(a, b)); if (LCM.m.size > 4000) LCM.m.clear(); LCM.m.set(k, r); return r;
}

const PORTS = [
  // the fish plants are where Råfisklaget lists landings on Senja and at Sommarøy and Brensholmen, each with the harbour unit and its bunker station (07-harbours.js); Finnsnes has a net loft and gear dealers but no plant and no ice chute (the tackle shop sells bagged ice).
  // The harbour point lies just off the plant's quay (Finnsnes: the quay by the net loft, south of the bridge); the quays themselves are QUAYS in 07-harbours.js.
  {id:'finnsnes', name:'Finnsnes', xy:[56.035,53.611], shore:[56.066,53.623], pier:false, fuel:true, ice:false, mottak:false, pf:1, home:true, sted:'butikk verft'},
  {id:'botnhamn', name:'Botnhamn', xy:[53.288,23.495], shore:[53.285,23.527], pier:true, fuel:true, ice:true, mottak:true, pf:1.0},
  {id:'husoy', name:'Husøy', xy:[43.803,19.676], shore:[43.783,19.692], pier:true, fuel:true, ice:true, mottak:true, pf:1.03},
  {id:'senjahopen', name:'Senjahopen', xy:[36.807,25.119], shore:[36.791,25.09], pier:true, fuel:true, ice:true, mottak:true, pf:1.02},
  {id:'gryllefjord', name:'Gryllefjord', xy:[20.319,39.836], shore:[20.309,39.867], pier:true, fuel:true, ice:true, mottak:true, pf:0.97},
  // Sommarøy and Brensholmen: the berth is on the water side of the OpenStreetMap quay nearest the largest industrial building (not checked against pictures)
  {id:'sommaroy', name:'Sommarøy', xy:[56.761,9.545], shore:[56.736,9.511], pier:true, fuel:true, ice:true, mottak:true, pf:1.0},
  {id:'brensholmen', name:'Brensholmen', xy:[58.589,12.628], shore:[58.626,12.649], pier:true, fuel:true, ice:true, mottak:true, pf:0.99},
  {id:'torsken', name:'Torsken', xy:[21.856,42.58], shore:[21.863,42.548], pier:true, fuel:true, ice:true, mottak:true, pf:0.99},
  {id:'frovag', name:'Frovåg', xy:[19.651,71.922], shore:[19.607,71.915], pier:true, fuel:true, ice:true, mottak:true, pf:0.98},
  // Vangshamn, Father's home (Jonas 08.10.2026: «nærmere botnhamn, jeg tenker vi legger naustet i vangshamn på senja»): the sheltered
  // bay south of the village (exposure 0.2, 30 m of water), 5.7 km from the plant in Botnhamn; nothing is sold here (07c-naust.js). From
  // step 289 (26.12.2026) by the shore Vangsstranda, 1.8 km north-east along the village's road and as open as before: by Kartverket's
  // chart the bay dries 300 m out at the lowest tide, and no boat got out from a quay there (docs/planer/dybde-naer-land.md)
  {id:'vangshamn', name:'Vangshamn', xy:[59.028,26.698], shore:[58.962,26.642], pier:false, fuel:false, ice:false, mottak:false, pf:1}
].map((p, i) => ({...p, i, xy:LGa(p.xy), shore:LGa(p.shore), p:LG(p.xy[0], p.xy[1]), coast:LG(p.shore[0], p.shore[1])}));
// A harbour's name on the chart and in lists: a plant is its place and what such a place is called (Jonas 08.10.2026: «Alle mottak må
// hete stedet + fiskemottak/mottak eller andre variasjoner av hva et fiskemottak kan kalles»), by its look where it has a harbour unit
// (b and d, the old ones: fiskebruk) and otherwise by the id, the same every time; the yards and shops carry theirs already (06c-steder.js).
// The prose keeps the place («til mottaket i Botnhamn»).
const PLANT_WORD = ['fiskemottak', 'mottak', 'fiskemottak', 'fiskebruk'];
function portLabel(p){
  if (!p || !p.mottak) return p ? p.name : '';
  if (p.label) return p.label;
  const U = typeof UNITS !== 'undefined' && UNITS[p.id]; let h = 0; for (const ch of p.id) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return (p.label = p.name + ' ' + (U && (U.v === 'b' || U.v === 'd') ? 'fiskebruk' : PLANT_WORD[h % PLANT_WORD.length]));
}
// what kind of place a harbour is, for its sign on the chart: 'mottak', 'verft' (Finnsnes too, with its boat hall), 'butikk', 'naust'
// (Father's home without trade) or '' (any other)
const portKind = p => p.mottak ? 'mottak' : /verft/.test(p.sted || '') ? 'verft' : /butikk/.test(p.sted || '') ? 'butikk' : p.id === HOME0 ? 'naust' : '';
// where Father's naust stands when the game has no home of its own (a new game picks one, ui/08c-start.js; older games are moved here)
const HOME0 = 'vangshamn';
// the rorbuer along the coast (07d-rorbu.js) are places you lie at too, but not harbours: portById knows them, PORTS does not
const RBID = new Map();
// (and the berths in the coast's harbours, 07e-havn.js, through PORTX)
let PORTX = null;
const portById = id => PORTS.find(p => p.id === id) || RBID.get(id) || (PORTX ? PORTX(id) : undefined);
// ===== the harbour unit (02.10.2026) =====
// One quay with the fish plant, the crane, the forklift, the ice silo and the bunker station, built in Blender
// (tools/harbour/kaimottak.py, data/harbour-unit.b64) and set down in every harbour with a plant; Finnsnes keeps its quay. Its frame:
// x along the face, y up from mean sea level, z out to the water. o is the middle of the face (metres), u the way along it, and the
// water is on n = (-u.z, u.x). The quay is a block of 54.8 x 24.4 m with straight walls down to 9 m below mean sea level; the basin
// in front is dredged to 6.6 m, which is 5 m at the lowest tide (TIDE_C adds up to 1.55 m), so the deepest coastal boat (kyst21,
// 3.4 m) lies afloat. The landing berth is round x = -5, where the crane and the ice chute reach, the bunker berth round x = 16.5 by
// the pump. The face lies on the plant's quay in QUAYS (the designer's), slid along it to stand on the most land with clear water in
// front (Husøy 12 m, Frovåg 14 m); Sommarøy and Brensholmen, which have no marked quay, by a search near the harbour point for the
// most land under the block and clear water in front. The landing berth stays within 25 m of the harbour point. Husøy (the user's
// wish 03.10.2026): the face on the line of the plant's sea walls in OpenStreetMap and parallel to its buildings, so the block stands
// on the shore, not out in the water.
// The fill behind the block (Jonas 04.10.2026: «det er viktig at fiskemottaket ser ut som det hører hjemme med omgivelsene»): where
// the shore lies back from the block, the ground goes on at the deck's height in to the land, so there is no water behind the quay.
// f is its outline in the unit's frame (lx, lz pairs, m): from the block's back to 3 m into the 3D ground's solid land (0.5 m and up
// for 10 m on), measured along every metre of the back from the view's packs (04.10.2026) where that land is within 70 m, at least
// 4 m deep all along the back (where the shore turns away at a corner, the block's back wall stands on that apron), simplified to 1 m.
// Its sides slope down to the seabed (view3d.js unitTerr); in the simulation it is land, as the block is.
// v is the plant that stands on it and c its colours (tools/harbour/mottak.py), set for the whole coast by what each takes in
// (06b-coastports.js plantLooks); s a shop's unit, y a yard's (06c-steder.js)
const UNIT = {E:27.4, B:24.4, bot:-9, basinX:33.4, basinZ:26, dredge:6.6, berth:{main:[-5, 24], bunker:[16.5, 23]}};
// A yard's unit is a big one (Jonas 08.10.2026: «Du må lage verftet slik at den kan ta opp de aller største båtene også»): the biggest vessel,
// the pelagic seiner, is 75 m long, 15.5 m abeam and draws 7.5 m, and the lift has to go down under her keel and out to the sides. So a face of
// 120 m, a deck 34 m deep, a basin dredged to 13 m below chart datum (about 11.5 m at the lowest tide; the lift's deck lies 7.5 m + 0.65 m under
// the water for her, 0.8 m lower while it is let down, and its girders reach 1.5 m deeper), the main berth long enough for her and the bunker berth east of the lift. Units
// with y set (tools/harbour/verft.py y; 06c-steder.js) use these, the others UNIT: ugeo(U).
const UNIT_Y = {E:60, B:34, bot:-14, basinX:66, basinZ:44, dredge:13, berth:{main:[-20, 90], bunker:[30, 40]}};
// A plant that takes the ocean vessels over 54 m has a longer quay (steg 325, 29.12.2026: the trawler of 60 m and the seiner of 75 m stuck out 8 and 15 m
// past the end of it; the register's quays there are 74 to 251 m): 11 m more at either end, the plant and its berths as they are. l is set in
// 06b-coastports.js from the quay rule (portWhy).
const UNIT_L = {...UNIT, E:38.4, basinX:44.4};
// A small yard's (steg 326, 29.12.2026: a boat of up to 21 m, core/06c-steder.js YARD_SMALL): a face of 68 m and a deck 34 m deep; its west end is the
// slipway or the dock under the boat hoist (tools/harbour/verft.py v, w), so the main berth lies in the middle and the fuel berth east of it
const UNIT_V = {...UNIT, E:34, B:34, basinX:40, berth:{main:[-1.5, 24], bunker:[21, 24]}};
const ugeo = U => U && U.y ? UNIT_Y : U && U.vs ? UNIT_V : U && U.l ? UNIT_L : UNIT;
function unitLong(U){ U.l = 1; const e = UNIT_L.E; if (U.f) U.f = U.f.map((v, i) => i % 2 || Math.abs(v) !== UNIT.E ? v : Math.sign(v) * e); }
// where a vessel of length L lies along a unit's face for a berth: in the middle of it, moved in only so far that she does not stick out past
// the quay's end; how far (m) from the berth's middle. (Up to half a metre past it is left as it is: nobody sees it, and the autoliner moved 0.6 m
// for 0.3 had no way out of the plant on Røst)
const UNIT_END = 0.3, UNIT_OVER = 0.5;
function unitAlong(U, kind, L){ const g = ugeo(U), b = g.berth[kind]; if (!b || Math.abs(b[0]) + L / 2 - g.E <= UNIT_OVER) return 0; const r = Math.max(0, g.E - L / 2 - UNIT_END); return clamp(b[0], -r, r) - b[0]; }
const UNITS = {
  botnhamn:{o:[53282.5, 23499.9], u:[-0.993, -0.116], f:[27.4,-24.4, 27.4,-70.9, 12,-65.9, 9,-61.4, 7,-28.4, -27.4,-28.4, -27.4,-24.4]}, husoy:{o:[43788.5, 19672.7], u:[-0.12, -0.993], f:[27.4,-24.4, 27.4,-28.4, -27.4,-28.4, -27.4,-24.4]}, senjahopen:{o:[36807.1, 25112.1], u:[0.876, -0.483], f:[27.4,-24.4, 27.4,-35.9, 9,-46.4, -2,-28.4, -9,-28.4, -27.4,-39.4, -27.4,-24.4]},
  gryllefjord:{o:[20312.3, 39841.9], u:[-0.947, -0.32], f:[27.4,-24.4, 27.4,-28.4, -27.4,-28.4, -27.4,-24.4]}, sommaroy:{o:[56736.6, 9544.3], u:[-0.707, -0.707], f:[27.4,-24.4, 27.4,-28.4, -27.4,-28.4, -27.4,-24.4]}, brensholmen:{o:[58576.6, 12633.9], u:[-0.766, -0.643], f:[27.4,-24.4, 27.4,-80.4, 12,-59.4, 8,-47.9, 7,-38.9, -7,-28.4, -27.4,-28.4, -27.4,-24.4]},
  torsken:{o:[21862.9, 42573.6], u:[0.977, 0.215], f:[27.4,-24.4, 27.4,-32.9, 4,-28.4, -27.4,-28.4, -27.4,-24.4]}, frovag:{o:[19637.0, 71900.4], u:[0.189, -0.982], f:[27.4,-24.4, 27.4,-47.9, 13,-47.4, -10,-43.4, -21,-65.4, -24,-69.9, -27.4,-71.9, -27.4,-24.4]}
};
for (const k in UNITS){ const U = UNITS[k], l = Math.hypot(U.u[0], U.u[1]); U.id = k; U.u = LGu(U.o, [U.u[0] / l, U.u[1] / l]); U.o = LGm(U.o); U.n = [-U.u[1], U.u[0]]; }
const UNITA = Object.values(UNITS);
// the unit's frame and the world (metres)
const unitW = (U, lx, lz) => [U.o[0] + U.u[0] * lx + U.n[0] * lz, U.o[1] + U.u[1] * lx + U.n[1] * lz];
const unitL = (U, x, z) => { const dx = x - U.o[0], dz = z - U.o[1]; return [dx * U.u[0] + dz * U.u[1], dx * U.n[0] + dz * U.n[1]]; };
// how far (m) lx, lz in a unit's frame lie outside its block, outside its fill (Infinity without one) and outside both: 0 on it
const blockOut = (lx, lz, g = UNIT) => Math.hypot(Math.max(0, Math.abs(lx) - g.E), Math.max(0, -g.B - lz, lz));
function fillOut(U, lx, lz){
  const f = U.f; if (!f) return Infinity;
  let inside = false, d2 = Infinity;
  for (let i = 0, j = f.length - 2; i < f.length; j = i, i += 2){
    const ax = f[j], az = f[j + 1], ex = f[i] - ax, ez = f[i + 1] - az;
    if ((az > lz) !== (f[i + 1] > lz) && lx < ax + (lz - az) * ex / ez) inside = !inside;
    const t = clamp(((lx - ax) * ex + (lz - az) * ez) / (ex * ex + ez * ez || 1), 0, 1), dx = lx - ax - ex * t, dz = lz - az - ez * t;
    d2 = Math.min(d2, dx * dx + dz * dz);
  }
  return inside ? 0 : Math.sqrt(d2);
}
const groundOut = (U, lx, lz) => Math.min(blockOut(lx, lz, ugeo(U)), fillOut(U, lx, lz));
// whether p (km) is on a unit's block or fill
function onUnitGround(p){
  const x = p.x * 1000, z = p.y * 1000; if (!harbourNear(x, z)) return false;
  // harbourNear indexes each unit in its own 200 m cell and all eight
  // neighbours. Both cutoffs below fit within that one-cell margin.
  const c = HCELL.get(Math.floor(x / 200) * 65536 + Math.floor(z / 200));
  for (const U of c.U){ const R = U.y ? 200 : 120; if (Math.abs(x - U.o[0]) > R || Math.abs(z - U.o[1]) > R) continue; const [lx, lz] = unitL(U, x, z); if (groundOut(U, lx, lz) === 0) return true; }
  return false;
}
// whether a point (m) is on a unit's block or fill, within m metres of it, or in its basin (the pack's piers, slabs and roads under a unit are dropped,
// 08.10.2026: a pier through the quay of Engenes and Lauksletta)
function unitCovers(x, z, m){
  if (!harbourNear(x, z)) return false;
  for (const U of UNITA){ const R = U.y ? 200 : 120; if (Math.abs(x - U.o[0]) > R || Math.abs(z - U.o[1]) > R) continue; const [lx, lz] = unitL(U, x, z), g = ugeo(U);
    if (groundOut(U, lx, lz) <= m || (Math.abs(lx) <= g.basinX && lz >= 0 && lz <= g.basinZ)) return true; }
  return false;
}
// a short bridge (under 80 m) that lies under a harbour unit or a site is not there: the unit stands on a filled quay, and a small
// bridge in the map's data would hang over the plant or the berth (Jonas 08.10.2026). extra(x, z): another place test (view3d.js onSite)
function bridgeUnderUnit(br, extra){
  if (br[1] >= 80) return false;
  for (let i = 4; i + 1 < br.length; i += 2) if (unitCovers(br[i], br[i + 1], 6) || (extra && extra(br[i], br[i + 1]))) return true;
  return false;
}
function portApproach(pt){
  let best = null;
  for (let r = 0.15; r <= 0.7; r += 0.05) for (let a = 0; a < 360; a += 7.5){
    const q = {x:pt.p.x + Math.sin(a * Math.PI / 180) * r, y:pt.p.y - Math.cos(a * Math.PI / 180) * r};
    if (isLand(q) || !legClear(q, pt.p)) continue;
    const sc = coastDist(q) - r * 0.6; if (!best || sc > best.sc) best = {x:q.x, y:q.y, sc};
  }
  return best ? {x:Math.round(best.x * 1000) / 1000, y:Math.round(best.y * 1000) / 1000} : null;
}

const GROUNDS = [
  {name:{no:'Havet nord for Husøy', en:'Offshore north of Husøy'}, xy:[44.05,8.35], r:6, sp:{torsk:1.0, sei:0.7, hyse:0.6, lange:0.25, brosme:0.2}},
  {name:{no:'Utenfor Mefjorden', en:'Off Mefjorden'}, xy:[32.35,18.65], r:5.5, sp:{torsk:0.9, sei:0.8, hyse:0.45, lange:0.4, brosme:0.3}},
  {name:{no:'Vest av Gryllefjord', en:'West of Gryllefjord'}, xy:[9.15,39.15], r:6.5, sp:{torsk:1.0, sei:0.6, hyse:0.5, lange:0.5, brosme:0.5}},
  {name:{no:'Malangsgapet', en:'Malangen mouth'}, xy:[59.65,19.35], r:4, sp:{torsk:0.55, sei:0.9, hyse:0.45, lange:0, brosme:0.1}},
  {name:{no:'Gisundet nord', en:'North Gisundet'}, xy:[57.25,44.35], r:1.6, sp:{torsk:0.25, sei:0.5, hyse:0.15, lange:0, brosme:0}},
  {name:{no:'Solbergfjorden', en:'Solbergfjorden'}, xy:[47.45,66.05], r:2.5, sp:{torsk:0.35, sei:0.35, hyse:0.3, lange:0, brosme:0}}
].map((g, i) => ({...g, i, xy:LGa(g.xy), p:LG(g.xy[0], g.xy[1])}));
[[0.15,0.12,0.1],[0.2,0.1,0.08],[0.15,0.15,0.12],[0.25,0,0.05],[0.2,0,0],[0.2,0,0.02]].forEach((v, i) => Object.assign(GROUNDS[i].sp, {lyr:v[0], uer:v[1], kveite:v[2]}));

