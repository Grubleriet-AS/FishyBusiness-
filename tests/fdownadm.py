"""The fished-down sea for the developers only, and only with the Admin app's switch on (Jonas 14.12.2026: «Bryter, av som standard»;
ui/03-map.js renderStatic «fdown», ui/06f-fishguide.js fdTxt, the card in ui/phone/05-rigg-innst-admin.js, admFdown in
ui/phone/14-act.js). An admin with the switch off sees the chart as a player does: no red patches, no «Nedfisket her (admin)» in the
Fish guide; with it on both come back, the open chart at once; a player who is not admin never sees them, even with the switch in the
save. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# the boat at sea a little off its harbour, and the sea round it fished down to 0.4 (cells of 2 km, 7 x 7 of them)
SETUP = """() => { S.tut = 0; S.lang = 'no'; const b = S.boat, h = PORTS[0].p; let p = null;
  for (let r = 1.5; r < 12 && !p; r += 0.5) for (let a = 0; a < 16 && !p; a++){ const q = {x:h.x + r * Math.cos(a * Math.PI / 8), y:h.y + r * Math.sin(a * Math.PI / 8)}; let land = true; try { land = isLand(q); } catch (e){} if (!land) p = q; }
  S.plan = null; S.draft = []; b.status = 'idle'; b.port = null; b.berth = null; b.v = 0; b.dyn = null; b.anch = null; b.pos = p; S.stock = {}; const c = stockIdx(p), cx = gridKeyX(c), cy = gridKeyY(c);
  for (let x = cx - 3; x <= cx + 3; x++) for (let y = cy - 3; y <= cy + 3; y++) S.stock[gridKey(x, y)] = 0.4;
  if (typeof fishedDown === 'function') fishedDown.c = null;
  S.settings.plotter = false; openPlotter(); view.cx = p.x; view.cy = p.y; view.z = MAP_H / 20; applyView(); renderStatic(); return p; }"""
STATE = """() => { renderStatic(); const fd = document.querySelectorAll('#gStatic .fdown circle').length; PHONE.show(true); PHONE.open('guide');
  const g = !!document.querySelector('#phone .gd-fd'); PHONE.show(false); return {fd, g}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("!!MAPD.core && !!MAPD.core.buf", timeout=60000)
        await pg.evaluate(SETUP)
        adm = await pg.evaluate("adminOk()")
        check(adm, 'testen går som admin (adminOk utenfor de offentlige adressene)', adm)
        await pg.evaluate("() => { S.adm = S.adm || {}; delete S.adm.fdown; }")
        off = await pg.evaluate(STATE)
        check(off['fd'] == 0 and not off['g'], 'admin med bryteren av (standard): ingen røde sirkler og ingen «Nedfisket her»', off)
        # the switch from the Admin app, as a tap does it, with the chart open: it is redrawn at once
        await pg.evaluate("() => { PHONE.show(true); PHONE.open('admin'); }")
        card = await pg.evaluate("() => { const t = document.querySelector('#phone .ph-appv').innerText; return /Vis nedfisket/.test(t) && !!document.querySelector('#phone [data-pa=admFdown]'); }")
        check(card, 'Admin-appen har kortet «Vis nedfisket» med en knapp', card)
        await pg.evaluate("() => { const k = document.querySelector('#phone [data-pa=admFdown]'); if (k) k.click(); PHONE.show(false); }")
        await pg.wait_for_timeout(300)
        live = await pg.evaluate("document.querySelectorAll('#gStatic .fdown circle').length")
        on = await pg.evaluate(STATE)
        check(live > 0 and on['fd'] > 0 and on['g'], 'bryteren på: sirklene (straks i det åpne kartet) og «Nedfisket her (admin)» kommer', [live, on])
        # a player: not admin, even with the switch standing in the save
        await pg.evaluate("() => { window.__adm = adminOk; adminOk = () => false; }")
        pl = await pg.evaluate(STATE)
        check(pl['fd'] == 0 and not pl['g'], 'en spiller (ikke admin) ser dem aldri, selv med bryteren på i lagringen', pl)
        await pg.evaluate("() => { adminOk = window.__adm; }")
        check(not errs, 'sidefeil', errs)
        await b.close()

asyncio.run(main())
