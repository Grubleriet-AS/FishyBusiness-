"""The handbook's pages when the network drops the fetch (klynge:4e30536c, 21.12.2026): the pages (handbok.json, 230 KB) are fetched
in the background the first time a «?» is drawn (ui/07e-hjelpknapp.js), and Safari on iOS and macOS says «Load failed» for a fetch the
network drops (a phone between Wi-Fi and the mobile net, the app put away). The game told that to the error list as
«handbok: Load failed», which the noise filter (errNoise, ui/10f-cloud.js) did not know with the prefix, though Chrome's
«Failed to fetch» for the same thing was dropped. Here fetch() is made to throw Safari's TypeError for handbok.json:
  1. the first time: hent() gives up (feilet) and the network's failure is not told to the error list; the next hent() (the
     player's «Prøv igjen» or a tap on «?») brings the pages;
  2. an HTTP 500 every time: that is still told to the error list (a fault of ours, not the network's).
Prints OK or FEIL per check, and the page errors last."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

# fetch() for handbok.json fails as the test says (mode 'net': Safari's TypeError; 'http': a 500), the first n times (-1: always);
# every call to cloudErr is kept
STUB = """(() => { const a = window.__hbA; window.__hb = {n:0, errs:[]}; const f0 = window.fetch.bind(window);
  window.fetch = (u, o) => { if (/handbok\\.json/.test(String(u))){ window.__hb.n++; if (a.n < 0 || window.__hb.n <= a.n)
      return a.mode === 'net' ? Promise.reject(new TypeError('Load failed')) : Promise.resolve(new Response('x', {status:500})); }
    return f0(u, o); }; })()"""
SPY = """() => { const c0 = window.cloudErr; window.cloudErr = (...x) => { window.__hb.errs.push(String(x[0])); return c0(...x); }; return {klar:OPPSLAG.klar(), n:window.__hb.n}; }"""
RUN = """async () => { const t = Date.now(); const r = await OPPSLAG.hent(); return {pages:Array.isArray(r) ? r.length : null, klar:OPPSLAG.klar(), feilet:OPPSLAG.feilet(),
  tries:window.__hb.n, errs:window.__hb.errs.filter(m => /^handbok/.test(m)), ms:Date.now() - t}; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for mode, n, tag in [('net', 1, '1'), ('http', -1, '2')]:
            ctx = await br.new_context(viewport={'width':1280, 'height':800}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await ctx.add_init_script('window.__hbA = ' + json.dumps({'mode':mode, 'n':n}) + ';' + STUB)
            await boot(pg, GAME)
            pre = await pg.evaluate(SPY)
            check(not pre['klar'] and pre['n'] == 0, tag + ': the pages are not fetched at the start (the check starts from nothing)', pre)
            r = await pg.evaluate(RUN)
            if tag == '1':
                check(r and r['feilet'] and not r['klar'] and r['tries'] == 1, '1: the network drops the fetch: hent() gives up, asked once', r)
                check(r and not r['errs'], '1: a failure of the network alone is not told to the error list', r)
                r2 = await pg.evaluate(RUN)
                check(r2 and r2['klar'] and r2['pages'] and r2['tries'] == 2 and not r2['errs'], '1: the next hent() brings the pages', r2)
            else:
                check(r and r['feilet'] and r['errs'] and 'HTTP 500' in r['errs'][0], '2: an HTTP 500 is still told to the error list', r)
            print('   sidefeil:', errs)
            if errs: bad.append('sidefeil')
            await ctx.close()
        await br.close()
    print('ALT OK' if not bad else 'FEIL: ' + '; '.join(bad))

asyncio.run(main())
