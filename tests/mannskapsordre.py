"""Mannskapsstyring S4 (docs/planer/mannskapsstyring.md, steg 216): the orders given on Om bord › Mannskap og drift with real taps, and the
share-out of the work follows them (read from workAssign, core/13-work.js). A set job from «Jobb: Auto ▾» and its sheet, the same from a
station's chip in «På dekk nå», «Hvil» to the bunk and «Avslutt hvilen», «Sløye selv», «Pause» and «Fortsett» on a crew job, and «Alle på
auto». One who never taps sees «Jobb: Auto» and nothing that asks for anything. Every order button is at least 48 px, in both formats, and
the screenshots with one, two and four of the crew are written to tmp/ (ms4_<n>_<format>.png). Without 3D. Prints OK or FEIL."""
from _env import boot
import asyncio, json, os
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)
TMP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tmp')

# a havsjark at sea jigging, the given hands (traits none, skills 3), 150 kg in the tub; you aboard
SETUP = """(n => { const b = S.boat, hp = portById('husoy'); S.tut = 0; S.lang = 'no'; S.me = S.cur; b.type = 'sjark'; applyVessel();
  S.crew = []; for (let i = 0; i < n; i++){ const c = Object.assign(genCrew(), {bi:false, biDays:null, off:false, fatigue:20, morale:62, traits:[], age:35, yrs:10, homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440});
    for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = 3; delete c.opp; delete c.mate; delete c.sk; c.known = [true, true]; S.crew.push(c); }
  S.crew.forEach(c => crewLife(c)); S.cevt = null; S.myPost = null; S.jobs = [];
  b.status = 'fishing'; b.port = null; b.pos = {x:hp.p.x - 2, y:hp.p.y - 3}; b.gop = null; b.deckStop = false; S.plan = null; S.ops = null; S.settings.gut = true; S.settings.ice = true;
  S.equip = Object.assign({}, S.equip, {jukse:2, jukseLv:1}); applyVessel(); S.hold = []; addCatch('torsk', 150, null, true);
  S.t = Math.floor(S.t / 1440) * 1440 + 1440 + 10 * 60; refreshAll(); DOCK.open('arbeid'); return S.crew.map(c => c.id); })"""
