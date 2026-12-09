"""Moving a hand to another boat of the company (core/04-crew.js crewMove, ui/phone/13-mannskap-bank-meld.js; Jonas 09.12.2026 after
Discord): two boats at the quay in Finnsnes, the button «Flytt til «…»» on the hand's card in Mannskap, the tap, and the hand on the other
boat; the note when the other boat lies elsewhere. Both formats, a screenshot each."""
from _env import GAME, boot
import asyncio, json, os
from playwright.async_api import async_playwright

OK = []
def check(c, label, val=''):
    OK.append(bool(c)); print(('OK   ' if c else 'FEIL ') + label, json.dumps(val, ensure_ascii=False, default=str)[:300])

SETUP = """() => { const b = S.boat, q = portById('finnsnes'); b.port = 'finnsnes'; b.pos = {x:q.p.x, y:q.p.y}; b.berth = 'main'; b.status = 'port'; S.ops = null;
  ensureFleet(); if (S.fleet.length < 2){ const v = newVesselObj('sjark', 'finnsnes'); vget(v, 'boat').status = 'port'; }
  const c = genCrew(); c.name = 'Stian Nilsen'; S.crew = [c]; return {fleet:S.fleet.length, other:vget(S.fleet.find(v => v.id !== S.cur), 'boatName')}; }"""
OPEN = """() => { DOCK.open('beholdning:crew'); document.querySelector('#drawerBody [data-pa=open][data-a=mannskap]').click(); }"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for w, h, tag in [(1280, 800, 'liggende'), (800, 1280, 'staaende')]:
            pg = await br.new_page(viewport={'width': w, 'height': h}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME + '#no3d')
            L0 = await pg.evaluate(SETUP); print(tag, L0)
            await pg.evaluate(OPEN); await pg.wait_for_timeout(500)
            btn = await pg.evaluate("(() => { const q = document.querySelector('[data-pa=cmove]'); if (!q) return null; q.scrollIntoView({block:'center'}); const r = q.getBoundingClientRect(); return {t:q.textContent, h:Math.round(r.height)}; })()")
            check(btn and L0['other'] in btn['t'] and btn['h'] >= 44, tag + ': «Flytt til «' + L0['other'] + '»» på kortet', btn)
            await pg.wait_for_timeout(200); await pg.screenshot(path='mannskapflytt_' + tag + '.png')
            await pg.click('[data-pa=cmove]'); await pg.wait_for_timeout(400)
            r = await pg.evaluate("(() => { const v = S.fleet.find(x => x.id !== S.cur); return {here:S.crew.map(c => c.name), there:vget(v, 'crew').map(c => c.name)}; })()")
            check(not r['here'] and 'Stian Nilsen' in r['there'], tag + ': Stian er flyttet til den andre båten', r)
            # the other boat in another harbour: the note, no button
            await pg.evaluate("(() => { const c = genCrew(); S.crew = [c]; const v = S.fleet.find(x => x.id !== S.cur); vget(v, 'boat').port = 'botnhamn'; })()")
            await pg.evaluate(OPEN); await pg.wait_for_timeout(400)
            r = await pg.evaluate("({btn:!!document.querySelector('[data-pa=cmove]'), note:/samme havn/.test((document.querySelector('#drawerBody') || document.body).innerText)})")
            check(not r['btn'] and r['note'], tag + ': den andre båten i en annen havn: ingen knapp, men en linje om når det går', r)
            check(not errs, tag + ': ingen sidefeil', errs)
            await pg.close()
        await br.close()
    print('errors: []' if all(OK) else 'errors: some')
asyncio.run(main())
