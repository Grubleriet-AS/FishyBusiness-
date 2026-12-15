"""«?» on the surfaces without a head (OV8, steg 249, ui/07e-hjelpknapp.js HJQ.flateKnapp and HJQ.feste): the strip's card and the whole
status box, the chart plotter, the deck log, Father's naust and the pub in 3D. In 800×1280, 1280×800 and 390×844 each «?» is at least 44 px
to tap, is the top element at its centre, covers none of the buttons and the text beside it, opens its own page in Håndboka with ‹ back to
the surface (the phone closes, the surface is still open), and is counted as hjelp {s, a} with the surface's own name. In 390×844 the deck
log's «?» is also tried grey (its page given no surface): a tap says there is no page and is counted as hjelp_mangler {s}. The strip itself
(the phone upright) has no «?»: it is one button already, and the card it opens has it.
The rooms in 3D refuse #no3d (KYST_LITE), so this runs with the scene (GAME3D_MIN) and stands in D3.
Seen red before the buttons: «ingen «?»» on every surface. Prints OK or FEIL per check, and a picture of each row in tests/out."""
from _env import *
import asyncio, json, os
from playwright.async_api import async_playwright

OUT = 'flatehjelp'


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# the «?» found by sel: its size, whether it is the top element at its centre, grey or not, and the elements beside it (in its row) it overlaps
GEO = """(([sel, nab]) => { const b = document.querySelector(sel); if (!b) return null; const r = b.getBoundingClientRect();
  const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
  // the visible disc or box of the button: the whole box for the rooms' framed buttons, the inner disc (26 px) for the round ones
  const disc = b.closest('.pb-top') ? r : {x:r.x + r.width / 2 - 13, y:r.y + r.height / 2 - 13, width:26, height:26};
  const hit = (a, c) => a.x < c.x + c.width - 0.5 && c.x < a.x + a.width - 0.5 && a.y < c.y + c.height - 0.5 && c.y < a.y + a.height - 0.5;
  const over = [];
  for (const n of document.querySelectorAll(nab)){ if (n === b || n.contains(b) || b.contains(n) || !n.getClientRects().length) continue;
    // text: the rectangle of its glyphs, not of its box, cut to what the boxes round it let show (a text cut short with «…» is not drawn past it)
    let g = n.matches('button') ? n.getBoundingClientRect() : (rg => { rg.selectNodeContents(n); return rg.getBoundingClientRect(); })(document.createRange());
    for (let a = n; a && a !== document.body; a = a.parentElement){ if (getComputedStyle(a).overflowX === 'visible') continue; const c = a.getBoundingClientRect();
      const x0 = Math.max(g.x, c.x), x1 = Math.min(g.x + g.width, c.x + c.width); g = {x:x0, y:g.y, width:Math.max(0, x1 - x0), height:g.height}; }
    if (g.width && hit(n.matches('button') ? r : disc, g)) over.push((n.id || n.className || n.tagName) + ' ' + (n.textContent || '').trim().slice(0, 16)); }
  return {w:Math.round(r.width), h:Math.round(r.height), top:top === b || b.contains(top), grey:b.classList.contains('mangler'), s:b.dataset.hjs, over}; })"""
EV = "(k => window.__ev.filter(e => e[0] === k))"


# a finger's tap at the centre of what sel finds (CDP touch, so pointerdown and the rest come as on a phone: a JS click() missed that
# the card closed on the first touch in the phone over it)
async def tap(pg, sel):
    r = await pg.evaluate("(s => { const e = [...document.querySelectorAll(s)].find(x => x.getClientRects().length); if (!e) return null; const q = e.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; })", sel)
    if not r: return False
    c = await pg.context.new_cdp_session(pg)
    await c.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]})
    await c.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    await c.detach(); return True


