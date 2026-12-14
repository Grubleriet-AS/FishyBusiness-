"""Håndboka (docs/onboarding.md 3–4, 10.10.2026): after the first trip the tips of chapters 2–6 drip one at a time when their moment
comes, in the guide's box without the dimmed layer; «Jeg kan dette» puts the chapter to rest; the app lists every tip by chapter with
a dot by the unseen, the search filters, and «Vis meg» closes the phone and shows the tip pointing; an old hand (five landings) gets
no drips; nothing drips during the first trip. Prints OK or FEIL per check, and the page errors last."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for W, H, tag in [(1280, 800, 'liggende'), (800, 1280, 'staaende')]:
            ctx = await br.new_context(viewport={'width': W, 'height': H}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME + ',hb'); await pg.wait_for_timeout(600)   # ',hb': the tips are off in the tests' games unless asked for (07c-handbook.js hbPick)
            # 1. an old hand gets no drips: five landings when the book arrives
            a = await pg.evaluate("(() => { S.hb = null; S.landN = 5; const H = hbState(); return {skip:Object.keys(H.skip).length, ready:hbReady()}; })()")
            check(a['skip'] == len(json.loads(await pg.evaluate('JSON.stringify(HB_CH)'))) and a['ready'] == 0, tag + ': five landings when the book arrives: every chapter at rest, nothing ready', a)
            # 2. a new skipper after the first trip: the first drip comes (the fish guide, at sea or in port), no dimmed layer, with both buttons
            b = await pg.evaluate("(() => { S.hb = null; S.landN = 1; S.tut = 0; hbState(); tutUpdate(); const t = document.getElementById('tip'); return {hid:t.hidden, txt:document.getElementById('tipText').textContent.slice(0, 40), cur:S.hb.cur, dim:document.getElementById('tutDim').hidden, ok:document.getElementById('tipOk').hidden, alt:document.getElementById('tipAlt').textContent, ready:hbReady()}; })()")
            check(not b['hid'] and b['cur'] and b['dim'] and not b['ok'] and b['alt'] == 'Jeg kan dette' and b['ready'] >= 1, tag + ': after the first trip the first tip drips, without the dimmed layer, with «Skjønner» and «Jeg kan dette»', b)
            # 3. «Skjønner» marks it seen and the next one waits its turn (the gap)
            c = await pg.evaluate("(() => { const cur = S.hb.cur; document.getElementById('tipOk').click(); return {seen:!!S.hb.seen[cur], next:S.hb.cur, hid:document.getElementById('tip').hidden}; })()")
            check(c['seen'] and not c['next'] and c['hid'], tag + ': «Skjønner» marks the tip seen, and the next waits', c)
            # 4. the gap over: the next drips; «Jeg kan dette» puts its chapter to rest and nothing of that chapter comes again
            d = await pg.evaluate("(() => { S.hb.at = 0; tutUpdate(); const cur = S.hb.cur, ch = HB.find(t => t.id === cur).ch; document.getElementById('tipAlt').click(); S.hb.at = 0; tutUpdate(); return {cur, ch, skip:!!S.hb.skip[ch], after:S.hb.cur, afterCh:S.hb.cur ? HB.find(t => t.id === S.hb.cur).ch : null}; })()")
            check(d['cur'] and d['skip'] and d['afterCh'] != d['ch'], tag + ': «Jeg kan dette» puts the chapter to rest, and the next drip is from another chapter or none', d)
            # 5. nothing drips in the first trip
            e = await pg.evaluate("(() => { S.hb = {seen:{}, skip:{}, cur:null, at:0}; S.tut = {v:2, m:{}, catch:true, pAt:Date.now()}; tutUpdate(); const id = tutStep() && tutStep().id; const r = {cur:S.hb.cur, step:id}; S.tut = 0; return r; })()")
            check(not e['cur'], tag + ': nothing drips during the first trip', e)
            # 6. the app: chapters with counts, a dot by the unseen, the search filters, «Vis meg» closes the phone and points
            await pg.evaluate("(() => { S.hb = {seen:{guide:1}, skip:{}, cur:null, at:Date.now()}; PHONE.show(true); PHONE.open('handbok'); })()"); await pg.wait_for_timeout(400)
            f = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {ch:v.querySelectorAll('.hb-ch').length, tips:v.querySelectorAll('.hb-t').length, dots:v.querySelectorAll('.hb-dot').length, seen:v.querySelectorAll('.hb-t.seen').length, q:!!v.querySelector('#hbQ')}; })()")
            check(f['ch'] == len(json.loads(await pg.evaluate('JSON.stringify(HB_CH)'))) and f['tips'] == len(json.loads(await pg.evaluate("JSON.stringify(HB.map(t => t.id))"))) and f['dots'] == len(json.loads(await pg.evaluate("JSON.stringify(HB.filter(t => !t.lex).map(t => t.id))"))) - 1 and f['seen'] == 1 and f['q'], tag + ': the app lists five chapters, every tip, a dot by the unseen and the search field', f)
            await pg.fill('#hbQ', 'diesel'); await pg.wait_for_timeout(200)
            g = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {tips:v.querySelectorAll('.hb-t').length, first:(v.querySelector('.hb-t h4') || {}).textContent, all:[...v.querySelectorAll('.hb-t h4')].map(e => e.textContent)}; })()")
            # (the tips that say «diesel»: Diesel first, the propeller's entry after it since OPP3)
            check(1 <= g['tips'] <= 3 and g['tips'] < f['tips'] and g['first'] == 'Diesel', tag + ': the search narrows the list to the tips that match, Diesel first', g)
            await pg.fill('#hbQ', ''); await pg.wait_for_timeout(200)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbshow][data-id=guide]').click()"); await pg.wait_for_timeout(500)
            h = await pg.evaluate("(() => ({open:PHONE.isOpen(), hid:document.getElementById('tip').hidden, txt:document.getElementById('tipText').textContent.slice(0, 30), ring:!document.getElementById('tutRing').hidden, cur:S.hb.cur}))()")
            check(not h['open'] and not h['hid'] and h['cur'] == 'guide' and h['ring'], tag + ': «Vis meg» closes the phone and the tip points at the phone button', h)
            await pg.screenshot(path='hb_' + tag + '.png')
            await pg.evaluate("document.getElementById('tipOk').click()"); await pg.wait_for_timeout(200)
            await pg.evaluate("(() => { PHONE.show(true); PHONE.open('handbok'); })()"); await pg.wait_for_timeout(400)
            await pg.screenshot(path='hb_app_' + tag + '.png')
            # 7. the reference pages (OV1, ui/07d-oppslag.js): fetched when the app is opened and not before, a group of their own at the top,
            # found by the player's own words, a page with the game's own numbers filled in, and the way back
            i = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {klar:OPPSLAG.klar(), rows:v.querySelectorAll('.hb-list > .hb-s').length, ch:v.querySelectorAll('.hb-ch').length, tips:v.querySelectorAll('.hb-t').length, inPage:document.documentElement.innerHTML.includes('Hvor lenge skal redskapet'), h:Math.min(...[...v.querySelectorAll('.hb-list > .hb-s')].map(e => e.getBoundingClientRect().height))}; })()")
            check(i['klar'] and i['rows'] >= 3 and i['ch'] == f['ch'] and i['tips'] == f['tips'] and i['h'] >= 48, tag + ': the reference pages come when the app is opened, as rows of at least 48 px over the chapters, and the tips are as before', i)
            j0 = await pg.evaluate("fetch('index.html').then(r => r.text()).then(t => ({inPage:t.includes('Hvor lenge skal redskapet'), fil:t.includes('handbok.json')}))")
            check(not j0['inPage'] and j0['fil'], tag + ': the pages are not in the game page itself, only the name of their file', j0)
            await pg.fill('#hbQ', 'stå ute'); await pg.wait_for_timeout(200)
            j = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {rows:[...v.querySelectorAll('.hb-list > .hb-s')].map(e => e.dataset.id), tips:v.querySelectorAll('.hb-t').length}; })()")
            check(j['rows'] == ['line-staatid'], tag + ': «stå ute» (the player\'s words, not the title\'s) finds the page on standing time', j)
            await pg.evaluate("document.querySelector('#phView .hb-s[data-id=line-staatid]').click()"); await pg.wait_for_timeout(300)
            k = await pg.evaluate("(() => { const v = document.getElementById('phView'), c = v.querySelector('.hb-side'); const txt = c ? c.textContent : ''; return {side:!!c, merker:/\\[\\[|\\]\\]/.test(txt), pst:txt.includes(' ' + hbFakta('staa.line.pst.6') + ' %'), best:txt.includes(String(soakBest('line').h)), up:!!v.querySelector('[data-pa=hball][data-up]'), se:[...v.querySelectorAll('.hb-side .hb-s')].map(e => e.dataset.id), over:c ? c.scrollWidth - c.clientWidth : -1}; })()")
            check(k['side'] and not k['merker'] and k['pst'] and k['best'] and k['up'] and k['se'] == ['spilltid'], tag + ': the page is shown with the numbers of the game filled in, «Se også» and the way back', k)
            await pg.screenshot(path='hb_side_' + tag + '.png')
            await pg.evaluate("PHONE.dact('handbok', 'hbside', {id:'baatene-side-om-side'}); PHONE.render()"); await pg.wait_for_timeout(300)
            m = await pg.evaluate("(() => { const v = document.getElementById('phView'), t = v.querySelector('.hb-tab'), w = v.querySelector('.hb-tw'); return {rows:t ? t.querySelectorAll('tbody tr').length : 0, boats:Object.keys(VESSELS).filter(k => !VESSELS[k].lock).length, pris:t ? /pris|price/i.test(t.querySelector('thead').textContent) : null, cols:t ? t.querySelectorAll('thead th').length : 0, first:t ? t.querySelector('tbody tr th').textContent : '', scroll:w ? w.querySelector('.hb-ts').scrollWidth > w.querySelector('.hb-ts').clientWidth : null, pageOver:document.documentElement.scrollWidth - innerWidth, view:v.scrollWidth - v.clientWidth}; })()")
            check(m['rows'] == m['boats'] and m['cols'] == 7 and m['pris'] is False and m['first'] and m['pageOver'] <= 0 and m['view'] <= 1, tag + ': the boats side by side: one row a boat that can be bought, no price (the yard has it), and the table scrolls inside its own box, not the app', m)
            await pg.screenshot(path='hb_tabell_' + tag + '.png')
            # (Jonas 14.12.2026: the boat's name stands still while the table is drawn sideways, and the edge says there is more)
            m2 = await pg.evaluate("(async () => { const v = document.getElementById('phView'), w = v.querySelector('.hb-tw'), s = w.querySelector('.hb-ts'), th = s.querySelector('tbody tr th'), last = s.querySelector('tbody tr td:last-child'); const x0 = th.getBoundingClientRect().left, h0 = w.classList.contains('mer-h'); s.scrollLeft = s.scrollWidth; await new Promise(r => setTimeout(r, 250)); const b = s.getBoundingClientRect(); return {x0, x1:th.getBoundingClientRect().left, box:b.left, lastRight:last.getBoundingClientRect().right, boxRight:b.right, h0, h1:w.classList.contains('mer-h'), v1:w.classList.contains('mer-v'), cover:getComputedStyle(th).backgroundColor, moved:s.scrollLeft}; })()")
            check(m2['moved'] > 20 and abs(m2['x1'] - m2['x0']) < 1 and abs(m2['x1'] - m2['box']) < 1 and m2['lastRight'] <= m2['boxRight'] + 1 and m2['h0'] and not m2['h1'] and m2['v1'] and 'rgba(0, 0, 0, 0)' not in m2['cover'], tag + ': drawn to the end, the boat\'s name stands still at the left over the numbers, the last column is in view, and the shade says which side has more', m2)
            await pg.screenshot(path='hb_tabell_dratt_' + tag + '.png')
            await pg.evaluate("document.querySelector('#phView [data-pa=hball]').click()"); await pg.wait_for_timeout(300)
            n = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {rows:v.querySelectorAll('.hb-list > .hb-s').length, side:!!v.querySelector('.hb-side'), q:document.getElementById('hbQ').value}; })()")
            check(n['rows'] == 1 and not n['side'] and n['q'] == 'stå ute', tag + ': «Hele Håndboka» goes back to the list, with the search as it stood', n)
            print('sidefeil', json.dumps(errs[:5]))   # (labelled, so tests/run.py reads it: an unlabelled list let «PHONE.app is not a function» through, OV1 14.12.2026)
            await ctx.close()
        await br.close()

asyncio.run(main())
