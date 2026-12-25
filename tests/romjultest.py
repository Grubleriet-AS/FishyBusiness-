"""Romjula 2026 (steg 270, docs/planer/romjul.md; core/03t-tilbud.js, ui/10ia-romjul.js, ui/phone/01-haill-fiske-service.js kbShop,
ui/10i-shop.js shopThanks): the calendar's window and card (a hatch is opened once on its day and gives the gift of the plan, a guest
is asked to register, and the server's answers are followed), the starter pack (its card, what it gives, the yard's and the hop's
lines, gone after the purchase) and the Christmas edition of Sjøværspakken (in the place of the usual pack till its end).
The dates are fixed (unit test butikk.test.mjs, tests/sqltest.py); here they are moved round the test's own «now», so the test says
the same on any day. The tests' games have the offers off («bw0»), and the first check is that Kaiboden then is as before.
In both formats, with pictures to tests/out/ (romjul-*.png). Prints OK or FEIL."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''))


# the calendar moved so that hatch number i (0..8) is today's, and the hatches before it are opened or not
DAY = "(i, opened) => { JUL.off = false; JUL.from = worldNow() - 864e5 * (i + 1); JUL.until = worldNow() + 864e5 * 20; JUL.luker.forEach((l, k) => { l.d = julDag(worldNow() + (k - i) * 864e5); }); localStorage.setItem('kyst_jul_luker', JSON.stringify(JUL.luker.filter((l, k) => opened.includes(k)).map(l => l.d))); }"
STATE = "{h:(S.haillInv || {}).haill || 0, k:(trimRec(S.boat) || {}).k || null, trim:Math.round(trimLeft(S.boat) / GAME_RATE), skip:skipOn() ? Math.round(skipLeft() / GAME_RATE) : 0, yard:S.yardCredit || 0, flagg:!!(S.cos && S.cos.flagg)}"
SHUT = "document.getElementById('modal').hidden = true"


async def one(br, name, w, h):
    pg = await br.new_page(viewport={'width': w, 'height': h}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    J = lambda js: pg.evaluate('JSON.stringify(' + js + ')')

    async def jj(js): return json.loads(await J(js))

    async def drain():
        # (the confirmations wait for each other, 2 s apart: closed until none has come for 5 s)
        quiet = 0
        while quiet < 5:
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("!document.getElementById('modal').hidden"): await pg.evaluate(SHUT); quiet = 0
            else: quiet += 1
    await pg.evaluate("localStorage.removeItem('kyst_jul_luker'); localStorage.removeItem('kyst_jul_sett'); S.intro = S.intro || 1; S.haillFree = true; if (typeof icAtlas === 'function') icAtlas()")
    # the tests' games: nothing of it shows, and Kaiboden has the usual pack alone
    await pg.evaluate("PHONE.open('trim')"); await pg.wait_for_timeout(400)
    r = await jj("{kort:!!document.querySelector('.jul-kort'), tilbud:document.querySelectorAll('.kbs-hero.tilbud').length, hero:document.querySelectorAll('.kbs-hero').length, off:JUL.off, venter:!!julVenter(), jul:julPakkeOn(), start:startOn()}")
    check(r == {'kort': False, 'tilbud': 0, 'hero': 1, 'off': True, 'venter': False, 'jul': False, 'start': False}, name + ': i testenes spill (bw0) vises verken kalenderen, Startpakken eller juleutgaven, og Sjøværspakken står som før', r)
    await pg.evaluate("PHONE.show(false)")

    # ---- the calendar: the first day ----
    await pg.evaluate("(%s)(0, [])" % DAY)
    await pg.wait_for_function("document.getElementById('kbBtn').classList.contains('kb-ny')", timeout=30000)
    await pg.wait_for_function("!!document.querySelector('#modal:not([hidden]) .julv')", timeout=15000)
    m = await jj("(() => { const m = document.getElementById('modal'), b = m.querySelector('#julGo'), r = b.getBoundingClientRect(); return {txt:m.textContent, btnH:Math.round(r.height), sett:localStorage.getItem('kyst_jul_sett') === JUL.luker[0].d}; })()")
    check(all(x in m['txt'] for x in ('Romjulskalenderen', 'Luke 1 av 9', 'God jul!', 'En gratis luke hver dag til og med fredag 1.1', 'Åpne luka', 'Senere')) and 'kr' not in m['txt'] and m['btnH'] >= 48 and m['sett'],
          name + ': vinduet kommer én gang for dagens luke, med dagens linje og uten et ord om kjøp eller pris', m)
    check('Åpner du 6 luker, er juleflagget ditt.' in m['txt'], name + ': vinduet sier at seks luker gir juleflagget (steg 271)', m['txt'][-160:])
    await pg.screenshot(path=os.path.join(OUT, 'romjul-vindu-%s.png' % name))
    s0 = await jj(STATE)
    await pg.evaluate("document.getElementById('julGo').click()")
    await pg.wait_for_function("!!document.querySelector('#modal:not([hidden]) .shoprc')", timeout=8000)
    s1 = await jj(STATE); t = await pg.evaluate("document.getElementById('modal').textContent")
    check(s1['k'] == 't2' and s1['trim'] == 2 and 'En gave fra Det Store Blå' in t and 'Turbotrim' in t and '29 kr' not in t, name + ': luka 24.12 gir Turbotrim i 2 timer, kvittert som en gave uten pris', [s0, s1, t[:160]])
    await pg.screenshot(path=os.path.join(OUT, 'romjul-gave-%s.png' % name))
    await pg.evaluate(SHUT); await pg.wait_for_timeout(9000)   # (two ticks of the window's clock)
    d = await jj("{again:!!document.querySelector('#modal:not([hidden]) .julv'), dot:document.getElementById('kbBtn').classList.contains('kb-ny'), venter:!!julVenter()}")
    await pg.wait_for_function("!document.getElementById('kbBtn').classList.contains('kb-ny')", timeout=30000)
    check(not d['again'] and not d['venter'], name + ': en åpnet luke kan ikke åpnes igjen, vinduet kommer ikke på nytt, og gullprikken går bort', d)
    # the card at the top of Kaiboden (Kaiboden opens on the shop's tab while the calendar runs, also with haill in store)
    await pg.evaluate("S.haillInv = Object.assign({haill:0, luksus:0}, S.haillInv); S.haillInv.haill += 2; PHONE.open('kaiboden')"); await pg.wait_for_timeout(500)
    c = await jj("(() => { const k = document.querySelector('.jul-kort'), b = document.querySelector('.ph-body, .phone') , r = k && k.getBoundingClientRect(); return {on:!!k, first:!!k && !k.previousElementSibling, n:k ? k.querySelectorAll('.jul-l').length : 0, apen:k ? k.querySelectorAll('.jul-l.apen').length : 0, btn:!!document.querySelector('.jul-go'), txt:k ? k.textContent : '', inside:!!r && r.left >= 0 && r.right <= innerWidth + 1}; })()")
    check(c['on'] and c['n'] == 9 and c['apen'] == 1 and not c['btn'] and c['inside'] and all(x in c['txt'] for x in ('Romjulskalenderen', 'Du har åpnet 1 av 9', 'Dagens luke er åpnet: Turbotrim i 2 timer', 'Ny luke i morgen')), name + ': kortet i Kaiboden har ni luker, den åpnede krysset av, og sier at ny luke kommer i morgen', c)
    # Juleflagget (steg 271): the card says how many hatches are missing, with the flag's picture; an account that can no longer reach
    # six in the days left is told nothing about it
    f1 = await jj("(() => { const e = document.querySelector('.jul-kort .jul-flagg'), r = e && e.getBoundingClientRect(), im = e && e.querySelector('img'); return {txt:e ? e.textContent : '', img:!!im && im.naturalWidth > 0, inside:!!r && r.left >= 0 && r.right <= innerWidth + 1, own:PAINT.owned('julflagg'), late:[julFlaggLinje([], JUL.luker[3].d).includes('Du mangler 6 luker'), julFlaggLinje([], JUL.luker[4].d), julFlaggLinje([JUL.luker[0].d], JUL.luker[4].d).includes('Du mangler 5 luker')]}; })()")
    check('Åpne 6 luker, så er juleflagget ditt' in f1['txt'] and 'Du mangler 5 luker' in f1['txt'] and f1['img'] and f1['inside'] and not f1['own'] and f1['late'] == [True, '', True],
          name + ': kortet sier hvor mange luker som mangler til juleflagget, med bilde av det, og sier ingenting om flagget til den som ikke lenger kan nå seks', f1)
    # ---- the next day: the card's own button, and each of the other gifts ----
    await pg.evaluate("(%s)(1, [0]); PHONE.render()" % DAY); await pg.wait_for_timeout(300)
    b = await jj("(() => { const b = document.querySelector('.jul-go'), r = b && b.getBoundingClientRect(), k = document.querySelector('.jul-kort'); return {on:!!b, h:r ? Math.round(r.height) : 0, idag:k.querySelectorAll('.jul-l.idag').length, txt:k.textContent}; })()")
    check(b['on'] and b['h'] >= 48 and b['idag'] == 1 and 'Første juledag' in b['txt'] and 'Åpne dagens luke' in b['txt'], name + ': neste dag har kortet dagens linje og knappen «Åpne dagens luke», minst 48 px høy', b)
    await pg.wait_for_timeout(600)
    await pg.screenshot(path=os.path.join(OUT, 'romjul-kort-%s.png' % name))
    s1 = await jj(STATE); await pg.evaluate("document.querySelector('.jul-l.idag').click()"); await pg.wait_for_timeout(700)   # (the day's own cell is a button too)
    s2 = await jj(STATE); await pg.evaluate("julApne()"); await pg.wait_for_timeout(300); s2b = await jj(STATE)
    check(s2['h'] - s1['h'] == 1 and s2b == s2 and not await pg.evaluate("!!document.querySelector('.jul-go')"), name + ': luka 25.12 gir 1 haill, og et trykk til gir ingenting', [s1, s2, s2b])
    await pg.evaluate(SHUT)
    fs = []
    for i in range(2, 9):
        await pg.evaluate("(%s)(%d, %s); julApne(); %s" % (DAY, i, json.dumps(list(range(i))), SHUT)); await pg.wait_for_timeout(250)
        fs.append(await jj("{own:PAINT.owned('julflagg'), txt:(document.querySelector('.jul-kort .jul-flagg') || {}).textContent || '', msg:S.msgs.filter(m => /juleflagget er ditt/.test(m.no)).length, toast:document.getElementById('toast').textContent}"))
    await drain(); await pg.evaluate("PHONE.render()")
    s3 = await jj(STATE); n = await pg.evaluate("(document.querySelector('.jul-kort') || {}).textContent || ''")
    check(s3['h'] - s2['h'] == 1 and s3['yard'] - s2['yard'] == 1 and s3['flagg'] and not s2['flagg'] and s3['skip'] == 4 and s3['trim'] == 6 and 'Du har åpnet 9 av 9' in n and 'Ny luke i morgen' not in n,
          name + ': de sju andre lukene gir ett haill til, «Ferdig nå» til gode, flaggene, Skippertak 2 + 2 timer og Turbotrim 2 + 2 timer til', [s2, s3, n[:120]])
    await pg.wait_for_timeout(400); await pg.screenshot(path=os.path.join(OUT, 'romjul-flagg-kort-%s.png' % name))
    fe = await jj("(() => { const l0 = S.lang, c0 = S.cos, D = JUL.luker.map(l => l.d); S.lang = 'en'; const a = julFlaggLinje(D, D[8]), k0 = localStorage.getItem('kyst_jul_luker'); localStorage.setItem('kyst_jul_luker', '[]'); const b = julFlaggLinje([D[0]], D[1]), c = julFlaggLinje(D.slice(0, 5), D[5]), d = julFlaggLinje(D.slice(0, 6), D[6]); localStorage.setItem('kyst_jul_luker', k0); S.cos = c0; S.lang = l0; return [a, b, c, d].map(x => x.replace(/<[^>]*>/g, '')); })()")
    check('The Christmas flag is yours' in fe[0] and 'Open 6 hatches and the Christmas flag is yours' in fe[1] and '5 hatches to go' in fe[1] and 'One hatch to go' in fe[2] and 'on its way to the paint shop' in fe[3],
          name + ': kortets linje om juleflagget på engelsk: vunnet, fem igjen, én igjen, og seks åpnet før kontoens eierskap er hentet', fe)
    # Juleflagget: the fifth hatch says one is missing, the sixth gives the flag and says so once (Meldinger and a line on the
    # screen), and the seventh, eighth and ninth give nothing more
    check([f['own'] for f in fs] == [False, False, False, True, True, True, True] and 'Du mangler én luke' in fs[2]['txt'] and all('Juleflagget er ditt' in f['txt'] for f in fs[3:])
          and [f['msg'] for f in fs] == [0, 0, 0, 1, 1, 1, 1] and 'Juleflagget er ditt' in fs[3]['toast'] and await pg.evaluate("localStorage.getItem('kyst_jul_flagg') === null && !(S.cos && S.cos.julflagg) && !/julflagg/.test(JSON.stringify(S)) && !COS.includes('julflagg')"),
          name + ': den sjette luka gir juleflagget og sier det én gang (i Meldinger og på skjermen); den femte sier at én mangler, de neste gir ikke noe mer, og ingenting om flagget lagres (verken i spillets lagring eller på enheten)', fs)
    # «Ferdig nå» from a hatch or the starter pack with no job running says it is kept, never that a job was done before a purchase came
    yt = await pg.evaluate("(() => { const out = []; for (const g of [{id:1, product:'verft_na', data:{give:'yard', comp:true}}, {id:2, product:'pakke_start', data:{give:'yard'}}, {id:3, product:'verft_na', data:{give:'yard'}}]){ SHOP.rc = []; const c0 = S.yardCredit || 0; shopGive(g); out.push(SHOP.rc[0].no); S.yardCredit = c0; } SHOP.rc = []; return out; })()")
    check(all('ligger klar' in x for x in yt) and 'før kjøpet kom fram' not in yt[0] + yt[1] and 'før kjøpet kom fram' in yt[2], name + ': «Ferdig nå» fra en luke eller Startpakken uten jobb på verftet sier at den ligger klar, ikke at jobben ble ferdig før kjøpet', yt)
    # after the last day: gone by itself
    await pg.evaluate("JUL.until = worldNow() - 1000; PHONE.render()"); await pg.wait_for_timeout(300)
    check(not await pg.evaluate("!!document.querySelector('.jul-kort') || !!julVenter() || julForst()"), name + ': etter 1.1 er kalenderen borte av seg selv')
    await pg.evaluate("PHONE.show(false)")
    # (the account owns it: the server's list, as tm_hello and shop_state give it; nothing in the save and no hatches on this device)
    # Juleflagget in the paint shop: yours without the flags bought, a nisse and nothing else (no shapes to choose), on the boat and in what the others are
    # sent; a nation's flag is still the flags'. Not won and the calendar running: shown as not won, tried on the boat and not kept,
    # and not sold. Not won and the calendar over: not there
    await pg.evaluate("S.boat.status = 'port'; S.cos = {}; localStorage.setItem('kyst_jul_luker', '[]'); CLOUD.owned = ['des_julflagg']; delete S.boat.liv; DOCK.render(); DOCK.open('maler')"); await pg.wait_for_selector('#drawerBody .pnt-fl')
    pm = await jj("""(() => { const q = s => document.querySelector('#drawerBody ' + s), fl = () => [...document.querySelectorAll('#drawerBody .pnt-fl')].map(e => e.dataset.k), out = {};
      out.first = [fl()[0], q('.pnt-fl[data-k=JUL]').classList.contains('laas'), PAINT.owned('flagg'), PAINT.owned('julflagg')];
      q('.pnt-fl[data-k=JUL]').click();
      out.tried = {f:flagOf(PAINTPRE), shapes:[...document.querySelectorAll('#drawerBody [data-pa=pntfs]')].map(e => e.dataset.k + (e.disabled ? ':av' : '') + (e.classList.contains('on') ? ':on' : '')), note:(q('.pnt-won') || {}).textContent || '', buy:!!q('[data-pa=pntbuy][data-d=flagg]'), go:q('[data-pa=pntgo]').disabled,
        noteFirst:q('.pnt-won').previousElementSibling.classList.contains('pnt-name'), noteSize:parseFloat(getComputedStyle(q('.pnt-won')).fontSize),
        pic:(() => { const e = q('.pnt-fl[data-k=JUL]'), im = e.querySelector('img'), r = im.getBoundingClientRect(), n = q('.pnt-fl[data-k=SE] img').getBoundingClientRect(); return [im.naturalWidth, Math.round(r.width), Math.round(n.width), +(r.width / r.height / (im.naturalWidth / im.naturalHeight)).toFixed(2)]; })(),
        hit:[...document.querySelectorAll('#drawerBody .pnt-fl, #drawerBody [data-pa=pntfs]')].map(e => { const r = e.getBoundingClientRect(); return Math.round(Math.min(r.width, r.height)); }).reduce((a, c) => Math.min(a, c), 999)};
      PAINT.act('pntfs', {k:'rekt'}); out.shape = flagOf(PAINTPRE).shape;
      q('[data-pa=pntgo]').click(); out.on = {flag:S.boat.liv && S.boat.liv.flag, str:livStr(S.boat), seen:livFlag(livStr(S.boat)), cos:JSON.stringify(S.cos || {}), save:/julflagg/.test(JSON.stringify(S))};
      q('.pnt-fl[data-k=SE]').click(); out.se = {f:flagOf(PAINTPRE), shapes:document.querySelectorAll('#drawerBody [data-pa=pntfs]').length, buy:!!q('[data-pa=pntbuy][data-d=flagg]'), won:!!q('.pnt-won'), go:q('[data-pa=pntgo]').disabled};
      q('.pnt-fl[data-k=NO]').click(); out.no = {f:flagOf(PAINTPRE), buy:!!q('[data-pa=pntbuy][data-d=flagg]')}; q('[data-pa=pntgo]').click(); out.off = (S.boat.liv && S.boat.liv.flag) || null;
      return out; })()""")
    check(pm['first'] == ['JUL', False, False, True] and pm['tried']['f'] == {'code': 'JUL', 'shape': 'nisse'} and pm['tried']['shapes'] == [] and 'Juleflagget er ditt' in pm['tried']['note']
          and not pm['tried']['buy'] and not pm['tried']['go'] and pm['shape'] == 'nisse' and pm['on']['flag'] == {'c': 'JUL', 's': 'nisse'} and 'f:JUL.nisse' in pm['on']['str'] and pm['on']['seen'] == {'code': 'JUL', 'shape': 'nisse'} and pm['on']['cos'] == '{}' and not pm['on']['save'],
          name + ': juleflagget står først i Malerverkstedet hos den som har vunnet det, uten flaggpakken; det er nissen og bare den (ingen former å velge), heises på båten og sendes til de andre, og eierskapet står ikke i lagringen', pm)
    check(pm['tried']['noteFirst'] and pm['tried']['noteSize'] >= 14 and pm['tried']['hit'] >= 48 and pm['tried']['pic'][1] >= 1.8 * pm['tried']['pic'][2] and 0.97 <= pm['tried']['pic'][3] <= 1.03,
          name + ': linja om juleflagget står rett under navnet, i minst 14 px, hver flaggrute er minst 48 px, og nissen har en rute så bred som to flagg og er ikke strukket', pm['tried'])
    check(pm['se']['f'] == {'code': 'SE', 'shape': 'rekt'} and pm['se']['shapes'] == 3 and pm['se']['buy'] and not pm['se']['won'] and pm['se']['go'] and pm['no']['f'] == {'code': 'NO', 'shape': 'rekt'} and not pm['no']['buy'] and pm['off'] is None,
          name + ': en nasjons flagg må fortsatt kjøpes med flaggpakken, og Norges flagg i rektangel er gratis rett etter juleflagget', [pm['se'], pm['no'], pm['off']])
    await pg.evaluate("document.querySelector('#drawerBody .pnt-fl[data-k=JUL]').click()"); await pg.wait_for_timeout(300)
    await pg.evaluate("(() => { const e = document.querySelector('#drawerBody .pnt-flags'); if (e) e.scrollIntoView({block:'center'}); })()"); await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT, 'romjul-flagg-maler-%s.png' % name))
    pl = await jj("""(() => { const q = s => document.querySelector('#drawerBody ' + s), out = {};
      S.cos = {}; CLOUD.owned = []; (%s)(1, [0]); DOCK.render(); DOCK.redraw(); const e = q('.pnt-fl[data-k=JUL]'), r = e && e.getBoundingClientRect();
      out.locked = [!!e, !!e && e.classList.contains('laas'), !!e && /ikke vunnet/.test(e.getAttribute('aria-label')), r ? Math.round(Math.min(r.width, r.height)) : 0];
      e.click(); out.tried = {f:flagOf(PAINTPRE), note:(q('.pnt-won') || {}).textContent || '', buy:!!q('[data-pa=pntbuy]'), go:q('[data-pa=pntgo]').disabled, tried:document.getElementById('drawerBody').textContent.includes('Du prøver')};
      q('[data-pa=pntgo]').click(); out.kept = (S.boat.liv && S.boat.liv.flag) || null;
      JUL.until = worldNow() - 1000; DOCK.render(); DOCK.redraw(); out.over = [!!q('.pnt-fl[data-k=JUL]'), PAINT.act('pntf', {k:'JUL'})];
      S.cos = {julflagg:1}; const saveOnly = PAINT.owned('julflagg'); S.cos = {}; CLOUD.owned = ['des_julflagg']; const viaAccount = PAINT.owned('julflagg'); cosSrv(['des_julflagg', 'des_flagg', 'des_finnesikke']); out.srv = [viaAccount, JSON.stringify(S.cos), saveOnly];
      DOCK.render(); DOCK.redraw(); out.won = !!q('.pnt-fl[data-k=JUL]') && !q('.pnt-fl[data-k=JUL]').classList.contains('laas');
      const m0 = S.msgs.length; tilbudTick(); tilbudTick(); out.said = [S.msgs.length - m0, localStorage.getItem('kyst_jul_flagg')]; CLOUD.owned = [];
      DOCK.close(); return out; })()""" % DAY)
    check(pl['locked'][:3] == [True, True, True] and pl['locked'][3] >= 48 and pl['tried']['f'] == {'code': 'JUL', 'shape': 'nisse'} and 'kan ikke kjøpes' in pl['tried']['note'] and 'Du har åpnet 1.' in pl['tried']['note']
          and not pl['tried']['buy'] and pl['tried']['go'] and not pl['tried']['tried'] and pl['kept'] is None,
          name + ': mens kalenderen går, vises juleflagget som ikke vunnet: det kan prøves på båten, men ikke beholdes og ikke kjøpes, og kortet sier hvor mange luker som er åpnet', pl)
    check(pl['over'] == [False, False] and pl['srv'] == [True, '{"flagg":1}', False] and pl['won'] and pl['said'] == [0, None],
          name + ': etter kalenderen er juleflagget borte for den som ikke vant det; kontoens eierskap fra serveren gir det (også etter kalenderen) uten at noe skrives i lagringen, en nøkkel i lagringen alene gir det ikke, og den som alt eier det, får ingen ny beskjed', pl)
    await pg.evaluate("S.cos = {flagg:1}; CLOUD.owned = []")

    # ---- the starter pack ----
    await pg.evaluate("TILBUD.start = true; S.yardCredit = 0; S.jobs = (S.jobs || []).concat([{kind:'svc', no:'Service', en:'Service', h:10, until:S.t + 600}]); PHONE.open('trim')"); await pg.wait_for_timeout(500)
    HERO = "(k => { const h = document.querySelector('.kbs-hero.' + k), all = [...document.querySelectorAll('.kbs-hero')], b = h && h.querySelector('.kbs-buy'), r = b && b.getBoundingClientRect(), c = h && h.getBoundingClientRect(); return {on:!!h, n:all.length, txt:h ? h.textContent : '', btnH:r ? Math.round(r.height) : 0, inside:!!c && c.left >= 0 && c.right <= innerWidth + 1, pic:!!h && !!h.querySelector('.kbs-hpic .kb-pic'), fine:document.querySelectorAll('.shop-fine').length}; })"
    r = await jj(HERO + "('start')"); t = r['txt']
    check(r['on'] and r['n'] == 2 and r['pic'] and r['btnH'] >= 48 and r['inside'] and all(x in t for x in ('Startpakken', 'Spar 81 %', 'Koster ellers: 255 kr', 'Tilbud på første kjøp, én gang per konto', 'Turbotrim og Skippertak i 8 timer', '2 haill', '«Ferdig nå»')),
          name + ': Startpakkens kort sier innholdet, «Spar 81 %» mot 255 kr og vilkåret, med en kjøpsknapp på minst 48 px', r)
    await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(OUT, 'romjul-start-%s.png' % name))
    en = await pg.evaluate("(() => { S.lang = 'en'; PHONE.render(); const t = document.querySelector('.kbs-hero.start').textContent; S.lang = 'no'; PHONE.render(); return t; })()")
    check(all(x in en for x in ('The starter pack', 'Save 81 %', 'Costs otherwise: 255 kr', 'An offer on your first purchase, once per account')), name + ': Startpakkens kort på engelsk', en[:200])
    # the yard's line and the hop's line
    y = await jj("(() => { PHONE.open('service'); const b = document.querySelector('.js-now .start-y'), r = b && b.getBoundingClientRect(), n = document.querySelector('.js-now'); return {on:!!b, h:r ? Math.round(r.height) : 0, txt:n ? n.textContent : ''}; })()")
    check(y['on'] and y['h'] >= 48 and all(x in y['txt'] for x in ('Ferdig nå', 'Startpakken med «Ferdig nå»', 'Tilbud på første kjøp', 'Koster ellers 255 kr')), name + ': på verftet står Startpakken ved siden av «Ferdig nå»', y)
    await pg.wait_for_timeout(500); await pg.screenshot(path=os.path.join(OUT, 'romjul-verft-%s.png' % name))
    hp = await jj("(() => { PHONE.show(false); modal('<h3>Hopp</h3><div class=\"btns\"><button class=\"btn\" data-close>Avbryt</button></div>' + startHopp()); startHoppBind(); const p = document.querySelector('#modal .start-hop'), txt = p ? p.textContent : ''; return {txt, link:!!document.getElementById('startSe')}; })()")
    await pg.screenshot(path=os.path.join(OUT, 'romjul-hopp-%s.png' % name))
    # (outside the calendar's days, with haill in store and the haill app used last: the link still opens the shop's tab, where the pack is)
    await pg.evaluate("(() => { window._jo = JUL.off; JUL.off = true; S.haillInv = {haill:2, luksus:0}; PHONE.open('haill'); PHONE.show(false); })()"); await pg.wait_for_timeout(300)
    await pg.evaluate("document.getElementById('startSe').click()"); await pg.wait_for_timeout(500)
    lk = await pg.evaluate("(() => { const on = !!document.querySelector('.kbs-hero.start'); JUL.off = window._jo; PHONE.show(false); PHONE.open('trim'); return on; })()"); await pg.wait_for_timeout(300)
    check(lk, name + ': lenka ved hoppet åpner butikkfanen med Startpakken også utenom kalenderdagene, med haill på lager', lk)
    # (the live shop: the line of consent stands right after each offer card's own button)
    fn = await jj("(() => { const o = [CLOUD.on, CLOUD.user, SHOP.ready, CLOUD.shopOff]; CLOUD.on = true; CLOUD.user = CLOUD.user || {id:'t'}; SHOP.ready = true; CLOUD.shopOff = false; const r = ['start', 'jul'].map(k => /<\\/button><\\/div><p class=\"ph-note shop-fine tilbud-fine\">[^<]*angreretten/.test(tilbudKort(k, ''))); r.push(shopMode()); [CLOUD.on, CLOUD.user, SHOP.ready, CLOUD.shopOff] = o; return r; })()")
    check(fn == [True, True, 'live'], name + ': i butikken med ekte penger står samtykkelinja rett under knappen på Startpakken og på juleutgaven', fn)
    check(hp['link'] and all(x in hp['txt'] for x in ('Første kjøp?', 'Startpakken til', '49 kr', 'Den inneholder ikke hoppet')) and await pg.evaluate("document.getElementById('modal').hidden && !!document.querySelector('.kbs-hero.start')"),
          name + ': ved hoppet står én linje om Startpakken som sier at hoppet ikke er med, og lenka åpner Kaiboden på kortet', hp)
    # the purchase (a test without payment): what the card says is what is given, the yard's job is done, and the offer is gone
    s4 = await jj(STATE); await pg.evaluate("document.querySelector('.kbs-hero.start .kbs-buy').click()"); await pg.wait_for_timeout(500)
    s5 = await jj(STATE); job = await pg.evaluate("S.jobs.filter(j => j.kind === 'svc' && j.until > S.t).length"); gone = await jj("{kort:!!document.querySelector('.kbs-hero.start'), on:startOn(), verft:startVerft(), hopp:startHopp()}")
    check(s5['h'] - s4['h'] == 2 and s5['yard'] == s4['yard'] and s5['trim'] - s4['trim'] == 8 and s5['skip'] - s4['skip'] == 8 and job == 0, name + ': kjøpet gir 2 haill, Turbotrim 8 timer, Skippertak 8 timer og gjør verftsjobben ferdig', [s4, s5, job])
    check(gone == {'kort': False, 'on': False, 'verft': '', 'hopp': ''}, name + ': etter kjøpet er Startpakken borte fra Kaiboden, verftet og hoppet', gone)
    # the confirmation of a paid starter pack: five grants are one line with the price once
    await drain()
    await pg.evaluate("PHONE.show(false); shopThanks([0, 1, 2, 3, 4].map(i => ({g:{id:9100 + i, product:'pakke_start', data:{give:i < 2 ? 'haill' : i === 2 ? 'trim' : i === 3 ? 'skip' : 'yard'}}, no:'x' + i, en:'x' + i})))")
    try: await pg.wait_for_function("!!document.querySelector('#modal:not([hidden]) .shoprc')", timeout=12000)
    except Exception: pass
    t = await pg.evaluate("(document.querySelector('#modal .shoprc') || {}).textContent || ''")
    check('Startpakken' in t and '49 kr' in t and '×' not in t and '98 kr' not in t and 'Takk for kjøpet' in t, name + ': kvitteringen for Startpakken er én linje med prisen 49 kr én gang', t[:200])
    await pg.evaluate(SHUT)

    # ---- the Christmas edition ----
    await drain()
    await pg.evaluate("PACKS.jul.until = worldNow() + 3 * 864e5; PHONE.open('trim')"); await pg.wait_for_timeout(500)
    r = await jj(HERO + "('jul')"); t = r['txt']
    check(r['on'] and r['n'] == 1 and r['pic'] and r['btnH'] >= 48 and r['inside'] and all(x in t for x in ('Sjøværspakken, juleutgaven', 'Spar 43 %', 'Koster ellers: 436 kr', '+1 haill i julegave: 5 haill i alt', 'Selges til og med fredag 1.1', '4 haill', '24 timer')) and 'Spar 48' not in t,
          name + ': juleutgaven står i stedet for Sjøværspakken, med standardinnholdet, «Spar 43 %» mot 436 kr og bonusen som egen linje', r)
    await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(OUT, 'romjul-jul-%s.png' % name))
    en = await pg.evaluate("(() => { S.lang = 'en'; PHONE.render(); const t = document.querySelector('.kbs-hero.jul').textContent; S.lang = 'no'; PHONE.render(); return t; })()")
    check(all(x in en for x in ('The fishing trip pack, Christmas edition', 'Save 43 %', '+1 luck as a Christmas gift: 5 luck in all', 'On sale through Friday 1 Jan')), name + ': juleutgavens kort på engelsk', en[:220])
    s6 = await jj(STATE); await pg.evaluate("document.querySelector('.kbs-hero.jul .kbs-buy').click()"); await pg.wait_for_timeout(500); s7 = await jj(STATE)
    check(s7['h'] - s6['h'] == 5 and s7['trim'] - s6['trim'] == 24 and s7['skip'] - s6['skip'] == 24, name + ': juleutgaven gir 5 haill, Turbotrim 24 timer og Skippertak 24 timer', [s6, s7])
    await pg.evaluate("PACKS.jul.until = worldNow() - 1000; document.querySelector('.kbs-hero.jul .kbs-buy').click()"); await pg.wait_for_timeout(400)
    s8 = await jj(STATE); toast = await pg.evaluate("document.getElementById('toast').textContent")
    await pg.evaluate("PHONE.render()"); await pg.wait_for_timeout(300)
    r = await jj("{jul:!!document.querySelector('.kbs-hero.jul'), hero:document.querySelectorAll('.kbs-hero').length, txt:(document.querySelector('.kbs-hero') || {}).textContent || ''}")
    check(s8 == s7 and 'Tilbudet er over' in toast and not r['jul'] and r['hero'] == 1 and 'Sjøværspakken' in r['txt'] and '4 haill' in r['txt'], name + ': etter 1.1 selger et kort som sto åpent ingenting, og den vanlige Sjøværspakken er tilbake', [toast, r['txt'][:80]])
    await pg.evaluate("PHONE.show(false)")

    # ---- the server's answers (the cloud stubbed: what is asked, and what the game does with the answers) ----
    await drain()
    sv = await pg.evaluate("""(async () => { const calls = [], out = {}; (%s)(0, []);
      const rpc0 = cloudRpc, ga0 = guestAsk; let asked = null;
      CLOUD.on = true; CLOUD.user = {id:'user_t'}; TILBUD.at = Date.now(); TILBUD.srv = null; TILBUD.start = null; TILBUD.luker = [];
      out.before = [tilbudOk(), !!julVenter(), startOn()];
      cloudRpc = async fn => { calls.push(fn); if (fn === 'tilbud_state') return {v:1, dag:JUL.luker[0].d, luker:[], start:true}; if (fn === 'jul_luke') return {ok:true, dag:JUL.luker[0].d, product:'trim_2'}; throw new Error(fn + ' 500'); };
      await tilbudAsk(); out.state = [tilbudOk(), !!julVenter(), TILBUD.start];
      await julApne(); out.opened = [TILBUD.luker.slice(), !!julVenter(), calls.includes('jul_luke'), calls.includes('shop_state')];
      TILBUD.luker = []; cloudRpc = async fn => { calls.push(fn); if (fn === 'jul_luke') return {ok:false, why:'open'}; throw new Error(fn + ' 500'); };
      await julApne(); out.twice = [TILBUD.luker.length, document.getElementById('toast').textContent];
      TILBUD.luker = []; CLOUD.guest = true; guestAsk = w => { asked = w; }; const n0 = calls.length; await julApne(); out.guest = [asked, calls.slice(n0).includes('jul_luke')]; CLOUD.guest = false; guestAsk = ga0;
      if (TILBUD.asking) await TILBUD.asking;   // (the page's own clock may have asked meanwhile)
      TILBUD.srv = null; TILBUD.at = Date.now(); cloudRpc = async fn => { throw new Error(fn + ' 404'); }; await tilbudAsk(); out.old = [TILBUD.srv, tilbudOk(), !!julVenter(), julKort(), startOn(), julPakkeOn()];
      // (the starter pack's page: the server says the page before is paid already, or that a payment is under way; shop-checkout 409)
      { const f0 = window.fetch, ct0 = cloudToken, ls0 = shopLeaveSave, sc0 = shopClaim; let claimed = 0, sent = null;
        cloudToken = async () => 'tok'; shopLeaveSave = async () => true; shopClaim = async () => { claimed++; };
        cloudRpc = async fn => { calls.push(fn); if (fn === 'tilbud_state') return {v:1, dag:JUL.luker[0].d, luker:[], start:false}; throw new Error(fn + ' 500'); };
        const ans = (st, o) => { window.fetch = async (u, q) => { sent = JSON.parse(q.body).product; return {ok:st < 400, status:st, json:async () => o}; }; };
        const here = location.href; TILBUD.srv = true; TILBUD.start = true; SHOP.busy = false; ans(409, {error:'bought'}); await shopGo('pk_start');
        out.bought = [sent, document.getElementById('toast').textContent, TILBUD.start, SHOP.busy, claimed, location.href === here];
        if (TILBUD.asking) await TILBUD.asking;
        TILBUD.start = true; ans(409, {error:'pending'}); await shopGo('pk_start'); out.pending = [document.getElementById('toast').textContent, TILBUD.start, SHOP.busy, claimed, location.href === here];
        ans(409, {error:'first'}); await shopGo('pk_start'); out.first = [document.getElementById('toast').textContent, TILBUD.start, SHOP.busy, claimed, location.href === here];
        if (TILBUD.asking) await TILBUD.asking;
        window.fetch = f0; cloudToken = ct0; shopLeaveSave = ls0; shopClaim = sc0; }
      CLOUD.on = false; CLOUD.user = null; cloudRpc = rpc0; return out; })()""" % DAY)
    check(sv['before'] == [False, False, False] and sv['state'] == [True, True, True], name + ': med sky vises ingenting før serveren har svart, og svaret slår på kalenderen og Startpakken', [sv['before'], sv['state']])
    check(len(sv['opened'][0]) == 1 and sv['opened'][1:] == [False, True, True], name + ': luka åpnes på serveren (jul_luke), og leveringen hentes med butikkens vanlige spørsmål (shop_state)', sv['opened'])
    check(sv['twice'][0] == 1 and 'alt åpnet' in sv['twice'][1], name + ': serverens «alt åpnet» merker luka som åpnet og sier det', sv['twice'])
    check(sv['guest'] == ['jul', False], name + ': en gjest blir bedt om å lage konto, og serveren spørres ikke', sv['guest'])
    check(sv['old'] == [False, False, False, '', False, False], name + ': en server fra før migreringen (404) viser verken kalenderen, Startpakken eller juleutgaven', sv['old'])
    check(sv['bought'][0] == 'pakke_start' and 'alt betalt' in sv['bought'][1] and sv['bought'][2:] == [False, False, 1, True], name + ': serveren svarer at Startpakken alt er betalt (et vindu betalt på en annen enhet): spillet sier det, henter leveringen, tar bort tilbudet og åpner ingen betaling', sv['bought'])
    check('alt i gang' in sv['pending'][0] and sv['pending'][1:] == [True, False, 1, True], name + ': serveren svarer at en betaling er i gang: spillet sier det, og åpner ingen betaling', sv['pending'])
    check('første kjøpet' in sv['first'][0] and 'Ingenting er trukket' in sv['first'][0] and sv['first'][1:] == [False, False, 2, True], name + ': serveren svarer at kontoen alt har handlet: spillet sier det, tar bort tilbudet og åpner ingen betaling', sv['first'])
    check(not errs, name + ': ingen sidefeil', errs)
    await pg.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        await one(br, 'staaende', 800, 1280)
        await one(br, 'liggende', 1280, 800)
        await br.close()

asyncio.run(main())
