"""The phone's Fiskeguide app (08.10.2026, ui/06f-fishguide.js): the month view (the species best first, the months as chips, the rules'
closed months and the skrei marked), the year view (all species and months, the closed ones striped), the species card (when, where, how,
price, rules), the sea's own places (little Greenland halibut south of 62° N), and the way back. Everything is tapped as a player taps.
Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 420, 'height': 820})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        # 1. the app is on the home screen, and opens on this month with all playable species
        r = await pg.evaluate("""(() => { S.tut = 0; S.lang = 'no'; PHONE.show(true); const home = !!document.querySelector('.ph-app[data-a=guide]'); PHONE.open('guide');
          const rows = [...document.querySelectorAll('.gd-row')].map(x => x.dataset.sp), chips = document.querySelectorAll('.gd-mon button').length, now = document.querySelectorAll('.gd-mon button.now.on').length;
          return {home, rows, chips, now, coast:PLAYSP.slice()}; })()""")
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['home'] and len(r['coast']) == 16 and sorted(r['rows']) == sorted(r['coast'] + ['snokrabbe']) and r['chips'] == 12 and r['now'] == 1), 'the app is on the home screen and opens on this month: all coastal species and snow crab (the mackerel from MK1, the brown crab from MK2, the Norway lobster from S6, the lobster from S4, the anglerfish from steg 192, the wrasse from S5), twelve month chips', [r['home'], len(r['rows']), r['chips'], r['now']])
        # 2. the months, tapped: March has the skrei first; January has the halibut closed (and last); July the redfish open, the cod without skrei
        async def tap(sel):
            await pg.evaluate("sel => document.querySelector(sel).click()", sel); await pg.wait_for_timeout(120)
        async def rows():
            return await pg.evaluate("""[...document.querySelectorAll('.gd-row')].map(x => ({sp:x.dataset.sp, dim:x.classList.contains('dim'), chips:[...x.querySelectorAll('.gd-chip')].map(c => c.innerText)}))""")
        await tap('.gd-mon button[data-m="2"]'); mar = await rows()
        await tap('.gd-mon button[data-m="0"]'); jan = await rows()
        async def closed_sizes():
            return await pg.evaluate("""() => [...document.querySelectorAll('.gd-row .gd-chip')].filter(c => /^(Fredet|Stengt)$/.test(c.textContent)).map(c => [c.textContent, c.clientWidth, c.scrollWidth])""")
        closed = await closed_sizes()
        await tap('.gd-mon button[data-m="6"]'); jul = await rows()
        closed += await closed_sizes()
        print(ok({label for label, _, _ in closed} == {'Fredet', 'Stengt'} and all(w >= sw for _, w, sw in closed)), 'the closure labels fit their chips', closed)
        await tap('.gd-mon button[data-m="3"]'); apr = await rows()
        await tap('.gd-mon button[data-m="9"]'); okt = await rows()
        f = lambda L, sp: next(x for x in L if x['sp'] == sp)
        print(ok('Skrei' in f(mar, 'torsk')['chips'] and 'Bare bifangst' in f(mar, 'uer')['chips']), 'March: the skrei marked, redfish by-catch only (which comes first is the place\'s: off Hasvik below, #358)', [x['sp'] for x in mar[:3]])
        cl = [x['sp'] for x in jan if 'Fredet' in x['chips']]
        print(ok(f(jan, 'kveite')['dim'] and 'Fredet' in f(jan, 'kveite')['chips'] and 'kveite' in cl and 'leppefisk' in cl and [x['sp'] for x in jan[-len(cl):]] == cl), 'January: the halibut (and the wrasse, S5) closed, dimmed and last', [f(jan, 'kveite'), cl])
        print(ok(not f(jul, 'uer')['chips'] and 'Skrei' not in f(jul, 'torsk')['chips'] and not f(jul, 'kveite')['dim']), 'July: the redfish open, no skrei, the halibut open', f(jul, 'uer'))
        print(ok(any('21. april' in c for c in f(apr, 'kveite')['chips']) and f(apr, 'kveite')['chips'] and not f(apr, 'kveite')['dim']), 'April: the halibut opens on the 21st', f(apr, 'kveite')['chips'])
        # 3. the year view: one row per species, the closed months striped (3 of the halibut), the redfish' nine by-catch months
        await tap('.gd-tabs button[data-t=ar]')
        y = await pg.evaluate("""(() => ({species:[...document.querySelectorAll('.gd-yrow[data-sp]')].map(x => x.dataset.sp), closed:[...document.querySelectorAll('.gd-yrow[data-sp=snokrabbe] i')].map(x => x.classList.contains('cl')), cells:document.querySelectorAll('.gd-yrow[data-sp] i').length,
          kcl:document.querySelectorAll('.gd-yrow[data-sp=kveite] i.cl').length, ucl:document.querySelectorAll('.gd-yrow[data-sp=uer] i.by').length, heads:document.querySelectorAll('.gd-yh button').length}))()""")
        print(json.dumps(y))
        print(ok(sorted(y['species']) == sorted(r['rows']) and y['closed'] == [6 <= m <= 10 for m in range(12)] and y['cells'] == 204 and y['kcl'] == 3 and y['ucl'] == 9 and y['heads'] == 12), 'the year view: seventeen species by twelve months, snow crab closed July–November, the halibut closed in three, the redfish by-catch in nine', y)
        align = await pg.evaluate("""(() => {
          const centre = e => { const r = e.getBoundingClientRect(); return r.x + r.width / 2; };
          const check = lang => {
            S.lang = lang; PHONE.render();
            const heads = [...document.querySelectorAll('.gd-yh button')];
            const cells = [...document.querySelectorAll('.gd-yrow[data-sp] i')];
            return [Math.max(...cells.map((e,i) => Math.abs(centre(e) - centre(heads[i % 12])))),
              new Set(heads.map(e => e.getAttribute('aria-label')).filter(Boolean)).size];
          };
          return [check('en'), check('no')];
        })()""")
        print(ok(all(d < 1 and labels == 12 for d, labels in align)), 'all 204 cells align with their month, with a full name for every month in both languages', align)
        # a letter in the header takes you to that month in the month view
        await tap('.gd-yh button[data-m="1"]')
        tb = await pg.evaluate("({tab:GUIDE.st.tab, m:GUIDE.st.m, rows:document.querySelectorAll('.gd-row').length})")
        print(ok(tb['tab'] == 'mnd' and tb['m'] in (1, None) and tb['rows'] == 17), 'a letter in the year view takes you to that month in the month view', tb)
        # 4. the species card: the cod with the skrei, the Greenland halibut with its shelf edge, the king crab with its pots; the way back
        await tap('.gd-row[data-sp=torsk]')
        c = await pg.evaluate("""(() => { const t = document.querySelector('.ph-appv').innerText; return {cols:document.querySelectorAll('.gd-col').length, sk:document.querySelectorAll('.gd-col u.sk').length, skM:[...document.querySelectorAll('.gd-col')].map((x, i) => x.querySelector('u.sk') ? i : -1).filter(i => i >= 0),
          best:t.includes('feb–mar') || t.includes('feb'), where:t.includes('Skreien'), gear:t.includes('Juksa') && t.includes('Garn'), bait:t.includes('Reke'), price:/kr\\/kg/.test(t), rules:t.includes('Minstemål'), back:!!document.querySelector('.gd-back')}; })()""")
        print(json.dumps(c, ensure_ascii=False))
        print(ok(c['cols'] == 12 and 1 <= c['sk'] <= 5 and all(i in (0, 1, 2, 3, 11) for i in c['skM']) and c['best'] and c['where'] and c['gear'] and c['bait'] and c['price'] and c['rules'] and c['back']), 'the cod card: twelve bars with the skrei only in its months (December to April, where the place\'s cod stands over its summer level, #358), where, gear, bait, price, rules, and a way back', c)
        await tap('.gd-back')
        await tap('.gd-row[data-sp=blakveite]')
        bk = await pg.evaluate("""(() => { const t = document.querySelector('.ph-appv').innerText, none = g => !!document.querySelector('.gd-g[data-g="' + g + '"] .gd-dots.none');
          return {depth:t.includes('300–1100 m'), egga:t.includes('Egga'), lines:t.includes('Bankline') && !none('line:bank'), jig:none('jig') && none('jig:kveite')}; })()""")
        await tap('.gd-back'); await tap('.gd-row[data-sp=krabbe]')
        kr = await pg.evaluate("""(() => { const t = document.querySelector('.ph-appv').innerText; return {pots:t.includes('Teiner'), no_jig:!t.includes('Juksa') && !t.includes('Garn'), q:t.includes('26° Ø'), nomin:!t.includes('Minstemål')}; })()""")
        await tap('.gd-back'); await tap('.gd-row[data-sp=kveite]')
        kv = await pg.evaluate("""(() => { const t = document.querySelector('.ph-appv').innerText, first = document.querySelector('.gd-g'); return {pilk:t.includes('Kveitepilk') && t.includes('krever kveiteutstyr') && !!first && first.dataset.g === 'jig:kveite', closed:t.includes('20. desember'), max:t.includes('100 kg')}; })()""")
        print(json.dumps([bk, kr, kv], ensure_ascii=False))
        print(ok(all(bk.values()) and all(kr.values()) and all(kv.values())), 'the cards: Greenland halibut on the shelf edge by bank line, and the jig and the halibut pilk marked «–», king crab in pots only, halibut best on the halibut pilk (needs the halibut gear) with its closed spell', [bk, kr, kv])
        await tap('.gd-back')
        # 5. the sea's own places: far south (60° N) there is little Greenland halibut and king crab; off Finnmark (70.5° N 25° E) next to no halibut worry and crab
        lo = await pg.evaluate("""(() => { S.boat.pos = natP(60.0, 5.0); PHONE.open('guide'); const t = i => [...document.querySelectorAll('.gd-row[data-sp=' + i + '] .gd-chip')].map(c => c.innerText).join('|'); const south = {bk:t('blakveite'), kr:t('krabbe')};
          S.boat.pos = natP(70.6, 25.0); PHONE.open('guide'); const north = {bk:t('blakveite'), kr:t('krabbe')}; return {south, north}; })()""")
        print(json.dumps(lo, ensure_ascii=False))
        print(ok('Lite der du er' in lo['south']['bk'] and 'Lite der du er' in lo['south']['kr'] and 'Lite der du er' not in lo['north']['bk'] and 'Lite der du er' not in lo['north']['kr']), 'little where you are: Greenland halibut and king crab are marked in the south, not off Finnmark', lo)
        # 6. English, and the link from the Sesong app
        en = await pg.evaluate("""(() => { S.lang = 'en'; PHONE.open('guide'); const a = document.querySelector('.ph-appv').innerText; S.lang = 'no'; PHONE.open('sesong'); const l = !!document.querySelector('.ph-appv [data-a=guide]'); PHONE.show(false); return {a:a.slice(0, 160), l}; })()""")
        print(ok('Month' in en['a'] and 'The year' in en['a'] and en['l']), 'English text, and the Sesong app links to the guide', en)
        await pg.evaluate("PHONE.open('guide')"); await pg.wait_for_timeout(250); await pg.screenshot(path='guide_app.png')
        # what the player found out on the search missions stands on the species card (L2, 31.10.2026)
        fo = await pg.evaluate("""(() => { S.lete = {torsk:[{t:S.t, p:{x:1, y:1}, mon:2, no:'Torsk 3,2 nm fra Botnhamn i mars: tettest nord i området.', en:'Cod 3.2 nm from Botnhamn in March: thickest to the north.'}]}; PHONE.open('guide'); GUIDE.st.sp = 'torsk'; PHONE.render();
          const t = document.getElementById('phView').innerText; const has = /Det du har funnet ut/.test(t) && /tettest nord i området/.test(t); S.lete = {}; PHONE.render(); const gone = !/Det du har funnet ut/.test(document.getElementById('phView').innerText); GUIDE.st.sp = null; PHONE.render(); return {has, gone}; })()""")
        print(ok(fo['has'] and fo['gone']), "the species card shows what the player found out on the search missions, and nothing when there is nothing", fo)
        await tap('.gd-row[data-sp=torsk]'); await pg.screenshot(path='guide_card.png')
        # the gear tab (FG1, 29.11.2026): a page a gear, read from the gear's own numbers
        gr = await pg.evaluate("""(() => { S.lang = 'no'; PHONE.dact('guide', 'gdBack', {}); PHONE.dact('guide', 'gdTab', {t:'red'}); PHONE.render(); const q = s => document.querySelector('#phone ' + s), R = {};
          R.list = [...document.querySelectorAll('#phone .gd-gr')].map(e => [e.dataset.g, e.textContent]); R.away = (q('#gdAway') || {}).textContent || ''; R.echo = !!q('#gdEcho');
          const open = g => { PHONE.dact('guide', 'gdG', {g}); PHONE.render(); return q('.gd').textContent; };
          R.hyse = open('line:hyse'); R.soakL = soakBest('line').h; R.garn = open('garn'); R.soakG = soakBest('garn').h; R.flyt = open('garn:flyt'); R.teine = open('teine'); R.kreps = open('teine:kreps'); R.hum = open('teine:hummer'); R.brf = open('garn:breiflabb'); R.soakB = soakBest('brf').h; R.topB = GUIDE.gearSp('garn:breiflabb')[0][0]; R.codB = GUIDE.gearSp('garn:breiflabb').find(x => x[0] === 'torsk')[2]; R.jig = open('jig');
          R.codG = GUIDE.gearSp('garn').find(x => x[0] === 'torsk')[2]; R.codF = GUIDE.gearSp('garn:flyt').find(x => x[0] === 'torsk')[2]; R.topF = GUIDE.gearSp('garn:flyt')[0][0]; R.topH = GUIDE.gearSp('line:hyse')[0][0];
          PHONE.dact('guide', 'gdGBack', {}); PHONE.render(); R.back = document.querySelectorAll('#phone .gd-gr').length; PHONE.dact('guide', 'gdTab', {t:'mnd'}); PHONE.render(); return R; })()""")
        # the nets' standing time deeper than 300 m (the independent check 12.12.2026): the guide reckons the cold bottom water there as the haul does
        # (soakWater in core/10-gear.js), so in August a net card read on the Greenland halibut's slope has more A than one read in shallow water
        dg = json.loads(await pg.evaluate("""(async () => { const b = S.boat, p0 = {...b.pos}, t0 = S.t; S.t = Math.round((Date.UTC(2027, 7, 10, 12) - EPOCH) / 6e4);
          const A = () => { PHONE.dact('guide', 'gdTab', {t:'red'}); PHONE.dact('guide', 'gdG', {g:'garn'}); PHONE.render(); return [...document.querySelectorAll('#phone .gd td')].filter(td => /^[EA]$/.test(td.textContent.trim())).length; };
          let deep = null; for (const q of [P(69.2, 14.5), P(69.4, 15), P(69.0, 13.5)]){ try { await mapNeed(q, MAPD.simR); if (!deep && !isLand(q) && depthF(q) > 450) deep = q; } catch (e){} }   // (the slope off Andøya and Senja)
          const R = {deep:!!deep}; b.pos = {...p0}; R.shal = A(); if (deep){ b.pos = deep; R.dp = A(); } b.pos = p0; S.t = t0; PHONE.dact('guide', 'gdGBack', {}); return JSON.stringify(R); })()"""))
        print(ok(dg['deep'] and dg['dp'] > dg['shal']), 'the nets card deeper than 300 m in August: more A than in shallow water (the cold bottom water, as the haul reckons it)', dg)
        lst = dict(gr['list'])
        print(ok(len(gr['list']) == 16 and 'Snøkrabbeteiner' in lst.get('teine:sno', '') and 'Autoline' in lst.get('line:auto', '') and 'leppefisk' in lst.get('teine:lepp', '').lower() and 'hummer' in lst['teine:hummer'].lower() and 'sjøkreps' in lst['teine:kreps'].lower() and 'makrell' in lst['jig:makrell'] and 'lite torsk' in lst['jig:makrell'] and 'lite torsk' in lst['jig:hoyt'] and 'sei' in lst['jig:hoyt'] and 'mye torsk' in lst['garn'] and 'mye torsk' in lst['jig'] and 'lite torsk' in lst['garn:flyt'] and 'lite torsk' in lst['line:hyse'] and 'lite torsk' in lst['jig:kveite']), 'the gear tab lists sixteen gears (the monkfish net, steg 192; the pots set for the Norway lobster: the lobster first, S6; the pots set for the lobster, S4; the jig high in the water: saithe, «lite torsk», AR2; the mackerel harp: mackerel, «lite torsk», MK1), the cod nets and the jig marked «mye torsk», the floating net, the haddock line and the halibut pilk «lite torsk»', lst)
        print(ok('Flytegarn' in gr['away'] and 'Hyseline' in gr['away'] and 'Bankline' in gr['away'] and 'sei' in gr['away'] and 'Torskegarn' not in gr['away'] and gr['echo']), '«Vil du unngå torsk?» names the floating net, the haddock line and the bank line with what they take and the depth, and the echo sounder has its word', gr['away'][:200])
        print(ok(gr['topF'] == 'sei' and gr['topH'] == 'hyse' and gr['codG'] == 3 and gr['codF'] <= 1), 'read from SELQ: the floating net takes saithe first and little cod, the haddock line haddock first, the cod net cod with three dots', [gr['topF'], gr['topH'], gr['codG'], gr['codF']])
        print(ok('Hvor lenge skal det stå' in gr['hyse'] and '36 timer' in gr['hyse'] and 'Kroker og agn' in gr['hyse'] and 'Sild og lodde' in gr['hyse'] and '5 000 kroker' in gr['hyse'].replace('\u00a0', ' ') and 20 <= gr['soakL'] <= 24), 'the haddock line: the standing time from the line\'s own curve (best about a day), hooks and bait, the fjord line\'s 5,000 hooks', gr['hyse'][:160])
        print(ok('Maskevidden' in gr['garn'] and '156 mm' in gr['garn'] and 'torsk rundt 5,' in gr['garn'] and '80 garn' in gr['garn'] and 'hver dag' in gr['garn'] and 'minst 2' in gr['garn'] and 24 <= gr['soakG'] <= 28), 'the cod nets: the mesh with the size of the cod it takes, 80 nets inside the fjord line, tended daily, two aboard', gr['garn'][-700:-380])
        print(ok('Død krabbe' in gr['teine'] and 'Hånd og maskin' in gr['jig'] and 'Hvor lenge' not in gr['jig'] and gr['back'] == 16 and '60 mm' in gr['hum'] and 'meldt på hummerfisket' in gr['hum'] and 'fluktåpningene stengt' in gr['kreps'] and 'Død krabbe' in gr['kreps'] and 'Sjøkreps' in gr['kreps'] and 'går ut gjennom fluktåpningene' in gr['teine']), 'the pots show the dead crab by the hours, the jig the hand jig against the reel and no standing time, and «Alle redskap» goes back to the list')
        # (steg 192) the monkfish net: 360 mm, tended every fourth day, the anglerfish first and little cod, its own soak curve (best about two days)
        print(ok(gr['topB'] == 'breiflabb' and gr['codB'] <= 1 and 'minst hver fjerde dag' in gr['brf'] and '96 timer' in gr['brf'] and 'Maskevidden' not in gr['brf'] and 36 <= gr['soakB'] <= 72 and 'Breiflabbgarn' in lst.get('garn:breiflabb', '')), 'the monkfish net (steg 192): the anglerfish first, little cod, tended every fourth day, the soak table to 96 hours, best after about two days', [gr['topB'], gr['codB'], gr['soakB']])
        # (the independent check 29.11.2026) «Best» is where the catch pays most, not where the gear holds most; a snow crab vessel's pots have
        # their own rule; and an ocean vessel is not told she can jig
        g2 = await pg.evaluate("""(() => { const q = s => document.querySelector('#phone ' + s), R = {}, t0 = S.boat.type, best = () => (q('#gdSoak .ph-kv') || {}).textContent || '';
          const open = g => { PHONE.dact('guide', 'gdTab', {t:'red'}); PHONE.dact('guide', 'gdG', {g}); PHONE.render(); return q('.gd').textContent; };
          open('garn'); R.garn = best(); open('line:hyse'); R.line = best(); open('teine'); R.pot = best();
          const sno = Object.keys(VESSELS).find(k => VESSELS[k].pot && POTS[VESSELS[k].pot] && POTS[VESSELS[k].pot].sno); S.boat.type = sno; applyVessel(); R.sno = open('teine');
          const before = S.pgear.pots; S.pgear.pots = {...before, sno:200};
          const shop = document.createElement('div'); shop.innerHTML = PHONE.page('agn');
          R.packs = [...new Set([...shop.querySelectorAll('button[data-w=bait]')].map(e => +e.dataset.n))];
          S.pgear.pots = before;
          R.help = !!q('.gd [data-hbid="teiner-og-krabbe"]');
          q('.gd [data-g="teine:sno"]')?.click(); R.pots = GUIDE.st.g; q('.gd-back')?.click(); R.back = GUIDE.st.g;
          PHONE.dact('guide', 'gdGBack', {}); PHONE.render(); R.jigDim = !!q('.gd-gr[data-g=jig].dim'); S.boat.type = t0; applyVessel(); PHONE.dact('guide', 'gdTab', {t:'mnd'}); PHONE.render(); return R; })()""")
        hi = lambda t: int(t.split('–')[1].split()[0]) if '–' in t else 0
        print(ok(hi(g2['garn']) <= 30 and hi(g2['line']) <= 30 and 40 <= hi(g2['pot']) <= 60), '«Best» follows what the catch pays: nets and line within about a day (not the day and a half the nets hold most), the pots two days', [g2['garn'], g2['line'], g2['pot']])
        print(ok('tredje uke' in g2['sno'] and 'Død krabbe' not in g2['sno'] and g2['jigDim']), 'a snow crab vessel: the pots tended every third week, none of the king crab\'s hours, and the jig marked as not hers', g2['sno'][:120])
        print(ok('Butikk › Fiskeutstyr' in g2['sno'] and 'passer ikke' in g2['sno'] and g2['help'] and g2['pots'] == 'teine:sno' and g2['back'] == 'teine'),
              'a snow crab skipper can still look up coastal pots and come back from snow crab pots', g2['pots'], g2['back'])
        # (#358) the season where the boat is, from the sea itself (denAv): off Hasvik (Sørøya) in April next to no saithe or pollack, and the
        # guide says so; off Bergen the same month it has them; the cod is there in both
        here = await pg.evaluate("""(async () => { const R = {}, p0 = {...S.boat.pos};
          for (const [k, lat, lon] of [['hasvik', 70.47, 22.25], ['bergen', 60.40, 4.85], ['egersund', 58.42, 5.85]]){ const p = P(lat, lon); try { await mapNeed(p, 2); } catch (e){}
            S.boat.pos = {...p}; PHONE.dact('guide', 'gdTab', {t:'mnd'}); PHONE.dact('guide', 'gdMon', {m:3}); PHONE.render();
            const low = sp => { const r = document.querySelector('#phone .gd-row[data-sp=' + sp + ']'); return !!r && /Lite der du er/.test(r.innerText); };
            R[k] = {sei:low('sei'), lyr:low('lyr'), torsk:low('torsk'), relSei:+GUIDE.rel('sei', 3).toFixed(2), head:(document.querySelector('#phone .gd-now small') || {}).textContent || '', top:(document.querySelector('#phone .gd-now p') || {}).textContent || ''};
            PHONE.dact('guide', 'gdMon', {m:2}); PHONE.render(); R[k].mar = (document.querySelector('#phone .gd-row') || {dataset:{}}).dataset.sp; }
          S.boat.pos = p0; PHONE.render(); return R; })()""")
        print(json.dumps(here, ensure_ascii=False))
        print(ok(here['hasvik']['sei'] and here['hasvik']['lyr'] and not here['hasvik']['torsk'] and not here['bergen']['sei'] and not here['bergen']['lyr'] and here['hasvik']['relSei'] < here['bergen']['relSei']),
              'the guide reads the season where the boat is (#358): off Hasvik in April «Lite der du er» on the saithe and the pollack, not the cod; off Bergen neither', here)
        print(ok(not any(x in here['egersund']['top'] for x in ('Kongekrabbe', 'Blåkveite')) and here['egersund']['top']),
              'off Egersund in April «Mest å hente» names neither king crab nor Greenland halibut: the sea has none there (kingArea, eggaArea)', here['egersund']['top'])
        print(ok(here['hasvik']['top'].startswith('Torsk') and 'Sei' not in here['hasvik']['top'] and 'Lyr' not in here['hasvik']['top']), '«Mest å hente» off Hasvik in April: the cod first, and none the guide says there is little of', here['hasvik']['top'])
        print(ok(here['hasvik']['mar'] == 'torsk'), 'off Hasvik in March, in the skrei, the cod comes first', here['hasvik']['mar'])
        print(ok('april' in here['hasvik']['head'] and len(here['hasvik']['head']) > len('april') + 3 and here['hasvik']['head'] != here['bergen']['head']), 'and it says where it is reckoned for', [here['hasvik']['head'], here['bergen']['head']])
        # From a species to its gear and back, including on a boat without a snow crab permit.
        extra = await pg.evaluate("""(() => {
          const click = sel => document.querySelector('#phone .gd ' + sel)?.click();
          const text = () => document.querySelector('#phone .gd').innerText;
          const species = [...document.querySelectorAll('#phone .gd-row[data-sp]')].map(x => x.dataset.sp);
          const missing = [], view = document.querySelector('#phView');
          view.scrollTop = view.scrollHeight;
          const listY = view.scrollTop;
          click('[data-sp=snokrabbe]'); const artY = view.scrollTop;
          view.scrollTop = 180; click('[data-g="teine:sno"]'); const gearY = view.scrollTop;
          click('.gd-back'); const restoreY = view.scrollTop;
          click('.gd-back'); const backY = view.scrollTop;
          const scroll = [listY, artY, gearY, restoreY, backY];
          for (const sp of species){
            click('[data-sp="' + sp + '"]');
            if (!document.querySelector('#phone .gd button[data-g]') || /undefined|NaN/.test(text())) missing.push(sp);
            click('.gd-back');
          }
          click('[data-m="6"]'); click('[data-sp=snokrabbe]');
          const snow = text(); click('[data-g="teine:sno"]'); const pots = text();
          click('.gd-back'); const back = GUIDE.st.sp; click('.gd-back');
          click('[data-t=red]'); click('[data-g="line:auto"]'); const line = text();
          return {scroll, missing, snow, pots, back, line};
        })()""")
        y0, art, gear, restore, y1 = extra['scroll']
        print(ok(y0 > 0 and art == gear == 0 and restore == 180 and y1 == y0), 'open each card at its heading and restore the previous scroll on Back', extra['scroll'])
        print(ok(not extra['missing'] and extra['back'] == 'snokrabbe' and all(x in extra['snow'] for x in ['1. desember', '1. juli', 'Stengt', 'Snøkrabbeteiner'])), 'every species has a gear link, snow crab opens from July and is still selected on return', extra['missing'], extra['back'])
        print(ok(all(x in extra['pots'] for x in ['Butikk › Fiskeutstyr', 'Mottak › Agn', '100 kg', '200', '21', 'snøkrabbetillatelse']) and 'Død krabbe' not in extra['pots']), 'snow crab gear is readable before purchase, with shops, permit, bait and tending', extra['pots'][:120])
        print(ok('Autoline' in extra['line'] and '85 kg' in extra['line'] and 'Mottak › Agn' in extra['line'] and 'Kroker per stamp' not in extra['line']), 'autoline uses strings and a baiting machine', extra['line'][:120])
        packs = [format(n, ',').replace(',', ' ') for n in g2['packs']]
        print(ok(len(packs) == 2 and all(size in extra[k].replace('\u00a0', ' ') for size in packs for k in ('snow', 'pots', 'line'))),
              'the ocean cards show the two bait pack sizes as well as consumption per string', packs)
        print(ok(not errs), 'no page errors', errs[:3])
        await b.close()

asyncio.run(main())
