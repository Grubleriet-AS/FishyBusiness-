"""The shore beside a harbour unit in 3D (tilbakemelding #841, 08.12.2026): a snekke on her way in to the plant's quay at Træna ran
with her side up onto ground the 3D view drew beside the quay, where the chart and the simulation have sea 3 m deep. unitTerr
(view3d/03-berths-naust.js) lifted the low ground round a unit towards the deck's height ("the low land round them is raised over the
highest tide"), and the foreshore the shore's profile draws in the sea (terrRaw: 2 m on the chart's coast line, falling 1 in 3 out from
it) was low ground too: 5-7 m out from the line, where the way in runs, it stood up to 2.3 m over the sea.
Now the lift is only on the chart's land (or where its fine coast is not in), and the sea is left as the shore's profile has it.
Checks, at Træna (the snekke's way in, as «Fortøy» finds it) and round the units at Bergen, Bodø and Båtsfjord (spot checks along the coast):
- on the way in, the 3D ground under her hull (middle and sides) stands no more than 0.5 m over mean sea level (2.33 m before);
- round the unit, where the chart has sea, the ground is not raised over the shore's profile (or the fill's side slope);
- round the unit, the chart's land under the deck's height is still raised as before (the reason for the lift).
Needs the whole coast (Træna and the others are outside Senja). One fresh page a place. Prints OK or FEIL per check.
Seen red before the fix (the build without it): the way in at Træna 2.33 m at her port side (0.44 m after, the shore's own profile), and
213 of 504 sea points round the unit raised, up to 1.9 m (none after); Bergen, Bodø and Båtsfjord were red as well (a first version of the
check, which left out the fill's slope only within 5 m of it: 67, 292 and 106 points), and are green after.
KYST_KAISTRAND=Træna runs one place."""
import asyncio, json, os, sys
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# (the plant with a unit nearest each place: Træna, then spot checks south, middle and north)
PLACES = [('Træna', 66.4952, 12.0870, True), ('Bergen', 60.3990, 5.3180, False), ('Bodø', 67.2870, 14.3790, False), ('Båtsfjord', 70.6349, 29.7230, False)]

GO = """async ([lat, lon]) => { const q = P(lat, lon); let best = null;
  for (const pt of PORTS){ if (!UNITS[pt.id]) continue; const d = dist(pt.p, q); if (!best || d < best.d) best = {pt, d}; }
  if (!best || best.d > 15) return null; const H = best.pt; await mapNeed(H.p, MAPD.simR); const b = S.boat;
  if (b.type !== 'snekke'){ b.type = 'snekke'; if (G3.vesselChanged) G3.vesselChanged(); }
  b.status = 'port'; b.port = H.id; b.berth = 'main'; b.v = 0; S.plan = null; S.draft = []; b.pos = {x:H.p.x, y:H.p.y};
  vecWant(H.p.x - 3, H.p.y - 3, H.p.x + 3, H.p.y + 3);
  S.t = Math.round((Date.UTC(2027, 5, 15, 12) - EPOCH) / 6e4); WX_FORCE = {w:2, d:200}; if (!G3.isActive()) G3.show(true); return {id:H.id, name:H.name}; }"""
READY = "(() => { const b = S.boat.pos, F = 3; return VEC.wait.size === 0 && coastFine(b) && !!coastIndexAt(b, false) && mapPacksIn('vec', b.x - F, b.y - F, b.x + F, b.y + F).every(pk => VEC.tiles.has(pk.tile[0] + ':' + pk.tile[1])); })()"
# the way in as «Fortøy» finds it (ui/10c-dock.js moorGo: leiaRoute to the harbour point from the start of its way in), its last legs and the
# way along the quay to the berth (berthPath), with the 3D ground under her middle and her sides every 2 m
WAY = """async (id) => { const D = G3._debug, H = portById(id), app = approachPath(H), bp = berthPose(id, 'snekke'), B = VESSELS.snekke.beam;
  const res = await leiaRoute({x:app[0].x, y:app[0].y}, {x:H.p.x, y:H.p.y}, null, id); if (res.why) return {why:res.why[0]};
  const W = res.wps.slice(-4), legs = W.concat(bp ? berthPath(W[W.length - 1], bp).slice(1) : []); let mx = -99, at = null, n = 0;
  for (let i = 0; i < legs.length - 1; i++){ const a = legs[i], c = legs[i + 1], m = Math.max(1, Math.ceil(dist(a, c) / 0.002)), hd = Math.atan2(c.x - a.x, -(c.y - a.y)), cs = Math.cos(hd), sn = Math.sin(hd);
    for (let k = 0; k <= m; k++) for (const ab of [-0.5, 0, 0.5]){ const x = (a.x + (c.x - a.x) * k / m) * 1000 + cs * ab * B, z = (a.y + (c.y - a.y) * k / m) * 1000 + sn * ab * B, h = D.terrH(x, z);
      if (h > -0.3) n++; if (h > mx){ mx = h; at = [Math.round(x), Math.round(z), ab, +D.terrRaw(x, z).toFixed(2)]; } } }
  return {legs:legs.length, n, mx:+mx.toFixed(2), at}; }"""
