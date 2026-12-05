"""The whole game started on Direct3D 11 (Chrome on Windows, tools/d3d/ and .github/workflows/d3d-sjo.yml, on the session branch at 43bd984 only): does the 3D view come up,
which sea did it get, and did the GPU process live. Each start in a browser of its own (a fresh GPU process, a fresh localStorage).
python tools/d3d/spill.py   (after node build.mjs; prints one line per start and OK/FEIL)"""
import asyncio, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UT = os.path.join(HERE, 'ut'); os.makedirs(UT, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tests'))
from _env import GAME3D_MIN
from playwright.async_api import async_playwright
READ = """({active:G3.isActive(), why:G3.failWhy || '', lvl:G3._debug.seaLvl, basic:G3._debug.seaBasic, lite:G3._debug.seaLite, mid:G3._debug.seaMid,
  one:G3._debug.seaOne, vtf:G3._debug.sstVS, gpu:(() => { try { const c = document.createElement('canvas').getContext('webgl2'); const d = c.getExtension('WEBGL_debug_renderer_info'); return c.getParameter(d.UNMASKED_RENDERER_WEBGL); } catch (e){ return '?'; } })(),
  midMark:localStorage.getItem('dsb_sea_mid'), sea:localStorage.getItem('dsb_sea')})"""
STARTS = [('vanlig', ''), ('full', ',sealvl=0')]
async def main():
    res = {}
    async with async_playwright() as p:
        for nm, h in STARTS:
            clog = os.path.join(UT, 'chrome-spill-%s.log' % nm)
            br = await p.chromium.launch(channel=os.environ.get('D3D_CHANNEL', 'chrome'), args=['--use-angle=' + os.environ.get('D3D_ANGLE', 'd3d11'), '--ignore-gpu-blocklist', '--enable-gpu', '--enable-logging', '--v=0', '--log-file=' + clog])
            pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []; con = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: con.append(m.text[:200]))
            R = {}
            try:
                # (as _env.boot, with more time: Microsoft's basic renderer draws on the CPU, and the first run 04.12.2026 never saw «Start» in 90 s)
                pg.set_default_timeout(300000); await pg.goto(GAME3D_MIN + h)
                try: await pg.wait_for_selector('#obGo', state='visible', timeout=300000)
                except Exception:
                    st = await pg.evaluate("({ready:document.readyState, ob:!!document.getElementById('obGo'), modal:!!document.getElementById('modal') && !document.getElementById('modal').hidden, boot:typeof bootStage !== 'undefined' ? String(bootStage) : '', body:document.body.innerText.slice(0, 300)})")
                    print('   no Start:', json.dumps(st), con[-8:], flush=True); raise
                await pg.click('#obGo')
                await pg.wait_for_function("typeof G3 !== 'undefined' && (G3.isActive() || G3.failWhy)", timeout=400000)
                await pg.wait_for_timeout(8000)   # (a few seconds of drawing: a driver may do its work at the first frames)
                R = await pg.evaluate(READ)
                await pg.screenshot(path=os.path.join(UT, 'spill-%s.png' % nm))
            except Exception as e: R = dict(R, err=str(e)[:300])
            R['errs'] = errs[:3]
            await br.close()
            try: R['crash'] = [l.strip()[:200] for l in open(clog, encoding='utf-8', errors='replace') if re.search(r'exit_code|GPU process|CONTEXT_LOST', l)][:4]
            except Exception: R['crash'] = ['?']
            res[nm] = R; print(nm, json.dumps(R), flush=True)
    json.dump(res, open(os.path.join(UT, 'spill.json'), 'w'), indent=1)
    v, f = res.get('vanlig', {}), res.get('full', {})
    # (the machine in Actions has no GPU: Microsoft's basic renderer, which starts on the old level 1 by design; a PC with a GPU gets
    # the full sea, tests/mellomsjotest.py)
    warp = 'Basic Render' in str(v.get('gpu'))
    print(('OK  ' if v.get('active') and (v.get('lvl') == 1 if warp else v.get('lvl') == 0) and not v.get('crash') else 'FEIL') + ' a plain start on Direct3D: %s, and the GPU process lives' % ('the old level 1 on the basic renderer' if warp else 'the full sea'))
    print(('OK  ' if f.get('active') and f.get('lvl') == 0 and not f.get('lite') and not f.get('basic') and not f.get('crash') else 'FEIL') + ' #sealvl=0 on Direct3D: the full sea links and draws, and the GPU process lives')
asyncio.run(main())
