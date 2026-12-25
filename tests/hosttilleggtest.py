from _env import boot, OUT
# Tilbakemelding #1853: cod landed while the fresh-fish scheme runs goes on the scheme first and not on the quota, so a landing with little
# cod left «Levert» at 0,00 t in the Kvote app with nothing on the card about where the cod went (the scheme's own card is folded under
# «Mer» before stage 3). The card for the cod quota says it now, in the open and in the closed group. A real landing with sell().
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''))


# lic: the right (null: the open group), month/day of the game year, cod and saithe landed at a plant
LAND = """(([lic, m, d, cod, sei]) => { S.tut = 0; S.settings.rmAll = false; const y = yearH(S.t / 60); S.t = Math.round((hOfDoy(y, doyOf(y, m, d)) + 12) * 60);
  S.lic = lic ? {id:lic, hl:'10 m', kf:1, since:y - 1} : null; S.boat.type = 'sjark'; applyVessel(); freshQuota(); const q = quotaState(); q.torsk = 0; q.ffTot = 0; q.ffCod = 0; q.ffW = -1;
  const pt = PORTS.find(p => p.mottak && !portWhy(p, S.boat.type)); S.boat.status = 'port'; S.boat.port = pt.id; S.boat.pos = {...pt.p}; delete S.boat.byc;
  const lot = (sp, kg) => ({sp, cls:SPECIES[sp].ref, kg, n:Math.ceil(kg / 4), bled:true, iced:true, hr:Math.floor(S.t / 60), fresh:95, hook:true});
  S.hold = [lot('torsk', cod), lot('sei', sei)]; sell(); try { closeModal(); } catch (e){}
  PHONE.show(true); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render();
  const c = document.querySelector('#phone .ph-card.kv-cod'), r = c && c.querySelector('.kv-ff'); if (c) c.scrollIntoView({block:'center'});
  return {acc:access(), pct:ffPct(S.t / 60), left:S.hold.length, torsk:Math.round(q.torsk), ff:Math.round(q.ffCod), card:c ? c.textContent.replace(/\\u00a0/g, ' ') : '', row:r ? r.textContent.replace(/\\u00a0/g, ' ') : ''}; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        for lic, name in ((None, 'åpen gruppe'), ('h10', 'lukket gruppe')):
            a = await pg.evaluate(LAND, [lic, 8, 15, 60, 440])
            check(a['left'] == 0 and a['pct'] == 0.2 and a['torsk'] == 0 and a['ff'] == 60, name + ', 15. august: 60 kg torsk av 500 kg går på høsttillegget og ikke på kvoten', {k: a[k] for k in ('acc', 'pct', 'torsk', 'ff')})
            check('60 kg' in a['row'] and '20 %' in a['row'], name + ': kvotekortet sier at de 60 kiloene gikk utenom kvoten', a['card'][:260])
            if lic is None:
                await pg.wait_for_timeout(400); await pg.screenshot(path=os.path.join(OUT, 'hosttillegg_liggende.jpg'), type='jpeg', quality=70)
                await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(400)
                await pg.evaluate("(() => { PHONE.render(); document.querySelector('#phone .ph-card.kv-cod').scrollIntoView({block:'center'}); })()"); await pg.wait_for_timeout(300)
                await pg.screenshot(path=os.path.join(OUT, 'hosttillegg_staaende.jpg'), type='jpeg', quality=70); await pg.set_viewport_size({'width': 1280, 'height': 800})
            b = await pg.evaluate(LAND, [lic, 8, 15, 300, 200])
            check(b['ff'] == 100 and b['torsk'] == 200 and 'Levert0,20 t' in b['card'] and '100 kg' in b['row'], name + ': av 300 kg torsk går 100 på tillegget og 200 på kvoten, og kortet viser begge', {k: b[k] for k in ('torsk', 'ff', 'row')})
            c = await pg.evaluate(LAND, [lic, 5, 15, 60, 440])
            check(c['pct'] == 0 and c['torsk'] == 60 and 'Levert0,06 t' in c['card'] and c['row'] == '', name + ', 15. mai: tillegget gjelder ikke, alt går på kvoten, og linja er borte', {k: c[k] for k in ('torsk', 'ff', 'row')})
        print('sidefeil', errs)
        await br.close()

asyncio.run(main())
