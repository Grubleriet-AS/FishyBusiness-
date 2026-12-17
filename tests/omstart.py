"""«Start på nytt» (Innstillinger) goes the new game's way (14.12.2026: a player who restarted was put in Finnsnes with no home, because
the reset set S.intro and skipped «Hvor står fars naust?»): no letter again (docs/systemer/opning-og-veiledning.md), the picker, the boat at
the chosen harbour with the first trip from there, and «Ta over båten». Prints OK or FEIL per check."""
from _env import GAME_TUT
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

async def pick(pg, rx):
    await pg.wait_for_selector('#startPick', timeout=20000)
    await pg.wait_for_selector('#stGo', state='visible', timeout=60000)
    got = await pg.evaluate("""(rx => { const it = [...document.querySelectorAll('#stAll > .st-it')];
      const t = it.find(e => new RegExp(rx).test(e.textContent) && e.dataset.id !== S.home) || it.find(e => e.dataset.id !== S.home && e.dataset.id !== HOME0);
      t.click(); return {id:t.dataset.id, name:t.querySelector('b').textContent}; })""", rx)
    await pg.click('#stGo')
    await pg.wait_for_selector('#obGo', timeout=90000)
    return got

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 760})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        pg.set_default_timeout(120000)
        # a new game the ordinary way: the letter, a place, «Ta over båten»
        # GAME_TUT keeps the letter and first trip. Honour the runner's LITE mode here too.
        await pg.goto(GAME_TUT + (',no3d' if os.environ.get('KYST_LITE') == '1' else ''))
        await pg.wait_for_selector('#ltEnv', state='visible', timeout=90000); await pg.click('#ltEnv')
        await pg.wait_for_selector('#ltGo.on', timeout=60000); await pg.click('#ltGo')
        first = await pick(pg, 'Egersund|Mandal|Farsund|Flekkefjord|Kristiansand')
        await pg.click('#obGo'); await pg.wait_for_function("S.intro === true && document.getElementById('modal').hidden", timeout=30000)
        await pg.evaluate("S.cash = 99999; log('før omstart', 'before restart')")

        # «Start på nytt» from Settings, as the player presses it
        await pg.evaluate("PHONE.open('innst')")
        await pg.click('#phone [data-pa=sub][data-s=konto]')
        await pg.click('#phone [data-act=reset]')
        await pg.wait_for_selector('#startPick', state='visible', timeout=20000)
        st = await pg.evaluate("""(() => ({pick:!!document.getElementById('startPick'), letter:!!document.getElementById('letter'), intro:S.intro, home:S.home || null,
          cash:S.cash, phone:document.body.classList.contains('ph-on')}))()""")
        print(json.dumps(st, ensure_ascii=False))
        print(ok(st['pick'] and not st['letter'] and not st['phone']), 'the restart opens «Hvor står fars naust?», without Father\'s letter again, and Settings is closed')
        print(ok(not st['intro'] and st['home'] is None and st['cash'] != 99999), 'the restart is a new game: no home and the boat not taken over yet, the old money gone')
        if st['pick']:
            second = await pick(pg, 'Bodø|Svolvær|Andenes|Honningsvåg|Båtsfjord')
            r = await pg.evaluate("""(() => { const b = S.boat, pt = portById(S.home), f = S.tutStart && S.tutStart.f;
              return {home:S.home, port:b.port, atPort:!!pt && dist(b.pos, pt.p) < 0.01, f:!!f, fd:f && pt ? +dist(f.p, pt.p).toFixed(2) : null, land:S.tutStart && S.tutStart.land}; })()""")
            print(json.dumps(r, ensure_ascii=False))
            print(ok(first['id'] != second['id'] and r['home'] == second['id'] and r['port'] == second['id'] and r['atPort']), 'the boat and Father\'s naust are at the place picked after the restart', second['name'], 'before:', first['name'])
            print(ok(r['f'] and 1 <= r['fd'] <= 6.5 and r['land'] == second['id']), 'the first trip goes from there', r['fd'], r['land'])
            await pg.click('#obGo'); await pg.wait_for_function("S.intro === true && document.getElementById('modal').hidden", timeout=30000)
            t = await pg.evaluate("({phone:document.body.classList.contains('ph-on'), tut:!!(S.tut && S.tut.v === 2), took:S.log.some(l => /Tok over båten/.test(l.no)), old:S.log.some(l => /før omstart/.test(l.no))})")
            print(ok(t['tut'] and t['took'] and not t['old'] and not t['phone']), '«Ta over båten» starts the first trip again, in a fresh log, with the phone shut', t)
        print('errors:', errs[:3])
        await b.close()

asyncio.run(main())
