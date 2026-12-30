# Moves the rorbuer the boats they take have no way out from (13.11.2026, steg 126 AS1; Jonas: «Jeg MÅ vite at alle stedene i spillet
# fungerer som de skal og at spillere ikke blir stuck NOEN steder», and «Grense ved 15 m»: a rorbu takes boats up to 15 m). The game
# finds a rorbu's quay near its point (07d-rorbu.js rorbuSite) where the boat gets out by water within 1.2 km (naustWay); tests/allesteder.py
# found 37 where Autonav then found no way on from there for the biggest boat it takes (kyst15, 14.99 m, 3.0 m), at any tide: a fjord
# arm shut by a sill, a bay behind a shoal. For each of those (KYST_RORBU=id,... or the rorbuer with no route in tests/out/allesteder.json)
# the game is asked, over Playwright, about points by the shore in rings round the old one (0.3 to 4.5 km, nearest first; the kind by a plant stands 1.5-4 km from it, rorbuer.py): the rorbu's
# point set there, its quay found as the game finds it, kyst15 put at its berth (on water, her draught under her at the lowest tide)
# and Autonav asked for a way from there as the test asks it (leiaRoute to one of the three nearest trade places 2-200 km off or open
# water within 3 km, now or at any third hour over the next twelve). The first point that holds is written as the rorbu's point in
# src/data/rorbuer.json (the order and so the ids rb<i> stay; a boat moored there moves with it, rorbuSite). A point keeps APART km
# from the plants, the shops, the yards and the other rorbuer (rorbuer.py).
#   KYST_VEC=1 KYST_DIST=dist-vec node build.mjs && python3 tools/rorbu/rorbuvei.py [--dry]
# (in parallel: KYST_RORBU=<a share> ... --dry > log in each process, then python3 tools/rorbu/rorbuvei.py --apply log1 log2 ...)
import os, sys, json, asyncio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
os.environ['KYST_DIST'] = os.environ.get('KYST_DIST') or os.path.join(ROOT, 'dist-vec')
sys.path.insert(0, os.path.join(ROOT, 'tests'))
RORBU = os.path.join(ROOT, 'src', 'data', 'rorbuer.json')
APART = float(os.environ.get('KYST_RORBU_APART', '1.5'))   # (1.4 is the least: nearer, the game asks which quay to moor at, tests/rorbutest.py)
# where no point APART km from the others has a way out (a rorbu behind a low bridge, Svolvær: the open water by the town is all within
# 1.5 km of its plant, shop and yard), a second round at APART2
APART2 = 0.8
# KYST_RORBU_FAST=1: each point asks for the way to open water within 3 km and the nearest trade place only, open water first (a way
# that is not found takes 45-50 s a search where the water is shut in, Langvasseid 14.11.2026: three places and five tides were over ten
# minutes a point, and the rings over an hour). A point that holds this way holds the test's way too (it tries those and two more); a point
# turned down this way might have held by the two others, so a rorbu may be moved further than it had to be
FAST = os.environ.get('KYST_RORBU_FAST') == '1'
# at the lowest tide (Jonas 15.11.2026: the test «på kun laveste lavvann»; tests/allesteder.py LOW): the tide held at chart datum, so a
# point holds only when the way out is there with no flood to wait for. KYST_RORBU_TIDE=live: now or at any third hour over twelve, as before
LOW = os.environ.get('KYST_RORBU_TIDE', 'cd') != 'live'
# KYST_RORBU_BRATT=1 (steg 328, 29.12.2026): the ground behind the quay is asked for too, as the 3D view draws it, and a point under a cliff
# is turned down. A rorbu stands into a slope at the back (rorbuer.py skraa) and is lifted 1.2 m at most (03-berths-naust.js siteLift), so
# where the ground is over FRONT m at the house's front, or over WALL m a step in, it goes into the hill (rb22: 20 m of rock 6.5 m in, and
# only the quay to see). --bratt lists the rorbuer that stand so; they are the ids for KYST_RORBU
BRATT = os.environ.get('KYST_RORBU_BRATT') == '1' or '--bratt' in sys.argv
FRONT, WALL = 3.9, 5.4
# how far off the points are, km (KYST_RORBU_RINGS=0.1,0.2,... for a town where the shore left between the plant, the shop and the 4 km is short)
RINGS = [float(x) for x in os.environ.get('KYST_RORBU_RINGS', '0.3,0.6,1,1.5,2,2.5,3,3.5,4,4.5').split(',')]
GROUND = r"""async (id, FRONT, WALL) => { const R = RBID.get(id); await mapPreload([R.cand], [['sim', 3], ['chart', 3], ['vec', 1.5]]); await Promise.all(['view', 'fin'].flatMap(q => mapPacksIn(q, R.cand.x - 1, R.cand.y - 1, R.cand.x + 1, R.cand.y + 1)).map(mapLoad)); rorbuSite(R); if (!R.site) return null;
  const o = R.site.o, u = R.site.u, n = [-u[1], u[0]], g = y => { let m = -99; for (const x of [-5, 0, 5]) m = Math.max(m, G3._debug.terrRaw(o[0] + u[0] * x - n[0] * y, o[1] + u[1] * x - n[1] * y)); return +m.toFixed(1); }, a = g(5), b = g(6.5);
  return {front:a, wall:b, deep:g(12), bad:a > FRONT || b > WALL}; }"""