# a ring round the unit's block and fill, 2 m apart out to 45 m (UNIT_LIFT), outside its basin's reach: where the chart has sea, the ground
# against the shore's profile (terrRaw) or the fill's side sloping 1 in 1.6 down from the deck (UNIT_TOP - 0.62 dF), whichever is higher;
# where the chart has land under the deck's height, whether it is raised
RING = """(id) => { const D = G3._debug, U = UNITS[id], g = ugeo(U), o = {sea:0, up:0, upMax:0, upAt:null, land:0, lifted:0, unk:0};
  for (let lx = -g.E - 45; lx <= g.E + 45; lx += 2) for (let lz = -g.B - 45; lz <= 45; lz += 2){
    const dB = blockOut(lx, lz, g), dF = fillOut(U, lx, lz), dG = Math.min(dB, dF); if (dG < 1 || dG > 44) continue;
    if (lz >= 0 && Math.hypot(Math.max(0, Math.abs(lx) - g.basinX), Math.max(0, lz - g.basinZ)) < 22) continue;   // the basin and its rise
    const w = unitW(U, lx, lz), c = coastAtIf({x:w[0] / 1000, y:w[1] / 1000}), raw = D.terrRaw(w[0], w[1]), h = D.terrH(w[0], w[1]); if (raw !== raw || h !== h) continue;
    if (c < 0){ o.unk++; continue; }
    if (c === 0){ o.sea++; const up = h - Math.max(raw, QTOP - 0.05 - 0.62 * dF); if (up > 0.05){ o.up++; if (up > o.upMax){ o.upMax = +up.toFixed(2); o.upAt = [Math.round(lx), Math.round(lz), +raw.toFixed(2), +h.toFixed(2)]; } } }
    else if (raw < 2.2 && dG < 25){ o.land++; if (h > raw + 0.05) o.lifted++; } }
  return o; }"""


async def main():
    only = os.environ.get('KYST_KAISTRAND')
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        for name, lat, lon, way in PLACES:
            if only and name != only: continue
            ctx = await br.new_context(viewport={'width': 800, 'height': 600}); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME3D_MIN)
            H = await pg.evaluate(GO, [lat, lon])
            if not H: print('(%s: no plant with a unit near; the whole coast is needed)' % name); await ctx.close(); continue
            try: await pg.wait_for_function(READY, timeout=150000)
            except Exception: check(False, '%s: the coast came in within 150 s' % name); await ctx.close(); continue
            await pg.wait_for_function("G3.isActive()", timeout=120000); await pg.wait_for_timeout(12000)
            if way:
                w = await pg.evaluate(WAY, H['id']); print(name, 'way', json.dumps(w))
                check(w.get('mx') is not None and w['mx'] <= 0.5, '%s: the snekke\'s way in to the quay: the 3D ground under her hull stands no more than 0.5 m over the sea' % name, w)
            r = await pg.evaluate(RING, H['id']); print(name, H['id'], 'ring', json.dumps(r))
            check(r['sea'] > 0 and r['up'] == 0, '%s (%s): round the unit, the sea the chart has is not raised over the shore\'s profile' % (name, H['id']), r)
            check(r['land'] == 0 or r['lifted'] >= r['land'] * 0.8, '%s: round the unit, the low land is still raised to the deck' % name, '%d of %d' % (r['lifted'], r['land']))
            await ctx.close()
        check(not errs, 'no page errors', errs[:3])
        await br.close()

asyncio.run(main())
