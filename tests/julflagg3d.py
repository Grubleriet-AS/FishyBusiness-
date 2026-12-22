"""Juleflagget in 3D (steg 271, docs/planer/romjul.md; vessel3d.js FLAGS.JUL, flagOf and livFlag, view3d/13-instruments.js flagTex and
drawPeerFlags): the Christmas flag is a pennant whatever the code says about the shape. Her own boat flies it when it is on her, and
another player's boat with 'f:JUL.<shape>' in her paint code is drawn with it, beside one with a nation's pennant. The picture of the
flag itself is checked on a canvas: the green hoist, the red fly, and clear outside the pennant. The light scene (GAME3D_MIN: no trees,
wildlife, wind, shore or marina; the flags are drawn all the same). At noon, when flags are up. Pictures julflagg3d_egen.jpg and
julflagg3d_andre.jpg in tests/out/. Prints OK or FEIL per check."""
from _env import GAME3D_MIN, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''), flush=True)


async def shot(pg, path):
    try: await pg.screenshot(path=path, type='jpeg', quality=70, timeout=300000)
    except Exception as e: print('skjermbildet %s kom ikke: %s' % (path, str(e)[:80]))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=90000)
        # the flag's own picture, as the 3D view is given it (flagCanvas): the hoist green, the fly red, and nothing outside the pennant
        cv = await pg.evaluate("""(() => { const c = document.createElement('canvas'); c.width = 256; c.height = 188; const f = flagOf({flag:{c:'JUL', s:'rekt'}}); flagCanvas(c, f.code, f.shape);
          const g = c.getContext('2d'), px = (x, y) => [...g.getImageData(Math.round(x * 256), Math.round(y * 188), 1, 1).data];
          return {f, hoist:px(0.05, 0.3), fly:px(0.6, 0.38), line:px(0.6, 0.5), cornerTop:px(0.95, 0.1)[3], cornerBot:px(0.95, 0.9)[3], tip:px(0.97, 0.5)[3]}; })()""")
        green = lambda c: c[3] == 255 and c[1] > c[0] + 30 and c[1] > c[2] + 20
        red = lambda c: c[3] == 255 and c[0] > c[1] + 80 and c[0] > c[2] + 80
        check(cv['f'] == {'code': 'JUL', 'shape': 'vimpel'} and green(cv['hoist']) and red(cv['fly']) and min(cv['line'][:3]) > 230 and cv['cornerTop'] == 0 and cv['cornerBot'] == 0 and cv['tip'] == 255,
              'juleflaggets bilde: grønt ved stanga, rødt med hvit midtlinje utover, og klart utenfor vimpelen', cv)
        # her own boat with the flag on her, at noon, the camera close behind her
        await pg.evaluate("""(() => { WX_FORCE = {w:7, d:250}; S.t = Math.floor(S.t / 1440) * 1440 + 360; S.mult = 0; const b = S.boat; b.status = 'idle'; b.port = null; b.v = 0; PEERS.length = 0;
          b.liv = Object.assign({}, b.liv, {flag:{c:'JUL', s:'vimpel'}}); const c = G3._debug.cam; c.helm = false; c.dist = 12; c.pitch = 0.16; c.yaw = 2.2; })()""")
        await pg.wait_for_timeout(6000)
        own = await pg.evaluate("({f:flagOf(S.boat.liv), str:livStr(S.boat), back:livFlag(livStr(S.boat))})")
        check(own['f'] == {'code': 'JUL', 'shape': 'vimpel'} and 'f:JUL.vimpel' in own['str'] and own['back'] == own['f'], 'egen båt: juleflagget står på henne som en vimpel, og koden de andre får, leses tilbake som det samme', own)
        close = "() => { for (const b of document.querySelectorAll('button[data-close]')) if (/Til sjøs|To sea/.test(b.textContent)) b.click(); }"
        await pg.evaluate(close); await pg.wait_for_timeout(1500)
        await shot(pg, os.path.join(OUT, 'julflagg3d_egen.jpg'))
        # three other players between her and the camera, one behind the other so that no boat hides another's flag (their flags in
        # the middle of the picture, clear of the HUD): the Christmas flag as the game sends it, the same with another shape in the code
        # (a pennant all the same), and a Swedish pennant
        await pg.evaluate("""(() => { const b = S.boat, bv = G3._debug.bv, e = G3._debug.eye, dx = e[0] - bv.x, dz = e[2] - bv.z, L = Math.hypot(dx, dz) || 1, u = [dx / L, dz / L], v = [-u[1], u[0]];
          const at = (a, w) => ({x:b.pos.x + (u[0] * a + v[0] * w) / 1000, y:b.pos.y + (u[1] * a + v[1] * w) / 1000}), hd = Math.atan2(v[0], -v[1]);
          const add = (id, a, w, liv) => PEERS.push(Object.assign({id, boat:'Julebris', vtype:'sjark', hd, v:0, st:'fishing', user:'Kari', fs:0, at:Date.now() + 36e5, liv}, at(a, w)));
          add('jul1aaaaaa', 12, -2, 'h:hvit;f:JUL.vimpel;m:T.112.LK'); add('jul1bbbbbb', 17, 8, 'h:kobolt;f:JUL.rekt;m:N.12.B'); add('jul1cccccc', 7, -12, 'h:oksblod;f:SE.vimpel;m:F.7.H');
          G3._debug.cam.dist = 34; G3._debug.cam.pitch = 0.22; })()""")
        pf = {}
        for _ in range(30):
            await pg.wait_for_timeout(2000); pf = await pg.evaluate("(G3._debug.peerFlags || null)")
            if not pf or pf.get('drawn') == 3: break
        pf = pf or {}
        codes = sorted(pf.get('codes') or [])
        check(pf.get('drawn') == 3 and codes == ['JUL|vimpel|', 'JUL|vimpel|', 'SE|vimpel|'], 'andre spillere: juleflagget tegnes som vimpel hos begge (også når koden sier rektangel), ved siden av en svensk vimpel', pf)
        await pg.evaluate(close); await pg.wait_for_timeout(1500)
        await shot(pg, os.path.join(OUT, 'julflagg3d_andre.jpg'))
        await pg.evaluate("PEERS.length = 0")
        check(errs == [], 'sidefeil', errs)
        await br.close()

asyncio.run(main())
