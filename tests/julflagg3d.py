"""Juleflagget in 3D (steg 271, docs/planer/romjul.md; vessel3d.js FLAGS.JUL, flagOf and livFlag, view3d/13-instruments.js flagTex and
drawPeerFlags): the Christmas flag is a nisse cut out of the cloth (Jonas 22.12.2026), whatever the code says about the shape. Her own
boat flies it when it is on her, and another player's boat with 'f:JUL.<shape>' in her paint code is drawn with it, beside one with a
nation's pennant. The picture itself is checked on a canvas: the mittens at the hoist, the boots at the fly, clear round him and between
his arms and his legs. His cloth (view3d/13-instruments.js clothNisse) is checked at set moments and winds (G3._debug.cloth): the hands
stay on the pole, he hangs in a light wind and lies straight out in a fresh one, as broad in both, and he flutters. The light scene (GAME3D_MIN: no trees,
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
        # the flag's own picture, as the 3D view is given it (flagCanvas)
        cv = await pg.evaluate("""(() => { const c = document.createElement('canvas'); c.width = 256; c.height = 188; const f = flagOf({flag:{c:'JUL', s:'rekt'}}); flagCanvas(c, f.code, f.shape);
          const g = c.getContext('2d'), px = (x, y) => [...g.getImageData(Math.round(x * 256), Math.round(y * 188), 1, 1).data];
          let clear = 0; const all = g.getImageData(0, 0, 256, 188).data; for (let i = 3; i < all.length; i += 4) if (all[i] === 0) clear++;
          return {f, hands:[px(0.03, 0.12), px(0.03, 0.88)], coat:px(0.48, 0.4), beard:px(0.4, 0.5), boots:[px(0.96, 0.22), px(0.96, 0.78)], out:[px(0.02, 0.5)[3], px(0.55, 0.05)[3], px(0.55, 0.95)[3], px(0.88, 0.5)[3]], clear:+(clear / (256 * 188)).toFixed(2)}; })()""")
        green = lambda c: c[3] == 255 and c[1] > c[0] + 30 and c[1] > c[2] + 20
        red = lambda c: c[3] == 255 and c[0] > c[1] + 80 and c[0] > c[2] + 80
        brown = lambda c: c[3] == 255 and c[0] > c[1] + 30 > c[2] + 45 and c[0] < 180
        check(cv['f'] == {'code': 'JUL', 'shape': 'nisse'} and all(map(green, cv['hands'])) and red(cv['coat']) and min(cv['beard'][:3]) > 230 and all(map(brown, cv['boots'])) and cv['out'] == [0, 0, 0, 0] and cv['clear'] > 0.25,
              'juleflaggets bilde: en utklipt nisse med vottene ved stanga og støvlene ytterst, og klart rundt ham, mellom armene og mellom beina', cv)
        cl = await pg.evaluate("""(() => { const f = (ph, w) => { const a = G3._debug.cloth('nisse', ph, w), n = a.length / 3, P = i => a.slice(i * 3, i * 3 + 3), hands = [];
            for (let j = 0; j < 16; j++) hands.push(P(j * 22 * 6), P(j * 22 * 6 + 5)); let x = 0, y = 0, z = 0; for (let i = 0; i < n; i++){ x = Math.max(x, a[i * 3]); y = Math.min(y, a[i * 3 + 1]); z = Math.max(z, Math.abs(a[i * 3 + 2])); }
            const top = P((15 * 22 + 10) * 6 + 5), bot = P(10 * 6); return {off:Math.max(...hands.map(p => Math.hypot(p[0], p[2]))), hy:[Math.min(...hands.map(p => p[1])), Math.max(...hands.map(p => p[1]))], x, y, z, broad:Math.hypot(top[0] - bot[0], top[1] - bot[1]), a}; };
          const r = {}; for (const [k, ph, w] of [['calm', 1, 0], ['some', 1, 5], ['fresh', 1, 14], ['later', 2.5, 14]]) r[k] = f(ph, w);
          r.moved = Math.max(...r.fresh.a.map((v, i) => Math.abs(v - r.later.a[i]))); for (const k of ['calm', 'some', 'fresh', 'later']){ delete r[k].a; for (const q in r[k]) r[k][q] = Array.isArray(r[k][q]) ? r[k][q].map(v => +v.toFixed(3)) : +r[k][q].toFixed(3); } r.moved = +r.moved.toFixed(3); return r; })()""")
        ks = ['calm', 'some', 'fresh', 'later']
        check(all(cl[k]['off'] < 0.001 and abs(cl[k]['hy'][0] + 0.57) < 0.001 and abs(cl[k]['hy'][1]) < 0.001 and abs(cl[k]['broad'] - 0.57) < 0.02 for k in ks) and cl['calm']['x'] < 1.0 and cl['calm']['y'] < -1.1
              and cl['calm']['y'] < cl['some']['y'] < cl['fresh']['y'] and cl['fresh']['x'] > 1.15 and cl['fresh']['y'] > -0.85 and cl['moved'] > 0.05 and 0.03 < cl['fresh']['z'] < 0.25,
              'nissens duk: hendene står i stanga i all slags vind, han henger i svak vind og ligger rett ut i frisk vind, er like bred i begge, og blafrer', cl)
        # her own boat with the flag on her, at noon, the camera close behind her
        await pg.evaluate("""(() => { WX_FORCE = {w:7, d:250}; S.t = Math.floor(S.t / 1440) * 1440 + 360; S.mult = 0; const b = S.boat; b.status = 'idle'; b.port = null; b.v = 0; PEERS.length = 0;
          b.liv = Object.assign({}, b.liv, {flag:{c:'JUL', s:'nisse'}}); const c = G3._debug.cam; c.helm = false; c.dist = 12; c.pitch = 0.16; c.yaw = 2.2; })()""")
        await pg.wait_for_timeout(6000)
        own = await pg.evaluate("({f:flagOf(S.boat.liv), str:livStr(S.boat), back:livFlag(livStr(S.boat))})")
        check(own['f'] == {'code': 'JUL', 'shape': 'nisse'} and 'f:JUL.nisse' in own['str'] and own['back'] == own['f'], 'egen båt: juleflagget står på henne som nissen, og koden de andre får, leses tilbake som det samme', own)
        close = "() => { for (const b of document.querySelectorAll('button[data-close]')) if (/Til sjøs|To sea/.test(b.textContent)) b.click(); }"
        await pg.evaluate(close); await pg.wait_for_timeout(1500)
        await shot(pg, os.path.join(OUT, 'julflagg3d_egen.jpg'))
        # three other players between her and the camera, one behind the other so that no boat hides another's flag (their flags in
        # the middle of the picture, clear of the HUD): the Christmas flag as the game sends it, the same with another shape in the code
        # (the nisse all the same), and a Swedish pennant
        await pg.evaluate("""(() => { const b = S.boat, bv = G3._debug.bv, e = G3._debug.eye, dx = e[0] - bv.x, dz = e[2] - bv.z, L = Math.hypot(dx, dz) || 1, u = [dx / L, dz / L], v = [-u[1], u[0]];
          const at = (a, w) => ({x:b.pos.x + (u[0] * a + v[0] * w) / 1000, y:b.pos.y + (u[1] * a + v[1] * w) / 1000}), hd = Math.atan2(v[0], -v[1]);
          const add = (id, a, w, liv) => PEERS.push(Object.assign({id, boat:'Julebris', vtype:'sjark', hd, v:0, st:'fishing', user:'Kari', fs:0, at:Date.now() + 36e5, liv}, at(a, w)));
          add('jul1aaaaaa', 12, -2, 'h:hvit;f:JUL.nisse;m:T.112.LK'); add('jul1bbbbbb', 17, 8, 'h:kobolt;f:JUL.rekt;m:N.12.B'); add('jul1cccccc', 7, -12, 'h:oksblod;f:SE.vimpel;m:F.7.H');
          G3._debug.cam.dist = 34; G3._debug.cam.pitch = 0.22; })()""")
        pf = {}
        for _ in range(30):
            await pg.wait_for_timeout(2000); pf = await pg.evaluate("(G3._debug.peerFlags || null)")
            if not pf or pf.get('drawn') == 3: break
        pf = pf or {}
        codes = sorted(pf.get('codes') or [])
        check(pf.get('drawn') == 3 and codes == ['JUL|nisse|', 'JUL|nisse|', 'SE|vimpel|'], 'andre spillere: juleflagget tegnes som nissen hos begge (også når koden sier rektangel), ved siden av en svensk vimpel', pf)
        await pg.evaluate(close); await pg.wait_for_timeout(1500)
        await shot(pg, os.path.join(OUT, 'julflagg3d_andre.jpg'))
        await pg.evaluate("PEERS.length = 0")
        check(errs == [], 'sidefeil', errs)
        await br.close()

asyncio.run(main())
