// ---------- the seabird feeding flocks (steg 182, docs/planer/radar.md R2) ----------
// Jonas 01.12.2026: «Kjør, men husk at fugler må vises på en realistisk måte i 3d visningen med gode animasjoner og oppførsel som virker
// ekte basert på den virkelige verden.» Seabirds gather where fish drive their prey to the surface: the mackerel in summer, the saithe
// and the herring. A flock here stands where the fish model (density) has those near the surface, so a flock seen on the radar or by eye
// is worth going to (the measurement: tests/fugletest.py). The flocks are a function of the world clock and the place alone: every
// player sees the same flock at the same time, and the clock runs on while the game is closed (WCLOCK). The radar sees them
// (ui/03h-radar.js), the 3D view draws the birds (view3d/19-wildlife-npc.js).
// The cells: FUGL.cell km squares on the world grid; each has a flock in a slot of FUGL.T hours when the hash of the cell and the slot
// falls under the chance its surface fish give; the flock begins somewhere in the slot and lasts FUGL.life of it (feeding flocks over
// a school last from minutes to an hour or so), drifting with the schools (schoolHeading). Feeding by day only.
const FUGL = {
  cell:1.6,          // km
  T:1.2,             // game hours a slot
  life:[0.1, 0.6],   // the share of the slot a flock lasts: 7-43 game minutes (a flock over a dense school lasts minutes, 4-8 in Barkley
                     // Sound, sora.unm.edu MO 39-2; over looser prey longer, Hoffman et al. 1981, The Auk 98)
  // a flock where the surface fish stand thicker than round about: the ratio of the fish at the place to the mean of four points
  // FUGL.ring km off (R0 where a flock begins to be likely, R1 where it is likeliest), and at least FUGL.F0 kg an hour (the measurement
  // of 01.12.2026: with fixed limits the flocks stood everywhere, since the herring alone gives 160 kg an hour off Senja in January)
  ring:2.4, R0:1.25, R1:2.0, F0:0.8,
  pmax:0.45,         // the chance at the most
  drift:0.6,         // km an hour the flock moves with the school
  SURF:{makrell:1, sei:0.8, sild:1},   // the species that bring the birds, and how much (the saithe stand deeper than the mackerel)
};
// the surface fish at p for the birds (on the heat map's scale, kg an hour for one jig): the species near the surface, each weighed by
// FUGL.SURF. Only what is the same for every player (the kontroll of steg 182: density reads the player's own S.stock, the first trip's
// bonus, and the coast with detail where its pack is in, so two players could get different flocks): the fish model's fields of the
// world clock (hotspot, school), the season and the place from the landing notes (fkAvail by the location, 03f-fiske.js), the species'
// own level (k, base), and the national core's land (isLandFar). den(sp, p, H): a stand-in fish model for the unit tests
function fuglFood(p, H, den){
  let F = 0;
  if (den){ for (const sp in FUGL.SURF){ let v = 0; try { v = den(sp, p, H) || 0; } catch (e){ v = 0; } F += 30 * FUGL.SURF[sp] * v; } return F; }
  if (isLandFar(p)) return 0;
  const T = denTime(H), q = {p, c:lokOfCell(p), d:80, E:0.5, skr:-1};
  for (const sp in FUGL.SURF){ const s = SPECIES[sp];
    const av = FK_SP[sp] ? fkAvail(sp, q, T) : T[sp].av;
    F += 30 * FUGL.SURF[sp] * 1.6 * s.k * s.base * 0.6 * hotspot(sp, p, H) * school(sp, p, H) * av; }
  return F;
}
// the species in a flock by the month (0-11) and the latitude, as shares that add up to 1 (FUGL_MIX, filled from the sources below)
function fuglMix(mo, lat, lon){
  const M = FUGL_MIX, out = {}; let s = 0;
  for (const k in M){ const r = M[k]; if (lat < r.lat[0] || lat > r.lat[1]) continue; if (r.west && lat < 61 && (lon == null ? 5 : lon) > r.west) continue; const w = r.mo[mo] || 0; if (w > 0){ out[k] = w; s += w; } }
  if (!s) return {maake:1};
  for (const k in out) out[k] /= s;
  return out;
}
// The species and when and where (a weight a month, January first, and the latitudes; the research of 01.12.2026, docs/planer/radar.md
// «Kildene for fuglene»): the gannet breeds from late March to early September in nine colonies from Runde north (snl.no/havsule, NINA
// 241), none in the Skagerrak, and spreads widely south in winter; the kittiwake breeds May-July mostly in the north and winters in the
// western Atlantic (SEAPOP, munin.uit.no 10037/26904); the common tern comes in May and leaves July-September, the arctic tern late May
// to August-September (snl.no); the herring and the great black-backed gulls are along the whole coast all year, and the wintering
// herring in the fjords of Troms draws «mainly gulls» (snl.no, PMC5493372).
const FUGL_MIX = {
  sule:   {mo:[0.15, 0.15, 0.5, 1, 1, 1, 1, 1, 0.8, 0.4, 0.2, 0.15], lat:[59.5, 71.5], west:6.5},   // northern gannet (havsule); south of 61° only west of 6.5° E (not the Skagerrak or the Oslofjord)
  krykkje:{mo:[0.05, 0.05, 0.2, 0.6, 1, 1, 1, 0.7, 0.4, 0.15, 0.05, 0.05], lat:[57.8, 71.5]},   // black-legged kittiwake (krykkje)
  terne:  {mo:[0, 0, 0, 0.1, 0.8, 1, 1, 0.8, 0.3, 0, 0, 0], lat:[57.8, 71.5]},              // common and arctic tern (makrellterne, rødnebbterne)
  maake:  {mo:[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], lat:[57.8, 71.5]},                      // herring gull and great black-backed gull
};
// the flocks within r km of p (grid km) at H (game hours): each {id, p, n (birds), mix, age (0-1 of its life), str (0-1), t0, t1 (game
// hours)}. Dark: none (the sun more than 6 degrees under). den: the fish model (density by default)
function fuglFlocks(p, H, r, den){
  const out = []; if (!p) return out;
  let dark = false; try { dark = sunAt(H, p).el < -6; } catch (e){ dark = false; } if (dark) return out;
  const C = FUGL.cell, i0 = Math.floor((p.x - r) / C), i1 = Math.floor((p.x + r) / C), j0 = Math.floor((p.y - r) / C), j1 = Math.floor((p.y + r) / C);
  let mo = 0, lat = 65, lon = 15; try { mo = gDate(H).getUTCMonth(); const ll = LL(p); lat = ll.lat; lon = ll.lon; } catch (e){}
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++){
    const id = (i * 73856093) ^ (j * 19349663), off = hash(id ^ 0x5bd1e995), k = Math.floor(H / FUGL.T + off), sh = h2(id, k);
    const L = FUGL.life[0] + (FUGL.life[1] - FUGL.life[0]) * h2(id, k + 303), t0 = (k - off) * FUGL.T + (1 - L) * FUGL.T * h2(id, k + 404), t1 = t0 + L * FUGL.T;
    if (H < t0 || H > t1) continue;
    if (sh >= FUGL.pmax) continue;   // (the cheap tests first: most cells have no flock in a slot)
    // where in the cell: the richest of six places in it, as the birds find the school (fuglSpot)
    const c0 = fuglSpot(id + '_' + k, id, k, i, j, t0, den);
    const str = fuglStr(id + '_' + k, c0, t0, den);
    if (!(str > 0) || sh >= FUGL.pmax * str) continue;
    // drifting with the school since it began
    let a = 0; try { a = schoolHeading('sei', c0, H); } catch (e){ a = 0; }
    const d = FUGL.drift * (H - t0); let q = {x:c0.x + Math.sin(a) * d, y:c0.y - Math.cos(a) * d}; if (!den && isLandFar(q)) q = c0;   // (never drifted onto land)
    if (Math.hypot(q.x - p.x, q.y - p.y) > r) continue;
    // (the birds: 37 on average and 2-543 in the one count found, not Norwegian; here 8 to about 120)
    const n = Math.round(8 + 110 * str * str * (0.4 + 0.6 * h2(id, k + 505)));
    out.push({id:'fl' + i + '_' + j + '_' + k, p:q, n, mix:fuglMix(mo, lat, lon), age:(H - t0) / (t1 - t0), str, t0, t1, hd:a});
  }
  return out;
}
// the place in cell (i, j) where slot k's flock stands: the richest in surface fish of six places in the cell (kept with the strength)
const FUGL_SPOT = new Map();
function fuglSpot(key, id, k, i, j, t0, den){
  if (!den && FUGL_SPOT.has(key)) return FUGL_SPOT.get(key);
  const C = FUGL.cell; let best = null, bf = -1;
  for (let q = 0; q < 6; q++){ const c = {x:(i + 0.12 + 0.76 * h2(id, k + 101 + q * 17)) * C, y:(j + 0.12 + 0.76 * h2(id, k + 202 + q * 17)) * C}, F = fuglFood(c, t0, den); if (F > bf){ bf = F; best = c; } }
  if (!den){ if (FUGL_SPOT.size > 4000) FUGL_SPOT.clear(); FUGL_SPOT.set(key, best); }
  return best;
}
// how strong a flock the place c0 gives at t0 (0-1): the surface fish against the four points round about (kept per cell and slot, so
// the fish model is asked once; at most 4 000 kept)
const FUGL_STR = new Map();
function fuglStr(key, c0, t0, den){
  if (!den && FUGL_STR.has(key)) return FUGL_STR.get(key);
  const F = fuglFood(c0, t0, den); let str = 0;
  // (the ring's points on land are left out: counted as no fish they made every flock by the shore look rich, the kontroll of steg 182)
  if (F >= FUGL.F0){ let m = 0, n = 0; for (let q = 0; q < 4; q++){ const a = q * Math.PI / 2 + 0.4, r = {x:c0.x + Math.cos(a) * FUGL.ring, y:c0.y + Math.sin(a) * FUGL.ring};
      if (!den && isLandFar(r)) continue; m += fuglFood(r, t0, den); n++; }
    if (n >= 2){ m = Math.max(0.5, m / n); str = Math.max(0, Math.min(1, (F / m - FUGL.R0) / (FUGL.R1 - FUGL.R0))); } }
  if (!den){ if (FUGL_STR.size > 4000) FUGL_STR.clear(); FUGL_STR.set(key, str); }
  return str;
}
// how many of each species in flock f (whole birds, at least one of the largest share)
function fuglCount(f){
  const o = {}; let left = f.n, best = null, bw = -1;
  for (const k in f.mix){ o[k] = Math.floor(f.n * f.mix[k]); left -= o[k]; if (f.mix[k] > bw){ bw = f.mix[k]; best = k; } }
  if (best) o[best] += left;
  return o;
}
