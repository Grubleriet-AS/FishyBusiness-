"""The life of the crew (core/14-crewlife.js del 2; docs/mannskap-plan.md): every hired person gets a family, a dream, savings that
start above nought and grow with what is earned, and a story; one whose savings reach the target gives notice by skipsarbeidsloven § 5-2 (Ø11.9: 14 days on probation, else a month), goes ashore
in port to a boat of their own (S.alumni), fishes out of the home port on the AIS (alumniStates) and is back at the exchange after a
year or two for a smaller share; time off with a date runs out by itself; a fall in a heavy sea puts someone ashore for weeks.
Without 3D. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400])
    if not c: bad.append(msg)

SETUP = """(() => { const b = S.boat; S.tut = 0; S.cash = 1e6; S.t = Math.round((Date.UTC(2027, 2, 12, 5, 30) - EPOCH) / 6e4); S.settings.autoOn = false; S.boatName = 'Testbåten';
  b.type = 'sjark'; applyVessel(); b.status = 'port'; b.port = 'husoy'; const q = portById('husoy'); b.pos = {x:q.p.x, y:q.p.y}; b.v = 0; S.plan = null; S.rest = null; S.alumni = [];
  S.crew = [Object.assign(genCrew(), {bi:false, off:false, fatigue:0, age:28, yrs:6}), Object.assign(genCrew(), {bi:false, off:false, fatigue:0, age:44, yrs:20})];
  S.crew.forEach(c => { c.job = null; delete c.life; }); S.crew[0].home = 'Tromsø'; S.crew[0].homePort = null; /* a home with no port in the game: the alumnus fishes out of the skipper's home port */ crewTick(S.t / 60);
  return S.crew.map(c => ({id:c.id, home:c.home, hp:c.homePort, life:c.life})); })()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        r = await pg.evaluate(SETUP)
        check(all(x['life'] and x['life']['fam'] and x['life']['goal'] in ('egenbat', 'skipper', 'ro') and x['life']['target'] >= 600000 and x['life']['story'] for x in r), 'everyone aboard has a family, a dream, a target and the first line of a story', r)
        check(all(0 < x['life']['saved'] <= round(0.7 * x['life']['target']) for x in r), 'the savings start above nought and below 70 % of the target (endowed progress)', [x['life']['saved'] for x in r])
        # earnings go to the savings; the best settlement is a line in the story
        r2 = await pg.evaluate("(() => { const c = S.crew[0], s0 = c.life.saved; lifeEarn(c, 20000); return {d:c.life.saved - s0, kids:c.life.fam === 'kids', story:c.life.story.map(q => q[1])}; })()")
        check(r2['d'] in (5000, 8000) and (r2['d'] == 5000) == r2['kids'] and any('Beste' in q for q in r2['story']), 'a settlement of 20 000 kr puts 40 % (25 % with children) in the savings, and the best one is in the story', r2)
        # the dream within reach: the week's notice on the next morning, the departure in port when it is up
        r3 = await pg.evaluate("""(() => { const c = S.crew[0]; c.life.goal = 'egenbat'; c.life.saved = c.life.target; c.life.fam = 'single'; const id = c.id, name = c.name;
          S.t += 1440; crewTick(S.t / 60); const notice = c.life.notice, n1 = S.crew.length;   // the morning after: the notice
          const end = c.opp && c.opp.end, frist = end && Math.round((end - S.t) / 1440);   // (Ø11.9: the notice of § 5-2)
          S.t = end - 1440; crewTick(S.t / 60); const n2 = S.crew.length;   // the day before it is up: still aboard
          S.boat.status = 'sailing'; S.t = end + 1; crewTick(S.t / 60); const n3 = S.crew.length;   // it is up, but at sea: stays till port
          S.boat.status = 'port'; S.t += 60; crewTick(S.t / 60);
          const a = (S.alumni || []).find(x => x.id === id); return {notice:notice != null && notice > 0 && notice === end, frist, n1, n2, n3, n4:S.crew.length, gone:!S.crew.some(x => x.id === id), alum:a && {boat:a.boat, hp:a.homePort, back:a.back > S.t + 300 * 1440, hasC:!!a.c, story:a.c && a.c.life && a.c.life.story.map(q => q[1])},
            msgs:S.msgs.slice(-4).map(m => m.from + ': ' + m.no)}; })()""")
        check(r3['notice'] and r3['frist'] in (14, 28, 29, 30, 31) and r3['n1'] == 2 and r3['n2'] == 2 and r3['n3'] == 2 and r3['n4'] == 1 and r3['gone'], 'the notice of § 5-2 is given (14 days on probation, else a month), and the hand goes ashore to a boat of their own in port when it is up, not at sea', r3)
        check(r3['alum'] and r3['alum']['boat'] and r3['alum']['back'] and r3['alum']['hasC'] and any('egen båt' in q for q in (r3['alum']['story'] or [])), 'the alumnus has a boat with a name, a return date a year or more on, and the story says so', r3['alum'])
        # the alumnus fishes out of the home port on the AIS (Senja grounds), and is quiet on Sunday (the hours by the clock: the game's
        # hour 0 is 06:00, EPOCH_HR)
        r4 = await pg.evaluate("""(() => { const a = S.alumni[0], out = [], D0 = Math.floor((S.t / 60 + EPOCH_HR) / 24) * 24 - EPOCH_HR; for (let d = 0; d < 7; d++){ const H0 = D0 + d * 24 + 10; const L = alumniStates(H0); out.push({wd:gDate(H0).getUTCDay(), n:L.length, st:L[0] && L[0].st, name:L[0] && L[0].name, land:L[0] ? (typeof isLand === 'function' ? isLand(L[0].p) : null) : null, id:L[0] && L[0].id}); }
          const night = alumniStates(D0 + 24 + 3).length, inAis = npcStates(D0 + 48 + 10).some(n => n.alum); return {out, night, inAis, g:a.g}; })()""")
        wk = [o for o in r4['out'] if o['wd'] != 0]; su = [o for o in r4['out'] if o['wd'] == 0]
        check(r4['g'] and all(o['n'] == 1 and o['st'] == 'fishing' for o in wk) and all(o['n'] == 0 for o in su) and r4['night'] == 0 and r4['inAis'], 'the alumnus fishes on a ground near home 07–15 on weekdays, not on Sunday or at night, and is among the AIS boats', r4)
        # back at the exchange after the years away, for a smaller share, with the story carried on
        r5 = await pg.evaluate("""(() => { const a = S.alumni[0], ask0 = a.c.ask; S.t = a.back + 60; S.bors = {pool:[], day:-1}; borsTick(S.t / 60); const c = S.bors.pool.find(x => x.id === a.id);
          return {back:!!c, left:S.alumni.length, ask:c && c.ask, ask0, story:c && c.life.story.map(q => q[1]).slice(-2)}; })()""")
        check(r5['back'] and r5['left'] == 0 and r5['ask'] < r5['ask0'] and any('Solgte' in q for q in (r5['story'] or [])), 'after the years away the old hand is back at the exchange for a smaller share, and the story says the boat was sold', r5)
        # time off with a date runs out by itself; a fall in a heavy sea puts someone ashore for weeks
        r6 = await pg.evaluate("""(() => { const c = S.crew[0]; lifeOff(c, 2, 'x', 'x', 'y', 'y'); const off1 = c.off; S.t += 1440; crewTick(S.t / 60); const off2 = c.off; S.t += 1440 + 60; crewTick(S.t / 60); const off3 = c.off;
          let hurt = 0; const r = Math.random; Math.random = () => 0; lifeInjury(c, 3.5); Math.random = r; hurt = c.off && c.offUntil > S.t + 13 * 1440; return {off1, off2, off3, hurt, story:c.life.story.map(q => q[1]).slice(-1)}; })()""")
        check(r6['off1'] and r6['off2'] and not r6['off3'], 'two days off run out by themselves', r6)
        check(r6['hurt'] and any('Skadet' in q for q in r6['story']), 'a fall on deck in a 3.5 m sea puts the hand ashore for two weeks or more', r6)
        # the small errands (steg 45a, errandHour): he asks (the message and the card's buttons in Mannskap), she says yes, puts in where he
        # asked, and the line is in his story with a week of learning a little faster; «Ikke nå» does no harm, and no asking again that week
        r7 = await pg.evaluate("""(() => { const b = S.boat, hp = portById('husoy'); S.alumni = []; S.cevt = null; S.tut = 0; S.settings.autoOn = false;
          const mk = () => Object.assign(genCrew(), {bi:false, biDays:null, off:false, fatigue:0, age:35, yrs:10, homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440});
          const A = mk(), B = mk(); delete A.opp; delete B.opp; S.crew = [A, B]; crewLife(A); crewLife(B);
          b.status = 'fishing'; b.port = null; b.errFrom = null; b.pos = {x:hp.p.x - 2, y:hp.p.y - 3}; S.plan = null; S.me = S.cur;   // (errFrom: not the harbour she just left, and the setup lay in Husøy)
          const D0 = Math.floor(S.t / 1440) * 1440; S.t = D0 + 1440 + 10 * 60 - (S.t % 60); S.t = Math.floor(S.t / 60) * 60; S.msgs = [];
          window.CREW_SEED = 7; const p0 = ERRAND.p; ERRAND.p = 1; WX_FORCE = {w:5, d:180}; crewTick(S.t / 60); ERRAND.p = p0; WX_FORCE = null;
          const who = S.crew.find(c => c.err); return {asked:!!who, k:who && who.err.k, id:who && who.id, other:who && S.crew.find(c => c !== who).id, msg:S.msgs.filter(m => who && m.from === who.name).map(m => m.no)}; })()""")
        check(r7['asked'] and r7['k'] in ('home', 'stop') and any('Mannskap' in m for m in r7['msg']), 'errand: one aboard asks, with a message saying where to answer', r7)
        await pg.evaluate("PHONE.open('mannskap')"); await pg.wait_for_timeout(400)
        btn = await pg.evaluate("id => [...document.querySelectorAll('[data-pa=cerr][data-id=\"' + id + '\"]')].map(e => e.dataset.o + ':' + e.innerText)", r7['id'])
        check(btn == ['yes:Ja', 'no:Ikke nå'], 'errand: the card in Mannskap has «Ja» and «Ikke nå»', btn)
        await pg.click('[data-pa=cerr][data-o=yes]'); await pg.wait_for_timeout(300)
        r8 = await pg.evaluate("""id => { const c = crewById(id), E = c.err, n0 = c.life.story.length, note = [...document.querySelectorAll('.ph-err')].map(e => e.innerText).join(' ');
          const b = S.boat, pt = portById(E.port); b.status = 'port'; b.port = E.port; b.pos = {x:pt.p.x, y:pt.p.y}; S.t += 60; crewTick(S.t / 60);
          const L = c.life; return {ok:E.ok, note, done:!c.err, line:L.story.length > n0 ? L.story[L.story.length - 1][1] : null, up:Math.round((L.errUp - S.t) / 1440), learn:errandLearn(c)}; }""", r7['id'])
        check(r8['ok'] and 'Legg til' in r8['note'] and r8['done'] and r8['line'] and ('innom' in r8['line'] or 'land' in r8['line']) and r8['up'] == 7 and abs(r8['learn'] - 1.05) < 1e-9,
              'errand: yes, the boat puts in where he asked, the line is in his story and he learns a little faster for seven days', r8)
        r9 = await pg.evaluate("""id => { const c = crewById(id), m0 = c.morale; c.err = {k:'off', port:null, why:['Ryggen trenger en dag uten løft.', 'x'], t0:S.t, ok:false}; crewLife(c).errT = S.t; refreshAll(); return m0; }""", r7['other'])
        await pg.wait_for_selector('[data-pa=cerr][data-o=no][data-id="%s"]' % r7['other'], timeout=5000)
        r10 = await pg.evaluate("""([id, _]) => { const c = crewById(id), m0 = c.morale, b0 = document.querySelector('[data-pa=cerr][data-o=no][data-id="' + id + '"]'); if (b0) b0.click();   // (clicked here, so no game minute runs between)
          const gone = !c.err, m1 = c.morale; const p0 = ERRAND.p; ERRAND.p = 1; WX_FORCE = {w:5, d:180}; S.boat.status = 'fishing'; S.boat.port = null;
          for (let h = 0; h < 48; h++){ S.t += 60; errandHour(S.t / 60); } ERRAND.p = p0; WX_FORCE = null; return {clicked:!!b0, gone, same:m1 === m0, again:!!c.err, btns:document.querySelectorAll('[data-pa=cerr]').length}; }""", [r7['other'], r9])
        check(r10['clicked'] and r10['gone'] and r10['same'] and not r10['again'], 'errand: «Ikke nå» costs nothing, and he does not ask again within the week', r10)
        # the apprentice (steg 45b, laerBors, laerSign, laerHour, laerAnswer): from ten years at sea a young one in the exchange, marked as an
        # apprentice and without haggling; hired through the button; after a string of nets he asks why, and the right answer on his card
        # lifts the skill and is a line in his story
        r11 = await pg.evaluate("""(() => { const b = S.boat, hp = portById('husoy'); S.crew = S.crew.slice(0, 1); S.cevt = null; S.tut = 0; b.status = 'port'; b.port = 'husoy'; b.pos = {x:hp.p.x, y:hp.p.y};
          S.fs = {p:fsNeed(10) + 1, rest:0, away:0}; S.bors = {pool:[], day:Math.floor((S.t / 60 + 6) / 24)}; const p0 = LAER.p; LAER.p = 1; const c = laerBors(S.bors); LAER.p = p0; S.msgs = S.msgs || [];
          return c && {id:c.id, age:c.age, lv:c.lv, ask:c.ask}; })()""")
        check(r11 and 18 <= r11['age'] <= 22 and r11['lv'] == 'lærling' and abs(r11['ask'] - 0.4) < 1e-9, 'apprentice: a young one stands in the exchange from ten years at sea, on 40 % of a share', r11)
        await pg.evaluate("PHONE.open('bors')"); await pg.wait_for_timeout(400)
        r12 = await pg.evaluate("""id => ({mark:[...document.querySelectorAll('.ph-laerb')].map(e => e.innerText).join(' '), hire:!!document.querySelector('[data-pa=bhire][data-id="' + id + '"]'), neg:!!document.querySelector('[data-pa=bneg][data-id="' + id + '"]')})""", r11['id'])
        check('Lærling' in r12['mark'] and r12['hire'] and not r12['neg'], 'apprentice: marked in the exchange, can be hired, no haggling over the share', r12)
        await pg.click('[data-pa=bhire][data-id="%s"]' % r11['id']); await pg.wait_for_timeout(300)
        r13 = await pg.evaluate("""id => { const c = crewById(id); if (!c) return null; const b = S.boat; b.status = 'fishing'; b.port = null; b.pos = {x:b.pos.x - 2, y:b.pos.y - 2}; S.me = S.cur;
          S.sets = [{id:'sl1', vid:S.cur, kind:'garn', n:4, tSet:S.t + 30, a:{x:b.pos.x, y:b.pos.y}, b:{x:b.pos.x + 0.3, y:b.pos.y}, acc:{}, dead:0, lost:null}]; S.t = Math.floor(S.t / 60) * 60 + 60;
          window.CREW_SEED = 3; laerHour(S.t / 60); return {t0:c.laer.t0 != null, k:c.laer.ask && c.laer.ask.k, o:c.laer.ask && c.laer.ask.o, g:c.gear.garn}; }""", r11['id'])
        check(r13 and r13['t0'] and r13['k'] == 'garn', 'apprentice: signed on, and after a string of nets he asks why', r13)
        await pg.evaluate("PHONE.open('mannskap')"); await pg.wait_for_timeout(400)
        btns = await pg.evaluate("id => [...document.querySelectorAll('[data-pa=claer][data-id=\"' + id + '\"]')].map(e => e.innerText)", r11['id'])
        check(len(btns) == 3, 'apprentice: his card in Mannskap has the question with three answers', btns)
        if r13 and r13['o']:
            await pg.click('[data-pa=claer][data-id="%s"][data-o="%d"]' % (r11['id'], r13['o'].index(0))); await pg.wait_for_timeout(300)
        r14 = await pg.evaluate("""id => { const c = crewById(id); return c && {ask:!!c.laer.ask, n:c.laer.n, g:c.gear.garn, line:c.life.story.slice(-1)[0][1], card:document.querySelectorAll('[data-pa=claer]').length, head:[...document.querySelectorAll('.ph-laer')].map(e => e.innerText).join(' ')}; }""", r11['id'])
        check(r14 and not r14['ask'] and r14['n'] == 1 and r13 and abs(r14['g'] - r13['g'] - 0.3) < 1e-9 and 'Lærte' in r14['line'] and r14['card'] == 0 and 'dag 1 av 90' in r14['head'],
              'apprentice: the right answer lifts his net skill by 0.3, is a line in his story, and the card shows day 1 of 90', r14)
        # Mannskapsstyring S1 (docs/planer/mannskapsstyring.md): the questions are found and answered where the crew is. An errand: the toast
        # has «Svar», which opens Om bord › Mannskap og drift with the question on top; «Ja» there answers it; the dot on «Om bord» comes with
        # the question and goes with the answer. The apprentice's question: «Svar» on the message in the phone's inbox, and the answer on the
        # card in the drawer. A question that runs out takes the dot with it. All taps are real clicks.
        dot = "!!document.querySelector('#dock [data-dk=beh] .dk-dot')"
        await pg.evaluate("(() => { PHONE.show(false); DOCK.close(); })()"); await pg.wait_for_timeout(200)
        s1 = await pg.evaluate("""(() => { const b = S.boat, hp = portById('husoy'); S.cevt = null; S.tut = 0; S.me = S.cur;
          const mk = () => Object.assign(genCrew(), {bi:false, biDays:null, off:false, fatigue:0, age:35, yrs:10, homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440});
          const A = mk(), B = mk(); delete A.opp; delete B.opp; S.crew = [A, B]; crewLife(A); crewLife(B); S.crew.forEach(c => { delete c.err; c.life.errT = -1e9; });
          b.status = 'fishing'; b.port = null; b.errFrom = null; b.pos = {x:hp.p.x - 2, y:hp.p.y - 3}; S.plan = null; S.t = Math.floor(S.t / 1440) * 1440 + 1440 + 10 * 60; refreshAll(); renderActs(); const d0 = """ + dot + """;
          window.CREW_SEED = 7; const p0 = ERRAND.p; ERRAND.p = 1; WX_FORCE = {w:5, d:180}; crewTick(S.t / 60); ERRAND.p = p0; WX_FORCE = null; refreshAll(); renderActs();
          const who = S.crew.find(c => c.err), t = document.getElementById('toast');
          return {d0, asked:!!who, id:who && who.id, dot:""" + dot + """, btn:(t.querySelector('.tst-btn') || {}).textContent || null, act:t.classList.contains('act') && t.classList.contains('on'), open:(typeof crewAskOpen === 'function' && crewAskOpen()), msg:S.msgs.slice(-1)[0].no}; })()""")
        check(not s1['d0'] and s1['asked'] and s1['open'] and s1['dot'] and s1['btn'] == 'Svar' and s1['act'] and 'Trykk Svar' in s1['msg'], 'S1: an errand asked: the toast has «Svar», the message says where, and «Om bord» has the dot', s1)
        if s1['btn']:
            await pg.click('#toast .tst-btn'); await pg.wait_for_timeout(400)
        s2 = await pg.evaluate("""id => { const dr = document.getElementById('drawerBody'), first = dr.querySelector('.ph-c.wk > .ph-card');
          return {page:DOCK.page, tab:(dr.querySelector('.ph-sub button.on') || {}).textContent, top:first && first.classList.contains('wk-ask'), btns:[...dr.querySelectorAll('.wk-ask [data-pa=cerr][data-id="' + id + '"]')].map(e => e.textContent),
            toastOff:!document.getElementById('toast').classList.contains('on')}; }""", s1['id'])
        check(s2['page'] == 'beholdning' and s2['tab'] == 'Mannskap og drift' and s2['top'] and s2['btns'] == ['Ja', 'Ikke nå'] and s2['toastOff'], 'S1: «Svar» opens Om bord › Mannskap og drift with the question on top, «Ja» and «Ikke nå»', s2)
        await pg.click('#drawerBody .wk-ask [data-pa=cerr][data-o=yes]'); await pg.wait_for_timeout(400)
        s3 = await pg.evaluate("id => { refreshAll(); renderActs(); const c = crewById(id); return {ok:!!(c.err && c.err.ok), card:!!document.querySelector('#drawerBody .wk-ask'), open:(typeof crewAskOpen === 'function' && crewAskOpen()), dot:" + dot + "}; }", s1['id'])
        check(s3['ok'] and not s3['card'] and not s3['open'] and not s3['dot'], 'S1: «Ja» in the drawer answers it: the card goes, and the dot with it', s3)
        # the apprentice's question, answered from the message in the phone
        await pg.evaluate("DOCK.close()")
        s4 = await pg.evaluate("""(() => { const c = S.crew[0]; c.laer = {t0:S.t - 1440, n:0, q:[]}; c.lv = 'lærling'; window.CREW_SEED = 3; laerAsk(c, 'garn'); refreshAll(); renderActs();
          return {id:c.id, o:c.laer.ask.o, dot:""" + dot + """, open:(typeof crewAskOpen === 'function' && crewAskOpen())}; })()""")
        await pg.evaluate("PHONE.open('meld')"); await pg.wait_for_timeout(400)
        s5 = await pg.evaluate("[...document.querySelectorAll('#phone .ph-msg [data-pa=open][data-a=arbeid]')].map(e => e.textContent)")
        check(s4['dot'] and s4['open'] and s5 == ['Svar'], 'S1: the apprentice asks: the dot, and «Svar» on his message in the inbox (only on the one still open)', [s4, s5])
        if s5:
            await pg.click('#phone .ph-msg [data-pa=open][data-a=arbeid]'); await pg.wait_for_timeout(500)
        s6 = await pg.evaluate("id => ({phone:PHONE.isOpen(), page:DOCK.page, btns:document.querySelectorAll('#drawerBody .wk-ask [data-pa=claer][data-id=\"' + id + '\"]').length})", s4['id'])
        check(not s6['phone'] and s6['page'] == 'beholdning' and s6['btns'] == 3, 'S1: «Svar» in the inbox closes the phone and opens the drawer on his question, three answers', s6)
        if s6['btns']:
            await pg.click('#drawerBody .wk-ask [data-pa=claer][data-id="%s"][data-o="%d"]' % (s4['id'], s4['o'].index(0))); await pg.wait_for_timeout(400)
        s7 = await pg.evaluate("id => { refreshAll(); renderActs(); const c = crewById(id); return {ask:!!c.laer.ask, n:c.laer.n, card:!!document.querySelector('#drawerBody .wk-ask'), dot:" + dot + "}; }", s4['id'])
        check(not s7['ask'] and s7['n'] == 1 and not s7['card'] and not s7['dot'], 'S1: his answer given in the drawer: the question and the dot are gone', s7)
        # a question that runs out takes the dot with it
        s8 = await pg.evaluate("""(() => { DOCK.close(); const c = S.crew[0]; c.laer.qT = -1e9; window.CREW_SEED = 3; laerAsk(c, 'garn'); refreshAll(); renderActs(); const d1 = """ + dot + """;
          c.laer.ask.t0 -= LAER.life + 60; laerHour(S.t / 60); refreshAll(); renderActs(); return {d1, ask:!!c.laer.ask, d2:""" + dot + """}; })()""")
        check(s8['d1'] and not s8['ask'] and not s8['d2'], 'S1: a question that runs out takes the dot with it', s8)
        # (the kontroll 09.12.2026, A) a question waits and the operations plan is stopped (its own dot): «Svar» lands on the question on
        # top, not on the plan under the crew
        s9 = await pg.evaluate("""(() => { const c = S.crew[0]; c.laer.qT = -1e9; window.CREW_SEED = 3; laerAsk(c, 'garn'); const o0 = S.ops;
          S.ops = Object.assign(plan2New({v:DRV3}), {on:false, stop:'test'}); refreshAll(); renderActs(); DOCK.open('arbeid'); const dr = document.getElementById('drawerBody'), q = dr.querySelector('.wk-ask');
          const r = q && q.getBoundingClientRect(), R = dr.getBoundingClientRect(), out = {plan:!!dr.querySelector('.dr-page'), seen:!!r && r.top >= R.top - 1 && r.top < R.bottom, st:dr.scrollTop};
          S.ops = o0; delete c.laer.ask; DOCK.close(); refreshAll(); return out; })()""")
        check(s9['plan'] and s9['seen'] and s9['st'] == 0, 'S1: with the plan stopped as well, «Svar» brings up the question on top, not the plan', s9)
        # (the kontroll 09.12.2026, B) a question on another boat of the fleet, asked while the fleet loop is on her: no «Svar», and the
        # message points to the Mannskap app (which has the boat chooser), not to Om bord, which is the boat you follow
        s10 = await pg.evaluate("""(() => { toastClear(); const v = {id:'vS1'}; storeVessel(v); S.fleet.push(v); let n0 = S.msgs.length;
          onVessel(v, () => { const c = Object.assign(genCrew(), {homePort:'husoy', home:'Husøy', hiredT:S.t - 30 * 1440}); crewLife(c); S.crew = [c]; c.laer = {t0:S.t - 1440, n:0, q:[]}; c.lv = 'lærling'; window.CREW_SEED = 3; laerAsk(c, 'garn'); });
          const m = S.msgs.slice(-1)[0], t = document.getElementById('toast'); S.fleet = S.fleet.filter(x => x !== v); refreshAll(); renderActs();
          return {n:S.msgs.length - n0, ask:!!m.ask, open:msgAskOpen(m), btn:!!t.querySelector('.tst-btn'), txt:m.no.slice(-40), dot:""" + dot + """}; })()""")
        check(s10['n'] == 1 and not s10['ask'] and not s10['open'] and not s10['btn'] and 'under Mannskap' in s10['txt'] and not s10['dot'],
              'S1: a question on another boat of the fleet: no «Svar», the message points to the Mannskap app', s10)
        check(not errs, 'no page errors', errs[:3])
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