# after: JS run right after the tap (the box drawn anew while the pages come); the pages are waited for before the checks
async def surface(pg, tag, name, sel, nab, page, still, after=None):
    g = await pg.evaluate(GEO, [sel, nab])
    if g is None:
        check(False, tag + ' ' + name + ': ingen «?»'); return
    check(g['w'] >= 44 and g['h'] >= 44, tag + ' ' + name + ': «?» er minst 44 × 44 px', [g['w'], g['h']])
    check(g['top'], tag + ' ' + name + ': «?» ligger øverst der den trykkes (ingenting over den)')
    check(not g['over'], tag + ' ' + name + ': «?» dekker ingenting ved siden av', g['over'])
    check(not g['grey'], tag + ' ' + name + ': «?» er ikke grå, siden finnes')
    n0 = len(await pg.evaluate(EV, 'hjelp'))
    await tap(pg, sel)
    if after: await pg.evaluate(after)
    await pg.wait_for_function("OPPSLAG.klar()", timeout=20000); await pg.wait_for_timeout(800)
    st = await pg.evaluate("(id => ({open:PHONE.isOpen(), app:PHONE.app, side:!!document.querySelector('#phView #hbs-' + id)}))", page)
    check(st['open'] and st['app'] == 'handbok' and st['side'], tag + ' ' + name + ': «?» åpner siden ' + page, st)
    ev = (await pg.evaluate(EV, 'hjelp'))[n0:]
    check(ev == [['hjelp', {'s': g['s'], 'a': page}]], tag + ' ' + name + ': trykket telles som hjelp {s, a} med flatens navn', ev)
    await tap(pg, '#phone .ph-nav [data-pa=back]'); await pg.wait_for_timeout(600)
    st = await pg.evaluate("(() => ({open:PHONE.isOpen(), still:" + still + "}))()")
    check(not st['open'] and st['still'], tag + ' ' + name + ': ‹ lukker telefonen, og flaten står der fortsatt', st)


