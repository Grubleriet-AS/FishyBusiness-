# The pub in 3D (ui/09b-pub.js, ui/09c-pubsoc.js; tools/harbour/pub.py, Jonas 08.10.2026): from the Bygd fan into the room on a stool
# at the bar, the wheel's segments as the game's PUB_WHEEL, a tap on the wheel's label opens it, a round turns the wheel in 3D and it stops
# in the segment the draw picked, paid once; the bartender's round for the crew lifts their mood once an evening; the week's quiz pays for
# the right answers and is done once; the world's 3D view holds its frames while the pub is open and gets them back after.
import asyncio, json, math
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'

async def tap(pg, x, y):
    s = await pg.context.new_cdp_session(pg)
    await s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    await s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 1000, 'height': 640}, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.pubE = -1e9; S.pubLast = null; S.crewRoundE = null;
          S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p};
          S.crew = [genCrew(), genCrew()].map(c => Object.assign(c, {morale:50, hiredT:S.t})); renderActs(); })()""")
        fan = await pg.evaluate("DOCK.items('bygd').some(x => x.id === 'pub' && !x.off)")
        print(ok(fan), 'Pub i Bygd-vifta kl. 19', fan)
        await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})"); await pg.wait_for_timeout(2500)
        st = json.loads(await pg.evaluate("JSON.stringify({on:PUB3.isOpen(), a:!!PUB3.anchors, segs:PUB3.anchors && PUB3.anchors.wheel.segs, w:PUB_WHEEL, body:document.body.classList.contains('in-pub')})"))
        print(ok(st['on'] and st['a'] and st['body']), 'puben åpner i 3D', {k: st[k] for k in ('on', 'a', 'body')})
        tot = sum(w for _, w in st['w']); a = 0; same = len(st['segs'] or []) == len(st['w'])
        for (k, w), sg in zip(st['w'], st['segs'] or []):
            same = same and sg[0] == k and abs(sg[1] - a) < 0.01 and abs(sg[2] - (a + w / tot * 360)) < 0.01; a += w / tot * 360
        print(ok(same), 'hjulets felt i modellen er de samme som PUB_WHEEL')
        # Sample one complete pub frame on either side of the real Christmas boundary.
        decor = await pg.evaluate("""async () => {
          const gl = document.querySelector('#pub3 canvas').getContext('webgl'), draw = gl.drawArrays;
          const saved = [JULA.off,JULA.at,JULA.at0], wait = () => new Promise(r => requestAnimationFrame(r));
          let counts = [];
          gl.drawArrays = function(mode, first, n){ counts.push(n); return draw.call(this,mode,first,n); };
          async function sample(ms){
            JULA.at = ms; JULA.at0 = Date.now();
            await wait(); counts = []; await wait();
            return counts.filter(n => n < 1000); // exclude the pub guests
          }
          try {
            const normal = await sample(JULA.from + 60000); // bw0 in the test game
            JULA.off = false;
            const festive = await sample(JULA.from + 60000), after = await sample(JULA.to);
            return {normal,festive,after};
          } finally { gl.drawArrays = draw; [JULA.off,JULA.at,JULA.at0] = saved; }
        }""")
        plain, festive = decor['normal'], decor['festive']
        print(ok(plain and plain == decor['after'] and len(plain) == len(festive)
                 and max(festive) > max(plain) and sum(festive) - sum(plain) <= 360),
              'julepynten deler skiltets tegnekall og er borte ved midnatt 4. januar', decor)
        await pg.screenshot(path='pub_in.png')
        # the wheel's label, tapped with a finger
        await pg.evaluate("PUB3.look(-0.75, 0.02)"); await pg.wait_for_timeout(1200)
        lab = await pg.evaluate("(() => { const b = document.querySelector('#pub3 .pb-lab [data-s=wheel]'); if (!b || b.style.display === 'none') return null; const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
        if lab: await tap(pg, lab[0], lab[1]); await pg.wait_for_timeout(600)
        pn = await pg.evaluate("PUB3.panel")
        print(ok(pn == 'wheel'), 'trykk på hjulet åpner hjulet', {'lab': lab, 'panel': pn})
        await pg.evaluate("document.querySelector('#pub3 [data-q=spin]') && document.querySelector('#pub3 [data-q=spin]').click()"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='pub_spin.png')
        await pg.wait_for_function("!PUB3.busy", timeout=30000); await pg.wait_for_timeout(300)
        r = json.loads(await pg.evaluate("JSON.stringify({cash:S.cash, k:S.pubLast && S.pubLast.k, ev:pubEvening(S.t / 60), pubE:S.pubE, a:PUB3.wheelA, segs:PUB3.anchors.wheel.segs, why:(document.querySelector('#pub3 .pb-why') || {}).textContent || ''})"))
        top = (360 - math.degrees(r['a'])) % 360
        land = next((s for s in r['segs'] if s[1] <= top < s[2]), None)
        print(ok(r['cash'] == 49000 and r['pubE'] == r['ev']), 'runden er betalt én gang', r['cash'])
        print(ok(land and land[0] == r['k']), 'hjulet stopper i feltet trekningen valgte', {'top': round(top, 1), 'felt': land and land[0], 'trukket': r['k']})
        print(ok('kveldens runde' in r['why']), 'knappen sier hvorfor den er grå etterpå', r['why'][:50])
        await pg.screenshot(path='pub_wheel.png')
        # the bartender: a round for the crew
        await pg.evaluate("PUB3.openSpot('bartender')"); await pg.wait_for_timeout(300)
        m0 = await pg.evaluate("S.crew.map(c => c.morale)")
        await pg.evaluate("document.querySelector('#pub3 [data-q=round]') && document.querySelector('#pub3 [data-q=round]').click()"); await pg.wait_for_timeout(300)
        m1 = await pg.evaluate("JSON.stringify({m:S.crew.map(c => c.morale), cash:S.cash, e:S.crewRoundE === pubEvening(S.t / 60), dis:(document.querySelector('#pub3 [data-q=round]') || {}).disabled})")
        m1 = json.loads(m1)
        print(ok(not m0 or (all(b > a for a, b in zip(m0, m1['m'])) and m1['e'] and m1['dis'])), 'runde på mannskapet løfter stemningen én gang i kvelden', {'før': m0, 'etter': m1['m'], 'kr': m1['cash']})
        await pg.screenshot(path='pub_bar.png')
        # the old hand at the bar: a report once a game day for game money, his place a chart mark until the day is out
        await pg.evaluate("S.kjent = null; PUB3.openSpot('bartender')"); await pg.wait_for_timeout(300)
        k0 = await pg.evaluate("S.cash")
        await pg.evaluate("document.querySelector('#pub3 [data-q=\"kjent:torsk\"]') && document.querySelector('#pub3 [data-q=\"kjent:torsk\"]').click()"); await pg.wait_for_timeout(600)
        kj = json.loads(await pg.evaluate("JSON.stringify({cash:S.cash, k:S.kjent, pin:(S.pins || []).filter(q => q.kjent).length, again:!!document.querySelector('#pub3 [data-q^=kjent]'), txt:(document.querySelector('#pub3 .pb-card:last-child') || {}).textContent || ''})"))
        print(ok(kj['k'] and k0 - kj['cash'] == 2500 and kj['pin'] == 1 and not kj['again']), 'kjentmannen gir rapport og et merke i kartet, én gang i spilldøgnet', {'kr': k0 - kj['cash'], 'pin': kj['pin'], 'tekst': kj['txt'][:90]})
        await pg.screenshot(path='pub_kjent.png')
        # (Discord 11.12.2026: «plassene 98 % av gangene … skikkelig kjipe») the mark stands until the pub opens the next evening; in a poor sea he
        # says so on the sounder's own scale (before, the species asked about always stood «mye»); with every place closed by the rules he takes no money
        until = await pg.evaluate("(() => { const pin = (S.pins || []).find(q => q.kjent); return pin ? pin.until - (Math.floor(S.t / 1440) + 1) * 1440 : null; })()")
        click = "(() => { const b = document.querySelector('#pub3 [data-q=\"kjent:torsk\"]'); if (b) b.click(); })()"
        await pg.evaluate("(() => { window.__d0 = density; density = (sp, p, H) => window.__d0(sp, p, H) * 0.01; S.kjent = null; PUB3.openSpot('bartender'); })()"); await pg.wait_for_timeout(300)
        await pg.evaluate(click); await pg.wait_for_timeout(600)
        poor = await pg.evaluate("(() => { density = window.__d0; return S.kjent ? S.kjent.lv.torsk : null; })()")
        await pg.evaluate("(() => { window.__rb = ruBlockMsg; ruBlockMsg = () => 'stengt'; S.kjent = null; PUB3.openSpot('bartender'); })()"); await pg.wait_for_timeout(300)
        c0 = await pg.evaluate("S.cash"); await pg.evaluate(click); await pg.wait_for_timeout(600)
        shut = json.loads(await pg.evaluate("(() => { ruBlockMsg = window.__rb; return JSON.stringify({kr:c0 - S.cash, k:!!S.kjent}); })()".replace('c0', str(c0))))
        # the halibut in its closed season (§ 39; the test's day is 3 March): he names no place and takes no money (the independent check 12.12.2026)
        kv = await pg.evaluate("(async () => { S.kjent = null; PUB3.openSpot('bartender'); await new Promise(r => setTimeout(r, 300)); const c0 = S.cash, b = document.querySelector('#pub3 [data-q=\"kjent:kveite\"]'); if (b) b.click(); await new Promise(r => setTimeout(r, 600)); return JSON.stringify({btn:!!b, closed:kveiteClosed(S.t / 60), kr:c0 - S.cash, k:!!S.kjent}); })()")
        kv = json.loads(kv)
        print(ok(kv['btn'] and kv['closed'] and kv['kr'] == 0 and not kv['k']), 'kjentmannen: kveite i fredningstida gir ingen plass og koster ingenting', kv)
        print(ok(until is not None and until >= 9 * 60 and poor == 0 and shut['kr'] == 0 and not shut['k']), 'kjentmannen: merket står til puben åpner neste kveld, i fattig sjø sier han «nesten ingenting», og der alt er stengt tar han ingen penger', {'til': until, 'fattig': poor, 'stengt': shut})
        # the week's quiz: five answers, paid for the right ones, then done
        await pg.evaluate("PUB3.openSpot('quiz')"); await pg.wait_for_timeout(300)
        c0 = await pg.evaluate("S.cash")
        for i in range(5):
            await pg.evaluate("(() => { const s = PUBSOC.quizSet(weekOf(S.t / 60)), Q = S.pubSoc.quiz, q = PUBSOC.QUIZ[s[Q.a.length]]; document.querySelector('#pub3 [data-q=\"qz:' + q[2] + '\"]').click(); })()"); await pg.wait_for_timeout(250)
        q = json.loads(await pg.evaluate("JSON.stringify({cash:S.cash, n:S.pubSoc.quiz.a.length, left:document.querySelectorAll('#pub3 [data-q^=qz]').length, ach:(S.ach && S.ach.c && S.ach.c.quiz) || 0})"))
        print(ok(q['cash'] - c0 == 2000 and q['n'] == 5 and q['left'] == 0 and q['ach'] == 1), 'quizen betaler 400 kr per riktig svar og er ferdig for uka', q)
        await pg.screenshot(path='pub_quiz.png')
        # the room from the stool, turned to the tables; then out again
        await pg.evaluate("PUB3.openSpot('board')"); await pg.wait_for_timeout(300); await pg.screenshot(path='pub_board.png')
        # the fiskarlag's board (F2, ui/09c-pubsoc.js lagBoardHtml) with a mock for the database, in both formats
        await pg.evaluate("""(() => { const q = portById(S.boat.port); const lag = {port:q.id, n:3, goal:4500, kg:5200, active:3, hit:true, hitAt:1, members:[{user:'Kari', kg:2600, me:false}, {user:'', kg:1800, me:true}, {user:'Per', kg:800, me:false}]};
          const board = [{user:'Kari', boat:'Måken', k:2, sp:'sei', place:q.id, nm:0.8, age:600, me:false}, {user:'Per', boat:'Von', k:4, sp:null, place:null, nm:null, age:7200, me:false}, {user:'', boat:'Havbris', k:0, sp:null, place:null, nm:null, age:30, me:true}];
          const MEM = [{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'aaaaaaaaaa', user:'Kari', boat:'Måken', rank:2, me:false, on:true, st:'port', days:0, land:false}];
          window.cloudRpc = async (fn, a) => fn === 'lag_get' ? lag : fn === 'lag2_get' ? {lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:2, cap:30, reg:'nord'}, rank:0, members:MEM, asks:[], invs:[]}
            : fn === 'lag2_avtale_get' ? {lag:true, w:48, from:0, to:0, now:0, gh:0, rank:0, left:3, open:true, due:[], cur:[{id:71, port:q.id, sp:'sei', size:1, kg:3000, pct:5, done_kg:3000, hit:true}], prev:[], wishes:[], ports:[], uke:{pts:310, gp:12, gp_me:0, step:1, n:2, done:false, steps:[300, 800, 1500], min:20, loads:5, members:[], me:{kg:1000, hold:5000, pts:40, kr:[0, 0, 0]}, place:2, of:5}}
            : fn === 'lag2_chat_get' ? {lag:true, lines:[{id:1, from:'aaaaaaaaaa', user:'Kari', body:'Full last i dag!', me:false, kind:0, age:300}], gone:[], notice:null, rank:0}
            : fn === 'lag2_rec_get' ? [{sp:'torsk', kg:24.6, user:'Kari', me:false}] : fn === 'lag2_pos' || fn === 'lag2_tows' ? [] : null; CLOUD.on = true; CLOUD.user = {id:'u1'}; CLOUD.guest = false; S.pubSoc = {};
          peerStates = () => [{id:'paaaaaaaaaa', st:'port', p:{...q.p}, user:'Kari', name:'Måken'}]; rtPubIds = () => ['aaaaaaaaaa'];
          LAG2._G.off = false; LAG2._G.d = null; LAG2._G.at = 0; LAG2.fetch(true); PUBSOC._lg.d = null; PUBSOC._lg.at = 0; })()"""); await pg.wait_for_timeout(600)
        await pg.evaluate("PUB3.openSpot('lag')"); await pg.wait_for_timeout(1200)
        lagP = await pg.evaluate("JSON.stringify((() => { const P = document.querySelector('#pub3 .pb-panel'), t = P.textContent, bs = [...P.querySelectorAll('.pb-sb button')].map(e => Math.round(e.getBoundingClientRect().height)), r = P.getBoundingClientRect(); return {on:PUB3.panel === 'lag', t:/Stambordet/.test(t) && /Fiskarlaget Nordavind/.test(t), sei:/Ved bordet nå: Kari/.test(t) && /322 poeng denne uka/.test(t) && /Kari: Full last i dag!/.test(t) && /Skål! Laget har nådd trinn 1/.test(t), btn:!/1 500 kg/.test(t), h:Math.min(...bs), n:bs.length, fits:r.left >= 0 && r.right <= innerWidth + 1}; })())")
        lagP = json.loads(lagP); print(ok(lagP['on'] and lagP['t'] and lagP['sei'] and lagP['btn'] and lagP['h'] >= 48 and lagP['n'] >= 8 and lagP['fits']), 'Stambordet i puben (liggende): bordet heter Stambordet og har laget, hvem som sitter der, uka, kanalen og skålen, tegnet av seg selv når svarene kom; det gamle havnelagets ukemål står der ikke; alt som trykkes, er 48 px (Fiskarlag 2 FL9, steg 210)', lagP)
        await pg.screenshot(path='pub_lag_liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(600); await pg.evaluate("PUB3.openSpot('lag')"); await pg.wait_for_timeout(400); await pg.screenshot(path='pub_lag_staaende.png')
        lagS = json.loads(await pg.evaluate("JSON.stringify((() => { const P = document.querySelector('#pub3 .pb-panel'), bs = [...P.querySelectorAll('.pb-sb button')].map(e => Math.round(e.getBoundingClientRect().height)), r = P.getBoundingClientRect(); return {h:Math.min(...bs), fits:r.left >= 0 && r.right <= innerWidth + 1}; })())"))
        print(ok(lagS['h'] >= 48 and lagS['fits']), 'Stambordet (stående): alt som trykkes, er 48 px, og panelet er innenfor skjermen', lagS)
        await pg.set_viewport_size({'width': 1000, 'height': 640}); await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('#pub3 [data-q=x]').click(); PUB3.look(2.6, -0.12)"); await pg.wait_for_timeout(1500); await pg.screenshot(path='pub_room.png')
        await pg.evaluate("document.querySelector('#pub3 [data-q=out]').click()"); await pg.wait_for_timeout(400)
        out = json.loads(await pg.evaluate("JSON.stringify({on:PUB3.isOpen(), body:document.body.classList.contains('in-pub')})"))
        print(ok(not out['on'] and not out['body']), 'Gå ut lukker puben', out)
        # closing time throws you out
        await pg.evaluate("PUB3.open(); S.t = Math.round((Date.UTC(2027, 2, 4, 4) - EPOCH) / 6e4)"); await pg.wait_for_timeout(1600)
        print(ok(not await pg.evaluate("PUB3.isOpen()")), 'puben stenger klokka 03')
        # closing time in the middle of a hand at the card table (Jonas 09.12.2026): the hand is played out, no new one dealt, then out
        await pg.evaluate("window.__toasts = []; { const t0 = toast; toast = (m, ms) => { __toasts.push(m); return t0(m, ms); }; } S.cash = 50000; S.pk = null; S.t = Math.round((Date.UTC(2027, 2, 4, 2, 50) - EPOCH) / 6e4); PUB3.open(); PKR.fast(true); PKR.open(); PKR.sit(5000)")
        await pg.wait_for_timeout(1300)
        for n in range(400):
            st = json.loads(await pg.evaluate("JSON.stringify({turn:PKR.state.turn, done:PKR.state.done})"))
            if st['turn'] == 'me' and not st['done']: break
            if st['done']: await pg.evaluate("document.querySelector('#pk [data-k=next]').click()")
            await pg.wait_for_timeout(30)
        n0 = await pg.evaluate("S.pk.n || 0")
        await pg.evaluate("S.t = Math.round((Date.UTC(2027, 2, 4, 3, 5) - EPOCH) / 6e4)"); await pg.wait_for_timeout(1600)
        mid = json.loads(await pg.evaluate("JSON.stringify({pub:PUB3.isOpen(), on:PKR.state.on, inHand:typeof PKR.inHand === 'function' ? PKR.inHand() : null, done:PKR.state.done})"))
        for n in range(400):
            st = json.loads(await pg.evaluate("JSON.stringify({on:PKR.state.on, turn:PKR.state.turn, done:PKR.state.done})"))
            if not st['on'] or st['done']: break
            if st['turn'] == 'me': await pg.evaluate("PKR.play(document.querySelector('#pk [data-k=check]') ? 'check' : 'call')")
            await pg.wait_for_timeout(30)
        await pg.wait_for_timeout(1600)
        aft = json.loads(await pg.evaluate("JSON.stringify({pub:PUB3.isOpen(), on:PKR.state.on, cash:S.cash, sess:S.pk && S.pk.sess, n:S.pk.n || 0, net:S.pk.net, toasts:__toasts.filter(m => /stenger|Siste/.test(m))})"))
        tw = aft['toasts']
        print(ok(len(tw) == 3 and 'klokka 03' in tw[0] and tw[1].startswith('Siste hånd') and 'for i kveld' in tw[2]), 'siste runde ropes én gang klokka 02:30–03, «Siste hånd» én gang ved 03 midt i hånda, så «stenger for i kveld»', tw)
        print(ok(mid['pub'] and mid['on'] and mid['inHand'] and not mid['done'] and not aft['pub'] and not aft['on'] and aft['n'] == n0 + 1 and aft['cash'] == 50000 + aft['net'] and not aft['sess']),
              'klokka 03 midt i en hånd: hånda spilles ferdig (ingen ny deles), så stenger puben og økta gjøres opp med det som lå foran henne', {'mid': mid, 'after': aft, 'n0': n0})
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
