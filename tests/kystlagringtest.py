"""A save this version cannot open (steg 345, VK4; saveFremmed in core/01f-land.js, load() in ui/02-format-state.js, bootFail in
ui/11-boot.js): a boat on a coast that is not in the game, or a save of a later kind. The start stops and says so in both languages and
both formats, and the save is the same sign for sign on the device and on the account. Before, the boat was moved to the nearest Norwegian
harbour and saved, or a new game began over the save. An ordinary save opens as it was and gets no new field. And what the other players do
on another coast (landings, catch, boats for sale, the paper) does nothing here: no page fails, no boat from there can be bought, and one
that is paid for is not marked as come. Prints OK or FEIL."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright

READY = "typeof SIMREADY !== 'undefined' && SIMREADY === true && !document.getElementById('cloudGate')"
STOPP = "!!document.getElementById('bfRetry')"
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:600])
    if not c: bad.append(msg)

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_kyst', email:'kyst@test.no'}), getAccessToken: async () => 'tok', signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
# the game as it lies on the device, and a page that writes no more
STILL = "(() => { save(); window.removeEventListener('pagehide', save); window.save = () => {}; return localStorage.getItem(KEY); })()"
# the same game with her on Shetland: the coast, the place in the map plane, a harbour this version has not
SKOTSK = """raw => { const o = JSON.parse(raw), p = P(60.155, -1.14); o.home = 'skottland-lerwick'; o.seq = (o.seq || 0) + 50; o.t += 600; o.cash = 777000;
  for (const v of o.fleet){ v.kyst = 'skottland'; v.boat.pos = {x:p.x, y:p.y}; v.boat.port = 'skottland-lerwick'; v.boat.status = 'port'; v.trail = [{x:p.x, y:p.y, port:'skottland-lerwick'}]; } return JSON.stringify(o); }"""
SER = """(() => { const m = document.getElementById('modal'), b = m && m.querySelector('.box'), r = b && b.getBoundingClientRect(), k = b ? [...b.querySelectorAll('button')].map(x => [x.id, x.innerText, Math.round(x.getBoundingClientRect().height)]) : [];
  return {text:b ? b.innerText.replace(/\\s+/g, ' ') : '', k, inne:!!r && r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, S:typeof S === 'undefined' ? null : S && 1}; })()"""
RYKK = "for (const e of ['resize', 'focus', 'online', 'pagehide']) window.dispatchEvent(new Event(e)); document.dispatchEvent(new Event('visibilitychange'))"
BAAT = "({port:S.boat.port, home:S.home, cash:S.cash, kyst:S.fleet.map(v => v.kyst)})"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        async def side(**kw):
            ctx = await b.new_context(**{'viewport': {'width': 1280, 'height': 800}, 'locale': 'nb-NO', **kw}); pg = await ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); return pg
        async def aapne(pg, raw):
            """the save put on the device, and the page started on it: the dialog, or the game"""
            await pg.evaluate("raw => { try { window.removeEventListener('pagehide', save); window.save = () => {}; } catch (e){} localStorage.setItem('kystfiske_v2', raw); }", raw)
            await pg.reload(); await pg.wait_for_function(STOPP + ' || ' + READY, timeout=60000)
            return await pg.evaluate(STOPP)

        # 1. an ordinary save: as it was, and no field for the coast
        pg = await side(); await boot(pg)
        norsk = await pg.evaluate("(() => { S.boatName = 'Prøve'; S.cash = 54321; S.t += 600; newVesselObj('sjark', S.boat.port); })(), " + STILL); o = json.loads(norsk)
        check(not any('kyst' in v for v in [o, *o['fleet']]) and len(o['fleet']) == 2, 'en norsk lagring har ikke noe nytt felt, heller ikke for en ny båt', [list(v) for v in o['fleet']][:1])
        stopp = await aapne(pg, norsk); r = None if stopp else await pg.evaluate(BAAT)
        check(not stopp and r['cash'] == 54321 and r['port'] == o['fleet'][0]['boat']['port'] and not pg.errs, 'og åpnes som før', [stopp, r, pg.errs])

        # 2. on a coast this version has not: stopped, said, and untouched, in both formats and both languages
        skotsk = await pg.evaluate(SKOTSK, norsk); await pg.evaluate("raw => localStorage.setItem('kystfiske_v2_prev', raw)", norsk)
        nyere = json.dumps({**json.loads(skotsk), 'v': 3}, ensure_ascii=False, separators=(',', ':'))
        for raw, slag, no, en in ((skotsk, 'en annen kyst', 'Spillet ditt er på en kyst som ikke er med i denne utgaven.', 'Your game is on a coast that is not in this version.'),
                                  (nyere, 'en nyere utgave', 'Spillet ditt er lagret i en nyere utgave av spillet enn denne.', 'Your game was saved in a newer version of the game than this one.')):
            stopp = await aapne(pg, raw); r = await pg.evaluate(SER)
            check(stopp and 'Spillet må oppdateres' in r['text'] and no in r['text'] and 'Lagringen din er trygg, og ingenting er endret.' in r['text'], slag + ': oppstarten stopper og sier hvorfor', r)
            check([k[0] for k in r['k']] == ['bfRetry'], slag + ': bare «Last på nytt», ikke den forrige lagringen eller sikker modus', r['k'])
            if not stopp: continue
            for nm, w, h in (('liggende', 1280, 800), ('stående', 800, 1280), ('mobil', 390, 844)):
                await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(250); q = await pg.evaluate(SER)
                check(q['inne'] and q['k'][0][2] >= 40, slag + ': beskjeden er inne på skjermen, ' + nm, q)
                if slag == 'en annen kyst': await pg.screenshot(path=os.path.join(OUT, 'kystlagring_' + nm + '.png'))
            await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate(RYKK); await pg.wait_for_timeout(800)
            same = await pg.evaluate("[localStorage.getItem(KEY), localStorage.getItem('kystfiske_v2_prev')]")
            check(same == [raw, norsk] and not r['S'], slag + ': lagringen er lik tegn for tegn, også etter at siden er skjult og lukket', [len(raw), [len(x or '') for x in same]])
            await pg.click('#bfRetry'); await pg.wait_for_load_state(); await pg.wait_for_function(STOPP, timeout=60000)
            check(await pg.evaluate("localStorage.getItem(KEY)") == raw, slag + ': «Last på nytt» prøver igjen uten å røre den')
            for _ in range(5): await pg.reload(); await pg.wait_for_function(STOPP, timeout=60000)   # (the start's own guard offers other ways in after some failed starts: not here)
            q = await pg.evaluate(SER); check([k[0] for k in q['k']] == ['bfRetry'] and await pg.evaluate("localStorage.getItem(KEY)") == raw, slag + ': det samme etter fem forsøk på rad', q)
            e = await side(locale='en-GB'); await e.goto(GAME); await e.wait_for_function(READY, timeout=60000); await aapne(e, raw); q = await e.evaluate(SER)
            check(en in q['text'] and 'The game needs an update' in q['text'] and 'Your save is safe, and nothing has been changed.' in q['text'], slag + ': og på engelsk', q); await e.context.close()
        # the game that can be opened opens again after it
        stopp = await aapne(pg, norsk); check(not stopp and (await pg.evaluate(BAAT))['cash'] == 54321, 'en lagring som kan åpnes, åpnes igjen etterpå', stopp)
        # a code pasted in (Innstillinger): not taken, and the game here goes on
        r = await pg.evaluate("(async raw => { const was = localStorage.getItem(KEY); let feil = ''; try { await loadCode(await rawCode(raw)); } catch (e){ feil = String(e.message); } return {feil, same:localStorage.getItem(KEY) === was, off:SAVE_OFF}; })", skotsk)
        check(r == {'feil': 'not a game of this version', 'same': True, 'off': False}, 'en lagringskode fra en annen kyst tas ikke imot, og spillet her står', r)
        # taken back from «Tidligere lagringer», from this device and from the account: not put in place of the game here either
        r = await pg.evaluate("""(async raw => { const was = localStorage.getItem(KEY), sagt = [], t0 = toast, c0 = cloudRpc, k0 = confirm; toast = m => sagt.push(m); confirm = () => { sagt.push('spurt'); return false; };
          localStorage.setItem(KEY_PREV, raw); await cloudRestore('local'); const kode = await rawCode(raw); cloudRpc = async () => ({data:kode}); await cloudRestore('side:1');
          toast = t0; cloudRpc = c0; confirm = k0; return {sagt, same:localStorage.getItem(KEY) === was, off:SAVE_OFF}; })""", skotsk)
        check(r['sagt'] == ['Dette spillet kan ikke åpnes i denne utgaven. Det er trygt der det ligger.'] * 2 and r['same'] and not r['off'], 'en tidligere lagring fra en annen kyst hentes ikke over spillet her', r)
        check(not pg.errs, 'ingen feil på siden', pg.errs[:3])

        # 3. the account's game is one of them, played on another device: it comes, the start stops, and nothing goes back up
        for fra, slag in ((skotsk, 'en annen kyst'), (nyere, 'en nyere utgave')):
            DB = {'data': await pg.evaluate("raw => rawCode(raw)", fra), 'saved_at': '2026-12-31T12:00:00+00:00', 'game_t': 1, 'summary': None, 'rev': 7, 'device': 'nettbrettet', 'device_name': 'Nettbrettet', 'updated_at': '2026-12-31T12:00:00+00:00'}
            inn, feil, sky = [], [], await side(); await sky.add_init_script(STUB)
            async def svar(route):
                fn = route.request.url.rsplit('/', 1)[-1]; inn.append(fn)
                if fn == 'tm_error': feil.append(json.loads(route.request.post_data or '{}').get('msg'))
                r = {'tm_hello': {'consent': False, 'owned': []}, 'save_get': DB, 'save_head': {k: v for k, v in DB.items() if k != 'data'}, 'save_side_put': {'ok': True, 'id': 1}, 'save_claim': {'ok': True, 'rev': 7},
                     'save_put4': {'ok': True, 'rev': 8, 'saved_at': DB['saved_at'], 'updated_at': DB['updated_at']}}.get(fn, '')
                await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
            await sky.route('https://sb.test/**', svar); await sky.route('**/tom.html', lambda r: r.fulfill(status=200, content_type='text/html', body='<p>tom</p>'))
            await sky.goto(GAME.split('index.html')[0] + 'tom.html'); await sky.evaluate("raw => localStorage.setItem('kystfiske_v2', raw)", norsk)
            await sky.goto(GAME)
            try: await sky.wait_for_function("localStorage.getItem('kystfiske_v2').includes('skottland-lerwick') && (" + STOPP + ' || ' + READY + ')', timeout=60000)
            except Exception: pass
            await sky.wait_for_timeout(1500); await sky.evaluate(RYKK); await sky.wait_for_timeout(500)
            r = await sky.evaluate("({stopp:" + STOPP + ", raw:localStorage.getItem('kystfiske_v2'), prev:localStorage.getItem('kystfiske_v2_prev')})")
            check(r['stopp'] and r['raw'] == fra, slag + ': spillet fra kontoen kommer til enheten, og oppstarten stopper uten å røre det', [r['stopp'], (r['raw'] or '')[:80], sky.errs[:2]])
            check(not [f for f in inn if f.startswith('save_put')], slag + ': og ingenting er sendt tilbake til kontoen', inn)
            check(r['prev'] == norsk and 'save_side_put' in inn, slag + ': spillet som sto her, er tatt vare på', [len(r['prev'] or ''), inn]); print('     til feillista:', feil); await sky.context.close()

        # 4. the others on another coast: their landings, their catch, their boats for sale and the paper
        r = await pg.evaluate("""(async () => { const yard = PORTS.find(p => portServices(p).verft), iso = ms => new Date(ms).toISOString(), now = Date.now(), H = S.t / 60, sk = P(60.155, -1.14), calls = [];
          const bt = (id, port, p) => ({id, type:'sjark', name:'Båt ' + id, vessel:{type:'sjark', name:'Båt ' + id, equip:{}, lic:null}, value:900000, lic_kr:0, start:400000, buynow:500000, top:null, bids:0, port, x:p.x, y:p.y, at:iso(now), until:iso(now + 36e5), seller:'Andre', mine:false, top_me:false});
          const R = {listings_get:() => ({now:iso(Date.now()), list:[bt(1, 'skottland-lerwick', sk), bt(2, yard.id, yard.p)], mine:[], bids:[], sold:[]}),
            broker_pending:() => [{id:9, kind:'boat', listing:9, kr:0, data:{vessel:{type:'sjark', name:'Fra Shetland', equip:{}, lic:null}, from:'skottland-lerwick', port:'skottland-lerwick', price:5e5, name:'Fra Shetland'}}],
            world_get:() => ({open:25000, boats:3, mkt:[['skottland-lerwick', 'torsk', 30000], [yard.id, 'torsk', 100]], cells:[[stockIdx(sk), 1300]], cur:42, grp:{'none:torsk':9e6}}),
            news_get:() => ({news:[{id:5, kind:'tur', me:false, boat:'Andre', gh:H - 1, x:sk.x, y:sk.y, d:{k:'best', to:'skottland-lerwick', sp:'torsk', kg:900, nm:40}}], land:[{gh:H - 2, port:'skottland-lerwick', sp:'torsk', kg:9000, boat:'Andre', me:false}, {gh:H - 3, port:yard.id, sp:'torsk', kg:800, boat:'Hun', me:false}]}),
            top_list:a => ({kind:a.kind, rows:[{rank:1, boat:'Andre', kg:9000, kr:90000, port:'skottland-lerwick', me:false}]}), bygde_top:() => ({rows:[{rank:1, port:'skottland-lerwick', kg:9000, n:2}, {rank:2, port:yard.id, kg:100, n:1}, {rank:3, port:'skottland-mallaig', kg:50, n:1}]})};
          window.cloudRpc = async (fn, a) => { calls.push([fn, a]); return R[fn] ? R[fn](a || {}) : null; }; CLOUD.on = true; CLOUD.user = {id:'me', email:'me@x.no'}; CLOUD.guest = false; MBC._st.off = false; MBC._st.at = 0;
          const n = S.fleet.length, kr0 = S.cash, plass = trkPlayersF('torsk', yearH(H), trykkYear('torsk', yearH(H))), far = stkGet(S.stock, stockIdx(sk)); S.cash = 5e6; mktState().wish = {cls:null, max:9e6};
          await MBC.load(true); await MBC.sync(); const ut = {til:MBC.list().map(x => x.id), kjop:await MBC.buy(1, null), nye:S.fleet.length - n, ferdig:calls.filter(c => c[0] === 'broker_done').length, ons:mbWishHits(MBC.list()).map(x => x.id)};
          WSH2.busy = false; WSH2.off = 0; await worldShare(); ut.verden = calls.some(c => c[0] === 'world_get'); ut.kvote = trkPlayersF('torsk', yearH(H), trykkYear('torsk', yearH(H))) === plass; ut.her = wshSat(yard.id, 'torsk', S.t / 60) > 0;
          return ut; })()""")
        check(r['til'] == [2] and r['ons'] == [2] and r['kjop'] == {'err': 'gone'}, 'en båt til salgs på en annen kyst vises ikke, passer ikke ønsket og kan ikke kjøpes', r)
        check(r['nye'] == 0 and r['ferdig'] == 0, 'en betalt båt derfra er ikke merket som levert: hun venter på serveren', r)
        check(r['verden'] and r['kvote'] and r['her'], 'landingene der rører ikke Norges kvoter, og de norske mottakene regnes som før', r)
        # every app opened from the phone's home page, as a player does, and the paper with the landings in it
        apper = await pg.evaluate("""(async () => { const vent = ms => new Promise(r => setTimeout(r, ms)), tlf = () => document.getElementById('phone'), hjem = async () => { PHONE.show(false); PHONE.show(true); PHONE.open('home'); await vent(80); };
          PRESS.at = 0; await hjem(); const A = [...tlf().querySelectorAll('.ph-app[data-a]')].map(e => e.dataset.a), tomme = [], feil = [];
          for (const a of A){ await hjem(); const k = tlf().querySelector('.ph-app[data-a="' + a + '"]'); if (!k){ tomme.push(a); continue; } k.click(); await vent(150); const t = tlf().innerText; if (t.length < 20) tomme.push(a); if (/skottland-|undefined/.test(t)) feil.push(a); }
          return {n:A.length, tomme, feil, avisa:pressLand(false).map(s => s.h[0])}; })()""")
        check(apper['n'] > 10 and not apper['tomme'] and not apper['feil'], 'alle appene på telefonen kan åpnes med dem i verden (' + str(apper['n']) + ')', apper)
        check(apper['avisa'] == ['Dagens største landing: 800 kg'], 'avisa skriver om den største landingen på kysten her', apper['avisa'])
        check(not pg.errs, 'ingen feil på siden med de andre på en annen kyst', pg.errs[:4])
        await b.close(); print('errors:', bad)
asyncio.run(main())
