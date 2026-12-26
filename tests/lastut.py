"""The page loaded again just after she cast off, as a login does (tilbakemelding #520): the way out from the berth was only in the page's
memory (DYN.dep, core/16b-dyn.js dynAuto), so the line was laid straight from her where she lay with her bow to the shore, and she went
round in a circle over the shallows and the land by the quay before she found the way out. Now the berth is found again from the save (the
port her trail begins at), and the hands take her on along the way out. Father's old boat at four places along the coast (Sandshamn, by
Bergen, Bodø, Båtsfjord): she casts off, the game is saved a few seconds after, and the page is really loaded again; and the same after a game minute
played with the model off, as for a page that was away (at Sandshamn its way round a pier ended in a hairpin in the basin). Checks: she
is over no land and knocks against nothing, and loaded again at once she keeps within 20 m of the way out the first page laid (it was
30-38 m at Sandshamn, Bodø and Båtsfjord, with 120 readings over land and a knock at Sandshamn; by Bergen 12-16 m; the way can be laid anew some 14 m beside it at Sandshamn, by what boats lie there; after time away she
is where the minutes played put her, so there only the land and the knocks are checked).
The whole coast in the build is needed for all four (dist-vec, as tests/allesteder.py); without it only Bodø is sailed, and it says so. python3 tests/lastut.py (no 3D). Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

CASES = [(2, 0), (8, 0), (8, 1)]   # game seconds after she is under way, and game minutes played with the model off before the save
START = r"""async ([ll, secs, away]) => { TAB.held = true; WCLOCK.on = false; S.tut = 0; WX_FORCE = {w:3, d:225}; const b = S.boat, o = P(ll[0], ll[1]);
  const pt = PORTS.filter(q => portKind(q) === 'mottak').sort((a, c) => dist(a.p, o) - dist(c.p, o))[0]; await mapPreload([pt.p], [['sim', 3], ['chart', 3], ['vec', 1.5]]);
  b.type = 'trebat'; applyVessel(); b.fuel = BOAT.fuelCap; b.status = 'port'; b.port = pt.id; b.berth = 'naust'; b.pos = {x:pt.p.x, y:pt.p.y}; b.v = 0; b.dyn = null; S.jobs = []; S.trail = [{x:pt.p.x, y:pt.p.y, port:pt.id}]; for (const k in BERTHPOSE) delete BERTHPOSE[k];
  const from = {...(quayPos(b) || b.pos)}, kind = berthKind(b), naust = kind === 'naust'; let r = null;
  // (open water 1-4 km off she finds a way to)
  for (let k = 1, n = 0; k <= 4 && !(r && r.wps) && n < 12; k += 0.5) for (let a = 0; a < 6.28 && !(r && r.wps) && n < 12; a += 0.7){ const q = {x:pt.p.x + Math.cos(a) * k, y:pt.p.y + Math.sin(a) * k}; if (isLand(q) || depthF(q) < 10 || coastDist(q) < 0.3) continue; n++; r = await draftWay(from, q, naust ? null : pt.id, null, naust, pt.id); }
  if (!r || !r.wps) return {name:pt.name, kind, why:'no way out ' + JSON.stringify(r && r.why)};
  S.plan = {wps:r.wps.map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true})), idx:0, speed:BOAT.vcruise, returning:false}; S.t = Math.round((Date.UTC(2027, 5, 15, 11) - EPOCH) / 6e4); DYN.on = true;
  S.intro = true; if (depart() === false) return {name:pt.name, why:'not cast off'}; for (let i = 0; i < 5 && b.status !== 'sailing'; i++) step();
  dynTick(0.05); const L = DYN.line, n = Math.round(secs / 6 / 0.05); for (let i = 1; i < n; i++) dynTick(0.05);
  if (away){ DYN.on = false; for (let i = 0; i < away; i++) step(); }
  const out = {name:pt.name, kind, st:b.status, s:L.s, line:{P:L.P, L:L.L, end:L.end, sOut:L.sOut, back:L.back, turnL:L.turnL}}; S.lastReal = Date.now(); save(); return out; }"""
AFTER = r"""async T => { TAB.held = true; WCLOCK.on = false; WX_FORCE = {w:3, d:225}; const b = S.boat; await mapPreload([b.pos], [['sim', 3], ['chart', 3], ['vec', 1.5]]);
  const stop = Math.max(T.back, T.sOut) + T.turnL; let off = 0, way = 0, land = 0, p0 = {...b.pos}; b.hits = []; if (b.status !== 'sailing') return {st:b.status};
  for (let i = 0; i < 4000 && b.status === 'sailing' && way < stop + 60; i++){ if (!simAreaReady()){ await new Promise(r => setTimeout(r, 20)); continue; }
    dynTick(0.05); if (!DYN.line){ await new Promise(r => setTimeout(r, 50)); continue; }   // (she waits for the piers' map: real time)
    if (i % 200 === 199){ step(); await new Promise(r => setTimeout(r, 0)); }
    if (isLand(b.pos)) land++; way += dist(p0, b.pos) * 1000; p0 = {...b.pos};
    const q = dynLineAt(T, dynLineProj(T, b.pos.x * 1000, b.pos.y * 1000, 0, 1e9)); off = Math.max(off, Math.hypot(q[0] - b.pos.x * 1000, q[1] - b.pos.y * 1000)); }
  return {st:b.status, off:+off.toFixed(1), land, way:Math.round(way), hits:(b.hits || []).length}; }"""
PLACES = [('Sandshamn', 62.2522, 5.4853), ('Bergen', 60.39, 5.32), ('Bodø', 67.28, 14.40), ('Båtsfjord', 70.63, 29.71)]


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1100, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg, GAME + ',no3d')
        whole = await pg.evaluate("MAPD.packs.filter(p => p.kind === 'sim').length > 200")
        if not whole: print('  only Bodø: the whole coast is not in the build')
        for name, lat, lon in PLACES if whole else [q for q in PLACES if q[0] == 'Bodø']:
            for secs, away in CASES:
                a = await pg.evaluate(START, [[lat, lon], secs, away])
                if 'why' in a or a['st'] != 'sailing': check(False, '%s: she is under way from the quay' % name, a); continue
                await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=90000)
                r = await pg.evaluate(AFTER, a['line'])
                check(r['st'] in ('sailing', 'idle') and (away or r.get('off', 99) <= 20) and r.get('way', 0) > 60 and not r['land'] and not r['hits'],
                      '%s (%s, %s), the page loaded again %d s out, %d min with the model off: she goes on along the way out' % (name, a['name'], a['kind'], secs, away), r)
        print('sidefeil', errs)
        await br.close()

asyncio.run(main())
