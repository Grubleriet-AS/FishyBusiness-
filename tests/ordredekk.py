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
  S.equip.jukse = 2; S.target = 'torsk'; S.hold = []; b.ice = 300; b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; b.gop = gop ? {a:{...g}, b:{x:g.x + 1, y:g.y}, ...gop} : null; b.deckStop = false; S.plan = null;
  S.settings.gut = true; S.settings.ice = true; addCatch('torsk', 120, null, true); for (const c of S.crew) crewLife(c);
  CREW3D.reset(); CREW3D._st.ctxT = 0; CREW3D.tick(0.05); return S.crew.map(c => c.id); })"""
STEP = """(([vt, n, dt]) => { const M = deckMap(vt), off = [], near = [];
  // (every step: on a deck cell, and none closer to another than 0.4 m; those inside, mode 'in', or at the wheel are not on the deck:
  // the packer on a boat that packs below, deckcrew.js nopack, is one of them by design)
  for (let i = 0; i < n; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(dt); const A = CREW3D.agents().filter(a => a.mode !== 'in' && a.mode !== 'helm');
    for (const a of A) if (!M.ok(M.cellOf(a.x, a.z))) off.push([a.id, +a.x.toFixed(2), +a.z.toFixed(2)]);
    for (let p = 0; p < A.length; p++) for (let q = p + 1; q < A.length; q++){ const d = Math.hypot(A[p].x - A[q].x, A[p].z - A[q].z); if (d < 0.4 && near.length < 5) near.push([i, A[p].id, A[q].id, +d.toFixed(2)]); } }
  const W = workAssign(); return {off:off.slice(0, 5), near, st:W.map(p => (p.c ? 'c' + p.c.id : 'me') + ':' + p.st + ':' + p.why), at:CREW3D.agents().map(a => a.id + ':' + a.st + ':' + a.mode)}; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        for vt, n, posts, gop, what in (('sjark', 3, ['fiske', 'sloy', 'is'], None, 'juksa på sjarken med tre: én satt til rekka, én til bordet, én til isen'),
                                         ('sjarkny', 4, ['haling', 'blogg', 'sloy', 'is'], {'kind':'line', 'op':'haul', 'n':4, 'done':0}, 'linetrekk på nysjarken med fire: haleren, bløggingen, bordet og isen')):
            ids = await pg.evaluate(SETUP, [vt, n, posts, gop])
            r = await pg.evaluate(STEP, [vt, 400, 0.05])
            want = ['c%s:%s:order' % (ids[i], posts[i]) for i in range(n)]
            # (and the figure itself stands at its station: the agent's st is the set job, at it or inside for one who packs below)
            fig = [next((a for a in r['at'] if a.startswith('c%s:' % ids[i])), '') for i in range(n)]
            figOk = all(fig[i].split(':')[1:2] == [posts[i]] and fig[i].split(':')[2] in ('at', 'in') for i in range(n))
            check(not r['off'] and not r['near'] and all(w in r['st'] for w in want) and figOk, what + ': hver ved sin stasjon med «fast jobb», også figuren, alle på dekket, ingen oppi hverandre', [r, fig])
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