async def run(b, w, h):
    tag = '%dx%d' % (w, h)
    ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    hb = []; pg.on('request', lambda r: hb.append(r.url) if 'handbok.json' in r.url else None)
    async def treg(route):   # (the pages come slowly, as on a phone's net: the first tap waits for them)
        await asyncio.sleep(2); r = await route.fetch(); await route.fulfill(response=r)
    await pg.route('**/handbok.json*', treg)
    await boot(pg, GAME3D_MIN)
    await pg.evaluate("window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d]); S.boat.status = 'idle'; renderActs(); renderHud()")
    # the box is drawn from the start, with its «?»: the handbook (230 KB) is still not fetched before a surface opens or a «?» is tapped
    await pg.wait_for_timeout(1500)
    check(hb == [], tag + ': Håndboka er ikke hentet ved oppstart, selv om boksen har sin «?»', hb)
    # the strip: on a phone upright it has no «?» of its own; the card it opens has. The first tap fetches the pages, and the box is
    # drawn anew while they come (the clock, the till): the page opens all the same
    strip = await pg.evaluate("document.body.classList.contains('hudstrip')")
    if strip:
        check(await pg.evaluate("!document.querySelector('#hud .hj-f')"), tag + ' stripa: stripa selv har ingen «?» (hele stripa er én knapp)')
        await pg.evaluate("hudCardOpen(true)"); await pg.wait_for_timeout(400)
    await pg.locator('#hud').screenshot(path=os.path.join(OUT + '-' + tag + '-stripa.png'))
    await surface(pg, tag, 'stripa' + (' (kortet)' if strip else ' (hele boksen)'), '#hud .hd .hj-f', '#hud .hd > *, #hud .st', 'stripa-og-statusboksen',
                  "document.body.classList.contains('hudcard') === " + ('true' if strip else 'false'), after="S.cash += 1; renderHud()")
    await pg.evaluate("hudCardOpen(false)")
    # the chart plotter
    await pg.evaluate("openPlotter()"); await pg.wait_for_timeout(2000)
    await pg.locator('#ecdisTop').screenshot(path=os.path.join(OUT + '-' + tag + '-kartplotter.png'))
    await surface(pg, tag, 'kartplotteren', '#ecdisTop .hj-f', '#ecdisTop .ec-b > *, #ecdisTop .ec-f', 'kartplotteren', "document.body.classList.contains('vplot')")
    await pg.evaluate("G3.show(true)"); await pg.wait_for_timeout(1200)
    # the deck log
    await pg.evaluate("BOOK.open()"); await pg.wait_for_timeout(800)
    await pg.locator('#book .bk-ctrl').screenshot(path=os.path.join(OUT + '-' + tag + '-dekksdagbok.png'))
    await surface(pg, tag, 'dekksdagboka', '#book .bk-ctrl .hj-f', '#book .bk-ctrl > *', 'dekksdagboka', "BOOK.isOpen()")
    if w == 390:
        # grey: the page names no surface (as before it was written); a tap stays and is counted apart
        await pg.evaluate("OPPSLAG.side('dekksdagboka').flater = []; HJQ.oppdater()")
        g = await pg.evaluate(GEO, ['#book .bk-ctrl .hj-f', '#book .bk-ctrl > *'])
        check(g and g['grey'], tag + ' dekksdagboka: uten side er «?» grå', g)
        await tap(pg, '#book .bk-ctrl .hj-f'); await pg.wait_for_timeout(400)
        st = await pg.evaluate("({open:PHONE.isOpen(), toast:(document.getElementById('toast') || {}).innerText || '', book:BOOK.isOpen()})")
        check(not st['open'] and 'ingen side' in st['toast'] and st['book'], tag + ' dekksdagboka: den grå «?» sier at siden ikke finnes, og boka står', st)
        check((await pg.evaluate(EV, 'hjelp_mangler'))[-1:] == [['hjelp_mangler', {'s': 'dekksdagbok'}]], tag + ' dekksdagboka: det grå trykket telles som hjelp_mangler {s}', await pg.evaluate(EV, 'hjelp_mangler'))
        await pg.evaluate("OPPSLAG.side('dekksdagboka').flater = ['dekksdagbok']; HJQ.oppdater()")
    await pg.evaluate("BOOK.close()"); await pg.wait_for_timeout(500)
    # Father's naust in 3D
    ok = await pg.evaluate("""(async () => { const F = portById('finnsnes'); await mapNeed(F.p, MAPD.simR); S.home = 'finnsnes'; S.naust = null; naustSite(); S.tut = 0;
      S.plan = null; S.draft = []; dock('finnsnes', 'naust'); renderActs(); return NAUST3D.open(); })()""")
    check(ok, tag + ' naustet: rommet åpner i 3D')
    if ok:
        await pg.wait_for_timeout(1500)
        await pg.locator('#naust3 .pb-top').screenshot(path=os.path.join(OUT + '-' + tag + '-naust.png'))
        await surface(pg, tag, 'naustet', '#naust3 .pb-top .hj-f', '#naust3 .pb-top > *', 'fars-naust', "NAUST3D.isOpen()")
        sz = await pg.evaluate("[...document.querySelectorAll('#naust3 .pb-top button')].map(b => Math.round(b.getBoundingClientRect().height))")
        check(all(x >= 44 for x in sz), tag + ' naustet: «Liste» og «Gå ut» er også minst 44 px høye', sz)
        await pg.evaluate("NAUST3D.close()")
    # the pub in 3D, in the evening
    await pg.evaluate("S.t = Math.floor(S.t / 1440) * 1440 + 20 * 60; PUB3.open()"); await pg.wait_for_timeout(2500)
    if await pg.evaluate("PUB3.isOpen()"):
        await pg.locator('#pub3 .pb-top').screenshot(path=os.path.join(OUT + '-' + tag + '-pub.png'))
        await surface(pg, tag, 'puben', '#pub3 .pb-top .hj-f', '#pub3 .pb-top > *', 'puben', "PUB3.isOpen()")
        t = await pg.evaluate("(e => [e.scrollWidth, e.clientWidth, e.textContent])(document.querySelector('#pub3 .pb-t'))")
        check(t[0] <= t[1] + 1, tag + ' puben: tittelen med stedsnavnet får plass ved siden av knappene (Gemini 15.12.2026)', t)
        await pg.evaluate("PUB3.close()")
    else: check(False, tag + ' puben: rommet åpner i 3D')
    check(errs == [], tag + ': sidefeil', errs)
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        fmt = [(800, 1280), (1280, 800), (390, 844)]
        if os.environ.get('KYST_FLATE_FMT'): fmt = [tuple(map(int, os.environ['KYST_FLATE_FMT'].split('x')))]   # (one format, to see one check red)
        for w, h in fmt: await run(b, w, h)
        await b.close()

asyncio.run(main())
