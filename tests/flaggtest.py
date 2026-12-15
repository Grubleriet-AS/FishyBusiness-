"""The flag on the leaderboard (CB4, steg 236, The Cold Blue; ui/10h-world.js flagSet/flagSync/flagTag, ui/phone/05-rigg-innst-admin.js,
ui/phone/09-vaer-post-salg-redning.js, supabase/migrations/20261214200000_cb4_felles.sql). Jonas 14.12.2026, A: the player picks the
country from a list, off until then; never from the IP address or the browser. With the cloud stubbed in the page (cloudRpc answers as
top_list and flag_set would): no row shows a flag unless the server sends cc for it (no flag is guessed for anyone), a row with cc shows
it, the own row shows the player's own flag once the server has it, and a save without the flag takes it from there; Innstillinger › Spill has the list with «Ikke vis flagg» chosen at
the start, picking Norway tells the server (flag_set NO) and keeps it, «Ikke vis flagg» tells it '' again; a guest sees the list but
cannot choose. Both formats. Prints values and OK/FEIL lines; screenshots in tests/out/."""
import asyncio, json, os
from _env import boot, GAME, OUT
from playwright.async_api import async_playwright

STUB = """() => {
  window.__set = [];
  CLOUD.on = true; CLOUD.user = {id:'user_test'}; CLOUD.guest = false;
  const row = (rank, hid, boat, user, kg, cc, me) => Object.assign({rank, hid, boat, user, kg, kr:kg * 30, f:null, me, port:'finnsnes', company:''}, cc ? {cc} : {});
  window.__rows = () => [row(1, 'aaaaaaaaaa', 'Havbris', 'Ola', 1800, null, false), row(2, 'bbbbbbbbbb', 'Sjøsprøyt', 'Kari', 1200, 'SE', false),
    row(3, 'cccccccccc', S.boatName, 'Meg', 300, window.__myCc || null, true)];
  cloudRpc = async (fn, a) => {
    if (fn === 'top_list') return {kind:a.kind || 'kg', grp:'all', rows:window.__rows(), mine:{rank:3, kg:300, kr:9000, worth:0}, n:3};
    if (fn === 'flag_set'){ window.__set.push(a.cc); window.__myCc = a.cc || null; return 'ok'; }
    return null; };
}"""

