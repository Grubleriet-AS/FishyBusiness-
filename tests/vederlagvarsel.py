"""Vederlaget V2, varslene (steg 162 of docs/planer/vederlag-tilsiktet.md): before the fish is taken, the echo sounder's field on the chart
plotter, the fishing panel and the jig card say in words when a catch where the boat lies would be taken on purpose over the quota (the
cod quota full and cod at least half of the fish there), also with the plain sounder; Kvote and Regler explain the rule with its source
(FOR-2010-03-12-390 § 3). The rule and the words are checked in tests/unit/vederlagvarsel.test.mjs; this checks them in the built game,
on a real cod ground on Senja in March (core/05-vessels.js tiMain), and takes the pictures in 1280×800 and 800×1280."""
from _env import boot, OUT
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))


# an open-group boat idle on the cod ground in March where cod is the main species, the plain sounder, the quota `used` (1 = full)
SETUP = """((used) => { const b = S.boat; S.t = Math.round((Date.UTC(2028, 2, 10, 9) - EPOCH) / 6e4); S.stock = initStock(); S.mult = 1; S.tut = 0; S.lic = null; S.tripOwner = true;
  S.plan = null; S.hold = []; b.port = null; b.gear = true; b.gop = null; S.equip.chirp = false; S.equip.sonar = false; S.equip.plotter = true; S.settings.chart = 'fish'; S.settings.echo = true;
  let at = null; for (const g of GROUNDS){ for (const [dx, dy] of [[0, 0], [1.2, 0.8], [-1, 0.6], [0.6, -1]]){ const p = {x:g.p.x + dx, y:g.p.y + dy}; try { if (!isLand(p) && depthAt(p) > 15 && tiMain(p, S.t / 60).includes('torsk')){ at = p; break; } } catch (e){} } if (at) break; }
  if (!at) return {at:null}; b.status = 'idle'; b.pos = at; b.fishUntil = null;
  const q = freshQuota(); q.torsk = Math.round(codLimitNow(S.t / 60) * used); TI_HERE = null;
  return {at, main:tiMain(at, S.t / 60), lim:codLimitNow(S.t / 60), acc:access()}; })"""