TRY = r"""async ([id, apart, FAST, LOW, BRATT, FRONT, WALL]) => { const ground = GROUND; const R = RBID.get(id), b = S.boat, c0 = {x:R.cand.x, y:R.cand.y}; TAB.held = true; S.tut = 0; if (LOW) tideH = (H, p) => -tideZC(p);
  if (b.type !== 'kyst15'){ b.type = 'kyst15'; if (!S.owned.includes('kyst15')) S.owned.push('kyst15'); applyVessel(); }
  const V = VESSELS[b.type], tried = [];
  const others = PORTS.map(q => q.p).concat([...RBID.values()].filter(Q => Q.id !== id).map(Q => Q.cand));
  const dests = PORTS.filter(q => !q.havOnly);
  // (a rorbu by a fishing harbour keeps to it: 1.5-4 km from the nearest plant, tests/placetest.py; on 29.12.2026 two of them were moved past it)
  const plants = R.kind === 0 ? PORTS.filter(q => q.mottak).map(q => q.p) : null, off = p => { const d = Math.min(...plants.map(q => dist(q, p))); return d < 1.5 || d > 4; };
  // the way out from the rorbu as it stands (R.site found): {ok, nm, h} or {ok:false, why}
  const wayOut = async () => {
    for (const k in BERTHPOSE) delete BERTHPOSE[k];
    S.plan = null; b.status = 'port'; b.port = id; b.berth = 'main'; b.pos = {x:R.p.x, y:R.p.y}; b.dyn = null;
    const bp = berthPose(id, b.type, 'main'); if (!bp) return {ok:false, why:'no berth'};
    const fx = Math.sin(bp.hd), fz = -Math.cos(bp.hd), sx = Math.cos(bp.hd), sz = Math.sin(bp.hd), X = bp.x * 1000, Z = bp.y * 1000;
    const pts = [[0, 0], [bp.Lb / 2 - 1, 0], [-bp.Lb / 2 + 1, 0], [0, bp.Bb / 2 - 0.3], [0, -bp.Bb / 2 + 0.3]].map(([l, s2]) => ({x:(X + fx * l + sx * s2) / 1000, y:(Z + fz * l + sz * s2) / 1000}));
    if (pts.some(p => isLand(p))) return {ok:false, why:'hull on land'};
    const dmin = Math.min(...pts.map(p => depthF(p))); if (dmin < V.draft) return {ok:false, why:'shallow ' + dmin.toFixed(1)};
    const from = {...(quayPos(b) || b.pos)};
    const cands = dests.filter(q => dist(q.p, from) > 2 && dist(q.p, from) < 200).sort((a, c) => dist(a.p, from) - dist(c.p, from)).slice(0, FAST ? 1 : 3).map(q => ({p:q.p, id:q.id}));
    let open = null; for (let rr = 0.5; rr <= 3 && !open; rr += 0.25) for (let a = 0; a < 6.28; a += 0.26){ const c = {x:from.x + Math.cos(a) * rr, y:from.y + Math.sin(a) * rr}; try { if (!isLand(c) && depthF(c) > 15 && coastDist(c) > 0.3){ open = {p:c, id:null}; break; } } catch (e){} }
    if (open) cands[FAST ? 'unshift' : 'push'](open);
    const T0 = S.t; let last = '';
    try { for (let h = 0; h <= (LOW ? 0 : 12); h += 3){ S.t = T0 + h * 60;
      for (const q of cands){ await mapPreload([q.p], [['sim', 3], ['chart', 3]]); let r = null; try { r = await draftWay(from, q.p, id, q.id, false, id); } catch (e){ r = {why:['error ' + String(e && e.message).slice(0, 60)]}; } if (r && r.wps){ if (LOW && !(await wayIn(r, from))) { last = 'no way in'; continue; } return {ok:true, h, nm:+r.nm.toFixed(1)}; } last = r && r.why ? r.why[0] : 'none'; } } } finally { S.t = T0; }
    return {ok:false, why:'no way out: ' + last}; };
  // (and in again, at the lowest tide: from 1.5 km along the way out back to the rorbu as the chart plotter finds it, ui/03b-route.js
  // draftWay, as tests/allesteder.py; Jonas 15.11.2026: «både inn og ut av»)
  const wayIn = async (r, from) => { let a = from, op = null; for (const w of r.wps){ for (let k = 1; k <= 20 && !op; k++){ const q = {x:a.x + (w.x - a.x) * k / 20, y:a.y + (w.y - a.y) * k / 20}; if (dist(q, from) >= 1.5) op = q; } if (op) break; a = w; }
    if (!op) op = r.wps[r.wps.length - 1]; const st = b.status; b.status = 'idle'; b.port = null; b.pos = {x:op.x, y:op.y};
    let r2 = null; try { r2 = await draftWay(op, R.p, null, id, false, null); } catch (e){} b.status = 'port'; b.port = id; b.pos = {x:R.p.x, y:R.p.y}; return !!(r2 && r2.wps); };
  const setAt = p => { R.cand = {x:p.x, y:p.y}; R.p = {x:p.x, y:p.y}; R.coast = {x:p.x, y:p.y}; R.xy = [p.x, p.y]; R.shore = [p.x, p.y]; delete R.site; RORBU.ver = (RORBU.ver || 0) + 1; delete APPROACH[id]; R.free = undefined; if (typeof QUAYF !== 'undefined') QUAYF = null; };
  for (const rr of RINGS){
    const ring = []; for (let a = 0; a < 6.28; a += 0.2618){ const p = {x:+(c0.x + Math.cos(a) * rr).toFixed(2), y:+(c0.y + Math.sin(a) * rr).toFixed(2)}; ring.push(p);   // (the very point that is written: at 0.1 km another stretch of shore was found than the one tried, 29.12.2026)
      }
    for (const p of ring){
      if (others.some(o => dist(o, p) < apart) || plants && off(p)) continue;
      try { await mapPreload([p], [['sim', 3], ['chart', 3], ['vec', 1.5]]); if (isLand(p) || coastDist(p) > 0.25) continue; } catch (e){ continue; }
      setAt(p); let s = null; try { s = rorbuSite(R); } catch (e){} if (!s){ tried.push([rr, 'no site']); continue; }
      if (BRATT){ const g = await ground(id, FRONT, WALL); if (!g || g.bad){ tried.push([rr, 'steep']); continue; } }
      const w = await wayOut(); { const ll = natLL(R.p); tried.push([rr, w.ok ? 'ok' : w.why, +ll.lat.toFixed(4), +ll.lon.toFixed(4)]); }
      if (w.ok){ const ll = natLL(p); return {ok:true, x:p.x, y:p.y, rr, ll:[+ll.lat.toFixed(4), +ll.lon.toFixed(4)], nm:w.nm, h:w.h, n:tried.length}; }
    }
  }
  setAt(c0); return {ok:false, n:tried.length, last:tried.slice(-4), all:tried}; }""".replace('GROUND', GROUND).replace('RINGS', json.dumps(RINGS))

