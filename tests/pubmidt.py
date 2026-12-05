# Puben 2 P5, punkt 1-3 (steg 195; ui/09b-pub.js, ui/09c-pubsoc.js, supabase/migrations/20261204140000_pub_midtpunkt.sql): the pub as
# the harbour's middle. With a stand-in for the database (window.cloudRpc), as the fiskarlag's board in pubtest:
#  1. «Kveldens skrøne»: the game sends its week's biggest fish when it enters (pub_brag_put with the week, species, weight and boat), the
#     wall behind the bar is painted from pub_brag_get (the board's texture carries the boat's name), the spot opens the panel, «Skål»
#     sends pub_brag_toast once for another's fish, never for one's own; the toasts to one's own fish come as a message once.
#  2. A round on everyone: 120 kr for each other player in the pub (rtPubIds), from the spending account, once an evening, a greeting
#     k 6 to each through pub_greet; one who receives it hears «… spanderte en runde på alle i puben».
#  3. The live quiz, Friday 20:00 game time: before it the board says when; at 20:00 the first question is on the chalkboard and in the
#     panel, an answer goes to pub_live_answer with the question's number, the others' answers come from pub_live_get, and once the
#     question has closed the right answer is marked and 400 kr paid once; after the five the evening's best stand on the board.
# Screenshots of the wall, the round's panel and the chalkboard in both formats (pubmidt_*.png).
import asyncio, json, re
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = r"""(() => {
  window.CALLS = []; const q = portById(S.boat.port);
  window.BRAG = [{id:'aaaaaaaaaa', user:'Kari_Kyst', boat:'Måken', sp:'kveite', kg:84.2, sk:3, mine:false, me:false},
                 {id:'bbbbbbbbbb', user:'', boat:'Havbris', sp:'torsk', kg:18.4, sk:1, mine:false, me:true},
                 {id:'cccccccccc', user:'Per', boat:'Von', sp:'sei', kg:12.1, sk:0, mine:false, me:false}];
  window.LIVE = [];
  window.cloudRpc = async (fn, a) => { CALLS.push([fn, a]);
    if (fn === 'pub_brag_get') return BRAG; if (fn === 'pub_brag_put' || fn === 'pub_brag_toast' || fn === 'pub_greet') return 'ok';
    if (fn === 'pub_live_answer'){ LIVE.push({id:'bbbbbbbbbb', user:'', q:a.q, k:a.k, me:true}); return 'ok'; }
    if (fn === 'pub_live_get') return LIVE; if (fn === 'pub_greets_get') return window.GREETS || []; return null; };
  CLOUD.on = true; CLOUD.user = 'u1'; CLOUD.guest = false;
  window.rtPubIds = () => ['aaaaaaaaaa', 'cccccccccc'];
})()"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # a Wednesday evening in week w, in a harbour with a receiver; the week's biggest fish is a cod of 18.4 kg
        await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.pubSoc = {}; const w = weekOf(S.t / 60) + 1; S.t = Math.round((w * 168 + 62) * 60);
          const q = PORTS.find(x => x.mottak && x.id === S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p};
          S.boatName = 'Havbris'; S.uke = {big:{w, sp:'torsk', kg:18.4}, seen:-1}; renderActs(); })()""")
        await pg.evaluate(MOCK)
        await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})"); await pg.wait_for_timeout(2500)
        clk = await pg.evaluate("(document.querySelector('#pub3 .pb-t small') || {}).textContent || ''")
        print(ok(clk.startswith('20:0')), 'klokka i puben viser spilltida (onsdag 20:00, ikke seks timer bak)', clk)
        put = json.loads(await pg.evaluate("JSON.stringify({on:PUB3.isOpen(), put:CALLS.filter(c => c[0] === 'pub_brag_put').map(c => c[1]), get:CALLS.filter(c => c[0] === 'pub_brag_get').map(c => c[1]), w:weekOf(S.t / 60), port:S.boat.port})"))
        print(ok(put['on'] and put['put'] == [{'wk': put['w'], 'fish': 'torsk', 'weight': 18.4, 'boatname': 'Havbris'}]), 'skrøna: ukas største fisk sendes når puben åpnes (uke, art, vekt, båt)', put['put'])
        print(ok(put['get'] and put['get'][0]['wk'] == put['w'] and put['port'] in put['get'][0]['ports']), 'skrøna: veggen hentes for havna og uka', put['get'][:1])
        # the wall behind the bar, looked at
        await pg.evaluate("PUB3.openSpot('brag'); document.querySelector('#pub3 [data-q=x]') && document.querySelector('#pub3 [data-q=x]').click()"); await pg.wait_for_timeout(1500)
        wl = json.loads(await pg.evaluate("JSON.stringify({w:PUB3.walls.brag || null, rows:PUBSOC.bragRows().map(r => r.boat), spot:(PUB3.anchors.spots || []).some(s => s[0] === 'brag')})"))
        print(ok(wl['w'] and wl['w']['drawn'] and 'Måken' in (wl['w']['sig'] or '') and wl['rows'][:2] == ['Måken', 'Havbris'] and wl['spot']), 'skrøna: veggen bak disken er malt med båtene, og har et trykkpunkt', wl)
        await pg.screenshot(path='pubmidt_skrone_liggende.png')
        # the panel and «Skål»
        await pg.evaluate("PUB3.openSpot('brag')"); await pg.wait_for_timeout(500)
        pn = json.loads(await pg.evaluate("JSON.stringify({p:PUB3.panel, txt:document.querySelector('#pub3 .pb-panel').textContent, a:!!document.querySelector('#pub3 [data-q=\"sk:aaaaaaaaaa\"]'), me:!!document.querySelector('#pub3 [data-q=\"sk:bbbbbbbbbb\"]')})"))
        print(ok(pn['p'] == 'brag' and 'Måken' in pn['txt'] and pn['a'] and not pn['me']), 'skrøna: panelet viser veggen med skål-knapp, ikke for egen fisk', {k: pn[k] for k in ('p', 'a', 'me')})
        await pg.screenshot(path='pubmidt_skrone_panel_liggende.png')
        await pg.evaluate("document.querySelector('#pub3 [data-q=\"sk:aaaaaaaaaa\"]').click()"); await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('#pub3 [data-q=\"sk:aaaaaaaaaa\"]') && document.querySelector('#pub3 [data-q=\"sk:aaaaaaaaaa\"]').click()"); await pg.wait_for_timeout(300)
        sk = json.loads(await pg.evaluate("JSON.stringify({t:CALLS.filter(c => c[0] === 'pub_brag_toast').map(c => c[1]), dis:(document.querySelector('#pub3 [data-q=\"sk:aaaaaaaaaa\"]') || {}).disabled, row:PUBSOC.bragRows()[0]})"))
        print(ok(sk['t'] == [{'target': 'aaaaaaaaaa', 'wk': put['w']}] and sk['dis'] and sk['row']['sk'] == 4 and sk['row']['mine']), 'skrøna: «Skål» sendes én gang, telles og knappen blir grå', sk['t'])
        mg = await pg.evaluate("S.msgs.filter(m => /skålt for fisken din/.test(m.no)).map(m => m.no)")
        print(ok(len(mg) == 1 and mg[0].startswith('1 har skålt')), 'skrøna: skålene for egen fisk kommer som én melding', mg)
        # the cash is untouched by the wall
        c0 = await pg.evaluate("S.cash")
        print(ok(c0 == 50000), 'skrøna: ingen penger', c0)
        # 2. a round on everyone, from the bartender's panel
        await pg.evaluate("PUB3.openSpot('bartender')"); await pg.wait_for_timeout(500)
        b0 = json.loads(await pg.evaluate("JSON.stringify({b:!!document.querySelector('#pub3 [data-q=roundall]'), dis:(document.querySelector('#pub3 [data-q=roundall]') || {}).disabled, txt:(document.querySelector('#pub3 [data-q=roundall]') || {}).textContent})"))
        await pg.screenshot(path='pubmidt_runde_liggende.png')
        await pg.evaluate("document.querySelector('#pub3 [data-q=roundall]').click()"); await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('#pub3 [data-q=roundall]') && document.querySelector('#pub3 [data-q=roundall]').click()"); await pg.wait_for_timeout(300)
        rd = json.loads(await pg.evaluate("JSON.stringify({cash:S.cash, g:CALLS.filter(c => c[0] === 'pub_greet').map(c => [c[1].target, c[1].k]), dis:(document.querySelector('#pub3 [data-q=roundall]') || {}).disabled, e:S.pubSoc.roundE === pubEvening(S.t / 60), haill:S.haill, msg:S.msgs.slice(-1)[0].no})"))
        print(ok(b0['b'] and not b0['dis'] and '240' in b0['txt'].replace(' ', '').replace(' ', '')), 'runden: knappen viser prisen for to i puben', b0)
        print(ok(rd['cash'] == 50000 - 240 and sorted(rd['g']) == [['aaaaaaaaaa', 6], ['cccccccccc', 6]] and rd['dis'] and rd['e']), 'runden: 120 kr per person, én hilsen k 6 til hver, én gang i kvelden', rd)
        # one who receives it
        await pg.evaluate("window.GREETS = [{from:'Kari_Kyst', id:'aaaaaaaaaa', k:6, port:'', age:5}]; PUBSOC._g.at = 0; PUBSOC.greetFetch()"); await pg.wait_for_timeout(400)
        rc = await pg.evaluate("S.msgs.filter(m => /spanderte en runde på alle/.test(m.no) && /Kari/.test(m.no)).map(m => m.no)")
        print(ok(rc == ['Kari_Kyst spanderte en runde på alle i puben.']), 'runden: den som får den, hører hvem som spanderte', rc)
        # portrait: the wall and the round's panel
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(800)
        await pg.evaluate("PUB3.openSpot('bartender')"); await pg.wait_for_timeout(500); await pg.screenshot(path='pubmidt_runde_staaende.png')
        await pg.evaluate("PUB3.openSpot('brag')"); await pg.wait_for_timeout(500); await pg.screenshot(path='pubmidt_skrone_panel_staaende.png')
        await pg.evaluate("document.querySelector('#pub3 [data-q=x]').click()"); await pg.wait_for_timeout(1500); await pg.screenshot(path='pubmidt_skrone_staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(800)
        # 3. the live quiz: Friday 19:00 (before), 20:00 (question 1 open), 20:05 (closed), 20:31 (after)
        F = "weekOf(S.t / 60) * 168 + 110"
        await pg.evaluate("S.t = Math.round((%s - 1) * 60); PUB3.openSpot('quiz')" % F); await pg.wait_for_timeout(1600)
        pre = json.loads(await pg.evaluate("JSON.stringify({n:PUBSOC.liveNow(), b:PUBSOC.liveBoard(), w:PUB3.walls.chalk || null, txt:document.querySelector('#pub3 .pb-panel').textContent})"))
        pre['s'] = await pg.evaluate("(PUB3.walls.slate || {}).drawn || false")
        print(ok(pre['n'] and pre['n']['ph'] == 'pre' and pre['w'] and pre['w']['drawn'] and pre['s'] and re.match(r'^om (10:00|[0-9]:[0-5][0-9])$', pre['b']['lines'][1]) and 'Live-quiz' in pre['txt']), 'quizen: en time før står det på tavla og i panelet når den går', pre['b'])
        await pg.evaluate("S.t = Math.round((%s + 0.005) * 60) ; PUB3.openSpot('quiz')" % F); await pg.wait_for_timeout(1600)
        q1 = json.loads(await pg.evaluate("""JSON.stringify((() => { const w = weekOf(S.t / 60), set = PUBSOC.liveSet(w), q = PUBSOC.QUIZ[set[0]];
          return {n:PUBSOC.liveNow(), b:PUBSOC.liveBoard(), q:q[0][0], right:q[2], own:PUBSOC.quizSet(w), set, btn:document.querySelectorAll('#pub3 [data-q^=\"lq:\"]').length, w:PUB3.walls.chalk}; })())"""))
        print(ok(q1['n']['ph'] == 'q' and q1['n']['i'] == 0 and q1['n']['open'] and q1['b']['q'] == q1['q'] and q1['btn'] == 3 and q1['w']['drawn'] and not set(q1['own']) & set(q1['set']) and len(set(q1['set'])) == 5),
              'quizen: kl. 20 står spørsmål 1 på tavla og i panelet, fem andre enn ukas egne', {'q': q1['q'], 'n': q1['n']})
        await pg.evaluate("PUB3.openSpot('slate')"); await pg.wait_for_timeout(300)
        sl = json.loads(await pg.evaluate("JSON.stringify({p:PUB3.panel, lab:(() => { const b = document.querySelector('#pub3 .pb-lab [data-s=slate]'); return !!b; })(), q:/Spørsmål 1 av 5/.test(document.querySelector('#pub3 .pb-panel').textContent)})"))
        print(ok(sl['p'] == 'quiz' and sl['q']), 'quizen: tavla bak disken åpner quizpanelet', sl)
        await pg.evaluate("document.querySelector('#pub3 [data-q=x]').click()"); await pg.wait_for_timeout(1500); await pg.screenshot(path='pubmidt_quiz_tavle_liggende.png')
        await pg.evaluate("PUB3.openSpot('quiz')"); await pg.wait_for_timeout(500)
        # (kontrollen 04.12.2026) the panel is not drawn again every second: the button under the finger stays the same element
        keep = await pg.evaluate("(async () => { const b = document.querySelector('#pub3 [data-q^=\"lq:\"]'); await new Promise(r => setTimeout(r, 2600)); return !!b && b.isConnected; })()")
        print(ok(keep), 'quizen: panelet tegnes ikke på nytt hvert sekund, så knappen under fingeren står', keep)
        # (kontrollen 04.12.2026) in the shared world the evening is read from the world's clock to the second, not the game's whole minute
        wt = await pg.evaluate("(() => { const H = %s + 0.0123, on = WCLOCK.on, off = WCLOCK.off; WCLOCK.on = true; WCLOCK.off = WORLD_T0 + H * 600000 - Date.now(); const n = PUBSOC.liveNow(); WCLOCK.on = on; WCLOCK.off = off; return n; })()" % F)
        print(ok(wt and wt['i'] == 0 and wt['open'] and wt['left'] == 38), 'quizen: i den felles verdenen leses klokka på sekundet (38 s igjen, ikke i steg på 10)', wt)
        c1 = await pg.evaluate("S.cash")
        await pg.evaluate("window.LIVE.push({id:'aaaaaaaaaa', user:'Kari_Kyst', q:0, k:%d, me:false}, {id:'cccccccccc', user:'Per', q:0, k:%d, me:false}); document.querySelector('#pub3 [data-q=\"lq:%d\"]').click()" % (q1['right'], (q1['right'] + 1) % 3, q1['right'])); await pg.wait_for_timeout(1500)
        an = json.loads(await pg.evaluate("JSON.stringify({a:CALLS.filter(c => c[0] === 'pub_live_answer').map(c => c[1]), mine:S.pubSoc.live && S.pubSoc.live.a, cash:S.cash, foot:PUBSOC.liveBoard().foot, dis:[...document.querySelectorAll('#pub3 [data-q^=\"lq:\"]')].every(b => b.disabled)})"))
        print(ok(len(an['a']) == 1 and an['a'][0]['q'] == 0 and an['a'][0]['k'] == q1['right'] and an['a'][0]['room'] and an['mine'] == {'0': q1['right']} and an['cash'] == c1 and an['dis'] and '3 har svart' in an['foot']),
              'quizen: svaret går til serveren med spørsmålets nummer, de andres svar telles, ingen penger før det er stengt', an)
        await pg.screenshot(path='pubmidt_quiz_panel_liggende.png')
        await pg.evaluate("S.t = Math.round((%s + 0.085) * 60); PUB3.openSpot('quiz')" % F); await pg.wait_for_timeout(2200)
        cl = json.loads(await pg.evaluate("JSON.stringify({b:PUBSOC.liveBoard(), cash:S.cash, paid:S.pubSoc.live.paid, sc:PUBSOC.liveScores(weekOf(S.t / 60)), txt:document.querySelector('#pub3 .pb-panel').textContent})"))
        await pg.evaluate("PUBSOC.liveTick(); PUBSOC.liveTick()")
        c2 = await pg.evaluate("S.cash")
        print(ok(cl['b']['right'] == q1['right'] and cl['cash'] == c1 + 400 and c2 == cl['cash'] and cl['paid'] == {'0': 1} and [e['n'] for e in cl['sc']] == [1, 1, 0] and 'Riktig' in cl['txt']),
              'quizen: når spørsmålet er stengt, er riktig svar merket, 400 kr betalt én gang og poengene telt', {k: cl[k] for k in ('cash', 'paid', 'sc')})
        await pg.evaluate("document.querySelector('#pub3 [data-q=x]').click()"); await pg.wait_for_timeout(1500); await pg.screenshot(path='pubmidt_quiz_svar_liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(800)
        await pg.evaluate("S.t = Math.round((%s + 0.105) * 60); PUB3.openSpot('slate'); document.querySelector('#pub3 [data-q=x]').click()" % F); await pg.wait_for_timeout(1500); await pg.screenshot(path='pubmidt_quiz_tavle_staaende.png')
        await pg.evaluate("PUB3.openSpot('quiz')"); await pg.wait_for_timeout(500); await pg.screenshot(path='pubmidt_quiz_panel_staaende.png')
        await pg.evaluate("S.t = Math.round((%s + 0.6) * 60); document.querySelector('#pub3 [data-q=x]').click()" % F); await pg.wait_for_timeout(1500)
        po = json.loads(await pg.evaluate("JSON.stringify({b:PUBSOC.liveBoard(), n:PUBSOC.liveNow()})"))
        print(ok(po['n']['ph'] == 'post' and po['b']['lines'][0].startswith('1. ')), 'quizen: etterpå står kveldens beste på tavla', po['b'])
        await pg.screenshot(path='pubmidt_quiz_slutt_staaende.png')
        await pg.evaluate("S.t = Math.round((%s + 2) * 60)" % F); await pg.wait_for_timeout(1500)
        gone = await pg.evaluate("PUBSOC.liveBoard() === null && !(PUB3.walls.chalk || {}).drawn && !(PUB3.walls.slate || {}).drawn && (document.querySelector('#pub3 .pb-lab [data-s=slate]') || {style:{}}).style.display === 'none'")
        print(ok(gone), 'quizen: tavla er som før når kvelden er over', gone)
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
