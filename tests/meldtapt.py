"""«Meld tapt redskap» while the gear is still adrift and a boat in the company has a radar (Driftsplan 4 D4-1b no. 3, ui/phone/14-act.js):
reported, it is taken off the sea and no radar can find it, so the game first says how many hours are left and lets you wait. Without a
radar, or with the buoys gone, it is reported at the first tap as before. Real taps in 800×1280 and 1280×800; a picture of each
(tests/out/meldtapt-*.png). Seen red against the build before: the gear was gone at the first tap. Prints OK or FEIL per check."""
from _env import OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' and not ok else ''))


SETUP = """J => { S.lang = 'no'; const p = S.boat.pos, a = {x:p.x + 2, y:p.y}, s = {id:'gd', vid:S.cur, kind:'garn', n:10, a, b:{x:a.x + 0.4, y:a.y}, tSet:S.t - 3000, depth:60, mesh:180, ty:'bunn', acc:{}, dead:0, lost:null, rep:false, warn:0, cond:0.9};
  S.boat.type = 'sjark'; applyVessel(); S.sets = [s]; S.gearLog = [gearLogEntry(s)]; S.equip.radar = J.radar; gearAdrift(s, 5000); s.drift.t0 = s.lost = S.t - 600; if (!J.drift) delete s.drift;
  $('modal').hidden = true; PHONE.open('redskap'); PHONE.dact('redskap', 'sub', {s:'sjo'}); PHONE.render(); const b = document.querySelector('[data-pa=grrep]'); if (b) b.scrollIntoView({block:'center'}); return {b:!!b, note:b ? b.previousElementSibling.textContent : null}; }"""
READ = "(() => { const m = document.getElementById('modal'); return {open:!m.hidden, text:m.hidden ? '' : m.innerText, gear:S.sets.length, h:[...m.querySelectorAll('button')].map(b => Math.round(b.getBoundingClientRect().height))}; })()"


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        for name, w, h in (('staende', 800, 1280), ('liggende', 1280, 800)):
            ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=True); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg); await pg.wait_for_timeout(300)
            async def tap(sel):
                try: await pg.locator(sel).first.tap(timeout=2500)
                except Exception: print('     (fant ikke ' + sel + ')')
                await pg.wait_for_timeout(200)
            q = await pg.evaluate(SETUP, dict(radar=True, drift=True)); check(q['b'] and '38 timer til' in (q['note'] or ''), name + ': på drift med radar: kortet sier hvor lenge det kan finnes', q)
            await tap('[data-pa=grrep]'); r = await pg.evaluate(READ); await pg.screenshot(path=os.path.join(OUT, 'meldtapt-' + name + '.png'))
            check(r['open'] and '38 timer' in r['text'] and 'Vent med å melde' in r['text'] and r['gear'] == 1, name + ': første trykk spør, og sier timene som er igjen', r); check(r['h'] and min(r['h']) >= 48, name + ': knappene er minst 48 px', r['h'])
            await tap('#modal [data-close]'); r = await pg.evaluate(READ); check(not r['open'] and r['gear'] == 1, name + ': «Vent med å melde»: redskapet driver videre', r)
            await tap('[data-pa=grrep]'); await tap('#grRepGo'); r = await pg.evaluate(READ); check(not r['open'] and r['gear'] == 0, name + ': «Meld tapt likevel»: meldt', r)
            for J, no in ((dict(radar=False, drift=True), 'uten radar i rederiet'), (dict(radar=True, drift=False), 'blåsene borte')):
                await pg.evaluate(SETUP, J); await tap('[data-pa=grrep]'); r = await pg.evaluate(READ); check(not r['open'] and r['gear'] == 0, name + ': ' + no + ': meldes med en gang, som før', r)
            await ctx.close()
        await br.close(); print('sidefeil', errs)
asyncio.run(main())