def apply(logs):
    """--apply <log>...: the points from earlier --dry runs (their «  rbN  name  {...}» lines) written as one, so the rorbuer can be
    tried in several processes at once"""
    import ast
    D = json.load(open(RORBU)); n = 0
    for f in logs:
        for line in open(f):
            m = line.strip().split(None, 1)
            if not m or not m[0].startswith('rb') or '{' not in line: continue
            r = ast.literal_eval(line[line.index('{'):].strip())
            if r.get('ok'): D['r'][int(m[0][2:])][0] = r['x']; D['r'][int(m[0][2:])][1] = r['y']; n += 1
    D['rorbuvei'] = '%d rorbuer moved to a quay the boats up to 15 m have a way out from by Autonav, tools/rorbu/rorbuvei.py' % (n + int(str(D.get('rorbuvei', '0')).split(' ')[0] or 0))
    json.dump(D, open(RORBU, 'w'), ensure_ascii=False, separators=(',', ':')); print(n, 'moved')

def gone(ids):
    """--gone rb1,rb2: those rorbuer taken away (rorbuer.json «gone»; 07d-rorbu.js RORBU_GONE): ones no point in the rings gave a way in
    and out from at the lowest tide (Jonas 15.11.2026: «Om noen få rorbuer er umulig å få grønn har du min tillatelse til å fjerne dem i
    sin helhet»). They keep their place and their point in the list (the ids rb<i> of the others stay, and taking one off «gone» brings it
    back as it was); --gone -rb1 takes one off again"""
    D = json.load(open(RORBU)); G = set(D.get('gone', []))
    for i in ids:
        if i.startswith('-'): G.discard(i[1:])
        else: assert i.startswith('rb') and int(i[2:]) < len(D['r']), i; G.add(i)
    D['gone'] = sorted(G, key=lambda i: int(i[2:]))
    json.dump(D, open(RORBU, 'w'), ensure_ascii=False, separators=(',', ':')); print('gone:', [(i, D['r'][int(i[2:])][3]) for i in D['gone']])

