"""The sea's rise under the boat over a long frame (22.12.2026, steg 272; view3d/16-motion.js hullMove, rdt): updateBoat's dt stops at 0.1 s,
and the rise over a frame that took a second was reckoned as if it came in 0.1 s, so the bow «slammed» a boat lying still: a cloud of spray
after every hang. The boat is stepped by hand through updateBoat (G3._debug.stepBoat) with the frame's own time (rdt), as the picture does
it (24-cinema.js). Checks, on the ground off Husøy:
  1. lying still in 1 m sea with a frame a second for ten minutes she never slams (the sjark, the hurtigsjark and the juksebåt);
  2. the same sea at 30 frames a second: no slams either (the usual frame rate as it was);
  3. in 6 m head sea at 8.5 knots and 30 frames a second the sjark still slams (at least twice in four minutes), as hull3d checks it;
  4. nothing goes NaN, no page errors.
Seen red with the old line (`/ dt`): check 1. No picture: GAME3D_MIN."""
import asyncio
from playwright.async_api import async_playwright
from _env import GAME3D_MIN, boot

ok = lambda c: 'OK  ' if c else 'FEIL'
LO, HI = 1, 18.5   # (m/s: the light sea, and about 6 m)
SETUP = """S.t = Math.round((Date.UTC(2027, 3, 10, 13) - EPOCH) / 6e4); S.mult = 0.00001; const b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; b.v = 0;
  window.HENG = {hs(){ const D = G3._debug, WV = D.WV, S2 = D.ssAt(D.bv.x, D.bv.z), ren = 1 / Math.sqrt(Math.max(1 - 2 * S2[2] * (1 - S2[2]) * (1 - WV.dot), 0.05));
    return Math.sqrt(8 * WV.list.reduce((x, c) => x + (c.swell ? S2[1] * c.wo : S2[0] * (S2[2] * c.wo + (1 - S2[2]) * c.wy) * ren) ** 2, 0)); },
   sea(U){ const D = G3._debug; WX_FORCE = {w:U, d:315}; D.WV.init = false; for (let i = 0; i < 3; i++) D.waves(1 / 30, S.t / 60); }}"""
# the boat on the ground in the wind U, and the sea there (ssAt [the wind sea, the swell, …]): the picture reckons it over some seconds, so it
# is read until it stands still before anything is run (started at once the same head sea gave 6, 3 and 0 slams, 22.12.2026; settled 7-12)
SEA = """(U) => { const D = G3._debug, b = S.boat, g = GROUNDS[0].p; b.pos = {x:g.x, y:g.y}; HENG.sea(U); D.bv.init = false; D.stepBoat(1 / 30, 150, 0, 1 / 30); return Array.from(D.ssAt(D.bv.x, D.bv.z)).slice(0, 2); }"""


async def settle(pg, U):
    await pg.evaluate("G3.hold(false)"); same, last = 0, None
    for _ in range(60):
        q = await pg.evaluate(SEA, U); same = same + 1 if last and all(abs(a - c) < 0.01 * max(a, 0.1) for a, c in zip(q, last)) else 0; last = q
        if same >= 4: await pg.evaluate("G3.hold(true)"); return [round(x, 2) for x in q]
        await pg.wait_for_timeout(1500)
    raise SystemExit('FEIL the sea on the ground never came to rest %s' % last)


# T seconds of the sea in frames of `fr` seconds (the clock and the way she makes go by the frame's own time, dt stops at 0.1 s as in the
# picture), and the frame's own time is passed on, as 24-cinema.js does
RUN = """(o) => { const D = G3._debug, b = S.boat, HS = D.bv.hsea; if (b.type !== o.type){ b.type = o.type; applyVessel(); G3.vesselChanged(); }
  const g = GROUNDS[0].p; b.status = 'idle'; b.port = null; S.plan = null; b.v = 0; b.pos = {x:g.x, y:g.y}; HENG.sea(o.U);
  const hd = D.WV.dir + o.rel * Math.PI / 180, v = o.kn * 0.5144, Fr = v / Math.sqrt(9.81 * VESSELS[o.type].len); D.nf.ph.fill(0); D.nf.gp.fill(0);
  HS.on = true; HS.ok = false; D.bv.init = false; b.heading = hd; let t = 200, fin = true;
  const step = fr => { const dt = Math.min(0.1, fr); t += fr; D.WK.kn = o.kn; D.WK.Fr = Fr; D.WK.pf = 0; b.pos = {x:b.pos.x + Math.sin(hd) * v * fr / 1000, y:b.pos.y - Math.cos(hd) * v * fr / 1000}; b.heading = hd;
    D.waves(dt, S.t / 60); D.bv.px = b.pos.x * 1000; D.bv.pz = b.pos.y * 1000; D.bv.cog = hd; D.bv.head = hd; D.bv.beta = 0; D.bv.yr = 0; D.stepBoat(dt, t, 0, fr); };
  for (let i = 0; i < 90; i++) step(1 / 30);
  const n0 = HS.n, n = Math.round(o.T / o.fr); for (let i = 0; i < n; i++){ step(o.fr); fin = fin && Number.isFinite(D.bv.y + D.bv.pitch + D.bv.roll); }
  return {type:o.type, hs:+HENG.hs().toFixed(2), frames:n, slams:HS.n - n0, fin}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 640, 'height': 400})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN); await pg.evaluate(SETUP)
        await pg.wait_for_function("G3.isActive() && G3._debug.bv.hsea", timeout=300000)
        await pg.evaluate("glbWant('juksebat')"); allr = []
        print('the sea in 1 m/s:', await settle(pg, LO))
        for rel in (90, 180):
            for ty in ('sjark', 'hurtigsjark', 'juksebat'):
                q = [await pg.evaluate(RUN, {'type': ty, 'U': LO, 'rel': rel, 'kn': 0, 'T': T, 'fr': fr}) for fr, T in ((1.0, 600), (1 / 30, 120))]; allr += q
                print(ok(q[0]['slams'] == 0 and q[0]['frames'] == 600), 'the %s lying still in %.1f m sea, %d° to it: no slams in ten minutes at a frame a second' % (ty, q[0]['hs'], rel), q[0])
                print(ok(q[1]['slams'] == 0), '   and none at 30 frames a second', q[1])
        print('the sea in %.1f m/s:' % HI, await settle(pg, HI))
        h = await pg.evaluate(RUN, {'type': 'sjark', 'U': HI, 'rel': 180, 'kn': 8.5, 'T': 240, 'fr': 1 / 30}); allr.append(h)
        print(ok(h['slams'] >= 2), 'in %.1f m head sea at 8.5 knots and 30 frames a second the sjark still slams (at least twice in four minutes)' % h['hs'], h)
        print(ok(all(q['fin'] for q in allr) and not errs), 'nothing goes NaN, no page errors', errs[:3])
        await b.close()

asyncio.run(main())
