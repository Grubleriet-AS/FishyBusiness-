"""The 3D view's first picture without a hang (klynge:f17c3d6e, 30.12.2026). The error list has «Spillet hang i 15 s · kart · port» half
a minute after a saved game was opened, with a trace that ends before «3d». The watchdog's last sign of life comes up to a second before
the hang, so what stands still right after the view is shown is told with the chart as the place: the first frame. It made everything the
view needs the first time in one stretch: the four meshes of the ground, the people, the boats round her, and the programs of the lamps
and the near things. Here, with the CPU slowed six times, 7-9 s of script in one frame. Now the first picture is made over several
frames (view3d/24-cinema.js picStop): a try that has taken a quarter of a second stops at the next stage it has not been past, and the
next one goes on from there, as what is made is kept.
Checks, a saved game opened again, CPU 6x, the whole scene, each frame's script timed from the page's first script:
  1. none of the first frames takes more than 3.5 s, or, on a machine busy with other things, more than 30 % of the first twenty together
  2. the first picture is finished: the frames go all the way to their end, with the ground's meshes, the squares of houses and the sea in
  3. a half-made picture is never seen: until it is finished the chart is there and the 3D canvas is not, and then the other way round
  4. first3d (ui/11-boot.js boot3dShown) counts the time until that picture, not until the first try
  5. no page errors
python3 tests/hengbilde.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

LIMIT, PART, N = 3500, 0.3, 20
HOOK = """(() => { const R = window.__fr = [], raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(ts => { const on = typeof G3 !== 'undefined' && G3.isActive && G3.isActive(), t = performance.now();
    try { cb(ts); } finally { if (on && cb.name === 'frame') { R.push(Math.round(performance.now() - t)); const c = document.getElementById('gl').style.opacity === '0', m = document.getElementById('map').style.visibility === 'visible';
      (window.__sett = window.__sett || []).push(c === m ? (c ? 'kart' : '3d') : 'feil'); if (!c && !window.__t3) window.__t3 = performance.now(); } } }); })()"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(300000)
        await boot(pg, GAME); await pg.wait_for_timeout(1500)
        await pg.evaluate("save()"); await pg.add_init_script(HOOK)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6})
        await pg.reload()
        await pg.wait_for_function("window.__fr && window.__fr.length >= %d" % N, timeout=300000)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        f = (await pg.evaluate("window.__fr"))[:N]; lim = max(LIMIT, PART * sum(f))
        check(max(f) < lim, 'ingen av de første bildene holder siden i %.1f s eller mer' % (lim / 1000), {'lengste_ms': max(f), 'sammen_ms': sum(f), 'bildene': f})
        # the picture's last step is the snapshot for the feedback app (snapTake, at the frame's end): it comes only from a frame that got there
        s = await pg.evaluate("G3.snap(400).then(x => x ? x.length : 0)")
        v = await pg.evaluate("({ruter:G3._debug.vec.chunks, terreng:G3._debug.tjobs.now})")
        check(s > 5000 and v['ruter'] > 0 and v['terreng'] >= 3, 'bildet blir ferdig, med terrenget og husene', {'bilde_tegn': s, **v})
        q = await pg.evaluate("__sett"); n = q.count('kart'); b = await pg.evaluate("({res:!!B3D.res, slutt:B3D.res && Math.round(B3D.ask + B3D.res.wait_s * 1000), bildet:Math.round(__t3)})")
        check(0 < n < len(q) and q == ['kart'] * n + ['3d'] * (len(q) - n), 'kartet står til bildet er ferdig, og byttes med 3D-bildet én gang', {'kart': n, '3d': len(q) - n})
        check(b['res'] and b['slutt'] >= b['bildet'] - 60, 'first3d (tida til første 3D-bilde) er målt etter at bildet er ferdig', b)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