def main():
    if '--apply' in sys.argv: return apply([a for a in sys.argv[1:] if a != '--apply'])
    if '--gone' in sys.argv: return gone(sys.argv[sys.argv.index('--gone') + 1].split(','))
    from _env import GAME, GAME3D_MIN, boot
    from playwright.async_api import async_playwright
    D = json.load(open(RORBU))
    ids = [s for s in os.environ.get('KYST_RORBU', '').split(',') if s]
    if not ids and '--bratt' not in sys.argv:
        R = json.load(open(os.path.join(ROOT, 'tests', 'out', 'allesteder.json')))
        ids = [r['id'] for r in R if r.get('kind') == 'rorbu' and str(r.get('why', '')).startswith(('route', 'no harbour', 'in: route'))]
    print(len(ids), 'rorbuer to move', flush=True)
    async def run():
        async with async_playwright() as p:
            br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] if BRATT else []); pg = await (await br.new_context(viewport={'width': 200, 'height': 140} if BRATT else {'width': 1280, 'height': 800})).new_page()
            await boot(pg, GAME3D_MIN if BRATT else GAME + ('' if 'no3d' in GAME else ',no3d')); out = {}
            if BRATT: pg.set_default_timeout(3600000); await pg.wait_for_function("G3.isActive()")
            if '--bratt' in sys.argv:
                for i in ids or await pg.evaluate("RORBUER.map(R => R.id)"):
                    r = await pg.evaluate("a => (%s)(...a)" % GROUND, [i, FRONT, WALL])
                    if not r or r['bad']: out[i] = r; print('  %-6s %-22s %s' % (i, D['r'][int(i[2:])][3], r), flush=True)
                print(len(out), 'under a cliff:', ','.join(out)); await br.close(); return {}
            for i in ids:
                r = await pg.evaluate(TRY, [i, APART, FAST, LOW, BRATT, FRONT, WALL])
                if not r.get('ok'): print('  %s: no point %.2f km from the others: %s' % (i, APART, r.get('all')), flush=True); r = await pg.evaluate(TRY, [i, APART2, FAST, LOW, BRATT, FRONT, WALL]); r['apart'] = APART2
                out[i] = r; print('  %-6s %-22s %s' % (i, D['r'][int(i[2:])][3], r), flush=True)
            await br.close(); return out
    res = asyncio.run(run())
    moved = [(i, r) for i, r in res.items() if r.get('ok')]
    for i, r in res.items():
        if not r.get('ok'): print('UNSOLVED', i, D['r'][int(i[2:])][3], r)
    if moved and '--dry' not in sys.argv:
        for i, r in moved: D['r'][int(i[2:])][0] = r['x']; D['r'][int(i[2:])][1] = r['y']
        D['rorbuvei'] = '%d rorbuer moved to a quay the boats up to 15 m have a way out from by Autonav, tools/rorbu/rorbuvei.py' % (len(moved) + int(str(D.get('rorbuvei', '0')).split(' ')[0] or 0))
        json.dump(D, open(RORBU, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(moved), 'moved,', len(res) - len(moved), 'unsolved')

if __name__ == '__main__': main()