PLOT = """(() => { const b = S.boat; heatReset(); openPlotter(); view.cx = b.pos.x; view.cy = b.pos.y; view.z = MAP_H / 9; applyView(); renderBase(); scheduleStatic(); renderDyn(); renderPanel(); heatTick(); HP.box = ''; heatBox(true);
  const e = document.querySelector('#heatBox .hb-ti');
  // (seen: under 980 px the field is overflow:hidden and cut the warning away; a box that clips it and does not hold it counts as hidden)
  const clipped = !!e && getComputedStyle(e).position !== 'fixed' && (() => { const q = e.getBoundingClientRect(); for (let a = e.parentElement; a; a = a.parentElement){ const cs = getComputedStyle(a); if (cs.overflow === 'visible') continue; const r = a.getBoundingClientRect(); if (q.left < r.left - 1 || q.right > r.right + 1 || q.top < r.top - 1 || q.bottom > r.bottom + 1) return true; } return false; })();
  return {ti:e ? e.textContent : null, vis:!!e && e.getBoundingClientRect().height > 0 && !clipped, clipped, tier:heatTier(), r:e ? (r => [r.left, r.top, r.right, r.bottom].map(Math.round))(e.getBoundingClientRect()) : null, W:innerWidth}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        a = await pg.evaluate(SETUP + "(1)")
        check(a.get('at') is not None and 'torsk' in a.get('main', []) and a.get('acc') == 'open', 'et torskefelt på Senja i mars der torsken er minst halvparten av fisken (åpen gruppe)', a)
        if not a.get('at'):
            await br.close(); return
        w = await pg.evaluate("tiWarn(tiHere(S.boat.pos, S.t / 60))")
        check(w and w[0].startswith('Kvoten for torsk er full, og det er mest torsk her'), 'kvoten full: tiHere og tiWarn gir meldingen', w)
        for vw, vh, tag in [(1280, 800, 'liggende'), (800, 1280, 'staaende'), (390, 844, 'telefon')]:
            await pg.set_viewport_size({'width': vw, 'height': vh}); await pg.wait_for_timeout(300)
            r = await pg.evaluate(PLOT); await pg.wait_for_timeout(600)
            check(r['tier'] == 'basic' and r['vis'] and (r['ti'] or '').startswith('Kvoten for torsk er full') and r['r'][0] >= 0 and r['r'][2] <= r['W'],
                  f'{tag}: ekkoloddfeltet sier det i klartekst, også med det enkle loddet (uten CHIRP), og står innenfor skjermen', r)
            await pg.screenshot(path=os.path.join(OUT, f'vederlagvarsel_lodd_{tag}.png'))
            # the fishing panel and the jig card in the dock row (3D view: the sounder's field is not shown there)
            f = await pg.evaluate("(() => { setBodyView(true); renderPanel(); const h = panelFish(); DOCK.menu('jukse'); DOCK.render(); const c = document.querySelector('.dk-card .dk-ti'); return {panel:/class=\"ti-box tiwarn\"/.test(h) && h.includes('Kvoten for torsk er full'), card:c ? c.textContent : null, cvis:!!c && c.getBoundingClientRect().height > 0}; })()")
            check(f['panel'], f'{tag}: fiskepanelet sier det før fisken er tatt')
            check(f['cvis'] and (f['card'] or '').startswith('Kvoten for torsk er full'), f'{tag}: juksekortet sier det over «Start jukse»', f)
            await pg.wait_for_timeout(400); await pg.screenshot(path=os.path.join(OUT, f'vederlagvarsel_jukse_{tag}.png'))
            await pg.evaluate("DOCK.menu(null); DOCK.render()")
            # Kvote: the card at the top with the warning, the rule and the source; Regler › Lær mer: the rule; Her og nå: the warning
            k = await pg.evaluate("(() => { PHONE.show(true); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render(); const e = document.querySelector('#kvTi'); return e ? {t:e.textContent, a:(e.querySelector('a') || {}).href} : null; })()")
            check(k and 'Kvoten for torsk er full' in k['t'] and 'Fangst over kvoten inndras ved levering' in k['t'] and 'minst halvparten' in k['t'] and 'FOR-2010-03-12-390 § 3' in k['t'] and 'lovdata.no' in (k['a'] or ''),
                  f'{tag}: Kvote-appen forklarer regelen i to setninger med kilden, og meldingen står øverst', k)
            await pg.evaluate("document.querySelector('#kvTi') && document.querySelector('#kvTi').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(OUT, f'vederlagvarsel_kvote_{tag}.png'))
            g = await pg.evaluate("(() => { PHONE.open('regler'); PHONE.dact('regler', 'sub', {s:'laer'}); PHONE.render(); const l = document.querySelector('#phone .ph-c').textContent; PHONE.dact('regler', 'sub', {s:'her'}); PHONE.render(); const h = document.querySelector('#phone .ph-c').textContent; return {l:l.includes('Fangst over kvoten') && l.includes('Fangst over kvoten inndras ved levering') && l.includes('FOR-2010-03-12-390 § 3'), h:h.includes('Kvoten for torsk er full')}; })()")
            check(g['l'], f'{tag}: Regler › Lær mer har regelen med kilden')
            check(g['h'], f'{tag}: Regler › Her og nå sier det for stedet')
            await pg.evaluate("PHONE.dact('regler', 'sub', {s:'laer'}); PHONE.render(); const c = [...document.querySelectorAll('#phone .ph-card h4')].find(e => e.textContent === 'Fangst over kvoten'); if (c) c.scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(OUT, f'vederlagvarsel_regler_{tag}.png'))
            await pg.evaluate("PHONE.show(false)")
        # quota left: nothing is said, and Kvote keeps the card further down
        n = await pg.evaluate(SETUP + "(0.2)")
        r = await pg.evaluate(PLOT)
        nf = await pg.evaluate("(() => { const h = panelFish(); PHONE.show(true); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render(); const e = document.querySelector('#kvTi'); const first = document.querySelector('#phone .ph-c').firstElementChild === e; PHONE.show(false); return {panel:/tiwarn/.test(h), card:!!e, first, warn:!!e && e.textContent.includes('Kvoten for torsk er full')}; })()")
        check(r['ti'] is None and not nf['panel'] and not nf['warn'] and not nf['first'], 'kvote igjen: ekkoloddet og fiskepanelet sier ingenting, og regelkortet i Kvote står ikke øverst', {'lodd': r['ti'], **nf})
        check(errs == [], 'sidefeil', errs[:4])
        await br.close()

asyncio.run(main())