DR = "document.getElementById('drawerBody')"
ST = "(id => { const p = workAssign().find(q => q.c && q.c.id === id); return p ? p.st + ':' + p.why : null; })"

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for vw, vh, tag in ((800, 1280, 'staende'), (1280, 800, 'liggende')):
            pg = await br.new_page(viewport={'width': vw, 'height': vh}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
            async def tap(sel):
                await pg.click('#drawerBody ' + sel); await pg.wait_for_timeout(250)
            async def redraw():
                await pg.evaluate("DOCK.open('arbeid')"); await pg.wait_for_timeout(150)
            ids = await pg.evaluate(SETUP, 2); await pg.wait_for_timeout(300)
            # one who never taps: «Jobb: Auto» on each card, no «Alle på auto», nothing else new that asks anything
            r0 = await pg.evaluate("(() => { const d = " + DR + "; return {jobs:[...d.querySelectorAll('[data-pa=wk-job]')].map(e => e.textContent), auto:!!d.querySelector('[data-pa=wk-auto]'), sheet:!!d.querySelector('.wk-sheet'), mate:d.querySelectorAll('.wk-btns > .ph-btn').length}; })()")
            check(r0['jobs'] == ['Jobb: Auto ▾', 'Jobb: Auto ▾'] and not r0['auto'] and not r0['sheet'] and r0['mate'] == 2, tag + ': uten ordre: «Jobb: Auto» på hvert kort, ingen «Alle på auto», styrmannsknappen som før', r0)
            # a set job from the card: the sheet, «Ising», and he stands there (the ice: someone else at the table, or he guts and ices himself)
            await tap('[data-pa=wk-job][data-id="%s"]' % ids[0])
            r1 = await pg.evaluate("(() => { const d = " + DR + ", s = d.querySelector('.wk-sheet'); return {sheet:!!s, opts:s ? [...s.querySelectorAll('[data-pa=wk-post]')].map(e => e.dataset.k || 'auto') : [], sloy:s ? (s.querySelector('[data-k=sloy]') || {}).textContent : '', meters:s ? s.querySelectorAll('.wk-m').length : 0}; })()")
            check(r1['sheet'] and r1['opts'][:1] == ['auto'] and 'sloy' in r1['opts'] and 'is' in r1['opts'] and 'fiske' in r1['opts'] and 'plasser' in r1['sloy'] and 'står der' in r1['sloy'] and 'flinkhet' in r1['sloy'] and r1['meters'] == 2, tag + ': «Jobb: Auto ▾» åpner arket med energi og humør, Auto og stasjonene båten har nå, med plassene, flinkheten og hvem som står der', r1)
            # (the «⋯» menu and the sheet never open together)
            await tap('[data-pa=wk-more][data-id="%s"]' % ids[0])
            rx = await pg.evaluate("(() => ({sheet:!!" + DR + ".querySelector('.wk-sheet'), menu:!!" + DR + ".querySelector('.wk-menu')}))()")
            check(not rx['sheet'] and rx['menu'], tag + ': «⋯» lukker arket', rx)
            await tap('[data-pa=wk-more][data-id="%s"]' % ids[0]); await tap('[data-pa=wk-job][data-id="%s"]' % ids[0])
            await tap('.wk-sheet [data-pa=wk-post][data-k=fiske]')
            r2 = await pg.evaluate("(id => { const c = crewById(id); return {post:c.post, st:" + ST + "(id), sheet:!!" + DR + ".querySelector('.wk-sheet'), btn:(" + DR + ".querySelector('[data-pa=wk-job][data-id=\"' + id + '\"]') || {}).textContent, auto:!!" + DR + ".querySelector('[data-pa=wk-auto]')}; })", ids[0])
            check(r2['post'] == 'fiske' and r2['st'] == 'fiske:order' and not r2['sheet'] and r2['btn'] == 'Jobb: Fiske ▾' and r2['auto'], tag + ': satt til fiske: han står ved rekka med grunnen «fast jobb», knappen sier det, og «Alle på auto» står øverst', r2)
            await tap('[data-pa=wk-job][data-id="%s"]' % ids[0]); await tap('.wk-sheet [data-pa=wk-post][data-k=""]')
            ra0 = await pg.evaluate("(id => ({post:crewById(id).post || null, btn:(" + DR + ".querySelector('[data-pa=wk-job][data-id=\"' + id + '\"]') || {}).textContent}))", ids[0])
            check(ra0['post'] is None and ra0['btn'] == 'Jobb: Auto ▾', tag + ': «Auto» i arket tar den faste jobben bort', ra0)
            await tap('[data-pa=wk-job][data-id="%s"]' % ids[0]); await tap('.wk-sheet [data-pa=wk-post][data-k=fiske]')
            # the same from a station's chip: «Sløying» shows who stands there; «Sett hit» for the other, «Ta bort» again
            await tap('[data-pa=wk-st][data-k=sloy]')
            r3 = await pg.evaluate("(() => { const s = " + DR + ".querySelector('.wk-sheet'); return {sheet:!!s, rows:s ? s.querySelectorAll('.wk-opt-r').length : 0}; })()")
            await tap('.wk-sheet [data-pa=wk-post][data-id="%s"][data-k=sloy]' % ids[1])
            r4 = await pg.evaluate("(id => ({post:crewById(id).post, st:" + ST + "(id)}))", ids[1])
            await tap('.wk-sheet [data-pa=wk-post][data-id="%s"]' % ids[1])
            r5 = await pg.evaluate("(id => crewById(id).post || null)", ids[1])
            check(r3['sheet'] and r3['rows'] == 2 and r4['post'] == 'sloy' and r4['st'] == 'sloy:order' and r5 is None, tag + ': brikka «Sløying» viser hvem som står der; «Sett hit» setter ham dit, «Ta bort» gir Auto igjen', [r3, r4, r5])
            await tap('[data-pa=wk-shx]')
            # «Hvil»: to the bunk the same minute (the havsjark has bunks), off the deck, and «Avslutt hvilen» brings him back
            await pg.evaluate("(([a, b]) => { crewById(a).fatigue = 10; crewById(b).fatigue = 60; refreshAll(); DOCK.open('arbeid'); })", ids); await pg.wait_for_timeout(200)
            ru = await pg.evaluate("(id => { const e = " + DR + ".querySelector('.wk-rest:not([data-id])'); return {txt:e && e.textContent, dis:!!(e && e.disabled), ord:!!crewById(id).ord}; })", ids[0])
            check(ru['txt'] == 'Uthvilt' and ru['dis'] and not ru['ord'], tag + ': en som er uthvilt, får «Uthvilt» og ingen hvil', ru)
            await tap('[data-pa=wk-rest][data-id="%s"]' % ids[1])
            r6 = await pg.evaluate("(id => { const c = crewById(id); return {ord:!!c.ord && c.ord.k, til:c.ord && c.ord.til - S.t, bunk:c.bunk || null, onDeck:crewAboard().some(x => x.id === id), wake:!!" + DR + ".querySelector('[data-pa=wk-wake][data-id=\"' + id + '\"]')}; })", ids[1])
            await tap('[data-pa=wk-wake][data-id="%s"]' % ids[1])
            r7 = await pg.evaluate("(id => { const c = crewById(id); return {ord:!!c.ord, bunk:c.bunk || null, onDeck:crewAboard().some(x => x.id === id)}; })", ids[1])
            check(r6['ord'] == 'hvil' and r6['til'] == 480 and r6['bunk'] == 'ord' and not r6['onDeck'] and r6['wake'] and not r7['ord'] and not r7['bunk'] and r7['onDeck'], tag + ': «Hvil» sender ham til køya samme minutt (høyst åtte timer), og «Avslutt hvilen» tar ham tilbake på dekk', [r6, r7])
            # «Sløye selv»: you at the table, the others take the helm
            await tap('[data-pa=wk-myp]')
            r8 = await pg.evaluate("(() => { const me = workAssign().find(p => !p.c); return {my:S.myPost, st:me && me.st + ':' + me.why, btn:(" + DR + ".querySelector('[data-pa=wk-myp]') || {}).textContent}; })()")
            check(r8['my'] == 'sloy' and r8['st'] == 'sloy:order' and 'slutt' in r8['btn'], tag + ': «Sløye selv» setter deg ved bordet', r8)
            # «Alle på auto» takes the orders away
            await tap('[data-pa=wk-auto]')
            r9 = await pg.evaluate("(() => ({posts:S.crew.map(c => c.post || null), my:S.myPost, auto:!!" + DR + ".querySelector('[data-pa=wk-auto]')}))()")
            check(r9['posts'] == [None, None] and not r9['my'] and not r9['auto'], tag + ': «Alle på auto» tar ordrene bort, og knappen går', r9)
            # a crew job on pause: in port with lines to bait, «Pause» and nobody on it, «Fortsett» and they bait
            await pg.evaluate("""(() => { const b = S.boat, hp = portById('husoy'); b.status = 'port'; b.port = 'husoy'; b.pos = {x:hp.p.x, y:hp.p.y}; S.hold = []; S.jobs = [{kind:'egn', n:2, h:1.5, no:'Egne line', en:'Bait line', until:null}]; refreshAll(); DOCK.open('arbeid'); })()""")
            await pg.wait_for_timeout(250); await tap('[data-pa=wk-hold][data-i="0"]')
            ra = await pg.evaluate("(() => ({hold:!!S.jobs[0].hold, on:workAssign().filter(p => p.jw === S.jobs[0]).length, live:jobsLive().length, btn:(" + DR + ".querySelector('[data-pa=wk-hold]') || {}).textContent}))()")
            await tap('[data-pa=wk-hold][data-i="0"]')
            rb = await pg.evaluate("(() => ({hold:!!S.jobs[0].hold, on:workAssign().filter(p => p.jw === S.jobs[0]).length}))()")
            check(ra['hold'] and ra['on'] == 0 and ra['live'] == 0 and ra['btn'] == 'Fortsett' and not rb['hold'] and rb['on'] >= 1, tag + ': «Pause» på egninga: ingen tar den og den holder ikke båten; «Fortsett» og de egner igjen', [ra, rb])
            await pg.evaluate("(() => { DOCK.open('verksted'); })()"); await pg.wait_for_timeout(500)
            await pg.click('#drawerBody [data-pa=wk-hold][data-i="0"]'); await pg.wait_for_timeout(300)
            rv = await pg.evaluate("(() => { const e = document.querySelector('#drawerBody [data-pa=wk-hold]'); return {hold:!!S.jobs[0].hold, btn:e && e.textContent, h:e && Math.round(e.getBoundingClientRect().height)}; })()")
            check(rv['hold'] and rv['btn'] == 'Fortsett' and rv['h'] >= 48, tag + ': «Pause» i verkstedets arbeidskø også, 48 px', rv)
            await pg.evaluate("(() => { delete S.jobs[0].hold; DOCK.open('arbeid'); })()"); await pg.wait_for_timeout(200)
            # the buttons and the sheets: 48 px, and no sideways scroll; the screenshots with one, two and four of the crew
            for n in (1, 2, 4):
                ids = await pg.evaluate(SETUP, n); await pg.wait_for_timeout(250)
                if n == 2: await pg.evaluate("(([a, b]) => { crewById(a).post = 'sloy'; crewById(b).fatigue = 60; crewById(b).ord = {k:'hvil', til:S.t + 480}; bunkMinute(); refreshAll(); DOCK.open('arbeid'); })", ids)   # (one in the bunk on order: «Avslutt hvilen» under «I køya»)
                if n == 4: await pg.click('#drawerBody [data-pa=wk-job][data-id="%s"]' % ids[1]); await pg.wait_for_timeout(300)
                sz = await pg.evaluate("(() => { const d = " + DR + "; return {small:[...d.querySelectorAll('.wk-ord button, .wk-sheet button, .wk-opt-r button, .wk-autoc button, button.wk-dkb, .wk-rest, .wk-holdb')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 47.5).map(e => e.textContent.slice(0, 18) + ':' + Math.round(e.getBoundingClientRect().height)), ov:d.scrollWidth > d.clientWidth + 1, sheetBottom:(s => s ? Math.round(d.getBoundingClientRect().bottom - s.getBoundingClientRect().bottom) : null)(d.querySelector('.wk-sheet'))}; })()")
                check(not sz['small'] and not sz['ov'] and (n != 4 or (sz['sheetBottom'] is not None and abs(sz['sheetBottom']) <= 2)), tag + ': %d i mannskapet: knappene minst 48 px, ingen sidelengs rulling%s' % (n, ', arket står nederst' if n == 4 else ''), sz)
                await pg.screenshot(path=os.path.join(TMP, 'ms4_%d_%s.png' % (n, tag)))
            check(not errs, tag + ': ingen sidefeil', errs[:3])
            await pg.close()
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
