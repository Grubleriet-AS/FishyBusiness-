"""Giving up a mission in the Oppdrag app (tilbakemelding #436): «Gi fra deg» on a mission taken asks first, so a tap meant for the
delivery does not end the mission; the question says where an order's fish is delivered; the button is the light, secondary one beside
«Kjør dit». Cancelled, the mission stands; confirmed, it is given up. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        dlg = {'answer': 'dismiss', 'msgs': []}

        async def on_dialog(d):
            dlg['msgs'].append(d.message)
            await (d.accept() if dlg['answer'] == 'accept' else d.dismiss())
        pg.on('dialog', lambda d: asyncio.ensure_future(on_dialog(d)))
        # an order from a plant taken from the board (the case in the report: tonnes of saithe for a plant), the boat in port
        m = await pg.evaluate("""(() => { const T = turState(); T.act = []; TUR.maxAct = 9; let o = null;
          for (let i = 0; i < 60 && !o; i++){ turEnsure(true); o = T.board.find(x => x.k === 'best'); }
          if (!o) return {none:true}; const e = turTake(o.id); return {id:o.id, err:e, act:T.act.length, port:S.boat.status, to:portById(o.to).name}; })()""")
        check(not m.get('none') and not m.get('err') and m.get('act') == 1, 'an order is taken from the board', m)
        if m.get('none'):
            print('sidefeil:', errs); await br.close(); return
        tap = """(() => { PHONE.show(true); PHONE.open('ordl'); const v = document.getElementById('phView');
          const b = v.querySelector('[data-pa="turdrop"][data-id="%d"]'); const cls = b ? b.className : null; if (b) b.click();
          return {found:!!b, cls, act:turState().act.some(x => x.id === %d)}; })()""" % (m['id'], m['id'])
        r1 = await pg.evaluate(tap)
        await pg.wait_for_timeout(300)
        r1['act'] = await pg.evaluate("turState().act.some(x => x.id === %d)" % m['id'])
        check(r1['found'] and r1['act'] and len(dlg['msgs']) == 1, '«Gi fra deg» asks first; cancelled, the mission stands', {'r': r1, 'msgs': dlg['msgs']})
        q = dlg['msgs'][0] if dlg['msgs'] else ''
        check('mottaket' in q and m['to'] in q, 'the question says the order is delivered by selling the fish at the plant it is for', q)
        check(r1['cls'] is not None and ' alt' in r1['cls'] and ' p' not in r1['cls'], '«Gi fra deg» is the light, secondary button, not one like «Kjør dit»', r1['cls'])
        dlg['answer'] = 'accept'
        await pg.evaluate(tap)
        await pg.wait_for_timeout(300)
        gone = await pg.evaluate("turState().act.some(x => x.id === %d)" % m['id'])
        check(not gone and len(dlg['msgs']) == 2, 'confirmed, the mission is given up', {'act': gone, 'n': len(dlg['msgs'])})
        print('sidefeil:', errs)
        await br.close()

asyncio.run(main())
