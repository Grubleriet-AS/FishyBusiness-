"""Vederlaget ved levering (steg 161, V1 of docs/planer/vederlag-tilsiktet.md): sell() in ui/08-actions.js gives the 20 % compensation only
for the confiscated catch that was not taken on purpose (lots marked x.ti by core/05-vessels.js catchTi), and the landing note has the row.
The rule that marks a lot is in tests/unit/vederlag.test.mjs; this checks the landing in the built game."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':600, 'height':900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        R = await pg.evaluate("""(()=>{
          const R = {};
          // an open-group boat at the quay in March with the year's cod quota landed, and 200 kg of cod aboard in two lots
          const land = (marked) => { S.t = Math.round((Date.UTC(2028, 2, 10, 9) - EPOCH) / 6e4); S.crew = []; S.quota = null; S.tripOwner = true;
            S.boat.status = 'port'; S.boat.port = 'husoy'; S.boat.pos = {...portById('husoy').p}; quotaState().torsk = codLimitNow(S.t / 60);
            const lot = ti => Object.assign({sp:'torsk', cls:1, kg:100, n:30, fresh:95, bled:true, iced:true, hr:Math.floor(S.t / 60) - 3, gut:true, hook:true}, ti ? {ti:1} : {});
            S.hold = [lot(marked > 0), lot(marked > 1)]; const warn = landWarn(portById('husoy')).replace(/<[^>]+>/g, ''); sell(); const ls = S.lastSale, d = S.sales[S.sales.length - 1].d;
            return {confKg:Math.round(ls.codKg), confKr:ls.codKr, ved:ls.vedKr, vtKg:ls.vtKg, vtKr:ls.vtKr, dVed:d.ved, dVt:d.vt, warn}; };
          R.none = land(0); R.half = land(1); R.all = land(2);
          return R; })()""")
        print(json.dumps(R, ensure_ascii=False))
        n, h, a = R['none'], R['half'], R['all']
        check(n['confKg'] == 200 and abs(n['ved'] - round(0.2 * n['confKr'])) <= 1 and n['vtKg'] == 0, 'ingen merket lott: alt inndras, og vederlaget er 20 % som før', n)
        check(h['confKg'] == 200 and h['vtKg'] == 100 and abs(h['ved'] - round(0.2 * (h['confKr'] - h['vtKr']))) <= 1 and h['ved'] > 0, 'halvparten merket: vederlag bare for den umerkede halvdelen', h)
        check(a['vtKg'] == 200 and a['ved'] == 0, 'alt merket tilsiktet: inndras uten vederlag', a)
        check(h['dVt'] == [h['vtKg'], h['vtKr']] and h['dVed'] == h['ved'], 'sluttseddelen i Salg-fanen har tallene (d.ved, d.vt)', [h['dVed'], h['dVt']])
        import re
        kr = lambda t: int(re.sub(r'\D', '', t)) if t else -1
        wn = re.search(r'Du får ca\. ([\d\s\u00a0\u202f.]+) kr', n['warn']); wh = re.search(r'Du får ca\. ([\d\s\u00a0\u202f.]+) kr', h['warn'])
        check(wn and abs(kr(wn.group(1)) - n['ved']) <= 0.01 * n['ved'] and 'inndras uten vederlag' not in n['warn'], 'kaia før levering, ingen merket: lover det sell betaler', [n['warn'][-260:], n['ved']])
        check(wh and abs(kr(wh.group(1)) - h['ved']) <= 0.01 * h['ved'] and '100 kg av det er tilsiktet over kvoten' in h['warn'] and 'inndras uten vederlag' in h['warn'], 'kaia før levering, halvparten merket: sier med samme ord som resten at 100 kg er tilsiktet over kvoten og inndras uten vederlag (steg 162) og lover det sell betaler', [h['warn'][-300:], h['ved']])
        check('Du får ca.' not in a['warn'] and 'inndras uten vederlag' in a['warn'], 'kaia før levering, alt merket: lover ikke vederlag', a['warn'][-200:])
        # the landing note in the dialog has the row
        html = await pg.evaluate("(()=>{ const r = portSlip(); return typeof r === 'string' ? r : JSON.stringify(r); })()")
        check('uten vederlag' in html or 'no compensation' in html, 'sluttseddelen sier at det tilsiktede er uten vederlag')
        check(errs == [], 'sidefeil', errs[:4])
        await b.close()

asyncio.run(main())
