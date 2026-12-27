"""A WebGL context lost while the page is out of sight, with the shaders just made (klynge:f2808118, 22.-27.12.2026): «konteksten er
mistet» from glSettle after the sea had linked, several times in one session. A phone takes the GPU from a page that is put away; the
start took that for the sea being too heavy, and put the device a sea level down for good (dsb_sea 1, dsb_sea_re no), a level each time.
Each case is a new browser context. The context is lost in the pause after the sea (glSettle's 80 ms), and given back 1.5 s later:
  1. out of sight, the full sea: it comes back on the full sea, with no mark left and no error reported
  2. the same, the loss told first when the page is back in sight
  3. out of sight on the middle sea (level 1): the middle sea is not marked off
  4. out of sight on the full sea once more (r2): it is not used up, and comes through afterwards
  5. in sight: as before, a level down, and the error reported
python3 tests/sjobortetest.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME3D_MIN
from playwright.async_api import async_playwright

INIT = """(() => { const how = %s, keys = %s; let hid = false, n = 0; window.__errs = []; window.__lost = 0;
  if (!sessionStorage.getItem('t_set')){ sessionStorage.setItem('t_set', '1'); for (const k in keys) localStorage.setItem(k, keys[k]); }
  Object.defineProperty(document, 'hidden', {get:() => hid}); Object.defineProperty(document, 'visibilityState', {get:() => hid ? 'hidden' : 'visible'});
  const see = on => { hid = !on; document.dispatchEvent(new Event('visibilitychange')); }, st = window.setTimeout;
  window.setTimeout = function (f, ms){
    if (ms === 80 && !n && /glSettle/.test(new Error().stack)){ n = 1; const c = document.getElementById('gl'), x = (c.getContext('webgl2') || c.getContext('webgl')).getExtension('WEBGL_lose_context');
      if (how !== 'synlig') see(false); if (how === 'sent') see(true);
      x.loseContext(); window.__lost = 1; st(() => { if (hid) see(true); st(() => x.restoreContext(), 100); }, 1500); }
    return st.apply(this, arguments); };
  const ce = console.error; console.error = function (...a){ window.__errs.push(a.map(String).join(' ').slice(0, 160)); return ce.apply(this, a); }; })()"""
READ = """({lost:window.__lost, on:G3.isActive(), why:G3.failWhy, lvl:G3._debug.seaLvl, midOn:!!G3._debug.seaMid, sea:localStorage.getItem('dsb_sea'), mid:localStorage.getItem('dsb_sea_mid'),
  tryLeft:localStorage.getItem('dsb_sea_try'), midTry:localStorage.getItem('dsb_sea_midtry'), re:localStorage.getItem('dsb_sea_re'), errs:window.__errs.filter(e => /konteksten/.test(e)).length})"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def case(b, how, keys, errs):
    ctx = await b.new_context(viewport={'width': 900, 'height': 600}); await ctx.add_init_script(INIT % (json.dumps(how), json.dumps(keys))); pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); r = None
    await pg.goto(GAME3D_MIN)
    for _ in range(90):
        await pg.wait_for_timeout(1000)
        if await pg.locator('#obGo').is_visible(): await pg.click('#obGo'); continue
        r = await pg.evaluate("typeof G3 === 'undefined' || typeof S === 'undefined' || !S ? null : " + READ)
        if r and r['lost'] and r['on']: break
    await ctx.close(); return r or {}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        up = lambda r: r.get('lost') and r.get('on') and not r['why'] and r['tryLeft'] is None and r['midTry'] is None
        r = await case(b, 'borte', {}, errs)
        check(up(r) and r['lvl'] == 0 and r['sea'] is None and r['re'] != 'r2:no' and not r['errs'], 'mistet mens siden var borte: full sjø når den kommer tilbake, og ingen feil meldt', r)
        r = await case(b, 'sent', {}, errs)
        check(up(r) and r['lvl'] == 0 and r['sea'] is None and not r['errs'], 'mistet mens siden var borte, sagt fra først når den er tilbake: full sjø', r)
        r = await case(b, 'borte', {'dsb_sea': '1', 'dsb_sea_re': 'r2:no'}, errs)
        check(up(r) and r['lvl'] == 1 and r['midOn'] and r['sea'] == '1' and r['mid'] is None, 'på mellomsjøen: den blir ikke merket av', r)
        r = await case(b, 'borte', {'dsb_sea': '1'}, errs)
        check(up(r) and r['lvl'] == 0 and r['sea'] is None and r['re'] == 'r2:ok', 'på full sjø på nytt: forsøket er ikke brukt opp, og det virker etterpå', r)
        r = await case(b, 'synlig', {}, errs)
        check(up(r) and r['lvl'] == 1 and r['sea'] == '1' and r['errs'], 'mistet med siden framme: et sjønivå ned og feilen meldt, som før', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
