"""Mannskapsstyring S5 (docs/planer/mannskapsstyring.md): a set job on each station, and the people on deck (deckcrew.js CREW3D, stepped by
hand without 3D as tests/crewwalk.py does): each stands on a deck cell of their own, none outside the deck map, none closer to another than
0.4 m, and those set to a station stand at it. The set job follows workAssign (core/13-work.js), which keeps each station's places
(stPlaces), so a set job never puts more at a station than the deck has room for. Jigging on the sjark with three, and hauling line on the
new sjark with four. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

SETUP = """(([vt, n, posts, gop]) => { const b = S.boat, g = GROUNDS[0].p; S.tut = 0; S.cash = 1e6; S.t = Math.round((Date.UTC(2027, 2, 12, 11) - EPOCH) / 6e4); S.settings.autoOn = false;
  b.type = vt; applyVessel(); S.crew = []; for (let i = 0; i < n; i++){ const c = Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[]}); c.job = null; c.post = posts[i] || undefined; if (!c.post) delete c.post; S.crew.push(c); }
  S.equip.jukse = 2; S.target = 'torsk'; S.hold = []; b.ice = 300; b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; b.gop = gop || null; b.deckStop = false; S.plan = null;
  S.settings.gut = true; S.settings.ice = true; addCatch('torsk', 120, null, true); for (const c of S.crew) crewLife(c);
  CREW3D.reset(); CREW3D._st.ctxT = 0; CREW3D.tick(0.05); return S.crew.map(c => c.id); })"""
STEP = """(([vt, n, dt]) => { const M = deckMap(vt), off = [];
  for (let i = 0; i < n; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(dt); for (const a of CREW3D.agents()){ if (a.mode === 'in' || a.mode === 'helm') continue; if (!M.ok(M.cellOf(a.x, a.z))) off.push([a.id, +a.x.toFixed(2), +a.z.toFixed(2)]); } }
  const A = CREW3D.agents().filter(a => a.mode !== 'in' && a.mode !== 'helm'), near = [];
  for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++){ const d = Math.hypot(A[i].x - A[j].x, A[i].z - A[j].z); if (d < 0.4) near.push([A[i].id, A[j].id, +d.toFixed(2)]); }
  const W = workAssign(); return {off:off.slice(0, 5), near, st:W.map(p => (p.c ? 'c' + p.c.id : 'me') + ':' + p.st + ':' + p.why), at:CREW3D.agents().map(a => a.id + ':' + a.st + ':' + a.mode)}; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        for vt, n, posts, gop, what in (('sjark', 3, ['fiske', 'sloy', 'is'], None, 'juksa på sjarken med tre: én satt til rekka, én til bordet, én til isen'),
                                         ('sjarkny', 4, ['haling', 'blogg', 'sloy', 'is'], {'kind':'line', 'op':'haul', 'n':4, 'done':0}, 'linetrekk på nysjarken med fire: haleren, bløggingen, bordet og isen')):
            ids = await pg.evaluate(SETUP, [vt, n, posts, gop])
            r = await pg.evaluate(STEP, [vt, 400, 0.05])
            want = ['c%s:%s:order' % (ids[i], posts[i]) for i in range(n)]
            check(not r['off'] and not r['near'] and all(w in r['st'] for w in want), what + ': hver ved sin stasjon med «fast jobb», alle på dekket, ingen oppi hverandre', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