LIST = """() => { const t = document.querySelector('#phone table.pf-top'); if (!t) return null;
  return [...t.querySelectorAll('tr.pf-tap')].map(r => [r.getAttribute('data-s'), (r.querySelector('.pf-flag') || {}).textContent || '']); }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for w, h, tag in ((1280, 800, 'liggende'), (800, 1280, 'staende')):
            pg = await br.new_page(viewport={'width': w, 'height': h})
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME + ',no3d')
            await pg.evaluate(STUB)
            R = {}
            async def top(name):
                await pg.evaluate("() => { for (const k in WTOP) delete WTOP[k]; PHONE.open('salg'); }")
                await pg.wait_for_timeout(500); await pg.evaluate("() => PHONE.render()"); await pg.wait_for_timeout(200)
                R[name] = await pg.evaluate(LIST)
                await pg.screenshot(path=os.path.join(OUT, 'flagg-%s-%s.png' % (name, tag)))
            async def innst(name):
                await pg.evaluate("() => { PHONE.open('innst'); }"); await pg.wait_for_timeout(300)
                R[name] = await pg.evaluate("""() => { const s = document.getElementById('setFlag'); if (!s) return null; s.scrollIntoView({block:'center'});
                  return {v:s.value, dis:s.disabled, n:s.options.length, first:s.options[0].textContent, no:[...s.options].some(o => o.value === 'NO' && /Norge|Norway/.test(o.textContent)),
                    note:(s.closest('.ph-card').querySelector('.ph-note') || {}).textContent || '', flag:S.settings.flag, ok:S.settings.flagOk}; }""")
                await pg.wait_for_timeout(200); await pg.screenshot(path=os.path.join(OUT, 'flagg-%s-%s.png' % (name, tag)))
            await top('for')                        # no one has chosen a flag but Kari (the server sends cc for her alone)
            await innst('innst0')                   # the list, off
            await pg.evaluate("() => { const s = document.getElementById('setFlag'); s.value = 'NO'; s.dispatchEvent(new Event('change', {bubbles:true})); }")
            await pg.wait_for_timeout(500)
            await innst('innstNO')
            await top('etter')                      # the own row has Norway's flag now
            await innst('innstNO2')
            await pg.evaluate("() => { const s = document.getElementById('setFlag'); s.value = ''; s.dispatchEvent(new Event('change', {bubbles:true})); }")
            await pg.wait_for_timeout(500)
            await top('av')
            R['sent'] = await pg.evaluate("() => window.__set.slice()")
            # a save without the flag (a new start, an older save from the cloud) while the server has one: the own row tells it, and
            # Innstillinger shows what the others see; nothing is sent back
            await pg.evaluate("() => { delete S.settings.flag; delete S.settings.flagOk; window.__myCc = 'SE'; }")
            await top('lagring')
            R['seen'] = await pg.evaluate("() => [S.settings.flag, S.settings.flagOk, window.__set.length]")
            await innst('innstSE')
            print('OK  ' if R['seen'] == ['SE', 'SE', 2] and R['innstSE'] and R['innstSE']['v'] == 'SE' else 'FEIL',
                  tag + ': en lagring uten flagget mens serveren har det: Innstillinger viser landet de andre ser, og ingenting sendes på nytt', R['seen'], R['innstSE'] and R['innstSE']['v'])
            # a guest: the list is there but cannot be used
            await pg.evaluate("() => { CLOUD.guest = true; window.isGuest = () => true; }")
            await innst('gjest')
            fl = lambda rows: {n: f for n, f in (rows or [])}
            print('OK  ' if R['for'] and fl(R['for']).get('aaaaaaaaaa') == '' and fl(R['for']).get('bbbbbbbbbb') == '🇸🇪' and fl(R['for']).get('cccccccccc') == '' and sum(1 for _, f in R['for'] if f) == 1 else 'FEIL',
                  tag + ': ingen rad har flagg uten at serveren sender et for den (bare Kari, som har valgt Sverige)', R['for'])
            print('OK  ' if R['innst0'] and R['innst0']['v'] == '' and not R['innst0']['dis'] and R['innst0']['no'] and R['innst0']['n'] > 200 and R['innst0']['flag'] in (None, '') else 'FEIL',
                  tag + ': Innstillinger › Spill har lista over land, med «Ikke vis flagg» valgt fra start', {k: R['innst0'][k] for k in ('v', 'dis', 'n', 'first', 'no', 'flag')} if R['innst0'] else None)
            print('OK  ' if R['innstNO'] and R['innstNO']['v'] == 'NO' and R['innstNO']['flag'] == 'NO' and R['innstNO']['ok'] == 'NO' and R['innstNO2']['v'] == 'NO' else 'FEIL',
                  tag + ': å velge Norge sier det til serveren (flag_set) og står når Innstillinger åpnes igjen', R['innstNO'] and {k: R['innstNO'][k] for k in ('v', 'flag', 'ok')})
            own = [f for n, f in (R['etter'] or []) if n == 'cccccccccc']
            print('OK  ' if own == ['🇳🇴'] and fl(R['etter']).get('aaaaaaaaaa') == '' else 'FEIL', tag + ': egen rad på topplista har Norges flagg etterpå, de andre som før', R['etter'])
            print('OK  ' if R['sent'] == ['NO', ''] and sum(1 for _, f in (R['av'] or []) if f) == 1 else 'FEIL', tag + ': «Ikke vis flagg» tar det bort igjen (flag_set med tomt), bare Karis flagg står', R['sent'], R['av'])
            print('OK  ' if R['gjest'] and R['gjest']['dis'] and 'Registrer' in R['gjest']['note'] or (R['gjest'] and R['gjest']['dis'] and 'Register' in R['gjest']['note']) else 'FEIL',
                  tag + ': en gjest ser lista, men kan ikke velge (flagg krever konto)', R['gjest'] and {k: R['gjest'][k] for k in ('dis', 'note')})
            print('sidefeil', tag, errs)
            await pg.close()
        await br.close()

asyncio.run(main())
