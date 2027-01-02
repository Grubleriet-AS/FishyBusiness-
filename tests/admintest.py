"""The admin dashboard (src/admin/index.html → admin/ in the build, docs/lansering.md E) in its demo mode: every tab draws from the
same shape as admin_dashboard() without page errors, and without the cloud's keys it shows made-up numbers and no sign-in; with keys
it asks for the sign-in first. Pictures admin_*.png. Prints OK or FEIL."""
from _env import BASE, OUT
import re, asyncio, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'triage'))
import viktighet
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)[:300]) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1100, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + 'admin/?demo'); await pg.wait_for_selector('nav button', timeout=20000)
        tabs = await pg.evaluate("[...document.querySelectorAll('nav button')].map(b => b.dataset.t)")
        seen = {}
        for t in tabs:
            await pg.click('nav button[data-t="%s"]' % t); await pg.wait_for_timeout(150)
            seen[t] = await pg.evaluate("document.querySelector('main').innerText.length")
            if t in ('status', 'oversikt', 'tid', 'penger', 'mediekort', 'kapplop'): await pg.wait_for_timeout(300 if t == 'mediekort' else 0); await pg.screenshot(path='admin_%s.png' % t, full_page=True)
        demo = await pg.evaluate("!!document.querySelector('.demo') && !document.getElementById('login')")
        # (22 tabs from 17.11.2026: Status first; Lansering, the founders' count and the profile pictures from 16.11.2026; Kappløp from KL3)
        # (27 tabs from 22.12.2026: Discord, the findings from the Discord server)
        check(len(tabs) == 27 and 'discord' in tabs and 'vhf' in tabs and 'avgjor' in tabs and tabs[0] == "status" and all(v > 40 for v in seen.values()), 'every tab of the dashboard draws in the demo', seen)
        # issue #1003 (24.12.2026): «Bare hele dager», on by default: Status leaves today out of the period and the one before (one
        # day more asked for, the server's last day dropped), the daily charts too; off, today is back in and the page says so; the choice outlives a reload.
        # One request for both: flipping the switch draws again from the same rows (the same TR), with no new admin_trend
        await pg.click('nav button[data-t="status"]'); await pg.wait_for_timeout(300)
        hd = {}
        for on in (True, False):
            if not on: await pg.evaluate("window.__tr = TR"); await pg.click('#hele'); await pg.wait_for_timeout(400); same = await pg.evaluate("TR === window.__tr && TR.rows.length === 2 * (Math.max(7, DAYS) + 1)")
            hd[on] = await pg.evaluate("""(() => { const n = Math.max(7, DAYS), t = osloDay(), dl = [{day:t}, {day:'2000-01-01'}], R = trRows(TR);
              return {box:!!document.querySelector('#hele') && document.querySelector('#hele').checked, hele:HELE, rows:R.length, n,
                today:R.some(r => String(r.day).slice(0, 10) === String(TR.to).slice(0, 10)), daily:heleDager(dl).length,
                eyebrow:(document.querySelector('.hero .eyebrow') || {}).textContent || '', note:(document.querySelector('.hero .note') || {}).textContent || ''}; })()""")
        await pg.reload(); await pg.wait_for_selector('#hele', timeout=20000)
        off = await pg.evaluate("!document.querySelector('#hele').checked && !HELE")
        await pg.click('#hele'); await pg.wait_for_timeout(400)
        kept = off and await pg.evaluate("localStorage.getItem('dsbAdminHele')")
        # the dashboard's days are a rolling window from (generated − days): its cut first day goes too, not only today (Codex on
        # #1004), counted from DATA.generated; «Siste døgn» then has no whole day and says so in Spilletid
        ends = await pg.evaluate("""(() => { const g = Date.parse(DATA.generated), n = DATA.days, d = k => osloDay(g - k * 864e5);
          return heleDager([{day:d(n)}, {day:d(Math.floor(n / 2))}, {day:d(0)}]).map(r => r.day).join() === d(Math.floor(n / 2)); })()""")
        await pg.select_option('#days', '1'); await pg.wait_for_selector('nav button'); await pg.click('nav button[data-t="tid"]'); await pg.wait_for_timeout(300)
        dag1 = await pg.evaluate("/Ingen hele dager i perioden/.test(document.querySelector('main').textContent)")
        await pg.select_option('#days', '30'); await pg.wait_for_selector('nav button'); await pg.click('nav button[data-t="status"]'); await pg.wait_for_timeout(300)
        Y, N = hd[True], hd[False]
        check(Y['box'] and Y['hele'] and same and Y['rows'] == 2 * Y['n'] + 1 and not Y['today'] and Y['daily'] == 1 and 'hele dager' in Y['eyebrow'] and 'I dag er ikke med' in Y['note']
              and not N['box'] and not N['hele'] and N['rows'] == 2 * N['n'] + 2 and N['today'] and N['daily'] == 2 and 'hele' not in N['eyebrow'] and 'I dag er med' in N['note'] and kept == '1' and ends and dag1,
              '«Bare hele dager» (on by default) leaves today out of Status and the daily rows, and off puts it back; the choice is kept over a reload; flipping it asks for nothing new; the cut first day of the dashboard window goes too', dict(hd, same=same, ends=ends, dag1=dag1))
        # 15.12.2026: «Til avgjørelse» (visning/avgjor.js, vurdering.js): a strip over the other tabs says how many wait; the tab has a
        # card per thing with what happened, the judgement and the buttons, the recommended one filled, in both formats
        await pg.click('nav button[data-t="status"]'); await pg.wait_for_timeout(150)
        bar = await pg.evaluate("(document.querySelector('#avGo') || {}).innerText || ''")
        av = {}
        for fmt, w, h in (('liggende', 1280, 800), ('staaende', 800, 1280)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.click('nav button[data-t="avgjor"]'); await pg.wait_for_selector('.avit', timeout=5000)
            av[fmt] = await pg.evaluate("""(() => { const it = [...document.querySelectorAll('.avit')];
              return {n:it.length, lvl:it.map(c => c.querySelector('.pill').innerText), rec:it.map(c => (c.querySelector('.avb button.p') || {}).innerText || ''),
                why:it.every(c => /Vurdering:/.test(c.innerText)), bar:!!document.querySelector('#avGo'), wide:document.documentElement.scrollWidth <= innerWidth + 1}; })()""")
            await pg.screenshot(path='admin_avgjor_%s.png' % fmt, full_page=True)
        L = av['liggende']
        check('6 avgjørelser venter' in bar and '1 med bevis' in bar and L['n'] == 6 and L['lvl'][:2] == ['Bevis', 'Sannsynlig juks'] and L['rec'][0] == 'Steng kontoen' and L['why'] and not L['bar']
              and all(av[f]['wide'] for f in av) and 'Trolig ekte' in L['lvl'],
              'Til avgjørelse: the strip on the other tabs counts what waits, the tab has one card per thing, the proofs first, a judgement on each and the recommended button filled, in both formats', {'bar': bar, 'av': av})
        rec = await pg.evaluate("[...document.querySelectorAll('.avit')].findIndex(c => /Trolig ekte/.test(c.querySelector('.pill').innerText))")
        await pg.evaluate("i => document.querySelectorAll('.avit')[i].querySelector('.avb button.p').click()", rec); await pg.wait_for_timeout(200)
        n2 = await pg.evaluate("document.querySelectorAll('.avit').length")
        check(n2 == L['n'] - 1, 'Til avgjørelse: «Fjern merket» on a judged real game takes it off the list', {'before': L['n'], 'after': n2})
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        # steg 210 (VHF4): the tab «VHF» in the demo: the reported player (her name escaped), the reasons, the status, the sound's
        # buttons and the actions, the numbers per day; and the sound's decoder reads the game's clip (ui/10y-vhf.js clipOf: «VC1», then
        # per frame the ms, the length and VHFA's frame) into 480 samples at 8 kHz per ADPCM frame, the end frame left out
        await pg.click('nav button[data-t="vhf"]'); await pg.wait_for_timeout(300)
        vt = await pg.evaluate("({t:document.querySelector('main').innerText, b:[...document.querySelectorAll('main button:not(#avGo)')].map(b => b.dataset.vhplay ? 'play' : b.dataset.vhseen ? 'seen' + b.dataset.lift : b.dataset.vhmute ? 'mute' + b.dataset.d : b.dataset.vhban ? 'ban' : b.id), html:document.querySelector('main').innerHTML.includes('<b>Havfisker88')})")
        await pg.screenshot(path='admin_vhf.png', full_page=True)
        import base64, struct
        fr = lambda seq, flags=0: bytes([0x56, 2, seq, 0, flags, 9]) + (b'' if flags & 2 else bytes(3) + bytes([0x37]) * 240)
        clip = b'VC1' + b''.join(struct.pack('<IH', i * 60, len(f)) + f for i, f in enumerate([fr(0, 1)] + [fr(i) for i in range(1, 6)] + [fr(6, 2)]))
        dec = await pg.evaluate("b => vhDecode(b).then(p => p.map(x => [x.t, x.pcm.length, x.rate]))", base64.b64encode(clip).decode())
        check('<b>Havfisker88</b>' in vt['t'] and not vt['html'] and 'Plaging 2' in vt['t'] and 'Dempet på VHF til' in vt['t'] and 'Tallene per dag' in vt['t'] and 'Minutter tale' in vt['t'] and 'uten lyd' in vt['t'] and '(gjest)' in vt['t']
              and vt['b'][:1] == ['vhR'] and vt['b'].count('play') == 2 and {'seen0', 'seen1', 'mute7', 'mute30', 'ban'} <= set(vt['b']) and dec == [[i * 60, 480, 8000] for i in range(6)],
              'VHF-fanen i demoen: den rapporterte spilleren (navnet escapet), grunnene, dempingen, lydknappene, «Sett», «Sett og opphev», «Demp» og «Steng kontoen», tallene per dag; og avspillingen leser spillets klipp', {'b': vt['b'], 'dec': dec, 't': vt['t'][:300]})
        # steg 153 (K5 of docs/planer/regler-i-klartekst.md, admin_regler): the share of landings with something confiscated, the reasons the
        # grey buttons showed, the «Mer» folds opened, the days from blad B to the first right, and the new tips in the handbook's list
        await pg.click('nav button[data-t="trakt"]'); await pg.wait_for_timeout(400); rg = await pg.evaluate("document.querySelector('main').innerText")
        check(all(s in rg for s in ('Kvoter og regler i klartekst', 'Leveringer med noe inndratt', '19 av 412', 'Fra blad B til første hjemmel', 'Banken vil se tre leveringer', 'Båthandel: større båter', 'Halve torskekvoten', 'Egen kvote')), 'the funnel has the card for the quotas and rules in plain words, and the handbook the new tips', [s for s in ('Kvoter og regler i klartekst', '19 av 412', 'Halve torskekvoten') if s not in rg])
        # steg PWA1 (admin_install): the app on the home screen per platform, of all and of those who came back, and the card's way
        check(all(s in rg for s in ('Appen på hjemskjermen', 'iPhone og iPad', 'Spiller fra appen', '168 av 876', '124 av 238', 'Trykket «Senere»', 'Første start fra ikonet', 'Gjest: registrerte seg først')), 'the funnel has the app on the home screen per platform (admin_install, demo)', rg[-900:])
        # steg 146 (admin_autonav): the players' share of Autonav 2.0, the two beside each other with the touches per 1000 trips and the hops of the groups, how much can be
        # chance, and the switch: it asks first, and «Avbryt» changes nothing; in both formats with no wider page
        an = {}; ANK = "[...document.querySelectorAll('main .card')].find(c => /^Autonav 2\\.0/.test(c.querySelector('h3') ? c.querySelector('h3').textContent : ''))"
        for nm, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(150)
            an[nm] = await pg.evaluate("(() => { const c = " + ANK + "; return c && {t:c.innerText, wide:document.scrollingElement.scrollWidth - innerWidth, out:c.getBoundingClientRect().right > innerWidth + 1, off:[...c.querySelectorAll('.anaSet')].filter(b => b.disabled).map(b => +b.dataset.p)}; })()")
            el = (await pg.evaluate_handle(ANK)).as_element()
            if el: await el.screenshot(path='admin_autonav_%s.png' % nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        sw = []; answer = [False]
        async def dlg(d): sw.append(d.message); await (d.accept() if answer[0] else d.dismiss())
        pg.on('dialog', dlg); tap = lambda v: pg.click('.anaSet[data-p="%d"]' % v)
        await tap(50); await pg.wait_for_timeout(150); no_ = await pg.evaluate('ANA.share'); answer[0] = True; await tap(50); await pg.wait_for_timeout(200); ja = await pg.evaluate('ANA.share'); await tap(0); await pg.wait_for_timeout(200); nul = await pg.evaluate("[ANA.share, " + ANK + ".innerText]"); pg.remove_listener('dialog', dlg)
        check(all(v and all(s in v['t'].replace('\u00a0', ' ') for s in ('Nå: 10 %', '21 400', '198 000', '0,7', '30,3', 'båt som lå stille', 'Hopp per spiller', 'kan være tilfeldig', 'ikke større enn det tilfeldigheter gir')) and v['wide'] <= 0 and not v['out'] and v['off'] == [10] for v in an.values()),
              'Autonav 2.0 i trakt-fanen: andelen, treff per 1000 turer for den nye og dagens, hoppene i de to gruppene og hva som kan være tilfeldig, i begge formater', an)
        check(no_ == 10 and ja == 50 and nul[0] == 0 and 'Nå: 0 %' in nul[1] and 'kan først regnes ut når' in nul[1] and len(sw) == 3 and '50 %' in sw[0] and 'tilbake fra alle' in sw[2], 'bryteren spør først, «Avbryt» endrer ingenting, og 0 % er et trykk', [no_, ja, nul, sw])
        # steg 246 (OV7, admin_oppslag): the handbook measured: the pages most read with their titles (put in by the build) and «Fant
        # svaret» per page, the searches without an answer (a player's text, escaped), the links used (a word in Ordboka as the word, not
        # its stem), the grey «?»; in both formats, the tables scrolling inside the card and never the page
        ov = {}
        for nm, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.click('nav button[data-t="trakt"]'); await pg.wait_for_timeout(400)
            ov[nm] = await pg.evaluate("""(() => { const m = document.querySelector('main'), cs = [...m.querySelectorAll('.card')].filter(c => /^Håndboka: /.test(c.querySelector('h3') ? c.querySelector('h3').textContent : ''));
              return {t:m.innerText, html:m.innerHTML, n:cs.length, wide:document.scrollingElement.scrollWidth - innerWidth, out:cs.filter(c => c.getBoundingClientRect().right > innerWidth + 1).length}; })()""")
            # (the picture: the four cards, from the KPI row above them, as one clip of the whole page)
            box = await pg.evaluate("""(() => { const cs = [...document.querySelectorAll('main .card')].filter(c => /^Håndboka: /.test(c.querySelector('h3') ? c.querySelector('h3').textContent : '')); if (!cs.length) return null;
              const g = cs[0].previousElementSibling && cs[0].previousElementSibling.classList.contains('grid') ? cs[0].previousElementSibling : cs[0], a = g.getBoundingClientRect(), b = cs[cs.length - 1].getBoundingClientRect();
              return {x:0, y:a.top + scrollY - 8, width:innerWidth, height:b.bottom - a.top + 16}; })()""")
            if box: await pg.screenshot(path='admin_oppslag_%s.png' % nm, full_page=True, clip=box)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        # (the page's title and Ordboka's word as the build put them in, from src/handbok/lott.json and ui/05k-ordbok.js, so a page's new
        # wording does not turn this red; the word must be another than the stem «sløy»)
        nv = await pg.evaluate("OV_NAVN ? [OV_NAVN.t.lott || '', OV_NAVN.ord['sløy'] || ''] : ['', '']")
        want = ('Håndboka: de mest leste sidene', nv[0] or 'lott-tittel', 'Fant svaret', 'Håndboka: søk uten treff', 'hvor er seien', '<b>kan jeg selge båten</b>',
                'Håndboka: lenkene som brukes', '«%s»' % (nv[1] if nv[1] != 'sløy' else '?'), 'Kvota er full', '«Mer» på varekortene', '«Les mer» i Ordboka', 'Håndboka: grå «?»', 'bank', 'Svarer dårligst')
        ot = ov['staaende']['t']
        check(all(s in v['t'] for s in want for v in ov.values()) and not any('<b>kan jeg' in v['html'] for v in ov.values()) and all(v['n'] == 4 and v['wide'] <= 0 and v['out'] == 0 for v in ov.values()),
              'Håndboka i trakt-fanen: mest leste sider med tittel og «Fant svaret», søk uten treff (escapet), lenkene (ordet, ikke stammen) og de grå «?», i begge formater uten at siden blir bredere',
              {'mangler': {k: [s for s in want if s not in v['t']] for k, v in ov.items()}, 'kort': {k: [v['n'], v['wide'], v['out']] for k, v in ov.items()}})
        # CB4 (steg 236, admin_funnel_split): the funnel by the address and the language: the two choices, the card per address and
        # language, and a pick that changes the funnel's numbers (the demo scales them); screenshots for docs/okter/2026-12-14-236/
        fa = await pg.evaluate("() => ({site:[...document.querySelectorAll('#fnSite option')].map(o => o.value), lang:[...document.querySelectorAll('#fnLang option')].map(o => o.value), groups:/Per adresse og språk/.test(document.querySelector('main').innerText) && /thecoldbluegame\\.com · Engelsk/.test(document.querySelector('main').innerText), n0:(document.querySelector('main .kpi b') || {}).textContent})")
        await pg.screenshot(path=os.path.join(OUT, 'admin-trakt-alle.png'), full_page=True)
        await pg.select_option('#fnSite', 'com'); await pg.wait_for_timeout(400)
        await pg.select_option('#fnLang', 'en'); await pg.wait_for_timeout(400)
        fa['n1'] = await pg.evaluate("(document.querySelector('main .kpi b') || {}).textContent"); fa['glob'] = await pg.evaluate("String(FN && FN.all && FN.all.start)"); fa['keep'] = await pg.evaluate("[document.getElementById('fnSite').value, document.getElementById('fnLang').value]")
        await pg.screenshot(path=os.path.join(OUT, 'admin-trakt-com-en.png'), full_page=True)
        await pg.select_option('#fnSite', ''); await pg.select_option('#fnLang', ''); await pg.wait_for_timeout(400)
        check(fa['site'] == ['', 'no', 'com', 'ukjent'] and fa['lang'] == ['', 'no', 'en', 'ukjent'] and fa['groups'] and fa['n0'] and fa['n1'] and fa['n0'] != fa['n1'] and fa['keep'] == ['com', 'en'] and fa['glob'] == fa['n0'].replace('\u00a0', '').replace(' ', ''),
              'Trakt: delt etter adresse (detstorebla.no, thecoldbluegame.com) og språk, med en tabell per adresse og språk, og et valg som endrer tallene i Trakt, men ikke tallene Status og Mediekort leser (CB4)', fa)
        # the race (KL3, steg 118, admin_lop): the sums, the share with trim and with a hop to the start, the flags, never a name
        await pg.click('nav button[data-t="kapplop"]'); await pg.wait_for_timeout(200); lp = await pg.evaluate("document.querySelector('main').innerText")
        check(all(s in lp for s in ('Påmeldt', 'I mål', 'Brutt', 'Med trim i en etappe', 'Hoppet til startstreken', 'Snittida per klasse', 'Sakte', 'Havfartøy', 'Hvorfor forsøkene ble brutt', 'Forsøkene med merke', 'Sporet (sprang)')),
              'Kappløp: påmeldt, i mål, brutt og hvorfor, snittida per klasse, andelen med trim og med hopp til startstreken, og forsøkene med merke, som summer', lp[:200])
        jw = await pg.evaluate("jkWhy({kind:'lop', data:{rid:'lnk-1-30', vtype:'trebat', k:'fast', leg:0, h:16.17, min_h:20.54, vmax:8.5, trim:1}})")
        check('Kappløpet' in jw and 'For rask etappe' in jw and 'etappe 1' in jw and 'Fjern merket' in jw, 'Juks: et merke fra kappløpet sier sjekken, etappen og tallene', jw)
        # steg 159 (20261130120000_cheat_shared.sql): a game from before HS5b has a mark of its own kind, which says that it goes away by itself
        # steg 176: a mark from the audit of the books says the breaks, the drift before and after, and whether the save was set back
        jb = await pg.evaluate("jkWhy({kind:'bok', data:{v:1, n:3, drift0:2000, drift1:777660416, cash:510319045, breaks:[{jump:3722}, {jump:5881800}, {jump:771772894}], restore:'none'}})")
        jb2 = await pg.evaluate("jkWhy({kind:'bok', data:{v:1, n:0, drift0:2000, drift1:502000, cash:560000, breaks:[], restore:'ok'}})")
        nbb = lambda v: v.replace('\u00a0', ' ').replace('\u202f', ' ')
        check(all(x in nbb(jb) for x in ('3 brudd i saldorekka', '+3 722 kr', '+771 772 894 kr', 'fra 2 000 kr til 777 660 416 kr', 'ingen bevart lagring fra før bruddet')) and 'ingen brudd i saldorekka' in jb2 and 'Satt tilbake til den siste lagringen' in jb2,
              'Juks: et merke på regnskapet sier bruddene, kassa minus det bokførte før og etter, og om lagringen er satt tilbake', {'brudd': jb, 'drift': jb2})
        jg = await pg.evaluate("jkWhy({kind:'old', data:{why:'old'}})")
        check('oppdatert spill' in jg and 'av seg selv' in jg and 'Landet' not in jg, 'Juks: merket for et utdatert spill sier hva det er, og at det går bort av seg selv', jg)
        # HS5b (27.11.2026, 20261127120000_cheat_worth.sql): a mark on the kroner says what the company was worth before and after (the cash,
        # the two accounts and the loans), what a new boat counts and a sold one explains; a mark from before it reads as it did
        jc = await pg.evaluate("jkWhy({kind:'cash', data:{v:2, base:'hist', cash0:50000, cash1:50000, bank0:120000, bank1:120000, debt0:5000000, debt1:4000000, w0:-4830000, w1:-3830000, 'in':850000, out:1150000, rise:700000, hours:0.01, land:0, ledger:0, cap:2, bucket:195000, unexplained:504998, day:804998, first:false, market:true, types0:'sjark', types1:'plastsjark'}})")
        jo = await pg.evaluate("jkWhy({kind:'cash', data:{cash0:15000, cash1:1400000, hours:0.02, land:0, ledger:0, cap:300, sale:0, equity:0, unexplained:1384700, day:1385000, first:false, type0:'trebat', type1:'trebat', fleet0:1, fleet1:1}})")
        nb = lambda v: v.replace('\u00a0', ' ').replace('\u202f', ' ')
        check(all(x in nb(jc) for x in ('Kasse og konti minus lån', 'kassa 50 000 kr', 'lån 5 000 000 kr → 4 000 000 kr', 'Ny båt teller 850 000 kr', 'Solgt båt eller hjemmel forklarer 1 150 000 kr', 'Uforklart 504 998 kr', 'Mot en bevart lagring', 'Båt fra megleren', 'sjark → plastsjark'))
              and 'Kassa 15 000 kr → 1 400 000 kr' in nb(jo) and 'Kasse og konti' not in jo,
              'Juks: et merke på kronene sier kassa, kontiene og lånene før og etter, hva en ny båt teller og en solgt forklarer; et merke fra før leses som før', {'ny': jc, 'gammel': jo})
        # the feedback agent: its report in the Agent tab, and under a feedback its suggestion, which «Bruk forslaget» only fills in
        await pg.click('nav button[data-t="agent"]'); await pg.wait_for_timeout(150); ag = await pg.evaluate("document.querySelector('main').innerText")
        # (the inbox, AT5, gives 50 a page; the blocks before it read the whole list, so one page of 200 here and after the reload)
        await pg.evaluate("INB.per = 200"); await pg.click('nav button[data-t="tilbake"]'); await pg.wait_for_selector('[data-fbai]', timeout=5000)
        before = await pg.evaluate("document.querySelector('.fbrow [data-fbre]').value"); await pg.click('[data-fbai]')
        after = await pg.evaluate("[document.querySelector('.fbrow [data-fbst]').value, document.querySelector('.fbrow [data-fbre]').value]")
        await pg.screenshot(path='admin_agent.png', full_page=True)
        check('Gibostad' in ag and 'Åpne PR-er' in ag and before == '' and after == ['seen', 'Takk! Vi ser på Autonav ved Gibostad.'],
              'the Agent tab shows the reports, and «Bruk forslaget» fills in the suggested status and reply without saving', {'after': after})
        # the Discord tab (fase 2a of docs/planer/discord-lytting.md): the findings heaviest first with the one that stops the game on
        # top, a closed one out of the open list, a status set from the row, the link to the message, and nothing wider than the screen
        # in either format
        await pg.click('nav button[data-t="discord"]'); await pg.wait_for_selector('[data-dc]', timeout=5000)
        dq = "({ids:[...document.querySelectorAll('[data-dc]')].map(e => +e.dataset.dc), kpi:document.querySelector('.kpi b').innerText, " \
             "link:document.querySelector('[data-dc] a').href, txt:document.querySelector('main').innerText})"
        d0 = await pg.evaluate(dq)
        await pg.select_option('[data-dc="2"] [data-dcst]', 'fixed'); await pg.click('[data-dcsave="2"]'); await pg.wait_for_timeout(150); d1 = await pg.evaluate(dq)
        await pg.select_option('#dcF', 'all'); await pg.wait_for_timeout(150); d2 = await pg.evaluate(dq)
        # the counts are the database's when it gives them (every finding, not only the rows given), and the tab says when closed ones are not shown
        d3 = await pg.evaluate("""(() => { DC.tall = {aapne:7, stopper:3, alle:20}; render();
            const o = {kpi:[...document.querySelectorAll('.kpi b')].slice(0, 2).map(b => b.textContent.trim()), alt:document.body.innerText.includes('20 i alt'),
                       skjult:document.body.innerText.includes('11 eldre lukkede funn vises ikke her')}; delete DC.tall; render(); return o; })()""")
        wide = {}
        for w, h in ((800, 1280), (1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(150)
            wide['%dx%d' % (w, h)] = await pg.evaluate("[document.documentElement.scrollWidth > innerWidth, Math.min(...[...document.querySelectorAll('[data-dc] button, [data-dc] select')].map(e => e.getBoundingClientRect().height))]")
            await pg.screenshot(path='admin_discord_%dx%d.png' % (w, h), full_page=True)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        check(d0['ids'][0] == 1 and 6 not in d0['ids'] and len(d0['ids']) == 5 and d0['kpi'] == '5' and d0['link'].startswith('https://discord.com/channels/100000000000000001/100000000000000002/')
              and 'Ingen navn og ingen meldingstekst lagres' in d0['txt'] and d0['txt'].count('Åpnet igjen: nye meldinger etter at funnet ble satt til Fikset') == 1 and 2 not in d1['ids'] and d1['kpi'] == '4' and sorted(d2['ids']) == [1, 2, 3, 4, 5, 6] and d3 == {'kpi': ['7', '3'], 'alt': True, 'skjult': True}
              and all(not v[0] and v[1] >= 48 for v in wide.values()),
              'the Discord tab: the findings heaviest first, one opened again says so, a closed one out of the open list, a status set from the row, the link to the message, and it fits both formats', {'først': d0['ids'], 'etter': d1['ids'], 'alle': d2['ids'], 'åpne': [d0['kpi'], d1['kpi']], 'tall': d3, 'lenke': d0['link'][:60], 'bredde': wide})
        # fase 2b (23.12.2026): the row says what became of the finding and which case it is in; a loose wish goes into a case and out again;
        # «Jo, det er en feil» gives a finding the routine called a wish back to the fix queue; and the weight is the queue's own
        await pg.click('nav button[data-t="discord"]'); await pg.wait_for_selector('[data-dc="3"]', timeout=5000)
        row = lambda i: pg.evaluate("(i => { const e = document.querySelector('[data-dc=\"' + i + '\"]'); return {t:e.innerText, gh:[...e.querySelectorAll('a[href*=\"/pull/\"], a[href*=\"/issues/\"]')].map(a => a.getAttribute('href').split('/').slice(-2).join('/')), inn:!!e.querySelector('[data-dcinn]'), ut:!!e.querySelector('[data-dcut]')}; })(%d)" % i)
        e0 = {i: await row(i) for i in (1, 3, 4, 6)}
        ord_ = await pg.evaluate("""(() => { const b = {id:9, type:'teknisk', alvor:3, skrivere:1, status:'new', utfall_nr:77, utfall_notat:'vil ha <b>mer</b>', klynge:null}, u = o => dcUtfall({...b, ...o}).replace(/<a [^>]*>|<\\/a>/g, '');
            return {pr:dcUtfall({...b, utfall:'pr', status:'planned'}).includes('/pull/77"') && u({utfall:'pr', status:'planned'}), koe:u({}), forvirring:u({alvor:2}), liten:u({alvor:1}), onske:u({type:'ønske', alvor:5}), lest:u({status:'seen'}), klynge:u({klynge:'3fa9c2e1'}), opp:u({utfall:'gitt_opp'}), ikke:u({utfall:'ikke_feil', type:'ønske'}),
                    igjen:u({utfall:'rettet'}), rettet:u({utfall:'rettet', status:'fixed'}), alt:u({utfall:'rettet', utfall_nr:null, status:'fixed'})}; })()""")
        vekt = await pg.evaluate("[[4, 1], [3, 2], [2, 1], [1, 8]].map(([alvor, skrivere]) => Math.round(dcVekt({alvor, skrivere}) * 10) / 10)")
        vpy = [viktighet.of_funn({'alvor': a, 'skrivere': n}) for a, n in ((4, 1), (3, 2), (2, 1), (1, 8))]
        inn = lambda c: pg.evaluate("(c => { const x = FCD.list(false).find(x => x.id === c).discord; return [x.n, x.meldinger, x.skrivere]; })(%d)" % c)
        await pg.select_option('[data-dc="3"] [data-dcto]', '3'); await pg.click('[data-dcinn="3"]'); await pg.wait_for_selector('[data-dcut="3"]', timeout=5000); e1 = [await inn(3), (await row(3))['t']]
        await pg.click('[data-dcut="3"]'); await pg.wait_for_selector('[data-dcinn="3"]', timeout=5000); e2 = await inn(3)
        await pg.evaluate("Object.assign(DCD.rows.find(r => r.id === 3), {type:'ønske', utfall:'ikke_feil', utfall_notat:'vil ha bedre pris på line'}); DC = null; render()"); await pg.wait_for_selector('[data-dcfeil="3"]', timeout=5000)
        await pg.click('[data-dcfeil="3"]'); await pg.wait_for_function("!document.querySelector('[data-dcfeil]') && document.querySelector('[data-dc=\"3\"]')", timeout=5000)
        e3 = await pg.evaluate("(r => [r.type, r.utfall, r.status])(DCD.rows.find(r => r.id === 3))"); await pg.evaluate("Object.assign(DCD.rows.find(r => r.id === 3), {type:'balanse'}); DC = null; render()")
        await pg.wait_for_selector('[data-dcto]', timeout=5000)
        for w, h in ((800, 1280), (1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(150)
            wide['2b %dx%d' % (w, h)] = await pg.evaluate("[document.documentElement.scrollWidth > innerWidth, Math.min(...[...document.querySelectorAll('[data-dc] button, [data-dc] select')].map(e => e.getBoundingClientRect().height))]")
            await pg.screenshot(path='admin_discord_2b_%dx%d.png' % (w, h), full_page=True)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        check('Venter i rettekøen, sammen med feilene fra spillet' in e0[1]['t'] and e0[1]['gh'] == [] and 'Rettet i PR #1187, som er ute hos spillerne' in e0[6]['t'] and e0[6]['gh'] == ['pull/1187']
              and 'I sak #2 · Større båt å spare mot' in e0[4]['t'] and e0[4]['ut'] and not e0[4]['inn'] and e0[3]['inn'] and not e0[3]['ut']
              and all(ord_[k].startswith(v) for k, v in {'pr': 'Rettes i PR #77, som ikke er ute', 'koe': 'Venter i rettekøen', 'forvirring': 'Venter i rettekøen', 'klynge': 'Feillista viser det samme (klynge 3fa9c2e1)', 'opp': 'Rutinen ga opp: sak #77 på GitHub',
                      'ikke': 'Ikke en feil, mente rutinen: vil ha &lt;b&gt;mer&lt;/b&gt;', 'igjen': 'PR #77 er ute hos spillerne, men noen har skrevet om det etterpå', 'rettet': 'Rettet i PR #77', 'alt': 'Rettet: vil ha'}.items())
              and ord_['liten'] == ord_['onske'] == ord_['lest'] == '' and vekt == vpy and vekt[2] == 3.0
              and e1[0] == [1, 14, 8] and 'I sak #3' in e1[1] and e2 == [0, 0, 0] and e3 == ['teknisk', None, 'new'] and all(not v[0] and v[1] >= 48 for v in wide.values()),
              'Discord fase 2b: utfallet, rettekøen og saken står på funnet, det legges i en sak og tas ut igjen, et ønske blir en feil igjen, og vekten er køens', {'ord': ord_, 'vekt': [vekt, vpy], 'e1': e1[0], 'e2': e2, 'e3': e3, 'bredde': wide, 'r': {k: v['t'][-160:] for k, v in e0.items()}})
        check(demo, 'without keys (or with ?demo) the numbers are marked made-up and there is no sign-in')
        # the batches (09.12.2026, AT5a of docs/planer/admin-tilbakemeldinger.md): the list opens on the new ones; the game's grounding
        # reports and the praise that asks for nothing stand in two cards above it, each handled at once, and the list keeps the rest
        await pg.click('nav button[data-t="tilbake"]'); await pg.wait_for_selector('#inbN', timeout=5000)
        b0 = await pg.evaluate("""(() => { const c = [...document.querySelectorAll('main .card')], t = e => e ? e.innerText : '', ag = c.find(e => /Grunnstøtinger:/.test(e.textContent)), ro = c.find(e => /^Ros:/m.test(e.innerText));
          const list = [...document.querySelectorAll('.fbrow .fbbody')].map(e => e.textContent), ros = [...document.querySelectorAll('.fbros label')].map(e => e.textContent);
          return {ag:t(ag), ro:ros, list, all:$('#fbAgAll') && $('#fbAgAll').textContent, send:$('#rosSend') && $('#rosSend').textContent,
            k:['Bra spill, men båten henger ved kaia', 'Kjempebra spill, takk!', 'Båten stopper ved kaia', 'Topp!', 'Love it but it crashes on my iPad', 'Supergøy!'].map(b => fbKind({body:b, rating:5, topic:'other'}))
              .concat(['uklar: roser spillet', 'ønske: flere båter', 'ros: liker det'].map(n => fbKind({body:'Topp!', rating:5, topic:'other', ai:{note:n}}))),
            // the independent check's complaints in praise (09.12.2026): none may be thanked for
            bad:['Fint spill, båten forsvant', 'Gøy spill, mistet hele fangsten', 'Love it! Glitch in the harbour', 'Nice game, black screen at start', 'Kult spill. Synd at garnet blir borte',
              'Bra spill, hakker litt', 'Elsker spillet, lagger på mobilen', 'Love it, lags a lot', 'Fint om dere legger til sei', 'Hadde vært kult med flere båter', 'Bra spill. Vil ha flere båter',
              'Great game, needs more fish', 'Kjekt spel, kvifor er det so dyrt', 'Fint spel, korleis sel eg fisk', 'Bra spill, får itj levert fisk', 'Topp spill, men.', 'Bra, men,båten synker']
              .filter(b => fbKind({body:b, rating:5, topic:'other'})).concat(fbKind({body:'Gøy!', rating:5, topic:'econ'}) ? ['econ'] : []),
            good:['Fantastisk spill!', 'Veldig fint laget', 'Så gøy å fiske her', 'So much fun', 'Elsker det 😍', 'Takk for et kjempebra spill', 'Really fun game, keep up the good work'].filter(b => fbKind({body:b, rating:5, topic:'other'}) !== 'ros'),
            odd:[{ag:{at:[69.5]}}, {ag:{at:[]}}, {ag:{at:[999, 5]}}, {pos:'x'}, null].map(m => agOf({body:'[Grunnstøting] x', meta:m}).at)}; })()""")
        traps = ('Bra spill, men båten henger ved kaia', 'Fint spill. Kan dere legge til sei?', 'Gøy, men jeg savner flere båter', 'Love it but it crashes on my iPad', 'Great game, please add more fish', 'Kjempebra! Hvorfor koster garn så mye?')
        check(bool(b0['ag']) and 'Grunnstøtinger: 400 nye' in b0['ag'] and 'Spillets feil' in b0['ag'] and 'Flest på samme sted' in b0['ag'] and b0['all'] == 'Merk alle 400 lest'
              and len(b0['ro']) == 44 and b0['send'] == 'Svar 44' and not any(t in r for t in traps for r in b0['ro']) and all(any(t in x for x in b0['list']) for t in traps)
              and not any('[Grunnstøting]' in x for x in b0['list']) and b0['k'] == [None, 'ros', None, 'ros', None, 'ros', 'ros', None, 'ros'] and b0['bad'] == [] and b0['good'] == [] and b0['odd'] == [None] * 5,
              'Tilbakemeldinger: 400 grunnstøtinger på ett kort og 44 ros i en bunke over lista; ros med en klage eller et spørsmål i seg står i lista', {k: (v if k != 'list' else len(v)) for k, v in b0.items() if k != 'ro'} | {'ros': len(b0['ro'])})
        # one praise left out stays new and comes into the list; the rest get the reply in their language with status Lest
        first = await pg.evaluate("+document.querySelector('[data-rosid]').dataset.rosid"); await pg.click('[data-rosid="%d"]' % first)
        n1 = await pg.evaluate("$('#rosSend').textContent")
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#rosSend'); await pg.wait_for_function("!document.querySelector('#rosSend') || /Svar 1$|Svar 0$/.test(document.querySelector('#rosSend').textContent)", timeout=10000)
        b1 = await pg.evaluate("""(() => { const R = FBD.rows.filter(r => fbKind(r) === 'ros'), sent = R.filter(r => r.status === 'seen');
          return {sent:sent.length, en:sent.filter(r => rosLang(r) === 'en').every(r => r.reply === ROS0.en), no:sent.filter(r => rosLang(r) === 'no').every(r => r.reply === ROS0.no), nen:sent.filter(r => rosLang(r) === 'en').length,
            left:FBD.rows.find(r => r.id === %d).status, inList:[...document.querySelectorAll('.fbrow')].some(e => e.dataset.id === '%d'), done:(document.querySelector('main').innerText.match(/\\d+ lagret[^.]*\\./) || [''])[0]}; })()""" % (first, first))
        check(n1 == 'Svar 43' and b1['sent'] == 43 and b1['en'] and b1['no'] and b1['nen'] > 0 and b1['left'] == 'new' and b1['inList'] and b1['done'] == '43 lagret.',
              'Ros: «Svar 43» svarer hver spiller på sitt språk og merker dem lest; den uten hake står som ny i lista', {'n1': n1} | b1)
        kept = await pg.evaluate("(() => { const r = FBD.rows.find(r => fbKind(r) === 'grunn'); r.reply = 'Vi ser på det'; return r.id; })()")
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#fbAgAll'); await pg.wait_for_function("!document.querySelector('#fbAgAll')", timeout=10000)
        b2 = await pg.evaluate("(() => { const G = FBD.rows.filter(r => fbKind(r) === 'grunn'); return {n:G.length, seen:G.filter(r => r.status === 'seen' && (r.reply === null || r.id === %d && r.reply === 'Vi ser på det')).length, card:/Grunnstøtinger:/.test(document.querySelector('main').textContent)}; })()" % kept)
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.screenshot(path='admin_bunker.png'); await pg.set_viewport_size({'width': 1100, 'height': 900})
        check(b2 == {'n': 400, 'seen': 400, 'card': False}, '«Merk alle 400 lest» merker grunnstøtingene lest, et svar som alt står, beholdes, og kortet er borte', b2)
        # under another status the list is as before, without the batches; and praise with the tick taken away stays so after a reload
        await pg.select_option('#fbS', ''); await pg.wait_for_selector('#inbN', timeout=5000)
        b3 = await pg.evaluate("(() => { const O = FCD.list(false), inO = new Set(O.flatMap(c => c.fids)); return {rows:INB.d.total, total:FBD.rows.filter(r => !inO.has(r.id)).length + O.length, batches:!!document.querySelector('#fbAgAll, #rosSend, .fbros')}; })()")
        # (a fresh start, not the same address: from #1009 a reload keeps «Alle statuser», which the address has; this check is the ticks)
        await pg.evaluate("history.replaceState(null, '', location.pathname + location.search)")
        await pg.reload(); await pg.wait_for_selector('nav button', timeout=20000); await pg.evaluate("INB.per = 200"); await pg.click('nav button[data-t="tilbake"]'); await pg.wait_for_selector('#rosSend', timeout=5000)
        b4 = await pg.evaluate("({off:!document.querySelector('[data-rosid=\"%d\"]').checked, send:$('#rosSend').textContent})" % first)
        await pg.evaluate("localStorage.removeItem('dsbRosOff')")
        check(b3['rows'] == b3['total'] and not b3['batches'] and b4 == {'off': True, 'send': 'Svar 43'},
              'Under «Alle statuser» har innboksen alle rapporter utenfor en åpen sak og de åpne sakene, uten bunkene; ros uten hake står uten hake etter en ny lasting', b3 | b4)
        # the cases (AT1 of docs/planer/admin-tilbakemeldinger.md, 09.12.2026): the demo starts with one, its feedback out of the loose list;
        # ticking two and «Lag sak» makes a second (the bar shows only while something is ticked), «Legg i sak» adds one, «Ta ut» puts one
        # back in the list, a title with markup is text, and closing a case marks its new feedback read and leaves one case open
        cs = lambda: pg.evaluate("FCD.list(false).map(c => ({id:c.id, kind:c.kind, title:c.title, note:c.note, fids:c.fids}))")
        loose = lambda: pg.evaluate("[...document.querySelectorAll('.fbrow')].map(e => +e.dataset.id)")
        await pg.select_option('#fbS', 'new'); await pg.wait_for_selector('.fbcase[data-fc="1"]', timeout=5000)
        c0 = await pg.evaluate("""(() => { const g = fbDemo().rows.filter(r => /^Garnet forsvant/.test(r.body)).map(r => r.id), L = [...document.querySelectorAll('.fbrow')].map(e => +e.dataset.id);
          return {n:g.length, inCase:FCD.list(false)[0].fids.length, inList:g.some(i => L.includes(i)), head:(document.querySelector('main').innerText.match(/Saker: \d+ åpne/) || [''])[0], bar:document.getElementById('fbPick').hidden}; })()""")
        tor = await pg.evaluate("[...document.querySelectorAll('.fbrow')].filter(e => /Torsken betaler for lite/.test(e.textContent)).map(e => +e.dataset.id)")
        for i in tor[:2]: await pg.check('[data-fbpick="%d"]' % i)
        c1 = await pg.evaluate("({bar:document.getElementById('fbPick').hidden, n:$('#fcN').textContent})")
        await pg.fill('#fcTitle', 'Torsken for billig i Bodø'); await pg.select_option('#fcKind', 'balanse'); await pg.click('#fcNew'); await pg.wait_for_selector('.fbcase[data-fc="4"]', timeout=5000)
        c2 = [x for x in await cs() if x['id'] == 4]; l2 = await loose()
        await pg.check('[data-fbpick="%d"]' % tor[2]); await pg.select_option('#fcTo', '4'); await pg.click('#fcAdd'); await pg.wait_for_timeout(200)
        c3 = [len(x['fids']) for x in await cs() if x['id'] == 4]
        await pg.click('.fbcase[data-fc="4"] summary'); await pg.click('.fbcase[data-fc="4"] [data-fctake="%d"]' % tor[0]); await pg.wait_for_timeout(200)
        c4 = [[len(x['fids']) for x in await cs() if x['id'] == 4], tor[0] in await loose()]
        await pg.click('.fbcase[data-fc="4"] summary'); await pg.fill('.fbcase[data-fc="4"] [data-fctitle]', 'Torskeprisen <b>i</b> Bodø'); await pg.fill('.fbcase[data-fc="4"] [data-fcnote]', 'Prisen er lav')
        await pg.click('[data-fcsave="4"]'); await pg.wait_for_timeout(200)
        c5 = await pg.evaluate("""({t:document.querySelector('.fbcase[data-fc="4"] summary b').textContent, tags:document.querySelectorAll('.fbcase[data-fc="4"] summary b b').length, note:FCD.list(false).find(c => c.id === 4).note})""")
        await pg.click('.fbcase[data-fc="4"] summary'); await pg.wait_for_timeout(100)
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.check('[data-fbpick="%d"]' % tor[0]); await pg.screenshot(path='admin_saker.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.screenshot(path='admin_saker_liggende.png'); await pg.set_viewport_size({'width': 1100, 'height': 900}); await pg.click('#fcClr')
        await pg.click('.fbcase[data-fc="1"] summary'); pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('[data-fcclose="1"]'); await pg.wait_for_timeout(200)
        c6 = await pg.evaluate("""(() => { const g = fbDemo().rows.filter(r => /^Garnet forsvant/.test(r.body)); return {open:FCD.list(false).map(c => c.id), seen:g.every(r => r.status === 'seen' && r.reply == null),
          head:(document.querySelector('main').innerText.match(/Saker: \d+ åpne/) || [''])[0], back:[...document.querySelectorAll('.fbrow')].some(e => /Garnet forsvant/.test(e.textContent))}; })()""")
        check(c0['n'] > 0 and c0['inCase'] == c0['n'] and not c0['inList'] and c0['head'] == 'Saker: 3 åpne' and c0['bar'] and len(tor) >= 3 and c1 == {'bar': False, 'n': '2 valgt'}
              and c2 and c2[0]['kind'] == 'balanse' and sorted(c2[0]['fids']) == sorted(tor[:2]) and not any(i in l2 for i in tor[:2]) and c3 == [3] and c4 == [[2], True]
              and c5 == {'t': 'Sak #4 · Torskeprisen <b>i</b> Bodø', 'tags': 0, 'note': 'Prisen er lav'} and c6 == {'open': [2, 3, 4], 'seen': True, 'head': 'Saker: 3 åpne', 'back': False},
              'Saker: tilbakemeldinger i en sak står under saken, ikke i lista; to hakes og blir en ny sak, én legges til, én tas ut, tittelen er tekst, og en lukket sak merker sine lest',
              {'c0': c0, 'c1': c1, 'c2': c2, 'l2': len(l2), 'c3': c3, 'c4': c4, 'c5': c5, 'c6': c6})
        # (the kontroll of AT1) a praise row taken out of the batch and put in a case leaves the batch too; a tick does not follow to
        # another filter; a case shows its feedback even when the list has not fetched it (the demo's list is copies, as the database's)
        rid = await pg.evaluate("+document.querySelector('[data-rosid]').dataset.rosid")
        await pg.uncheck('[data-rosid="%d"]' % rid); await pg.evaluate("render()"); await pg.wait_for_selector('[data-fbpick="%d"]' % rid, timeout=5000)
        await pg.check('[data-fbpick="%d"]' % rid); await pg.fill('#fcTitle', 'Ros i sak'); await pg.click('#fcNew'); await pg.wait_for_selector('.fbcase[data-fc="5"]', timeout=5000)
        k1 = await pg.evaluate("({batch:!!document.querySelector('[data-rosid=\"%d\"]'), list:!!document.querySelector('.fbrow[data-id=\"%d\"]'), off:FBROSOFF.has(%d)})" % (rid, rid, rid))
        await pg.check('.fbrow [data-fbpick]'); await pg.select_option('#fbS', ''); await pg.wait_for_selector('#inbN', timeout=5000)
        # (under «Alle statuser» the new case ranks past the first page: the search finds it)
        await pg.fill('#inbQ', '#5'); await pg.wait_for_selector('.fbcase[data-fc="5"]', state='attached', timeout=5000)
        k2 = await pg.evaluate("({n:FBPICK.size, bar:document.getElementById('fbPick').hidden, shown:document.querySelectorAll('.fbcase[data-fc=\"5\"] .fcrow').length})")
        await pg.fill('#inbQ', ''); await pg.wait_for_function("INB.f.q === '' && INB.d && !INB.busy", timeout=5000)
        await pg.select_option('#fbS', 'new'); await pg.wait_for_selector('.fbrow', timeout=5000)
        # (fetched without it: the list under «Ny» leaves out the feedback in a case; taken out, it is back in the list at once)
        k3 = [await pg.evaluate("FB.rows.some(r => r.id === %d)" % rid)]
        await pg.click('.fbcase[data-fc="5"] summary'); await pg.click('.fbcase[data-fc="5"] [data-fctake="%d"]' % rid); await pg.wait_for_timeout(300)
        k3.append(await pg.evaluate("!!document.querySelector('.fbrow[data-id=\"%d\"]')" % rid))
        check(c6['back'] is False and k1 == {'batch': False, 'list': False, 'off': True} and k2 == {'n': 0, 'bar': True, 'shown': 1} and k3 == [False, True],
              'Saker etter kontrollen: en melding i en sak står ikke i ros-bunken og hentes ikke til de løse; tatt ut står den i lista med en gang; et valg følger ikke med til et annet filter',
              {'c6': c6, 'k1': k1, 'k2': k2, 'k3': k3})
        # the findings from Discord in a case (fase 2b, 23.12.2026) stand by themselves: never added to the players, with the way to the message
        # and out of the case; a case with findings only does not say «0 meldinger» and offers no answer nobody can get
        await pg.evaluate("FCD.admin_discord_inn({fid:3, cid:FCD.new({title:'Garn og line lønner seg ikke', kind:'balanse', fids:[]})}); FB = null; render()"); await pg.wait_for_selector('.fbcase[data-fc="6"]', timeout=5000)
        dcq = """(c => { const e = document.querySelector('.fbcase[data-fc="' + c + '"]'); e.open = true; const b = e.querySelector('[data-fcdcut]'), a = e.querySelector('a[href^="https://discord.com/channels/"]'), rep = e.querySelector('.fcreply');
            return {s:e.querySelector('summary .note').textContent, rows:e.querySelectorAll('.fcrow').length, hoyde:b ? Math.min(b.getBoundingClientRect().height, b.getBoundingClientRect().width) : 0, lenke:!!a, svar:!!e.querySelector('[data-fcreply]'), rep:rep ? rep.textContent : ''}; })(%d)"""
        g1, g2 = await pg.evaluate(dcq % 2), await pg.evaluate(dcq % 6); gn = await pg.evaluate("(c => [c.fids.length, c.players])(FCD.list(false).find(c => c.id === 2))"); gw = {}
        for w, h in ((800, 1280), (1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate(dcq % 6); await pg.evaluate("document.querySelector('.fbcase[data-fc=\"6\"]').scrollIntoView(); scrollBy(0, -130)"); await pg.wait_for_timeout(150)
            gw['%dx%d' % (w, h)] = await pg.evaluate("document.documentElement.scrollWidth > innerWidth"); await pg.screenshot(path='admin_sak_discord_%dx%d.png' % (w, h))
            await pg.evaluate(dcq % 2); await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"] .fcrows').scrollIntoView(); scrollBy(0, -330)"); await pg.wait_for_timeout(100); await pg.screenshot(path='admin_sak_begge_%dx%d.png' % (w, h))
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        await pg.click('[data-fcdcut="3"]'); await pg.wait_for_function("FCD.list(false).find(c => c.id === 6).discord.n === 0", timeout=5000)
        # (what the answer to the whole case and the closing do with the findings, as admin_case_reply and discord_sak_lukket)
        g3 = await pg.evaluate("""(() => { const r = DCD.rows.find(r => r.id === 3), k = r.status; FCD.admin_discord_inn({fid:3, cid:6}); const a = FCD.reply({cid:6, st:'planned', nb:'x'}), s1 = r.status; r.status = 'new'; FCD.set({cid:6, status:'closed'}); const s2 = r.status;
            Object.assign(r, {status:k, case:null}); FB = null; render(); return [a.n, a.discord, s1, s2]; })()""")
        await pg.wait_for_function("document.querySelector('.fbcase') && !document.querySelector('.fbcase[data-fc=\"6\"]')", timeout=5000)
        check('%d meldinger fra %d spillere · fra Discord: 1 funn, 4 meldinger fra 3 skrivere' % tuple(gn) in g1['s'].replace('\xa0', ' ') and g1['rows'] == gn[0] + 1 and g1['hoyde'] >= 48 and g1['lenke'] and g1['svar'] and 'Funnene fra Discord får samme status' in g1['rep']
              and 'fra Discord: 1 funn, 14 meldinger fra 8 skrivere' in g2['s'] and ' 0 meldinger' not in g2['s'] and g2['rows'] == 1 and not g2['svar'] and 'ingen kan få svar i spillet' in g2['rep'] and not any(gw.values()) and g3 == [0, 1, 'planned', 'seen'],
              'Saker: funnene fra Discord står for seg, aldri lagt sammen med spillerne, med lenke og «Ta ut»; en sak med bare funn tilbyr ikke et svar ingen kan få', {'2': g1, '6': g2, 'n': gn, 'bredde': gw, 'g3': g3})
        # the agent's proposals (AT3, 09.12.2026): they stand first, marked; «Godta» makes one the admin's, «Løs opp» gives its reports
        # back to the list and keeps the agent off them, «Flytt alt dit» merges, and a report ticked inside a case moves with the bar
        await pg.select_option('#fbS', 'new'); await pg.wait_for_selector('.fbcase.prop', timeout=5000)
        big = await pg.evaluate("fbDemo().rows.filter(r => r.status === 'new' && /^Ønsker meg en større båt/.test(r.body)).map(r => r.id)")
        dorg = await pg.evaluate("fbDemo().rows.filter(r => r.status === 'new' && /sei med dorg/.test(r.body)).map(r => r.id)")
        q0 = await pg.evaluate("""({props:[...document.querySelectorAll('.fbcase.prop')].map(e => +e.dataset.fc), first:+document.querySelector('.fbcase').dataset.fc,
          head:(document.querySelector('main').innerText.match(/Saker: \d+ åpne · \d+ forslag fra agenten/) || [''])[0], loose:[...document.querySelectorAll('.fbrow')].map(e => +e.dataset.id)})""")
        q0['bigOut'] = len(big) > 1 and not any(i in q0['loose'] for i in big); q0['loose'] = len(q0['loose'])
        await pg.click('.fbcase[data-fc="2"] summary'); await pg.set_viewport_size({'width': 800, 'height': 1280})
        await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"]').scrollIntoView(); scrollBy(0, -130)"); await pg.screenshot(path='admin_forslag.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"]').scrollIntoView(); scrollBy(0, -130)"); await pg.screenshot(path='admin_forslag_liggende.png')
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        await pg.click('[data-fcok="2"]'); await pg.wait_for_timeout(300)
        q1 = await pg.evaluate("({ok:!!FCD.list(false).find(c => c.id === 2).ok_at, prop:document.querySelector('.fbcase[data-fc=\"2\"]').classList.contains('prop')})")
        await pg.click('.fbcase[data-fc="3"] summary'); pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('[data-fcdrop="3"]'); await pg.wait_for_timeout(300)
        q2 = await pg.evaluate("""(ids => ({gone:!FCD.list(false).some(c => c.id === 3), back:ids.every(i => !!document.querySelector('.fbrow[data-id="' + i + '"]')),
          again:FCD.agent('Igjen', 'ønske', ids)}))""", dorg)
        await pg.click('.fbcase[data-fc="4"] summary'); await pg.select_option('.fbcase[data-fc="4"] [data-fcinto]', '2')
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('[data-fcmerge="4"]'); await pg.wait_for_timeout(300)
        q3 = await pg.evaluate("(ids => ({gone:!FCD.list(false).some(c => c.id === 4), into:ids.every(i => FCD.list(false).find(c => c.id === 2).fids.includes(i))}))", tor[1:3])
        await pg.click('.fbcase[data-fc="2"] summary'); await pg.check('.fbcase[data-fc="2"] [data-fbpick="%d"]' % big[0])
        await pg.fill('#fcTitle', 'Båt å spare mot'); await pg.click('#fcNew'); await pg.wait_for_timeout(300)
        q4 = await pg.evaluate("(id => ({in2:FCD.list(false).find(c => c.id === 2).fids.includes(id), inNew:FCD.list(false).some(c => c.id > 5 && c.fids.includes(id))}))", big[0])
        check(q0['props'] == [2, 3] and q0['first'] == 2 and q0['head'] == 'Saker: 4 åpne · 2 forslag fra agenten' and q0['bigOut'] and len(dorg) > 1
              and q1 == {'ok': True, 'prop': False} and q2 == {'gone': True, 'back': True, 'again': None} and q3 == {'gone': True, 'into': True} and q4 == {'in2': False, 'inNew': True},
              'Agentens forslag står først og merket; Godta gjør det til admins, Løs opp gir meldingene tilbake og holder agenten unna, Flytt alt dit slår sammen, og en hake i en sak flytter meldingen',
              {'q0': q0, 'q1': q1, 'q2': q2, 'q3': q3, 'q4': q4})
        # one answer to the whole case (Magnus 09.12.2026: «how can i reply to users in one case?»): the English one to a player whose game is
        # in English, the status for all, the takk-haill once per player; a report noted again as technical is marked in a wish case
        await pg.evaluate("""(ids => { const R = fbDemo().rows; R.find(r => r.id === ids[1]).meta = {...R.find(r => r.id === ids[1]).meta, lang:'en'};
          R.find(r => r.id === ids[2]).ai = {note:'teknisk: båten forsvant'}; FB = null; render(); })""", big)
        await pg.wait_for_selector('.fbcase[data-fc="2"] [data-fcreply]', state='attached', timeout=5000); await pg.click('.fbcase[data-fc="2"] summary')
        await pg.fill('.fbcase[data-fc="2"] [data-fcnb]', 'Takk! Større båter kommer.'); await pg.fill('.fbcase[data-fc="2"] [data-fcen]', 'Thanks! Bigger boats are coming.')
        await pg.select_option('.fbcase[data-fc="2"] [data-fcst]', 'planned')
        odd = await pg.evaluate("[...document.querySelectorAll('.fbcase[data-fc=\"2\"] .fcodd')].map(e => e.textContent)")
        for w, h, nm in ((800, 1280, 'admin_svar.png'), (1280, 800, 'admin_svar_liggende.png')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"] .fcreply').scrollIntoView(); scrollBy(0, -200)"); await pg.screenshot(path=nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('[data-fcreply="2"]'); await pg.wait_for_timeout(400)
        q5 = await pg.evaluate("""(ids => { const R = fbDemo().rows.filter(r => FCD.list(false).find(c => c.id === 2).fids.includes(r.id));
          return {n:R.length, st:[...new Set(R.map(r => r.status))], en:R.find(r => r.id === ids[1]).reply, nb:R.filter(r => r.id !== ids[1]).every(r => r.reply === 'Takk! Større båter kommer.'),
            haill:R.filter(r => r.rewarded).length, players:new Set(R.map(r => r.player)).size, msg:(document.querySelector('main').innerText.match(/Sak #2: svarte \d+ meldinger fra \d+ spillere\./) || [''])[0],
            kept:JSON.parse(localStorage.getItem('dsbCaseSvar') || '{}').en}; })""", big)
        check(odd == ['Notert: teknisk'] and q5['n'] > 2 and q5['st'] == ['planned'] and q5['en'] == 'Thanks! Bigger boats are coming.' and q5['nb'] and q5['haill'] == q5['players']
              and q5['msg'] == 'Sak #2: svarte %d meldinger fra %d spillere.' % (q5['n'], q5['players']) and q5['kept'] == 'Thanks! Bigger boats are coming.',
              'Svar alle i saken: det engelske svaret til en spiller med spillet på engelsk, statusen på alle, takk-haill én gang per spiller; en melding notert som teknisk i en ønskesak er merket',
              {'odd': odd, 'q5': q5})
        # the case's GitHub issue (AT4/AT7, 09.12.2026): linked by hand, the line says where the fix is; when the routine sees it on main
        # (klynge.py --belonn → agent_case_gh_set) everyone in the case is answered «fixed», the takk-haill once per player, the case closed
        await pg.click('.fbcase[data-fc="2"] summary'); await pg.fill('.fbcase[data-fc="2"] [data-fcghn]', '77'); await pg.click('[data-fcgh="2"]'); await pg.wait_for_timeout(300)
        line = lambda: pg.evaluate("(document.querySelector('.fbcase[data-fc=\"2\"] .fcgh') || {}).textContent || ''")
        h0 = [await line(), await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"] summary').textContent.includes('GitHub #77')"),
              await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"] .fcgh a').href")]
        # closed without a merged PR: the line says to answer by hand
        await pg.evaluate("FCD.ghSet(2, 'completed', null, false); FB = null; render()"); await pg.wait_for_selector('.fbcase[data-fc="2"] .fcgh', state='attached', timeout=5000)
        h0.append(await line())
        # the switch: on; «Slå av» stops the routine's answers (the demo's ghSet refuses as agent_case_gh_set does); «Slå på» again
        swt = lambda: pg.evaluate("(document.querySelector('.fcsw') || {}).textContent || ''")
        sw0 = await swt(); pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#ghSw'); await pg.wait_for_timeout(300)
        sw1 = [await swt(), await pg.evaluate("(() => { try { FCD.ghSet(2, 'completed', 440, false); return 'ran'; } catch (e){ return e.message; } })()")]
        for w, h, nm in ((800, 1280, 'admin_synk.png'), (1280, 800, 'admin_synk_liggende.png')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("document.querySelector('.fcsw').scrollIntoView(); scrollBy(0, -160)"); await pg.screenshot(path=nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#ghSw'); await pg.wait_for_timeout(300); sw2 = await swt()
        # the answers that go by themselves (G3): its own line and button under the GitHub sync's; off and on again
        swa = lambda: pg.evaluate("([...document.querySelectorAll('.fcsw')][1] || {}).textContent || ''")
        au = [await swa()]
        for _ in range(2):
            pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#autoSw'); await pg.wait_for_timeout(300); au.append(await swa())
        check(au[0].startswith('Automatiske svar: av') and 'alle svar venter på deg' in au[0] and 'Slå på' in au[0] and au[1].startswith('Automatiske svar: på') and 'eldre enn 30 dager lukkes uten svar' in au[1]
              and au[2].startswith('Automatiske svar: av')
              and (await swt()).startswith('GitHub-synk: på'),
              'De automatiske svarene (G3): egen linje med bryter under GitHub-synken, av fra start, på og av igjen uten at synken røres', au)
        await pg.evaluate("FCD.ghSet(2, 'completed', 440, false); FB = null; render()"); await pg.wait_for_selector('.fbcase[data-fc="2"] .fcgh', state='attached', timeout=5000)
        await pg.click('.fbcase[data-fc="2"] summary'); h1 = await line()
        for w, h, nm in ((800, 1280, 'admin_github.png'), (1280, 800, 'admin_github_liggende.png')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("document.querySelector('.fbcase[data-fc=\"2\"]').scrollIntoView(); scrollBy(0, -130)"); await pg.screenshot(path=nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        ids2 = await pg.evaluate("FCD.list(false).find(c => c.id === 2).fids")
        await pg.evaluate("FCD.ghSet(2, 'completed', 440, true); FB = null; render()"); await pg.wait_for_timeout(300)
        h2 = await pg.evaluate("""(ids => { const R = fbDemo().rows.filter(r => ids.includes(r.id)); return {open:FCD.list(false).some(c => c.id === 2), st:[...new Set(R.map(r => r.status))],
          haill:R.filter(r => r.rewarded).length, players:new Set(R.map(r => r.player)).size, card:!!document.querySelector('.fbcase[data-fc="2"]')}; })""", ids2)
        check(h0[0].startswith('Issue #77 · åpen.') and h0[1] and h0[2].endswith('/issues/77') and 'lukket uten en flettet PR' in h0[3] and 'PR #440 · på testadressen, ikke hos spillerne ennå' in h1
              and sw0.startswith('GitHub-synk: på') and sw1[0].startswith('GitHub-synk: av') and 'Slå på' in sw1[0] and sw1[1] == 'the GitHub sync is off (admin_switches)' and sw2.startswith('GitHub-synk: på')
              and h2 == {'open': False, 'st': ['fixed'], 'haill': h2['players'], 'players': h2['players'], 'card': False},
              'GitHub-saken: koblet for hånd, linja sier at issuen er åpen, lukket uten PR, så at PR-en er flettet men ikke sluppet; bryteren slår synken av og på; sluppet får alle svar og takk-haill én gang per spiller, og saken lukkes',
              {'h0': h0, 'h1': h1, 'h2': h2, 'sw': [sw0, sw1, sw2]})
        # AT6 (09.12.2026): a case becomes a GitHub issue from admin (the demo stands in for admin-github): the title filled in, a summary
        # too short is refused, then the issue is made and linked to the case, and a case with an issue has no button
        # The summary opens with the routine's proposal, and «Foreslå tekst» puts Claude's in (after asking, as the field has text)
        DRT = 'Rutinen foreslår: spillerne vil sette garn fra land, uten båt.'
        cid = await pg.evaluate("(() => { const id = FCD.new({title:'Garn fra land', kind:'ønske', fids:[]}); FCD.draftSet(id, '%s'); FB = null; render(); return id; })()" % DRT)
        sel = '.fbcase[data-fc="%d"]' % cid
        await pg.wait_for_selector(sel, state='attached', timeout=5000); await pg.click(sel + ' summary'); await pg.click(sel + ' .fcis summary')
        q = "s => [document.querySelector(s + ' [data-fcist]').value, document.querySelector(s + ' [data-fcisb]').value, document.querySelector(s + ' [data-fcair]').textContent]"
        i0 = await pg.evaluate(q, sel)
        said = []; hear = lambda d: (said.append(d.message), asyncio.ensure_future(d.accept())); pg.on('dialog', hear)
        await pg.click('[data-fcai="%d"]' % cid); await pg.wait_for_timeout(300)
        ai = await pg.evaluate(q, sel)
        await pg.fill(sel + ' [data-fcisb]', 'Kort'); cleared = await pg.evaluate("s => document.querySelector(s + ' [data-fcair]').textContent", sel); await pg.click('[data-fcis="%d"]' % cid); await pg.wait_for_timeout(300)
        await pg.fill(sel + ' [data-fcisb]', 'Spillerne vil sette garn fra land, ikke bare fra båten.')
        for w, h, nm in ((800, 1280, 'admin_issue.png'), (1280, 800, 'admin_issue_liggende.png')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("s => { document.querySelector(s + ' .fcis').scrollIntoView(); scrollBy(0, -200); }", sel); await pg.screenshot(path=nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        await pg.click('[data-fcis="%d"]' % cid); await pg.wait_for_selector(sel, state='attached', timeout=5000)
        i1 = await pg.evaluate("s => ({mark:document.querySelector(s + ' summary').textContent.includes('GitHub #' + (900 + %d)), done:(document.querySelector('main').innerText.match(/Sak #\\d+: issue #\\d+ er laget på GitHub og koblet til saken\\./) || [''])[0], button:!!document.querySelector(s + ' .fcis'), num:FCD.list(false).find(c => c.id === %d).gh_num})" % (cid, cid), sel)
        pg.remove_listener('dialog', hear)
        # without the Claude key no «Foreslå tekst», without the GitHub key no form (GET ready/ai false)
        c2 = await pg.evaluate("(() => { const id = FCD.new({title:'Uten nøkler', kind:'ønske', fids:[]}); FB = null; render(); return id; })()")
        await pg.wait_for_selector('.fbcase[data-fc="%d"]' % c2, state='attached', timeout=5000)
        keys = await pg.evaluate("id => { const s = '.fbcase[data-fc=\"' + id + '\"]', r = []; r.push([!!document.querySelector(s + ' .fcis'), !!document.querySelector(s + ' [data-fcai]')]);"
                                 " GHAI = false; render(); r.push([!!document.querySelector(s + ' .fcis'), !!document.querySelector(s + ' [data-fcai]')]);"
                                 " GHREADY = false; render(); r.push([!!document.querySelector(s + ' .fcis'), !!document.querySelector(s + ' [data-fcghn]')]); GHREADY = GHAI = true; return r; }", c2)
        check(i0 == ['Garn fra land', DRT, i0[2]] and i0[2].startswith('Forslag fra rutinen') and ai[1] == 'Spillerne i saken «Garn fra land» ber om det samme (forslag i demoen).' and ai[2].startswith('Forslag fra Claude') and cleared == ''
              and keys == [[True, True], [True, False], [False, True]],
              'Forslaget til issuetekst: skjemaet åpner med rutinens forslag, «Foreslå tekst» spør før det bytter ut og fyller inn Claudes, merknaden går når adminen skriver; uten Claude-nøkkel ingen knapp, uten GitHub-nøkkel bare koblingen',
              {'i0': i0, 'ai': ai, 'cleared': cleared, 'keys': keys})
        check(i0[0] == 'Garn fra land' and said == ['Bytte ut sammendraget med et nytt forslag fra Claude?', 'sammendraget må være 10–3000 tegn'] and i1 == {'mark': True, 'done': 'Sak #%d: issue #%d er laget på GitHub og koblet til saken.' % (cid, 900 + cid), 'button': False, 'num': 900 + cid},
              'Issue fra saken: tittelen fylt inn, et for kort sammendrag avvist, så laget og koblet; en sak med issue har ingen knapp', {'i0': i0, 'said': said, 'i1': i1})
        # AT5 (09.12.2026, docs/planer/admin-tilbakemeldinger.md): the inbox. Cases and loose reports in one list by importance, the
        # agent's proposals first, 50 a page with the total; badges for type, area and importance; the search asks once, 300 ms after the
        # last key, keeps the field and its focus, and an answer older than the newest asked for is thrown away; «#3» finds report 3; the
        # filters; status and reply for several at once
        await pg.evaluate("INB.per = 50; INB.f = {q:'', kind:'', area:'', gh:'', jonas:false}; INB.live = ''; INB.pg = 0; FBF.status = 'new'; FB = null; render()")
        await pg.wait_for_selector('#inbN', timeout=5000)
        n0 = await pg.evaluate("""(() => { const d = INB.d, it = d.items, pr = it.map(i => i.prop), imp = it.filter(i => !i.prop).map(i => i.imp), row = it.find(i => i.t === 'fb' && (d.rows.find(r => r.id === i.id) || {}).area);
          const card = row && document.querySelector('.fbrow[data-id="' + row.id + '"] h3'), r = row && d.rows.find(x => x.id === row.id);
          return {total:d.total, n:it.length, propFirst:pr.join() === [...pr].sort((a, b) => b - a).join(), sorted:imp.every((v, k) => !k || imp[k - 1] >= v), pager:(document.querySelector('.inbpg') || {}).innerText || '',
            badges:card ? [...card.querySelectorAll('.fcmark')].map(e => e.textContent) : null, want:r ? [INB_KIND[r.kind], r.area, 'Viktighet ' + nf(row.imp, 1)] : null,
            caseBadge:!!document.querySelector('.inbcase .inbimp'), line:$('#inbN').textContent}; })()""")
        # the debounce: seven keys 40 ms apart give one question, 300 ms after the last
        s0 = await pg.evaluate("INB.seq"); await pg.click('#inbQ'); await pg.keyboard.type('Torsken', delay=40); await pg.wait_for_timeout(150)
        s1 = await pg.evaluate("INB.seq"); await pg.wait_for_function("INB.d && !INB.busy && INB.f.q === 'Torsken'", timeout=5000); await pg.wait_for_timeout(100)
        d1 = await pg.evaluate("""({asked:INB.seq, focus:document.activeElement && document.activeElement.id, val:$('#inbQ').value, n:INB.d.total,
          all:INB.d.items.every(i => i.t === 'case' ? true : /torsk/i.test((INB.d.rows.find(r => r.id === i.id) || {}).body || ''))})""")
        # an older answer arriving after a newer one: «Hakker» answers in 900 ms, «#3» at once; the late one is thrown away
        await pg.evaluate("(() => { INB.lag = a => a.q === 'Hakker' ? 900 : 0; })()")
        await pg.fill('#inbQ', 'Hakker'); await pg.wait_for_timeout(450); await pg.fill('#inbQ', '#3'); await pg.wait_for_timeout(450)
        o1 = await pg.evaluate("INB.d.items.map(i => i.t + i.id)"); await pg.wait_for_timeout(900)
        o2 = await pg.evaluate("[INB.d.items.map(i => i.t + i.id), $('#inbQ').value]")
        await pg.evaluate("INB.lag = null"); await pg.fill('#inbQ', ''); await pg.wait_for_function("INB.f.q === '' && INB.d && !INB.busy", timeout=5000)
        # the filters
        async def filt(sel, val):
            if sel == '#inbJ': await pg.check(sel)
            else: await pg.select_option(sel, val)
            await pg.wait_for_function("INB.d && !INB.busy", timeout=5000); await pg.wait_for_timeout(50)
            r = await pg.evaluate("""(() => { const cs = Object.fromEntries(FBC.map(c => [c.id, c])); return INB.d.items.map(i => i.t === 'case' ? ['case', cs[i.id].kind, cs[i.id].gh_num || null] : ['fb', inbNk(INB.d.rows.find(r => r.id === i.id)), (INB.d.rows.find(r => r.id === i.id) || {}).area]); })()""")
            if sel == '#inbJ': await pg.uncheck(sel)
            else: await pg.select_option(sel, '')
            await pg.wait_for_function("INB.d && !INB.busy", timeout=5000)
            return r
        fk = await filt('#inbKind', 'ønske'); fj = await filt('#inbJ', None); fa = await filt('#inbArea', 'fiske'); fg = await filt('#inbGh', 'none')
        # the pages
        p0 = await pg.evaluate("[INB.d.pg, INB.d.items[0].t + INB.d.items[0].id]"); await pg.click('[data-inbpg="1"]'); await pg.wait_for_function("INB.d && INB.d.pg === 1", timeout=5000)
        p1 = await pg.evaluate("[INB.d.pg, INB.d.items[0].t + INB.d.items[0].id, document.querySelector('.inbpg').innerText.includes('Side 2 av')]")
        await pg.click('[data-inbpg="0"]'); await pg.wait_for_function("INB.d && INB.d.pg === 0", timeout=5000)
        # status and reply for two at once
        two = await pg.evaluate("[...document.querySelectorAll('.fbrow')].slice(0, 2).map(e => +e.dataset.id)")
        for i in two: await pg.check('.fbrow[data-id="%d"] [data-fbpick]' % i)
        for w, h, nm in ((800, 1280, 'admin_innboks.png'), (1280, 800, 'admin_innboks_liggende.png')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("document.getElementById('inb').scrollIntoView(); scrollBy(0, -140)"); await pg.screenshot(path=nm)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        await pg.select_option('#fbPickSt', 'seen'); await pg.fill('#fbPickRe', 'Takk, vi ser på det.')
        asked = []; pg.once('dialog', lambda d: (asked.append(d.message), asyncio.ensure_future(d.accept()))); await pg.click('#fbPickSave')
        await pg.wait_for_function("!FBRUN && FBPICK.size === 0 && INB.d && !INB.busy", timeout=5000)
        b5 = await pg.evaluate("ids => ids.map(i => { const r = FBD.rows.find(x => x.id === i); return [r.status, r.reply]; })", two)
        # (the kontroll of AT5) an empty reply keeps the reply of a report the page has not loaded (in a case); a page past the end
        # gives the last page; «#3» finds report 3 under a filter that would hide it
        inc = await pg.evaluate("(() => { const R = fbDemo().rows, i = FCD.list(false).flatMap(c => c.fids).find(f => R.some(x => x.id === f)), r = R.find(x => x.id === i); r.reply = 'Svart før'; FBPICK.add(i); render(); return i; })()")
        await pg.select_option('#fbPickSt', 'planned'); await pg.fill('#fbPickRe', '')
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#fbPickSave')
        await pg.wait_for_function("!FBRUN && FBPICK.size === 0 && INB.d && !INB.busy", timeout=5000)
        kept = await pg.evaluate("i => { const r = fbDemo().rows.find(x => x.id === i); return [r.status, r.reply]; }", inc)
        await pg.evaluate("INB.pg = 99; inbLoad()"); await pg.wait_for_function("INB.d && !INB.busy && INB.seq > 0", timeout=5000); await pg.wait_for_timeout(100)
        past = await pg.evaluate("[INB.d.pg, Math.ceil(INB.d.total / INB.d.per) - 1, INB.d.items.length > 0]")
        await pg.evaluate("INB.pg = 0; INB.f = {...INB.f, kind:'ønske', q:'#3'}; inbLoad()"); await pg.wait_for_function("INB.d && !INB.busy && INB.f.q === '#3'", timeout=5000); await pg.wait_for_timeout(100)
        byid = await pg.evaluate("INB.d.items.map(i => i.t + i.id)")
        await pg.evaluate("INB.f = {q:'', kind:'', area:'', gh:'', jonas:false}; INB.live = ''; inbLoad()"); await pg.wait_for_function("INB.d && !INB.busy && INB.f.q === ''", timeout=5000)
        check(n0['total'] > 50 and n0['n'] == 50 and n0['propFirst'] and n0['sorted'] and 'Side 1 av' in n0['pager'] and n0['badges'] and all(x in n0['badges'] for x in n0['want']) and n0['caseBadge']
              and n0['line'].startswith('%d i innboksen' % n0['total']),
              'Innboksen: saker og løse rapporter i én liste, agentens forslag først og så etter viktighet, 50 per side med totalen, merker for type, område og viktighet', n0)
        check(s1 == s0 and d1['asked'] == s0 + 1 and d1['focus'] == 'inbQ' and d1['val'] == 'Torsken' and d1['n'] > 0 and d1['all']
              and o1 == ['fb3'] and o2 == [['fb3'], '#3'],
              'Søket venter 300 ms etter siste tast og spør én gang, feltet beholder teksten og markøren; et eldre svar som kommer etter et nyere, kastes; «#3» finner rapport 3',
              {'s0': s0, 's1': s1, 'd1': d1, 'o1': o1, 'o2': o2})
        check(fk and all(x[1] == 'ønske' for x in fk) and fj and all(x[1] in ('ønske', 'balanse') for x in fj) and fa and all(x[0] == 'fb' and x[2] == 'fiske' for x in fa)
              and fg and all(x[0] == 'fb' or x[2] is None for x in fg) and p0[0] == 0 and p1[0] == 1 and p1[1] != p0[1] and p1[2],
              'Filtrene for type, Til Jonas, område og GitHub gir bare det de sier, og «Neste» gir side 2', {'fk': len(fk), 'fj': len(fj), 'fa': len(fa), 'fg': len(fg), 'p0': p0, 'p1': p1})
        check(len(two) == 2 and b5 == [['seen', 'Takk, vi ser på det.']] * 2 and asked == ['Sett «Lest» på 2 tilbakemeldinger med samme svar?']
              and kept == ['planned', 'Svart før'] and past[0] == past[1] and past[0] > 0 and past[2] and byid == ['fb3'],
              'Status og svar for flere samtidig: to valgte får «Lest» og samme svar etter én bekreftelse, og valget tømmes; tomt svar beholder svaret til en rapport i en sak; en side etter slutten gir den siste; «#3» forbi filtrene',
              {'two': two, 'b5': b5, 'asked': asked, 'kept': kept, 'past': past, 'byid': byid})
        # the media card (steg 28): the home ports by county (Kartverket's, tools/regions/fylke.py) with the parts of the coast under,
        # and the pictures of the formats from docs/sponsor/ (tests/mediekortshot.py), put in by build.mjs
        await pg.click('nav button[data-t="mediekort"]'); await pg.wait_for_timeout(300)
        mk = await pg.evaluate("""(() => { const c = [...document.querySelectorAll('main .card')], h = c.find(e => /Hjemhavn etter fylke/.test(e.textContent)), im = [...document.querySelectorAll('main .mk-img img')];
          return {fy:h ? h.textContent.slice(0, 400) : null, txt:h ? h.textContent.slice(-260) : '', img:im.length, ok:im.filter(i => i.complete && i.naturalWidth > 600).length}; })()""")
        nimg = len(json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'sponsor', 'format.json')))) if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'sponsor', 'format.json')) else 0
        check(mk['fy'] is not None and all(f in mk['fy'] for f in ('Troms', 'Nordland', 'Finnmark', 'Møre og Romsdal', 'Vestland', 'Rogaland')) and 'Etter landsdel: Nord-Norge' in mk['txt'] and 'Kartverket' in mk['txt']
              and nimg == 5 and mk['img'] == nimg and mk['ok'] == nimg, 'Mediekort viser hjemhavnene per fylke med landsdelene under, og de fem bildene av formatene', mk)
        await pg.screenshot(path='admin_mediekort.png', full_page=True)
        # the funnel's upgrades (OPP4, 20261107160000_funnel_tier.sql): the share who bought a tier within day 7, of those who have had
        # seven days, and the column per week
        await pg.click('nav button[data-t="trakt"]'); await pg.wait_for_timeout(200)
        tr = await pg.evaluate("""(() => { const m = document.querySelector('main'), k = [...m.querySelectorAll('.kpi')].find(e => /Kjøpt trinn innen dag 7/.test(e.textContent));
          return {kpi:k ? k.innerText.replace(/\s+/g, ' ') : null, col:[...m.querySelectorAll('th')].some(e => e.textContent === 'Trinn ≤ dag 7')}; })()""")
        await pg.screenshot(path='admin_trakt.png', full_page=True)
        check(tr['kpi'] and re.search(r'\d+ %', tr['kpi']) and 'som har hatt sju dager' in tr['kpi'] and tr['col'], 'the funnel shows the share with a tier bought within day 7, and a column per week', tr)
        # steg 254 (Første uka F0, 20261210120000_apning2.sql): under «Åpningen» the second landing, the letter step by step (shown, envelope,
        # «Ta over» up and pressed, among the games with the marks) and the landings among games begun 36 hours ago or more, the third of the second
        fu = await pg.evaluate("""(() => { const c = [...document.querySelectorAll('main .card')], f = re => c.find(e => re.test((e.querySelector('h2,h3') || e).textContent));
          const rows = e => e ? [...e.querySelectorAll('tr')].slice(1).map(r => [...r.querySelectorAll('td')].map(d => d.textContent.replace(/\\s+/g, ' ').trim())) : null;
          const ap = f(/Åpningen for alle nye/), br = f(/Brevet, steg for steg/), o = f(/eldre enn 36 timer/);
          const ar = rows(ap) || [], l2 = ar.find(r => r[0] === 'Andre levering'), l3 = ar.find(r => r[0] === 'Tredje levering');
          return {l2:l2 ? l2[1] : null, l3of:l3 ? l3[4] : null, br:rows(br), o:rows(o)}; })()""")
        check(fu['l2'] == '360' and fu['l3of'] == '83 %' and fu['br'] and [r[1] for r in fu['br']] == ['900', '880', '520', '470', '430'] and fu['br'][2][2] == '59 %'
              and fu['o'] and [r[1] for r in fu['o']] == ['1 100', '170', '100', '88'] and fu['o'][2][2] == '59 %',
              'Åpningen har «Andre levering» (tredje av andre), brevet steg for steg og leveringene blant spill eldre enn 36 timer', fu)
        for nm, vp in (('liggende', {'width': 1280, 'height': 800}), ('staaende', {'width': 800, 'height': 1280})):
            await pg.set_viewport_size(vp); await pg.wait_for_timeout(300)
            await pg.evaluate("(() => { const c = [...document.querySelectorAll('main .card')].find(e => /Brevet, steg for steg/.test(e.textContent)); if (c) c.scrollIntoView(); })()")
            await pg.screenshot(path='admin_trakt_forsteuka_' + nm + '.png')
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        # the sponsors' report after IAB 2.0 (steg 66): the three buckets, the shares, the distribution, the median and mean viewable
        # time, and the CSV with the same columns; pictures in both formats
        await pg.click('nav button[data-t="sponsorer"]'); await pg.wait_for_timeout(300)
        sp = await pg.evaluate("""(() => { const m = document.querySelector('main'), th = [...m.querySelectorAll('.sptw th')].map(e => e.textContent), k = [...m.querySelectorAll('.kpi')].map(e => e.innerText.replace(/\\s+/g, ' '));
          let csv = null; const U = URL.createObjectURL; URL.createObjectURL = b => { b.text().then(t => { window.__csv = t; }); return 'blob:x'; };
          const a0 = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function(){}; document.getElementById('spCsv').click(); HTMLAnchorElement.prototype.click = a0; URL.createObjectURL = U;
          return {th, k, bars:m.querySelectorAll('.spbk').length, wide:document.documentElement.scrollWidth > innerWidth}; })()""")
        await pg.wait_for_timeout(200); csv = await pg.evaluate("window.__csv || ''")
        await pg.screenshot(path='admin_sponsorer_liggende.png', full_page=True)
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(300)
        sp2 = await pg.evaluate("({wide:document.documentElement.scrollWidth > innerWidth})")
        await pg.screenshot(path='admin_sponsorer_staaende.png', full_page=True)
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        need = ['Gjengitt', 'Synlige', 'Ikke synlige', 'Ubestemte', 'Fordelingen', 'Målt andel', 'Synlig andel', 'Gjensyn', 'Median synlig tid (s)', 'Snitt synlig tid (s)']
        head = csv.lstrip('\ufeff').split('\n')[0].split(';')
        check(all(n in sp['th'] for n in need) and sp['bars'] == 2 and any('Målt andel' in x for x in sp['k']) and any('Synlig andel' in x for x in sp['k'])
              and all(c in head for c in ('rendered', 'imp', 'nonview', 'undet', 'measured', 'viewable', 're', 'med', 'mean')) and not sp['wide'] and not sp2['wide'],
              'Sponsorer-fanen viser de tre bøttene, målt og synlig andel, fordelingen og median og snitt synlig tid, og CSV-en har kolonnene (IAB 3.2.10.2)', {'th': sp['th'], 'csv': head, 'wide': [sp['wide'], sp2['wide']]})
        # the marks (HS5, 20261110160000_cheat_flags.sql): the tab with the public id, what, how much over and when; a boat's name with
        # markup is shown as text; «La stå» and «Fjern merket» change the row, the switch turns; and the economy's numbers say whose they are
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.click('nav button[data-t="juks"]'); await pg.wait_for_selector('.jkrow', timeout=5000)
        jk = lambda: pg.evaluate("""(() => { const m = document.querySelector('main'), rows = [...m.querySelectorAll('.jkrow')].map(r => r.innerText.replace(/\\s+/g, ' '));
          return {rows, th:[...m.querySelectorAll('th')].map(e => e.textContent), tag:!!m.querySelector('.jkrow i'), keep:m.querySelectorAll('[data-jkkeep]').length, clr:m.querySelectorAll('[data-jkclr]').length,
                  sw:document.getElementById('jkSw').textContent, kpi:[...m.querySelectorAll('.kpi')].map(e => e.innerText.replace(/\\s+/g, ' ')), wide:document.documentElement.scrollWidth > innerWidth}; })()""")
        j0 = await jk(); await pg.screenshot(path='admin_juks_liggende.png', full_page=True)
        bokc = await pg.evaluate("document.querySelector('main').innerText")
        check(all(x in bokc for x in ('Regnskapet i lagringene', 'Slå på: sett tilbake av seg selv', 'Bryteren er av', 'venter')), 'Juks: kortet for regnskapet i lagringene viser bryteren (av) og hvor mange lagringer som er lest', bokc[:0])
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200); j0s = await jk(); await pg.screenshot(path='admin_juks_staaende.png', full_page=True)
        await pg.click('[data-jkkeep]'); await pg.wait_for_timeout(150); j1 = await jk()
        await pg.click('[data-jkclr]'); await pg.wait_for_timeout(150); j2 = await jk()
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await pg.click('#jkSw'); await pg.wait_for_timeout(200); j3 = await jk()
        await pg.screenshot(path='admin_juks_paa.png', full_page=True)
        await pg.click('nav button[data-t="okonomi"]'); await pg.wait_for_timeout(200); ok_ = await pg.evaluate("document.querySelector('main').innerText")
        await pg.set_viewport_size({'width': 1100, 'height': 900})
        check(len(j0['rows']) == 3 and all(h in j0['th'] for h in ('Konto', 'Hva', 'Over', 'Sist')) and 'a1b2c3d4e5' in j0['rows'][0] and '1 085 000 kr' in j0['rows'][0].replace(' ', ' ') and 'Kronene' in j0['rows'][0]
              and not j0['tag'] and '<i>Storfangst</i>' in j0['rows'][1] and j0['keep'] == 1 and j0['clr'] == 2 and 'Slå på' in j0['sw'] and not j0['wide'] and not j0s['wide'],
              'the Juks tab lists the marks by the public id with what, how much over and when, a name with markup is text, and it fits both formats', {'rows': j0['rows'], 'keep': j0['keep'], 'clr': j0['clr'], 'wide': [j0['wide'], j0s['wide']]})
        check(j1['keep'] == 0 and 'Står, sett' in j1['rows'][0] and j1['clr'] == 2 and j2['clr'] == 1 and 'Fjernet' in j2['rows'][0] and 'Slå av' in j3['sw'] and any('På' in k for k in j3['kpi']),
              '«La stå» marks the row as seen, «Fjern merket» takes the mark away, and the switch turns after a question', {'keep': j1['keep'], 'clr': [j1['clr'], j2['clr']], 'sw': j3['sw'], 'kpi': j3['kpi']})
        check('Meldt av spillet' in ok_ and ok_.count('meldt av spillet') >= 2, "the economy's numbers are marked as reported by the game")
        # Kvotemarkedet (KM5): the sales a week against the takst, players against the register per group, the first bid, the events
        await pg.click('nav button[data-t="okonomi"]'); await pg.wait_for_timeout(400); km = await pg.evaluate("document.querySelector('main').innerText")
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(150); await pg.screenshot(path='admin_kvotemarkedet.png', full_page=True)
        kmw = await pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        check(all(h in km for h in ('Kvotemarkedet: salg per uke', 'Median mot taksten', 'Kjøpt fra spillere mot registeret', 'Andel fra spillere', 'Tid til første bud', 'Målingen', 'Kjøpt fra registeret'))
              and '96,2 %' in km and '10–10,9 m' in km and 'user_' not in km and kmw,
              'Økonomi i spillet has Kvotemarkedet: sales a week with the median against the takst, players against the register per group, the hours to the first bid and the events, never who', km[km.find('Kvotemarkedet'):][:300])
        # Korrigering (28.11.2026): «Legg inn» opens only with the e-mail WorkOS shows for the id, the same as the player wrote from, and
        # the box ticked; two different e-mails say so and keep it shut
        await pg.click('nav button[data-t="korr"]'); await pg.fill('#krWho', 'a1b2c3d4e5'); await pg.click('#krFind'); await pg.wait_for_timeout(300)
        kr = await pg.evaluate("""(() => { const b = () => document.getElementById('krAdd').disabled, g = () => document.getElementById('krGate').textContent, set = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')); };
          const r = {start:b()}; set('krMail', 'a@b.no'); set('krFromMail', 'c@b.no'); document.getElementById('krSeen').checked = true; document.getElementById('krSeen').dispatchEvent(new Event('change'));
          r.differ = b(); r.msg = g(); set('krFromMail', 'A@b.no '); r.same = b(); document.getElementById('krSeen').checked = false; document.getElementById('krSeen').dispatchEvent(new Event('change')); r.unticked = b(); return r; })()""")
        check(kr['start'] and kr['differ'] and 'ikke like' in kr['msg'] and not kr['same'] and kr['unticked'],
              'Korrigering: «Legg inn» stays shut until the WorkOS e-mail equals the one the player wrote from and the box is ticked', kr)
        # steg 197: the account's kept saves, each with «Sett tilbake», shut behind the same account check
        await pg.click('#krSList'); await pg.wait_for_timeout(300)
        ks = await pg.evaluate("""(() => { const bs = () => [...document.querySelectorAll('.krsave')], set = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')); };
          const r = {rows:bs().length, text:document.body.innerText.includes('enhetens spill') && document.body.innerText.includes('ikke valgt'), start:bs().every(b => b.disabled)};
          set('krSMail', 'a@b.no'); set('krSFromMail', 'a@b.no'); r.unticked = bs().every(b => b.disabled);
          document.getElementById('krSSeen').checked = true; document.getElementById('krSSeen').dispatchEvent(new Event('change')); r.open = bs().every(b => !b.disabled); return r; })()""")
        check(ks['rows'] == 3 and ks['text'] and ks['start'] and ks['unticked'] and ks['open'],
              'Korrigering: Lagringer lists the kept saves with their kind, and «Sett tilbake» opens only after the account check', ks)
        # (/kontroll before the release, 08.12.2026, Magnus' choice: label, not block) a device's game came from the device and was never
        # checked by the server, and a restore of it skips the check of the kroner: the row says so, the others do not
        sd = await pg.evaluate("[...document.querySelectorAll('.krsave')].map(b => [b.dataset.krsave.split(':')[0], b.closest('tr').innerText.includes('ikke sjekket')])")
        check(sd and all(lab == (src == 'side') for src, lab in sd) and any(src == 'side' for src, _ in sd),
              'Korrigering: Lagringer marks a device\'s game «fra enheten, ikke sjekket», and only that one', sd)
        # with keys: the sign-in comes first, nothing is fetched before it
        await pg.add_init_script("")
        raw = await (await pg.request.get(BASE + 'admin/')).text()
        # the page's own CSP (build.mjs, Ø6 funn 15): only its script by its hash, only Supabase; the copy below changes the script, so
        # it goes without it
        csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', raw)
        check(csp and "script-src 'sha256-" in csp.group(1) and "default-src 'none'" in csp.group(1) and 'unsafe-inline' not in csp.group(1).split('style-src')[0] and not errs,
              'the admin page has a strict CSP (its own script by hash, nothing else runs) and draws under it', csp.group(1)[:120] if csp else None)
        html = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '', raw).replace('const CFG = ', 'const CFG = {supabaseUrl:"https://sb.test", supabaseAnon:"anon"} || ')
        pg2 = await br.new_page(); reqs = []
        pg2.on('request', lambda r: reqs.append(r.url) if 'sb.test' in r.url else None)
        await pg2.route(BASE + 'admin/x', lambda route: route.fulfill(status=200, content_type='text/html', body=html))
        await pg2.goto(BASE + 'admin/x'); await pg2.wait_for_selector('#login #go', timeout=10000)
        check(not reqs, 'with keys the dashboard asks for the sign-in before it fetches anything', reqs)
        # the sign-in kept for 14 days (17.11.2026): a session from the second factor in localStorage outlives the tab; an access token about
        # to run out is renewed with the refresh token before the first call (the 14 days run from the code, t0 is kept); a 401 renews once
        # and calls again; after 14 days it asks for the sign-in without fetching anything
        async def keyed(sess, deny=None, slow=0):
            pg3 = await br.new_page(); seen = []; left = [slow]
            async def sb(route):
                rq = route.request; u = rq.url; auth = rq.headers.get('authorization', ''); seen.append((u.split('sb.test')[1].split('?')[0], auth[-2:], (rq.post_data or '')[:60]))
                if 'grant_type=refresh_token' in u:
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'A2', 'refresh_token': 'R2', 'expires_in': 3600}))
                if '/rest/v1/rpc/' in u:
                    if deny and auth.endswith(deny): return await route.fulfill(status=401, content_type='application/json', body='{"message":"JWT expired"}')
                    fn = u.split('/rpc/')[1]
                    if fn == 'admin_dashboard' and left[0] > 0:   # the database's stop after 8 s, as PostgREST sends it
                        left[0] -= 1; return await route.fulfill(status=500, content_type='application/json', body='{"code":"57014","details":null,"hint":null,"message":"canceling statement due to statement timeout"}')
                    body = {'admin_dashboard': {'generated': '2026-11-17T02:00:00Z', 'overview': {'players': 5}, 'daily': []}, 'admin_trend': {'rows': [], 'base': {'players': 0, 'reg': 0}}, 'admin_funnel': {'weeks': []}}.get(fn, {})
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps(body))
                await route.fulfill(status=404, body='{}')
            await pg3.route('https://sb.test/**', sb)
            await pg3.route(BASE + 'admin/x', lambda route: route.fulfill(status=200, content_type='text/html', body=html))
            await pg3.add_init_script('localStorage.setItem("dsbAdmin", %s)' % json.dumps(json.dumps(sess)))
            await pg3.goto(BASE + 'admin/x'); await pg3.wait_for_selector('#login, header .ht, #reLogin', timeout=10000); await pg3.wait_for_timeout(400)
            r = await pg3.evaluate("({login:!!document.getElementById('login'), ses:JSON.parse(localStorage.getItem('dsbAdmin') || 'null'), drawn:!!document.querySelector('header .ht'), again:!!document.getElementById('again'), text:document.getElementById('app').innerText.slice(0, 160)})")
            if r['again']:   # «Prøv igjen» asks once more and draws the dashboard
                await pg3.click('#again'); await pg3.wait_for_selector('header .ht', timeout=10000); r['drawnAfter'] = True
            await pg3.close(); return r, seen
        # the first sign-in enrols the second factor under the site's own address (09.12.2026: without issuer Supabase used its Site URL,
        # localhost:3000, and 1Password saved the code under localhost)
        pg4 = await br.new_page(); enrol = []
        async def sb4(route):
            rq = route.request; u = rq.url.split('sb.test')[1].split('?')[0]
            if u == '/auth/v1/token': return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'A1', 'refresh_token': 'R1', 'expires_in': 3600}))
            if u == '/auth/v1/user': return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'factors': []}))
            if u == '/auth/v1/factors':
                enrol.append(json.loads(rq.post_data or '{}'))
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'id': 'f1', 'totp': {'qr_code': 'data:image/png;base64,iVBORw0KGgo=', 'secret': 'S', 'uri': 'otpauth://totp/x'}}))
            await route.fulfill(status=404, body='{}')
        await pg4.route('https://sb.test/**', sb4); await pg4.route(BASE + 'admin/x', lambda route: route.fulfill(status=200, content_type='text/html', body=html))
        await pg4.goto(BASE + 'admin/x'); await pg4.wait_for_selector('#login #go', timeout=10000)
        await pg4.fill('#em', 'a@b.no'); await pg4.fill('#pw', 'x'); await pg4.click('#go'); await pg4.wait_for_selector('#code', timeout=10000); await pg4.close()
        check(len(enrol) == 1 and enrol[0].get('issuer') == '127.0.0.1' and enrol[0].get('factor_type') == 'totp',
              'totrinnskoden meldes inn under sidens egen adresse (issuer), ikke Supabase-prosjektets Site URL', enrol)
        import time as _t
        now = int(_t.time())
        k1, s1 = await keyed({'access_token': 'A1', 'refresh_token': 'R1', 'expires_at': now + 60, 't0': (now - 13 * 86400) * 1000})
        k2, s2 = await keyed({'access_token': 'A1', 'refresh_token': 'R1', 'expires_at': now + 3000, 't0': (now - 86400) * 1000}, deny='A1')
        k3, s3 = await keyed({'access_token': 'A1', 'refresh_token': 'R1', 'expires_at': now + 3000, 't0': (now - 15 * 86400) * 1000})
        rpc1 = [x for x in s1 if '/rpc/' in x[0]]
        # the database's timeout (57014, 01.12.2026): asked once more by itself, and after a second stop a message in words with «Prøv igjen»
        # first, never the raw JSON
        k4, s4 = await keyed({'access_token': 'A1', 'refresh_token': 'R1', 'expires_at': now + 3000, 't0': (now - 86400) * 1000}, slow=1)
        k5, s5 = await keyed({'access_token': 'A1', 'refresh_token': 'R1', 'expires_at': now + 3000, 't0': (now - 86400) * 1000}, slow=2)
        n4 = sum(1 for x in s4 if x[0].endswith('/admin_dashboard'))
        check(k4['drawn'] and n4 == 2 and not k5['drawn'] and k5['again'] and 'for lang tid' in k5['text'] and '57014' not in k5['text'] and k5.get('drawnAfter'),
              'a database timeout on the dashboard: asked again by itself once, then «Databasen brukte for lang tid» with «Prøv igjen», which draws it', {'n4': n4, 'k5': k5['text'][:90], 'again': k5['again']})
        check(not k1['login'] and s1 and 'refresh_token' in s1[0][2] and rpc1 and all(x[1] == 'A2' for x in rpc1) and k1['ses'] and k1['ses']['refresh_token'] == 'R2' and k1['ses']['t0'] == (now - 13 * 86400) * 1000
              and not k2['login'] and any(x[1] == 'A1' for x in s2) and any('refresh_token' in x[2] for x in s2) and k2['ses']['refresh_token'] == 'R2'
              and k3['login'] and not s3 and k3['ses'] is None,
              'the sign-in lasts 14 days: kept past the tab, the token renewed before it runs out and after a 401, and asked for again after 14 days', {'k3': k3, 's3': s3, 'k1': k1['login'], 'k2': k2['login']})
        # ?demo only on this machine (09.12.2026): the same page under a name that is not localhost asks for the sign-in
        port = BASE.rsplit(':', 1)[1].strip('/')
        brh = await p.chromium.launch(args=['--host-resolver-rules=MAP admin.detstorebla.test 127.0.0.1'])
        ph = await brh.new_page(); await ph.goto('http://admin.detstorebla.test:%s/admin/?demo' % port); await ph.wait_for_selector('#login, nav button', timeout=10000)
        dh = await ph.evaluate("({login:!!document.getElementById('login'), demo:!!document.querySelector('.demo'), tabs:document.querySelectorAll('nav button').length})"); await brh.close()
        lh = await pg.evaluate("['localhost', '127.0.0.1', '[::1]', '192.168.1.20', '10.0.0.5', '172.20.1.1', 'detstorebla.no', 'test.detstorebla.no', 'localhost.evil.com', '192.168.1.20.evil.com', '172.32.0.1', '8.8.8.8'].map(h => LOCAL_HOST.test(h))")
        check(dh == {'login': True, 'demo': False, 'tabs': 0} and lh == [True] * 6 + [False] * 6, '?demo på en annen adresse enn localhost eller det lokale nettet gir innloggingen, ikke demoen', dh | {'lokal': lh})
        # issue #1009 (24.12.2026): the tab and its picks stand in the address (js/98-ruter.js): a reload stands where it was, with the
        # period and the picks in Trakt, Tilbakemeldinger and Discord; back and forward go between tabs, not through every pick; a link
        # opens the same view; what the page does not know falls back to the default; the inbox's search never goes in the address
        pr = await br.new_page(viewport={'width': 1100, 'height': 900}); perr = []
        pr.on('pageerror', lambda e: perr.append(str(e)))
        await pr.goto(BASE + 'admin/?demo'); await pr.wait_for_selector('nav button', timeout=20000)
        h0 = await pr.evaluate("location.hash")
        await pr.click('nav button[data-t="trakt"]'); await pr.wait_for_selector('#fnSite', timeout=5000)
        await pr.select_option('#fnSite', 'no'); await pr.wait_for_timeout(300); await pr.select_option('#days', '7'); await pr.wait_for_selector('#fnSite', timeout=5000)
        h1 = await pr.evaluate("location.hash")
        await pr.reload(); await pr.wait_for_selector('#fnSite', timeout=20000); await pr.wait_for_timeout(300)
        r1 = await pr.evaluate("({tab:TAB, days:DAYS, site:FN_F.site, sel:document.querySelector('#fnSite').value, dsel:document.querySelector('#days').value})")
        await pr.click('nav button[data-t="discord"]'); await pr.wait_for_selector('#dcF', timeout=5000); await pr.select_option('#dcF', 'ønske'); await pr.wait_for_timeout(300)
        h2 = await pr.evaluate("location.hash")
        await pr.click('nav button[data-t="tilbake"]'); await pr.wait_for_selector('#fbS', timeout=5000); await pr.select_option('#fbS', ''); await pr.wait_for_selector('#fbS', timeout=5000)
        await pr.fill('#inbQ', 'garn'); await pr.wait_for_timeout(900)
        h3 = await pr.evaluate("location.hash")
        await pr.reload(); await pr.wait_for_selector('#fbS', timeout=20000); await pr.wait_for_timeout(300)
        r3 = await pr.evaluate("({tab:TAB, days:DAYS, status:FBF.status, sel:document.querySelector('#fbS').value, q:INB.f.q})")
        await pr.go_back(); await pr.wait_for_selector('#dcF', timeout=5000); await pr.wait_for_timeout(300)
        b1 = await pr.evaluate("({tab:TAB, vis:DCF, sel:document.querySelector('#dcF').value})")
        await pr.go_back(); await pr.wait_for_selector('#fnSite', timeout=5000); await pr.wait_for_timeout(300)
        b2 = await pr.evaluate("({tab:TAB, site:FN_F.site, days:DAYS})")
        await pr.go_forward(); await pr.wait_for_selector('#dcF', timeout=5000)
        f1 = await pr.evaluate("TAB")
        # a link pasted in a new tab; then an address with what the page does not know, and one that is no tab
        pl = await br.new_page(viewport={'width': 1100, 'height': 900}); pl.on('pageerror', lambda e: perr.append(str(e)))
        await pl.goto(BASE + 'admin/?demo#discord?dager=90&vis=balanse'); await pl.wait_for_selector('#dcF', timeout=20000)
        l1 = await pl.evaluate("({tab:TAB, days:DAYS, vis:DCF, n:history.length})")
        await pl.evaluate("location.hash = '#trakt?dager=13&adresse=%3Cb%3E&sprak=en'"); await pl.wait_for_selector('#fnSite', timeout=5000); await pl.wait_for_timeout(300)
        l2 = await pl.evaluate("({tab:TAB, days:DAYS, site:FN_F.site, lang:FN_F.lang, hash:location.hash})")
        await pl.evaluate("location.hash = '#finnesikke'"); await pl.wait_for_timeout(300)
        l3 = await pl.evaluate("TAB")
        # back and forward between two periods before the first answer came: a slow 7-day answer must not overwrite the 90 days that
        # the address and the picker show (Codex on #1012)
        await pl.evaluate("LOAD_LAG = d => d === 7 ? 1500 : 0; location.hash = '#status?dager=7'"); await pl.wait_for_timeout(150)
        await pl.evaluate("location.hash = '#status?dager=90'"); await pl.wait_for_timeout(2500)
        race = await pl.evaluate("({days:DAYS, data:DATA && DATA.days, sel:(document.querySelector('#days') || {}).value})")
        # the same for Tilbakemeldinger: a slow answer for «Båter og utstyr» after «Knapper og skjerm» is chosen must not fill the list
        # (the batches act on it)
        await pl.evaluate("FB_LAG = a => a.topic_f === 'boat' ? 1500 : 0; location.hash = '#tilbake?status=alle&emne=boat'"); await pl.wait_for_timeout(300)
        await pl.evaluate("location.hash = '#tilbake?status=alle&emne=ui'"); await pl.wait_for_timeout(2500)
        race2 = await pl.evaluate("({topic:FBF.topic, rows:FB && FB.rows ? FB.rows.length : -1, other:FB && FB.rows ? FB.rows.filter(r => r.topic !== 'ui').length : -1, boat:fbDemo().rows.filter(r => r.topic === 'boat').length})")
        await pl.close(); await pr.close()
        check(h0 == '#status' and h1 == '#trakt?dager=7&adresse=no' and r1 == {'tab': 'trakt', 'days': 7, 'site': 'no', 'sel': 'no', 'dsel': '7'}
              and h2 == '#discord?dager=7&vis=%C3%B8nske' and h3 == '#tilbake?dager=7&status=alle' and r3 == {'tab': 'tilbake', 'days': 7, 'status': '', 'sel': '', 'q': ''}
              and b1 == {'tab': 'discord', 'vis': 'ønske', 'sel': 'ønske'} and b2 == {'tab': 'trakt', 'site': 'no', 'days': 7} and f1 == 'discord'
              and l1['tab'] == 'discord' and l1['days'] == 90 and l1['vis'] == 'balanse'
              and l2 == {'tab': 'trakt', 'days': 30, 'site': '', 'lang': 'en', 'hash': '#trakt?sprak=en'} and l3 == 'trakt' and race == {'days': 90, 'data': 90, 'sel': '90'} and race2['topic'] == 'ui' and race2['rows'] > 0 and race2['other'] == 0 and race2['boat'] > 0 and not perr,
              'Adressen: fanen og valgene står i adressen og står seg etter en ny lasting (Trakt, Tilbakemeldinger, Discord, perioden); tilbake og fram går mellom fanene; en lenke åpner samme visning; ukjente verdier blir standard; søket kommer ikke i adressen; et tregt svar for en periode som ikke lenger er valgt, forkastes',
              {'h': [h0, h1, h2, h3], 'r1': r1, 'r3': r3, 'b': [b1, b2, f1], 'l': [l1, l2, l3], 'race': race, 'race2': race2, 'err': perr[:2]})
        # issue #1006 (24.12.2026): «Spillere i alt» (every guest id and account) is not people. With admin_players (the migration
        # 20261224140000_spillere.sql) Nøkkeltall shows «Spillere» (an account, or «Ta over» pressed: not a bot) and «Åpnet siden», with
        # the table «Hvem er spillere», and the accounts on Nøkkeltall, Mediekort and Status come from it; without the migration the
        # accounts come from admin_trend as before (#1013) and Nøkkeltall asks for the migration; the refresh every minute fetches
        # again, also after a failed answer (Codex on #1013); all also when opened straight from the address without Status first;
        # the gap between new players and accounts is no longer called the guests; and the old label is gone
        kt = {}
        for t in ('oversikt', 'mediekort', 'status'):
            pk = await br.new_page(viewport={'width': 1100, 'height': 900}); kerr = []; pk.on('pageerror', lambda e: kerr.append(str(e)))
            await pk.goto(BASE + 'admin/?demo#' + t); await pk.wait_for_selector('nav button', timeout=20000); await pk.wait_for_timeout(900)
            kt[t] = await pk.evaluate("""(() => { const D = splDemo().all, m = document.querySelector('main').textContent;
              return {spl:kontoer() === D.accounts && m.includes(nf(D.accounts, 0)), players:m.includes(nf(D.players, 0)), rows:m.includes(nf(D.rows, 0)),
                spLabel:/Spillere|spillere \(konto eller «Ta over»\)/.test(m), card:/Hvem er spillere/.test(m), open:/Åpnet siden|åpnet siden \(med roboter\)/.test(m),
                old:/Spillere i alt|spillere i alt|Gapet mellom dem er gjestene/.test(m)}; })()""")
            # without the migration: the accounts from admin_trend, and Nøkkeltall says what is missing
            await pk.evaluate("SPL = {err:'PGRST202', missing:true}; SPLD = DAYS; render()"); await pk.wait_for_timeout(900)
            kt[t]['fb'] = await pk.evaluate("""(() => { const want = TR && TR.base ? (+TR.base.reg || 0) + TR.rows.reduce((a, r) => a + (+r.reg || 0), 0) : null, m = document.querySelector('main').textContent;
              return {ok:want != null && kontoer() === want && m.includes(nf(want, 0)) && /Kontoer|kontoer/.test(m), note:/kjør migreringen/.test(m), noSp:!/Lagret et spill/.test(m)}; })()""")
            if t != 'status':   # a failed answer from both, then the refresh: the accounts again, from admin_players
                await pk.evaluate("window.__s = SPL; SPL = {err:'midlertidig'}; SPLD = DAYS; TR = {err:'midlertidig'}; TRD = DAYS; render()"); await pk.wait_for_timeout(200)
                dash = await pk.evaluate("kontoer() === null")
                await pk.evaluate("oppfrisk()"); await pk.wait_for_timeout(900)
                kt[t]['again'] = dash and await pk.evaluate("kontoer() === splDemo().all.accounts && SPL !== window.__s && !SPL.err && document.querySelector('main').textContent.includes(nf(kontoer(), 0))")
            kt[t]['err'] = kerr[:1]; await pk.close()
        O, M, S = kt['oversikt'], kt['mediekort'], kt['status']
        check(all(v['spl'] and v['fb']['ok'] and not v['old'] and not v['err'] and v.get('again', True) for v in kt.values())
              and O['players'] and O['rows'] and O['spLabel'] and O['card'] and O['open'] and O['fb']['note'] and O['fb']['noSp']
              and S['players'] and S['spLabel'] and S['open'],
              'Spillerne: Nøkkeltall viser «Spillere» (konto eller «Ta over») og «Åpnet siden» med tabellen, Status viser spillerne, og kontoene kommer fra admin_players; uten migreringen fra admin_trend som før, og Nøkkeltall sier hva som mangler; oppfriskingen henter igjen etter en feil; «Spillere i alt» og «gapet er gjestene» er borte', kt)
        # issue #1010 (25.12.2026): Penger has the revenue a day as bars, the running total, the paying players and kroner per paying
        # player a day, each with the period before, from the same admin_trend rows as Status (trPer): the same sum on both tabs with
        # «Bare hele dager» on and off, and no new request between the tabs; Status's new players, registrations and totals carry
        # their own period before (dashed), and Spilletid per dag its grey line; a day without buyers is empty, not 0
        pm = await br.new_page(viewport={'width': 1100, 'height': 900}); merr = []; pm.on('pageerror', lambda e: merr.append(str(e)))
        await pm.goto(BASE + 'admin/?demo#status'); await pm.wait_for_selector('nav button', timeout=20000); await pm.wait_for_timeout(900)
        big = """(t => { const h = [...document.querySelectorAll('.chh')].find(x => x.querySelector('h3').textContent === t); return h ? (h.querySelector('.big') || {}).textContent || '' : null; })"""
        ms = {}
        for hele in (True, False):
            await pm.evaluate("HELE = %s; render()" % ('true' if hele else 'false')); await pm.wait_for_timeout(300)
            stv = await pm.evaluate("""(() => { const c = [...document.querySelectorAll('.card')], f = t => c.find(x => (x.querySelector('h3') || {}).textContent === t);
              return {tr:(window.__tr1 = window.__tr1 || TR) === TR, cum:(%s)('Inntekt, samlet gjennom perioden'), nr:f('Nye spillere og registreringer per dag').querySelectorAll('path.gs').length,
                tot:f('Spillere og kontoer totalt').querySelectorAll('path.gs').length}; })()""" % big)
            await pm.click('nav button[data-t="penger"]'); await pm.wait_for_timeout(400)
            pgv = await pm.evaluate("""(() => { const T = trPer(), m = document.querySelector('main'), rs = sum(T.rows, 'rev');
              return {tr:window.__tr1 === TR, cum:(%s)('Inntekt, samlet gjennom perioden'), day:((%s)('Inntekt per dag') || '').startsWith(cmp(rs) + ' kr'),
                titles:['Inntekt per dag', 'Inntekt, samlet gjennom perioden', 'Betalende per dag', 'Inntekt per betalende per dag'].every(t => m.textContent.includes(t)),
                bars:m.querySelectorAll('.charts rect.br').length > 0, ghosts:m.querySelectorAll('.charts path.gh').length === 4,
                empty:T.rows.some(r => !(+r.payers > 0)) && trPerDay(T.col('rev'), T.col('payers')).every((v, i) => (+T.rows[i].payers > 0) === (v != null)),
                rows:T.rows.length === T.n && T.prev.length === T.n}; })()""" % (big, big))
            box = await (await pm.query_selector('.charts .ch svg')).bounding_box(); await pm.mouse.move(box['x'] + box['width'] * 0.5, box['y'] + box['height'] * 0.5); await pm.wait_for_timeout(150)
            pgv['tip'] = await pm.evaluate("/Perioden før/.test(document.querySelector('.charts .ch .tip').textContent)")
            await pm.click('nav button[data-t="tid"]'); await pm.wait_for_timeout(300)
            # the averages under it from the same days as the line (Codex on #1037: they came from the dashboard's days, one day short)
            pgv['tid'] = await pm.evaluate("""(() => { const c = [...document.querySelectorAll('.card')].find(x => (x.querySelector('h3') || {}).textContent === 'Spilletid per dag'), T = trPer();
              const want = 'Snitt ' + nf(sum(T.rows, 'sessions') / T.n, 0) + ' økter og ' + nf(sum(T.rows, 'active') / T.n, 0) + ' spillere per dag';
              return !!c && c.querySelectorAll('path.gh').length === 1 && window.__tr1 === TR && c.textContent.includes(want); })()""")
            await pm.click('nav button[data-t="status"]'); await pm.wait_for_timeout(300)
            ms[hele] = {'status': stv, 'penger': pgv}
        await pm.close()
        check(all(v['status']['tr'] and v['penger']['tr'] and v['status']['cum'] and v['status']['cum'] == v['penger']['cum'] and v['status']['nr'] == 2 and v['status']['tot'] == 2
                  and all(v['penger'][k] for k in ('day', 'titles', 'bars', 'ghosts', 'empty', 'rows', 'tip', 'tid')) for v in ms.values()) and not merr,
              'Penger: inntekt per dag (søyler), samlet, betalende og per betalende, hver med perioden før, med samme sum som Status med og uten «Bare hele dager» og uten ny forespørsel; Status har perioden før stiplet for nye, registreringer og totalene, og Spilletid per dag den grå linja; dager uten kjøp står tomme', dict(ms, err=merr[:1]))
        # issue #1010 B (25.12.2026): «Hvem inntekten kommer fra» on Penger (admin_payer_spread): the payers, the mean against the median,
        # the share from the largest, top 5 and top 10 %, the kroner steps and the largest payers, each against the period before; asked
        # for with the same days and switch as the charts (at least a week, «Bare hele dager»), again when they change and with the
        # refresh after an error; without the migration it says which to run
        pw = await br.new_page(viewport={'width': 1100, 'height': 900}); werr = []; pw.on('pageerror', lambda e: werr.append(str(e)))
        await pw.goto(BASE + 'admin/?demo#penger'); await pw.wait_for_selector('.charts', timeout=20000); await pw.wait_for_timeout(700)
        card_js = """(() => { const c = [...document.querySelectorAll('.card')].find(x => (x.querySelector('h3') || {}).textContent === 'Hvem inntekten kommer fra'); return c ? c.textContent : ''; })()"""
        wh = await pw.evaluate("""(() => { const c = %s, C = WH.cur, P = WH.prev;
          return {key:WHK === '30|1' && WH.days === 30 && WH.whole === true, kpis:['Betalende', 'Snitt per betalende', 'Fra den største', 'Fra topp 5', 'Fra topp 10 %%'].every(t => c.includes(t)),
            share:c.includes(pct(C.top1 / C.revenue)) && c.includes('før: ' + pct(P.top1 / P.revenue)) && c.includes('median ' + nf(C.median, 0) + ' kr'),
            steps:WH_STEP.every(t => c.includes(t)), top:c.includes('De største betalende') && c.includes('slettet') && c.includes(WH.top[0].player)}; })()""" % card_js)
        await pw.click('#hele'); await pw.wait_for_timeout(400)
        wh['hele'] = await pw.evaluate("WHK === '30|0' && WH.whole === false")
        await pw.select_option('#days', '1'); await pw.wait_for_selector('nav button'); await pw.wait_for_timeout(500)
        wh['week'] = await pw.evaluate("WHK === '7|0' && WH.days === 7 && %s.includes('De siste 7 dager')" % card_js)
        await pw.evaluate("WH = {err:'PGRST202', missing:true}; WHK = whKey(); render()"); await pw.wait_for_timeout(200)
        wh['missing'] = await pw.evaluate("%s.includes('20261225120000_hvaler.sql')" % card_js)
        await pw.evaluate("window.__wh = WH = {err:'midlertidig'}; WHK = whKey(); render()"); await pw.wait_for_timeout(200)
        await pw.evaluate("oppfrisk()"); await pw.wait_for_timeout(900)
        wh['again'] = await pw.evaluate("WH !== window.__wh && !WH.err && %s.includes('Fra topp 5')" % card_js)
        await pw.close()
        check(all(wh.values()) and not werr,
              'Hvalene: Penger viser betalende, snitt mot median, andelen fra den største, topp 5 og topp 10 %, kronetrinnene og de største betalende mot perioden før; samme dager og «Bare hele dager» som grafene, hentet igjen når de endres og ved oppfriskingen etter en feil; uten migreringen står det hvilken som mangler', dict(wh, err=werr[:1]))
        print('errors:', errs[:3]); await br.close()


asyncio.run(main())
