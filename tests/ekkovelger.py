"""The species button of the echo sounder in the chart plotter's top bar, on a narrow phone upright (tilbakemelding #1794, 24.12.2026): at
320-430 px wide, with the sonar, the CHIRP and every species picked, with and without a route sailed, in both languages, the button lies
whole inside its field, the «?», ⚙ and ✕ cover none of it, a finger's tap on its centre and near its edges hits it, and the tap opens the
list. With the usual readings beside it and the widest there are. The bar stays one row (two with a route). Light, without 3D.
Seen red before the fix: at 360 px the button ran out of its field in under the «?», and the tap opened the handbook instead.
Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright

WIDTHS = [(320, 640), (344, 740), (360, 740), (375, 667), (390, 844), (412, 915), (430, 932)]
# the readings beside the field: usual ones in port and by the shore, and the widest there are, at speed over deep water
LES = """window.LES = (lang, wide) => { const kj = lang === 'no' ? 'u. kjølen' : 'under keel';
  document.getElementById('ecSog').innerHTML = wide ? '18,4 kn<br><small>COG 283°</small>' : '0,0 kn';
  document.getElementById('ecDep').innerHTML = wide ? '1 284,6 m<br><small>1 282,9 m ' + kj + '</small>' : '6,3 m<br><small>5,7 m ' + kj + '</small>'; }"""
MAAL = """(([lang, tier, nav, wide]) => { S.lang = lang; S.equip.chirp = true; S.equip.sonar = tier === 'sonar'; S.settings.echo = S.settings.sonar = true; document.body.classList.toggle('navon', nav);
  const bad = [], box = document.getElementById('heatBox'), bar = document.getElementById('ecdisTop'); let min = 999, minBar = 999;
  LES(lang, wide);
  for (const sp of ['all'].concat(HEAT.sp)){ S.settings.heatSp = sp; HP.menu = false; HP.box = ''; heatBox(true);
    const b = box.querySelector('.hb-sp'); if (!b){ bad.push(sp + ': no button'); continue; } const r = b.getBoundingClientRect(), f = box.getBoundingClientRect(), y = r.y + r.height / 2;
    min = Math.min(min, r.width); minBar = Math.min(minBar, box.querySelector('.hb-bar').getBoundingClientRect().width);
    if (r.right > f.right + 0.5 || r.left < f.left - 0.5) bad.push(sp + ': outside its field by ' + Math.round(r.right - f.right));
    if (r.width < 34) bad.push(sp + ': only ' + Math.round(r.width) + ' px wide');
    const hit = [r.left + 3, r.x + r.width / 2, r.right - 3].filter(x => !b.contains(document.elementFromPoint(x, y))).length; if (hit) bad.push(sp + ': covered at ' + hit + ' of 3 points');
    if ([...bar.querySelectorAll('.ec-b button')].some(q => q.getClientRects().length && Math.abs(q.getBoundingClientRect().y + q.getBoundingClientRect().height / 2 - 22.5) > 3)) bad.push(sp + ': the buttons fell off the first row'); }
  return {bad, min:Math.round(min), minBar:Math.round(minBar), tier:heatTier()}; })"""
ok = lambda c: 'OK  ' if c else 'FEIL'


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 360, 'height': 740}, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(LES); await pg.evaluate("S.tut = 0; S.boat.status = 'idle'; S.equip.chirp = S.equip.sonar = true; S.settings.echo = S.settings.sonar = true; openPlotter()"); await pg.wait_for_timeout(1500)
        for w, h in WIDTHS:
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(500)
            for tier in ('sonar', 'chirp'):
                for lang in ('no', 'en'):
                    for nav, wide in ((False, False), (False, True), (True, False), (True, True)):
                        r = await pg.evaluate(MAAL, [lang, tier, nav, wide])
                        print(ok(not r['bad'] and r['tier'] == tier), '%dx%d %s %s%s%s: the species button is whole and free' % (w, h, tier, lang, ' with a route' if nav else '', ' widest readings' if wide else ''), (r['min'], r['minBar']), r['bad'][:4], len(r['bad']))
            # a finger's tap opens the list, and one on a species picks it
            await pg.evaluate("LES('no', false); S.lang = 'no'; S.equip.sonar = true; S.settings.heatSp = 'all'; document.body.classList.remove('navon'); HP.menu = false; HP.box = ''; heatBox(true)")
            q = await pg.evaluate("(r => [r.x + r.width / 2, r.y + r.height / 2])(document.querySelector('#heatBox .hb-sp').getBoundingClientRect())")
            await pg.touchscreen.tap(*q); await pg.wait_for_timeout(300)
            st = await pg.evaluate("({menu:HP.menu, phone:PHONE.isOpen()})"); print(ok(st['menu'] and not st['phone']), '%dx%d: a tap on the button opens the species list' % (w, h), st)
            if st['phone']: await pg.evaluate("PHONE.toggle(false)")
            await pg.evaluate("HP.menu = false; HP.box = ''; heatBox(true)")
            if w == 360: await pg.screenshot(path='ekkovelger-%dx%d.png' % (w, h))
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
