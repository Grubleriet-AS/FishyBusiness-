"""The device's own trial of what the picture got in bygg 2 (docs/planer/bygg-2.md; view3d/17j-skygger.js gfxProve): the buildings' surfaces and
the shadows on Lav, the mirror in the sea on Høy.

  1  the trial by itself, on frames of a known length: a device that goes from 16 to 100 ms a frame is told no, one that stays at 16 yes, one
     that was slow before and gets no slower yes; a stalled frame is not counted, and the answer is there within half a minute
  2  the surfaces in the page, on Lav by a building: the building is drawn without them first; when the frames are slow only while they are
     drawn, they go by themselves, the near versions are drawn no further out than they must, and the shadows are tried after them
  3  the mirror in the page, on Høy: when the frames are slow only while it is drawn, it goes out by itself (it never did before 29.12.2026:
     its strength was put to 0 before the trial read it, so the trial waited for ever)
  4  nothing of it is kept in the browser

Prints OK or FEIL per check."""
from _env import boot, GAME, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright
from havnelivtest import SET as HAVN, ERR


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''), flush=True)


# frames of ms0 without the thing and ms1 with it: what the trial says, and after how many seconds
RUN = """([ms0, ms1, stall]) => { const T = {st:'før', a:[], t:0, w:0}; let now = 0, held = true;
  for (let i = 0; i < 4000 && T.st !== 'ok' && T.st !== 'av'; i++){ const ms = held ? ms0 : ms1; now += ms; held = SKYGGE.prove(T, 5, !held, false, stall && i % 7 === 0 ? 2 : ms / 1000, now); }
  return {st:T.st, s:+(now / 1000).toFixed(1), med:T.with && Math.round(T.with), held:SKYGGE.prove(T, 5, true, false, 0.016, now)}; }"""
# the page's own frames made long only while the thing is drawn (no eval: the page's CSP stops it)
SLOW = """() => { const f = () => { if (IS){ const t = performance.now(); while (performance.now() - t < 500); } requestAnimationFrame(f); }; f(); }"""
KEPT = "Object.keys(localStorage).filter(k => /skygge|speil|flate/.test(k))"


async def page(br, addr, errs, lvl=None):
    pg = await br.new_page(viewport={'width': 480, 'height': 300}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.add_init_script(ERR); await boot(pg, addr); pg.set_default_timeout(300000); await pg.wait_for_function("G3.isActive()")
    if lvl: await pg.evaluate("v => { G3._debug.QUAL.fix = false; G3.quality(v); }", lvl)   # (the tests' level is Høy, held: #qfix)
    await pg.evaluate(HAVN); return pg


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        pg = await page(br, GAME3D_MIN, errs, 'low')
        q = {k: await pg.evaluate(RUN, a) for k, a in {'16 til 100': [16, 100, 0], '16 til 16': [16, 16, 0], '90 til 92': [90, 92, 0], '16 til 100 med stopp': [16, 100, 1]}.items()}
        check(q['16 til 100']['st'] == 'av' and q['16 til 100']['held'] and q['16 til 16']['st'] == 'ok' and not q['16 til 16']['held'] and q['90 til 92']['st'] == 'ok' and q['16 til 100 med stopp']['med'] == 100 and all(v['s'] < 30 for v in q.values()),
              'prøven sier nei når bildet blir tregere, ja når det ikke blir det, og er ferdig innen et halvt minutt', q)
        await pg.evaluate(SLOW.replace("IS", "BYGGFLATE.stand().cur && BYGGFLATE.stand().k > 0")); await pg.wait_for_function("() => BYGGFLATE.stand().st === 'på'"); a = await pg.evaluate("BYGGFLATE.stand()")
        await pg.wait_for_function("() => { const t = BYGGFLATE.stand().trial; return t && (t.st === 'av' || t.st === 'ok'); }"); await pg.wait_for_timeout(1500); b = await pg.evaluate("({...BYGGFLATE.stand(), sk:SKYGGE.stand().trial, lvl:G3._debug.QUAL.lvl})")
        check(a['hold'] and a['cur'] is False and b['trial']['st'] == 'av' and b['hold'] and b['cur'] is False and b['near'] >= 1, 'flatene på byggene prøves først uten, og går av seg selv der de gjør bildet tregt; bygget står', [a, b])
        check(b['sk'] and b['sk']['st'] == 'med' and abs(b['sk']['base'] - b['trial']['base']) < 1, 'skyggene prøves etter flatene, mot det bildet flatene ble målt mot', b['sk'])
        k = await pg.evaluate(KEPT); await pg.close()
        # sailed off in the middle of it: the trial starts again by the next building, it does not weigh one place against another
        pg = await page(br, GAME3D_MIN, errs, 'low'); await pg.wait_for_function("() => { const t = BYGGFLATE.stand().trial; return t && t.st === 'med'; }"); a = await pg.evaluate("BYGGFLATE.stand().trial")
        await pg.evaluate("(() => { const p = S.boat.pos; for (let r = 3; r < 40; r += 1) for (let v = 0; v < 6.28; v += 0.4){ const q = {x:p.x + Math.cos(v) * r, y:p.y + Math.sin(v) * r}; if (!isLand(q) && UNITA.every(U => Math.hypot(U.o[0] / 1000 - q.x, U.o[1] / 1000 - q.y) > 2) && rorbuNear(q, 2).length === 0){ S.boat.pos = q; G3._debug.flkLook(null); return; } } })()")
        try: await pg.wait_for_function("() => BYGGFLATE.stand().trial.st === 'før'", timeout=60000)
        except Exception: pass
        b = await pg.evaluate("BYGGFLATE.stand().trial"); check(a['st'] == 'med' and b['st'] == 'før', 'seiler båten bort midt i prøven, begynner den på nytt ved neste bygg', [a, b]); await pg.close()
        pg = await page(br, GAME + ',skygge1', errs); await pg.evaluate(SLOW.replace("IS", "SPEILET.stand().k > 0.05")); await pg.wait_for_function("() => { const q = SPEILET.stand(); return q.st === 'på' && q.trial; }"); a = await pg.evaluate("SPEILET.stand()")
        try: await pg.wait_for_function("() => SPEILET.stand().trial.st === 'av'", timeout=90000)
        except Exception: pass
        await pg.wait_for_timeout(1000); b = await pg.evaluate("SPEILET.stand()")
        check(b['trial']['st'] == 'av' and b['k'] == 0 and b['trial']['with'] > b['trial']['base'] * 1.12, 'speilet i sjøen går av seg selv der det gjør bildet tregt', [a, b])
        k += await pg.evaluate(KEPT); check(not k, 'prøven lagrer ingenting i nettleseren', k)
        print('sidefeil', errs); await br.close()


if __name__ == "__main__": asyncio.run(main())
