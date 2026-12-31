"""Håndboka (docs/onboarding.md 3–4, 10.10.2026; OV2 14.12.2026: the drips are the part «Tips underveis» of the app): after the first trip the tips of chapters 2–6 drip one at a time when their moment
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
            # (OV2: the tips are a part of the app of their own, «Tips underveis» on the front page; the checks in it are the same as before)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbtips]').click()"); await pg.wait_for_timeout(300)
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
            # 7. the app (OV1–OV2, ui/07d-oppslag.js): the pages fetched when the app is opened and not before; the front page with «Vanlige
            # spørsmål», the subjects with their counts and «Tips underveis», every row at least 48 px; the search by the player's own words over
            # the pages, the fish guide, Lær mer, the item cards and the tips; a page with the game's own numbers filled in; the way back; the counting
            await pg.evaluate("(() => { window.__ev = []; cloudEv = (k, d) => { __ev.push([k, d]); }; })()")
            g0 = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {up:!!v.querySelector('.hb-up[data-pa=hball][data-up]'), ch:v.querySelectorAll('.hb-ch').length}; })()")
            await pg.evaluate("document.querySelector('#phView .hb-up[data-pa=hball]').click()"); await pg.wait_for_timeout(300)
            i = await pg.evaluate("(() => { const v = document.getElementById('phView'), r = [...v.querySelectorAll('.hb-list > .hb-s')]; return {klar:OPPSLAG.klar(), heads:[...v.querySelectorAll('.hb-oh b')].map(e => e.textContent), vanlige:r.filter(e => e.dataset.pa === 'hbside').map(e => e.dataset.id), emner:r.filter(e => e.dataset.pa === 'hbemne').map(e => e.dataset.e + ':' + e.querySelector('small').textContent), tips:r.filter(e => e.dataset.pa === 'hbtips').length, last:r.length ? r[r.length - 1].dataset.pa : '', ch:v.querySelectorAll('.hb-ch').length, inPage:document.documentElement.innerHTML.includes('Hvor lenge skal redskapet'), h:Math.min(...r.map(e => e.getBoundingClientRect().height)), q:document.getElementById('hbQ').getBoundingClientRect().height, n:r.length, V:OPPSLAG.VANLIGE}; })()")
            check(g0['up'] and g0['ch'] == f['ch'] and i['klar'] and i['heads'][:2] == ['Vanlige spørsmål', 'Emner'] and i['vanlige'] == i['V'] and i['vanlige'][:6] == ['levere-fisken', 'is-og-kvalitet', 'lasterommet-fullt', 'torskekvoten', 'spilltid', 'hvor-er-fisken'] and 'baater:11 sider' in i['emner'] and i['tips'] == 1 and i['last'] == 'hbtips' and i['ch'] == 0 and i['h'] >= 48 and i['q'] >= 48, tag + ': ‹ from the tips gives the front page: «Vanlige spørsmål» (in the order of VANLIGE, OV3), the subjects with their counts, «Tips underveis» last, every row and the search at least 48 px', i)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbemne][data-e=redskap]').click()"); await pg.wait_for_timeout(300)
            i2 = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {rows:[...v.querySelectorAll('.hb-list > .hb-s')].map(e => e.dataset.id), head:(v.querySelector('.hb-oh b') || {}).textContent}; })()")
            check(['fiskeutstyr', 'line-staatid'] == [r for r in i2['rows'] if r in ('fiskeutstyr', 'line-staatid')] and len(i2['rows']) == len(set(i2['rows'])) and 'agn-og-egning' in i2['rows'] and i2['head'] == 'Redskap', tag + ': a subject lists its pages', i2)
            await pg.evaluate("document.querySelector('#phView .hb-up[data-pa=hball]').click()"); await pg.wait_for_timeout(200)
            j0 = await pg.evaluate("fetch('index.html').then(r => r.text()).then(t => ({inPage:t.includes('Hvor lenge skal redskapet'), fil:t.includes('handbok.json')}))")
            check(not j0['inPage'] and j0['fil'], tag + ': the pages are not in the game page itself, only the name of their file', j0)
            await pg.fill('#hbQ', 'stå ute'); await pg.wait_for_timeout(200)
            j = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {rows:[...v.querySelectorAll('.hb-list > .hb-s[data-pa=hbside]')].map(e => e.dataset.id), tips:v.querySelectorAll('.hb-t').length}; })()")
            # (OV6, 15.12.2026: the plan's own soak, staatid-paa-planen, is the second hit)
            check(j['rows'][:1] == ['line-staatid'], tag + ': «stå ute» (the player\'s words, not the title\'s) finds the page on standing time', j)
            # the other places: a species of the fish guide, a rule of Lær mer, an item card of the Net, each opened where it lives
            for qq, want, app, sel in [('blåkveita', 'art|blakveite', 'guide', None), ('torskegarn', 'redskap|garn', 'guide', None),
                                       ('snøkrabbe', 'art|snokrabbe', 'guide', None), ('snøkrabbe', 'redskap|teine:sno', 'guide', None),
                                       ('autoline', 'redskap|line:auto', 'guide', None), ('fjordlinjene', 'laer|rl-0', 'regler', '#rl-0'), ('ekkolodd', 'vare|', 'nett', '.ic')]:
                if app == 'guide': await pg.evaluate('GUIDE.st.m = 7')  # a previous month must not follow a search
                await pg.fill('#hbQ', qq); await pg.wait_for_timeout(250)
                o = await pg.evaluate("((want) => { const v = document.getElementById('phView'), b = [...v.querySelectorAll('.hb-list .hb-a')].find(e => e.dataset.hbg.startsWith(want)); return {all:[...v.querySelectorAll('.hb-list .hb-a')].map(e => e.dataset.hbg).slice(0, 5), hbg:b ? b.dataset.hbg : null, h:b ? b.getBoundingClientRect().height : 0}; })('" + want + "')")
                if o['hbg']: await pg.evaluate("((g) => document.querySelector('#phView .hb-a[data-hbg=\"' + g + '\"]').click())('" + o['hbg'] + "')"); await pg.wait_for_timeout(400)
                o2 = await pg.evaluate("((sel, id) => { const v = document.getElementById('phView'), e = sel ? v.querySelector(sel.startsWith('.') ? '#ic-' + id : sel) : null, r = e ? e.getBoundingClientRect() : null, vr = v.getBoundingClientRect(); return {app:PHONE.app, sp:GUIDE.st.sp, g:GUIDE.st.g, m:GUIDE.st.m, seen:r ? r.top < vr.bottom && r.bottom > vr.top : null}; })('" + (sel or '') + "', '" + ((o['hbg'] or '').split('|')[1] if o['hbg'] else '') + "')")
                check(o['hbg'] and o['h'] >= 48 and o2['app'] == app and (o2['seen'] is True if sel else True) and (app != 'guide' or o2['m'] is None) and (not want.startswith('art|') or o2['sp'] == want.split('|')[1]) and (not want.startswith('redskap') or (o2['g'] == want.split('|')[1] and not o2['sp'])), tag + ': «' + qq + '» finds ' + want + ' and a press opens it in ' + app + ', in view', [o, o2])
                await pg.evaluate("document.querySelector('#phone [data-pa=back]').click()"); await pg.wait_for_timeout(300)
                bk = await pg.evaluate("({app:PHONE.app, q:document.getElementById('hbQ') && document.getElementById('hbQ').value})")
                check(bk['app'] == 'handbok' and bk['q'] == qq, tag + ': one ‹ from ' + app + ' comes back to the handbook with the search as it stood', bk)
            # a search with no hits: says so, offers «Send spørsmålet» (Tilbakemelding with the question in it), and is counted once
            await pg.fill('#hbQ', 'xqzv qjirk'); await pg.wait_for_timeout(2600)   # (OV2b: «blørp» is now close to «blødd» on the ice page)
            nt = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {tom:!!v.querySelector('.hb-tom'), send:!!v.querySelector('[data-pa=hbsend]'), ev:__ev.filter(e => e[0] === 'hbq' && e[1].q === 'xqzv qjirk')}; })()")   # (the searches above have no page either, and are counted when they stood two seconds: timing, so only this one is checked)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbsend]').click()"); await pg.wait_for_timeout(300)
            nt2 = await pg.evaluate("({app:PHONE.app, body:FEEDBACK.draft.body, topic:FEEDBACK.draft.topic})")
            # (a draft the player had in Tilbakemelding is kept, the question after it; the kontroll 14.12.2026)
            await pg.evaluate("(() => { FEEDBACK.input('Mitt utkast'); document.querySelector('#phone [data-pa=back]').click(); })()"); await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbsend]').click()"); await pg.wait_for_timeout(300)
            nt3 = await pg.evaluate("FEEDBACK.draft.body")
            check(nt3.startswith('Mitt utkast') and nt3.count('xqzv qjirk') == 1, tag + ': «Send spørsmålet» keeps a draft the player had, with the question after it', nt3)
            check(nt['tom'] and nt['send'] and nt['ev'] == [['hbq', {'q': 'xqzv qjirk', 'n': 0}]] and nt2['app'] == 'tilbake' and 'xqzv qjirk' in nt2['body'] and nt2['topic'], tag + ': a search with no hits says so, is counted once, and «Send spørsmålet» opens Tilbakemelding with the question', [nt, nt2])
            await pg.evaluate("(() => { FEEDBACK.input(''); FEEDBACK.draft.topic = null; document.querySelector('#phone [data-pa=back]').click(); })()"); await pg.wait_for_timeout(300)
            await pg.fill('#hbQ', 'stå ute'); await pg.wait_for_timeout(200)
            await pg.evaluate("document.querySelector('#phView .hb-s[data-id=line-staatid]').click()"); await pg.wait_for_timeout(300)
            k = await pg.evaluate("(() => { const v = document.getElementById('phView'), c = v.querySelector('.hb-side'); const txt = c ? c.textContent : ''; return {side:!!c, merker:/\\[\\[|\\]\\]/.test(txt), pst:txt.includes(' ' + hbFakta('staa.line.pst.6') + ' %'), best:txt.includes(String(soakBest('line').h)), up:!!v.querySelector('[data-pa=hball][data-up]'), se:[...v.querySelectorAll('.hb-side .hb-s')].map(e => e.dataset.id), over:c ? c.scrollWidth - c.clientWidth : -1}; })()")
            check(k['side'] and not k['merker'] and k['pst'] and k['best'] and k['up'] and k['se'] == ['spilltid', 'snokrabbe', 'teiner-og-krabbe'], tag + ': the page is shown with the numbers of the game filled in, «Se også» and the way back', k)
            # (OV2b, 14.12.2026: every page, in both languages, with no mark left and no «?» for a number the game did not know; seen red with a
            # page asking for a key that is not there)
            km = await pg.evaluate("(() => { const l0 = S.lang, bad = []; for (const l of ['no', 'en']){ S.lang = l; for (const s of OPPSLAG.finn('')){ const d = document.createElement('div'); d.innerHTML = OPPSLAG.html(s.id); const t = d.textContent; if (/\\[\\[|\\]\\]/.test(t) || /\\s\\?(\\s|\\.|,|$)/.test(t)) bad.push(l + ':' + s.id); } } S.lang = l0; return {n:OPPSLAG.finn('').length, bad}; })()")
            check(km['n'] >= 11 and km['bad'] == [], tag + ': every page has its numbers filled in, in both languages', km)
            # «Fant du svaret?»: counted once, then a thank-you; the page view counted (hbs)
            jn = await pg.evaluate("(() => { const b = [...document.querySelectorAll('#phView [data-pa=hbsvar]')].map(e => e.getBoundingClientRect()); return b.length === 2 ? {h:Math.min(b[0].height, b[1].height), w:Math.min(b[0].width, b[1].width), gap:b[1].left - b[0].right} : null; })()")
            check(jn and jn['h'] >= 48 and jn['w'] >= 48 and jn['gap'] >= 12, tag + ': «Ja» and «Nei» are at least 48 px, with room between them for a thumb', jn)
            await pg.evaluate("document.querySelector('#phView [data-pa=hbsvar][data-ja=\"1\"]').click()"); await pg.wait_for_timeout(200)
            sv = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {btn:v.querySelectorAll('[data-pa=hbsvar]').length, ev:__ev.filter(e => e[0] === 'hbsvar' || e[0] === 'hbs'), h:0}; })()")
            check(sv['btn'] == 0 and ['hbs', {'id': 'line-staatid'}] in sv['ev'] and ['hbsvar', {'id': 'line-staatid', 'ja': True}] in sv['ev'], tag + ': «Fant du svaret?» is counted once with the page, and the page view is counted', sv)
            await pg.screenshot(path='hb_side_' + tag + '.png')
            await pg.evaluate("PHONE.dact('handbok', 'hbside', {id:'baatene-side-om-side'}); PHONE.render()"); await pg.wait_for_timeout(300)
            m = await pg.evaluate("(() => { const v = document.getElementById('phView'), t = v.querySelector('.hb-tab'), w = v.querySelector('.hb-tw'); return {rows:t ? t.querySelectorAll('tbody tr').length : 0, boats:Object.keys(VESSELS).filter(k => !VESSELS[k].lock).length, pris:t ? /pris|price/i.test(t.querySelector('thead').textContent) : null, cols:t ? t.querySelectorAll('thead th').length : 0, first:t ? t.querySelector('tbody tr th').textContent : '', scroll:w ? w.querySelector('.hb-ts').scrollWidth > w.querySelector('.hb-ts').clientWidth : null, pageOver:document.documentElement.scrollWidth - innerWidth, view:v.scrollWidth - v.clientWidth}; })()")
            check(m['rows'] == m['boats'] and m['cols'] == 7 and m['pris'] is False and m['first'] and m['pageOver'] <= 0 and m['view'] <= 1, tag + ': the boats side by side: one row a boat that can be bought, no price (the yard has it), and the table scrolls inside its own box, not the app', m)
            await pg.screenshot(path='hb_tabell_' + tag + '.png')
            # (Jonas 14.12.2026: the boat's name stands still while the table is drawn sideways, and the edge says there is more)
            m2 = await pg.evaluate("(async () => { const v = document.getElementById('phView'), w = v.querySelector('.hb-tw'), s = w.querySelector('.hb-ts'), th = s.querySelector('tbody tr th'), last = s.querySelector('tbody tr td:last-child'); const x0 = th.getBoundingClientRect().left, h0 = w.classList.contains('mer-h'); s.scrollLeft = s.scrollWidth; await new Promise(r => setTimeout(r, 250)); const b = s.getBoundingClientRect(); return {x0, x1:th.getBoundingClientRect().left, box:b.left, lastRight:last.getBoundingClientRect().right, boxRight:b.right, h0, h1:w.classList.contains('mer-h'), v1:w.classList.contains('mer-v'), cover:getComputedStyle(th).backgroundColor, moved:s.scrollLeft}; })()")
            check(m2['moved'] > 20 and abs(m2['x1'] - m2['x0']) < 1 and abs(m2['x1'] - m2['box']) < 1 and m2['lastRight'] <= m2['boxRight'] + 1 and m2['h0'] and not m2['h1'] and m2['v1'] and 'rgba(0, 0, 0, 0)' not in m2['cover'], tag + ': drawn to the end, the boat\'s name stands still at the left over the numbers, the last column is in view, and the shade says which side has more', m2)
            await pg.screenshot(path='hb_tabell_dratt_' + tag + '.png')
            # (OV2: ‹ goes back to the page the table was opened from, then to the hits, with the search as it stood)
            await pg.evaluate("document.querySelector('#phView [data-pa=hball]').click()"); await pg.wait_for_timeout(300)
            n0 = await pg.evaluate("(() => { const v = document.getElementById('phView'), c = v.querySelector('.hb-side'); return c ? c.id : null; })()")
            await pg.evaluate("document.querySelector('#phView [data-pa=hball]').click()"); await pg.wait_for_timeout(300)
            n = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {rows:[...v.querySelectorAll('.hb-list > .hb-s[data-pa=hbside]')].map(e => e.dataset.id), side:!!v.querySelector('.hb-side'), q:document.getElementById('hbQ').value}; })()")
            check(n0 == 'hbs-line-staatid' and n['rows'][:1] == ['line-staatid'] and not n['side'] and n['q'] == 'stå ute', tag + ': ‹ goes back to the page the table was opened from, then to the hits, with the search as it stood', [n0, n])
            # a page opened from a menu's «?» (Magnus' ui/07e-hjelpknapp.js, PR #636: HBUI.side, HBUI.sideQ, PHONE.open): ‹ goes back to that menu
            await pg.evaluate("(() => { PHONE.open('vaer'); HBUI.side = 'line-staatid'; HBUI.sideQ = true; PHONE.open('handbok'); })()"); await pg.wait_for_timeout(300)
            hq = await pg.evaluate("(() => { const v = document.getElementById('phView'), b = v.querySelector('.hb-up'); return {side:!!v.querySelector('#hbs-line-staatid'), pa:b && b.dataset.pa, up:b ? b.hasAttribute('data-up') : null, finn:OPPSLAG.finn('').length, flate:(OPPSLAG.forFlate('nofinnes') === null)}; })()")
            await pg.evaluate("document.querySelector('#phView .hb-up').click()"); await pg.wait_for_timeout(300)
            hq['etter'] = await pg.evaluate("PHONE.app")
            check(hq['side'] and hq['pa'] == 'back' and hq['up'] is False and hq['etter'] == 'vaer' and hq['finn'] >= 3 and hq['flate'], tag + ': a page opened from a menu\'s «?» goes back to the menu, and OPPSLAG.finn(\'\') gives every page (Magnus\' 07e reads it)', hq)
            # the icon on the home screen opens the front page, wherever the app stood (the kontroll 14.12.2026: the tips stood on)
            await pg.evaluate("(() => { HBUI.vis = 'tips'; if (S.apps) S.apps.handbok = 1; document.querySelector('#phone [data-pa=home]').click(); })()"); await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#phView [data-pa=open][data-a=handbok]').click()"); await pg.wait_for_timeout(300)
            ic = await pg.evaluate("(() => { const v = document.getElementById('phView'); return {app:PHONE.app, front:!!v.querySelector('[data-pa=hbtips]'), ch:v.querySelectorAll('.hb-ch').length}; })()")
            check(ic['app'] == 'handbok' and ic['front'] and ic['ch'] == 0, tag + ': the icon on the home screen opens the front page, not the part it stood in', ic)
            # Trip two. Keep the phone open across the gift, as it is when the guide ends.
            gift = await pg.evaluate("""() => {
              window.__achOn = true; S.landN = 1; S.tutDone = 1; S.tut = 0;
              S.cash = 1000; S.iceFree = 1; S.boat.ice = BOAT.iceCap;
              S.hb = {seen:{}, skip:{}, cur:null, at:0}; PHONE.open('home');
              const goal = () => document.querySelector('#phView .ph-goal[data-a=fartoy] small')?.innerText;
              const before = goal(); S.cash = 80000;
              const items = ACH.slice(0,3).map(a => ({a, g:{tier:0, t:['Gave','Gift']}}));
              achShow(items); PHONE.tickHome(); tutUpdate();
              const after = goal(), clear = $('tip').hidden;
              PHONE.render(); return {before, after, reopened:goal(), clear};
            }""")
            check(gift['before'] != gift['after'] == gift['reopened'] and gift['clear'],
                  tag + ': the open goal follows the gift and stays readable', gift)
            await pg.wait_for_selector('#achOpen', timeout=7000)
            check(await pg.evaluate("$('modal').innerText.includes('Iskassa er full')"), tag + ': full ice box after gifts')
            await pg.evaluate("""() => {
              $('modal').hidden = true; PHONE.show(false); window.__achOn = false;
              S.boat.ice = 30; S.boat.gear = true; S.boat.rig = 'juksa'; S.draft = [];
              S.turer = null; S.hb = {seen:{},skip:{},cur:null,at:Date.now()};
              if (!inPlot()) $('miniPlot').click();
            }""")
            await pg.wait_for_function("inPlot() && RU.ok")
            # The same point off Finnsnes as trip2. Use the game's own route finder.
            await pg.evaluate("async () => { await leiaTo({x:867.3466, y:364.3926}); tutUpdate(); }")
            await pg.wait_for_timeout(450)
            pick = await pg.evaluate("""() => {
              const last = S.draft.at(-1), before = JSON.stringify(S.draft);
              const offered = !$('tip').hidden && $('tipOk').innerText.includes('Fisk her') && $('tipAlt').innerText.includes('Bare seil');
              const fits = [$('tipOk'),$('tipAlt')].every(b => { const r=b.getBoundingClientRect();
                return r.width>=48 && r.height>=48 && r.left>=0 && r.right<=innerWidth && r.top>=0 && r.bottom<=innerHeight;
              });
              if (offered) $('tipOk').click();
              const added = last?.fish, sum = S.draft.reduce((n,w)=>n+w.fish,0), port = S.boat.status;
              const undo = offered && draftUndo() && JSON.stringify(S.draft) === before;
              tutUpdate(); return {offered,fits,added,sum,port,undo,hidden:$('tip').hidden};
            }""")
            check(pick['offered'] and pick['fits'] and pick['added'] == pick['sum'] == 1 and pick['port'] == 'port' and pick['undo'] and pick['hidden'],
                  tag + ': only the chosen end point gets an hour, once, undoable and still at the quay', pick)
            opt = await pg.evaluate("""() => {
              S.lang='en'; const point = {x:867.3466, y:364.3926, port:null, fish:0};
              const offer = () => {tutUpdate();return !$('tip').hidden && $('tipOk').innerText.includes('Fish here');};
              S.hb = {seen:{},skip:{},cur:null,at:Date.now()}; S.draft=[{...point}];
              const before = JSON.stringify(S.draft), en = offer() && $('tipAlt').innerText.includes('Just sail');
              if (en) $('tipAlt').click();
              const sail = JSON.stringify(S.draft) === before && !offer() && !S.hb.skip[2];
              S.hb = {seen:{},skip:{},cur:null,at:Date.now()};
              const stale = offer(); S.draft=[{...point}]; if(stale) $('tipOk').click();
              const safe = !S.draft[0].fish;
              const blocked = [];
              for (const extra of [{port:'finnsnes'}, {act:{op:'haul'}}, {fish:2}, {anchor:true}]){
                S.draft=[{...point,...extra}]; blocked.push(!offer());
              }
              S.draft=[{...point}]; S.turer={act:[{k:'frakt'}]}; blocked.push(!offer()); S.turer=null;
              S.boat.gear=false; blocked.push(!offer()); S.boat.gear=true;
              S.landN=2; blocked.push(!offer()); S.landN=1;
              S.hb.skip[2]=1; blocked.push(!offer()); S.hb.skip={};
              const rule = ruWpMsg;
              try { ruWpMsg = w => w.fish > 0 ? 'Closed' : null; blocked.push(!offer()); }
              finally { ruWpMsg = rule; }
              const moved = offer(); S.draft[0].x += 0.001; if (moved) $('tipOk').click();
              blocked.push(moved && !S.draft[0].fish); S.draft=[{...point}];
              const back = offer(); return {en,sail,stale,safe,blocked,back};
            }""")
            check(opt['en'] and opt['sail'] and opt['stale'] and opt['safe'] and all(opt['blocked']) and opt['back'],
                  tag + ': just sail keeps the draft, no stale action or prompt for a different job', opt)
            await pg.evaluate("""() => {
              S.boat.port='botnhamn'; S.boat.berth='main'; S.boat.ice=12; S.draft=[]; S.lang='en';
            }""")
            async def ice_lead(free):
                await pg.evaluate("""free => {
                  S.iceFree=free; achCard('Test','Default',[{a:achOf('land')}]);
                }""", free)
                lead = pg.locator('#modal .achc p').first
                await lead.wait_for(state='visible', timeout=8000)
                text = await lead.inner_text()
                await pg.evaluate("$('modal').hidden=true")
                return text
            free, used = await ice_lead(1), await ice_lead(0)
            check('for free' in free and used=='Default', tag + ': only an unused free fill at a plant is promised', [free,used])
            # In the guided trip (Claude's check of #944): a milestone taken there is told at once, with the gift to come; many at once
            # leave no card of bare titles behind, since the week's come again with their gifts, but the long badges do not, and keep theirs
            # trip two, a tip with its app on the phone: the ring goes along from the phone button to the app when the player taps where it points
            ring = await pg.evaluate("""() => {
              const was = [S.hb, S.landN, S.tut, S.tutDone, S.draft], at = () => { tutUpdate(); const r = document.getElementById('tutRing'); return {tip:!document.getElementById('tip').hidden, cur:tutCur && tutCur.st.id, ring:!!r && !r.hidden, el:tutCur && tutCur.T0.el && (tutCur.T0.el.id || tutCur.T0.el.dataset.app || tutCur.T0.el.dataset.id || tutCur.T0.el.className)}; };
              try { PHONE.show(false); S.landN = 1; S.tut = 0; S.tutDone = 1; S.draft = []; S.hb = {seen:{is:1, bok:1, beh:1, rute:1, status:1}, skip:{}, cur:null, at:0}; const shut = at(); PHONE.show(true); PHONE.open('home'); const home = at();
                S.hb.cur = null; S.hb.at = 0; const wait = at(); return {shut, home, wait}; }
              finally { PHONE.show(false); [S.hb, S.landN, S.tut, S.tutDone, S.draft] = was; tutUpdate(); }
            }""")
            check(ring['shut']['cur'] == 'hb:guide' and ring['home']['cur'] == 'hb:guide' and ring['home']['tip'] and ring['home']['ring'] and ring['home']['el'] != ring['shut']['el'],
                  tag + ': trip two, a tip points on at its app when the phone is opened', ring)
            check(ring['wait']['cur'] != 'hb:guide', tag + ': and no new tip comes over the front page with the goal', ring['wait'])
            ice = await pg.evaluate("(() => { const was = S.iceFree, h = HB.find(z => z.id === 'is'), o = {}; for (const f of [1, 0]){ S.iceFree = f; o[f] = [/tar mottaket/.test(h.no), /covers the first fill/.test(h.en)]; } S.iceFree = was; return o; })()")
            check(ice == {'1': [True, True], '0': [False, False]}, tag + ': the ice tip promises the free fill only while it is unused', ice)
            guide = await pg.evaluate("""async () => {
              const wait = ms => new Promise(r => setTimeout(r, ms)), card = achCard, cards = [], was = [S.tut, S.lang], bare = ACH.slice(0, 3).map(a => ({a, g:null}));
              while (ACHQ_ON || ACHQ.length) await wait(200);
              // (from here on in one go: the game's own ticks never see this half of a guided trip)
              window.__achOn = true; S.lang = 'no'; S.tut = {v:2}; achCard = (t, l, items) => cards.push(items.map(f => f.long ? 'long' : 'week').join());
              try {
                achShow(bare.slice(0, 1)); const pop = document.getElementById('achPop'), one = pop && pop.classList.contains('on') ? pop.innerText : '';
                achShow(bare); achShow([bare[0], {long:ACHL[0], tier:0, g:null}, {long:ACHL[1], tier:0, g:null}]);
                S.tut = 0; achShow(bare.map(f => ({...f, g:{tier:0, t:['Gave', 'Gift']}})));
                return {one, name:ACH[0].n[0], cards, left:ACHQ.length};
              } finally { achCard = card; ACHQ.length = 0; [S.tut, S.lang] = was; window.__achOn = false; }
            }""")
            check(guide['name'] in guide['one'] and 'En gave venter' in guide['one'], tag + ': a milestone in the guided trip is told at once', guide['one'])
            check(guide['cards'] == ['long,long', 'week,week,week'] and guide['left'] == 0, tag + ': many at once in the guided trip: a card for the long badges only, the week comes with its gifts', guide)
            # Out at sea past the detailed tiles the chart is the national one: a fishing point as good as any
            far = await pg.evaluate("""() => {
              S.lang = 'no'; S.boat.port = 'finnsnes'; S.boat.gear = true; S.boat.rig = 'juksa'; S.landN = 1; S.tut = 0; S.tutDone = 1; S.turer = null; const o = portById('finnsnes').p, T = MAPD.man.tile; let w = null;
              for (let r = 1; r < 14 && !w; r++) for (let k = 0; k < 24 && !w; k++){ const q = {x:o.x + r * T * Math.cos(k * Math.PI / 12), y:o.y + r * T * Math.sin(k * Math.PI / 12)};
                if (!mapSimAt(q) && !isLandFar(q) && !ruWpMsg({...q, port:null, fish:1})) w = q; }
              if (!w) return null; S.hb = {seen:{}, skip:{}, cur:null, at:Date.now()}; S.draft = [{...w, port:null, fish:0}]; tutUpdate();
              const offered = !$('tip').hidden && $('tipOk').innerText.includes('Fisk her'); if (offered) $('tipOk').click(); const fish = S.draft[0].fish; S.draft = []; S.lang = 'en'; tutUpdate(); return {w, offered, fish};
            }""")
            check(far and far['offered'] and far['fish'] == 1, tag + ': the choice comes past the detailed map tiles too', far)
            print('sidefeil', json.dumps(errs[:5]))   # (labelled, so tests/run.py reads it: an unlabelled list let «PHONE.app is not a function» through, OV1 14.12.2026)
            await ctx.close()
        await br.close()

asyncio.run(main())
