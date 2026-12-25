from _env import boot, OUT
# KV1 (steg 148, 25.11.2026): the open group's additions to the cod quota in the Kvote app and at the landing, and the card «Torskekvoten
# er full». J-161-2026 §§ 21–23: the quota by the vessel's length, 3.5 t from the coastal-fishing scheme for a home in the scheme's
# municipalities (Båtsfjord here) and 2 t as the age addition for everyone; no cod as bycatch beyond the quota. Pictures of Mine kvoter
# in 1280×800, 800×1280 and on a phone, with the quota full and with room left. The rules themselves: tests/unit/apentillegg.test.mjs.
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))


FIT = """(() => { const d = document.querySelector('#phone'); if (!d) return ['none']; const r = d.getBoundingClientRect();
  return [...d.querySelectorAll('*')].filter(e => { const q = e.getBoundingClientRect(); return q.width && q.right > r.right + 1 && !e.closest('svg') && !e.closest('.ph-sub'); }).map(e => e.tagName + '.' + e.className).slice(0, 5); })()"""

# a save in the open group with the wooden boat, at home in `home` (a harbour's name, or an id), with `used` of the quota landed (1 = full)
SETUP = """((home, used) => { S.tut = 0; S.lic = null; S.boat.status = 'port'; const pt = portById(home) || PORTS.find(q => q.mk && q.name === home); S.home = pt.id;
  const q = freshQuota(), H = S.t / 60, lim = codLimitNow(H); q.torsk = Math.round(lim * used); PHONE.show(true); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render();
  const txt = sel => { const e = document.querySelector(sel); return e ? e.textContent : null; }, l = codLimits(H);
  const card = document.querySelector('#phone .ph-card.kv-cod');
  const O = yearQuota(yearH(H)).open; return {home:pt.name, kyst:kystOrd(pt.id), yk:Math.round(O.kyst * 1000), ya:Math.round(O.alder * 1000), lim, base:[l.base.max, l.base.guar], add:l.add, full:txt('#kvFull'), first:(document.querySelector('#phone .ph-c') || {firstElementChild:null}).firstElementChild === document.querySelector('#kvFull'), card:card ? card.textContent : null, btn:!!document.querySelector('#kvFull [data-pa="sub"][data-s="mkt"]')}; })"""

# the landing: cod aboard over what is left goes on the quota up to the limit with the additions, and the rest is confiscated
LAND = """((over) => { const H = S.t / 60, q = quotaState(), room = codRoom(H); S.hold = [{sp:'torsk', kg:room + over, t:S.t, q:1}, {sp:'sei', kg:200, t:S.t, q:1}];
  const r = landConf(H, q, access()); S.hold = []; return {acc:access(), room, codQ:Math.round(r.codQ), conf:Math.round(r.codConf), grp:Math.round(codGroupKg(q.torsk, r.codQ, codLimitNow(H), openAdd(H).kyst))}; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # 1. Båtsfjord, the quota full: the card on top, with what is open and the dates, and the quota card with both additions
        a = await pg.evaluate(SETUP + "('Båtsfjord', 1)"); f = a['full'] or ''; yk, ya = a['yk'], a['ya']; t1 = lambda kg, n=1: (('%.' + str(n) + 'f') % (kg / 1000)).replace('.', ',')
        # (the test's own clock stands in 2027: 3 and 2 t, J-254-2026 §§ 22 and 23, written out here; until steg 298 only their ratio was checked)
        check(a['kyst'] and a['add'] == {'kyst': yk, 'alder': ya, 'sum': yk + ya} and a['lim'] == a['base'][0] + yk + ya and [yk, ya] == [3000, 2000], 'Båtsfjord er i kystfiskeordningen: § 21 + årets kystfisketillegg (%s t) + alderstillegg (%s t)' % (t1(yk), t1(ya)), {k: a[k] for k in ('home', 'lim', 'base', 'add')})
        check(a['first'] and 'Torskekvoten er full' in f and 'Hysefritt fiske' in f and 'Seiigjen på kvoten 30,0 t' in f and 'Ny kvote' in f and 'Blad B' in f and 'ikke lov å ha torsk som bifangst' in f and a['btn'],
              'full kvote: kortet «Torskekvoten er full» står øverst i Mine kvoter med hva som er åpent, datoene, blad B og knappen til Marked', f[:400])
        check('Ferskfiskordningen' in f and ('Maksimalkvoten kan bli økt' in f or 'stoppet' in (a['card'] or '')), 'og det sier når ferskfiskordningen starter, og når maksimalkvoten kan bli økt så lenge fisket ikke er stoppet', f[:300])
        c = a['card'] or ''
        check('Kystfiskeordningen+ %s t' % t1(yk) in c and 'Alderstillegg+ %s t' % t1(ya) in c and 'Kvoten din nå%s t' % t1(a['lim']) in c and 'Igjen nå0,00 t' in c, 'kvotekortet viser § 21, kystfiskeordningen, alderstillegget, summen og at ingenting er igjen', c[:420])
        fits = [await pg.evaluate(FIT)]
        await pg.screenshot(path=os.path.join(OUT, 'kvfull_baatsfjord_liggende.png'))
        ld = await pg.evaluate(LAND + "(300)")
        check(ld['acc'] == 'open' and ld['room'] == 0 and ld['codQ'] == 0 and ld['conf'] == 300, 'full kvote: 300 kg torsk om bord blir inndratt, ingen bifangst ut over kvoten (§ 21)', ld)
        for w, h, tag in [(800, 1280, 'staaende'), (390, 844, 'telefon')]:
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(300)
            await pg.evaluate("PHONE.render()"); await pg.wait_for_timeout(200); fits.append(await pg.evaluate(FIT))
            await pg.screenshot(path=os.path.join(OUT, 'kvfull_baatsfjord_%s.png' % tag))
            await pg.evaluate("(() => { const e = document.querySelector('#phone .ph-card.kv-cod'); if (e) e.scrollIntoView({block:'center'}); })()"); await pg.wait_for_timeout(200)
            await pg.screenshot(path=os.path.join(OUT, 'kvfull_kvotekort_%s.png' % tag))
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(200)
        # 2. Vangshamn on Senja, the quota of § 21 just landed: outside the scheme, 2 t to go on, no card
        b = await pg.evaluate(SETUP + "('vangshamn', 0)"); room = await pg.evaluate("(() => { const q = quotaState(), l = codLimits(); q.torsk = codOpen(S.t / 60) ? l.base.max : l.base.guar; PHONE.render(); return {room:codRoom(S.t / 60), full:!!document.querySelector('#kvFull'), card:document.querySelector('#phone .ph-card.kv-cod').textContent}; })()")
        check(not b['kyst'] and b['add'] == {'kyst': 0, 'alder': ya, 'sum': ya} and room['room'] == ya and not room['full'], 'Vangshamn (Senja) er utenfor: bare alderstillegget, og den som hadde fylt § 21-kvoten, har det igjen og ser ikke kortet', {'add': b['add'], 'room': room['room'], 'full': room['full']})
        check('gjelder ikke hjemstedet ditt' in room['card'] and 'Alderstillegg+ %s t' % t1(ya) in room['card'] and 'Igjen nå%s t' % t1(ya, 2) in room['card'], 'kvotekortet sier at kystfiskeordningen ikke gjelder hjemstedet, og viser alderstillegget og det som er igjen', room['card'][:420])
        await pg.evaluate("(() => { const e = document.querySelector('#phone .ph-card.kv-cod'); if (e) e.scrollIntoView({block:'center'}); })()"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=os.path.join(OUT, 'kvfull_vangshamn_liggende.png')); fits.append(await pg.evaluate(FIT))
        ld = await pg.evaluate(LAND + "(500)")
        check(ld['room'] == ya and ld['codQ'] == ya and ld['conf'] == 500 and ld['grp'] == ya, 'leveringen: alderstillegget går på kvoten (alt på gruppekvota utenfor ordningen) og 500 kg over blir inndratt', ld)
        # 2b. the cod aboard counts as in the log's warning: 1 000 kg left on the quota and 1 200 kg aboard shows the card, with what is left
        ab = await pg.evaluate("(() => { const q = quotaState(), lim = codLimitNow(S.t / 60); q.torsk = lim - 1000; S.hold = [{sp:'torsk', kg:1200, t:S.t, q:1}]; PHONE.render(); const a = (document.querySelector('#kvFull') || {}).textContent || ''; S.hold = [{sp:'torsk', kg:400, t:S.t, q:1}]; PHONE.render(); const b = !!document.querySelector('#kvFull'); S.hold = []; return {a, b}; })()")
        check('Torsken om bord fyller kvoten' in ab['a'] and 'Torsk om bord1 200 kg' in ab['a'].replace('\u00a0', ' ') and not ab['b'], 'torsken om bord teller: 1 000 kg igjen og 1 200 kg om bord viser kortet «Torsken om bord fyller kvoten», 400 kg om bord gjør det ikke', ab['a'][:160])
        # 2c. the fresh-fish scheme on (after 29 June): the card says what goes outside the quota, not that all cod is confiscated
        ff = await pg.evaluate("(() => { const t0 = S.t, y = yearH(S.t / 60); S.t = Math.round(hOfDoy(y, doyOf(y, 8, 1)) * 60); const q = freshQuota(), H = S.t / 60, pct = ffPct(H); q.torsk = codLimitNow(H); PHONE.render(); const a = (document.querySelector('#kvFull') || {}).textContent || ''; const fin = isFinite(codLimitNow(H)); S.t = t0; S.quota = null; PHONE.render(); return {a, pct, fin}; })()")
        check((not ff['fin']) or (ff['pct'] > 0 and 'går utenom kvoten' in ff['a'] and 'Når ferskfiskordningen starter' not in ff['a'] and 'Fisk hyse, sei og andre arter til torsken åpner igjen' not in ff['a']), '1. august med full kvote: kortet sier at torsk innenfor ferskfiskordningen går utenom kvoten, ikke at all torsk inndras', {'pct': ff['pct'], 'fin': ff['fin'], 'a': ff['a'][:260]})
        # 3. the coast, three more homes: north (Honningsvåg, in), middle (Henningsvær, out), south of 62° N (Egersund, out)
        for name, inn in [('Honningsvåg', True), ('Skjervøy', True), ('Henningsvær', False), ('Egersund', False)]:
            s = await pg.evaluate(SETUP + "(%s, 0.2)" % json.dumps(name))
            check(s['kyst'] == inn and s['add']['kyst'] == (yk if inn else 0) and s['add']['alder'] == ya and not s['full'], '%s: %s, kvoten %s t' % (name, 'i kystfiskeordningen' if inn else 'utenfor', ('%.1f' % (s['lim'] / 1000)).replace('.', ',')), s['add'])
        # the part of a landing on the coastal scheme's 3.5 t is not the group's
        g = await pg.evaluate("(() => { const pt = PORTS.find(q => q.mk && q.name === 'Båtsfjord'); S.home = pt.id; const q = freshQuota(), lim = codLimitNow(S.t / 60); q.torsk = lim - 4000; return (" + LAND + ")(0); })()")
        check(g['codQ'] == 4000 and g['grp'] == 4000 - yk, 'Båtsfjord, 4 000 kg igjen: bare det under kystfisketillegget går på gruppekvota, resten på ordningens egen avsetning', g)
        # 4. KV2 (steg 171): the closed group's vessel quota full: the same card, with haddock and saithe, the fresh-fish scheme, the new year
        # and the way to Fiskeguiden › Redskap; not with room left, and not for an ocean permit
        LIC = """((used, ab) => { S.home = 'vangshamn'; S.lic = {id:'h10', hl:HJ.h10.hl, kpk:kpkAt(S.t / 60), since:yearH(S.t / 60), from:'', st:[]}; const q = freshQuota(), H = S.t / 60, lim = licQ(S.lic, H).torsk; q.torsk = Math.round(lim * used);
          S.hold = ab ? [{sp:'torsk', kg:ab, t:S.t, q:1}] : []; PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render(); const e = document.querySelector('#kvFull');
          return {acc:access(), lim, full:e ? e.textContent : null, first:!!e && document.querySelector('#phone .ph-c').firstElementChild === e, red:!!document.querySelector('#kvFull [data-pa="open"][data-a="guide"][data-s="red"]'), mkt:!!document.querySelector('#kvFull [data-pa="sub"][data-s="mkt"]')}; })"""
        k = await pg.evaluate(LIC + "(1, 0)"); f = (k['full'] or '').replace(' ', ' ')
        check(k['acc'] == 'lukket' and k['lim'] > 0 and k['first'] and 'Torskekvoten er full' in f and 'Fartøykvoten er brukt opp' in f and 'Hyse' in f and 'Sei' in f and 'Ferskfiskordningen' in f and 'Ny kvote' in f and 'flytegarn' in f and k['red'] and k['mkt'],
              'lukket gruppe, fartøykvoten full: kortet står øverst med hyse og sei, ferskfiskordningen, ny kvote og knappene til Redskap og Kvotemarkedet', {'lim': k['lim'], 'f': f[:420]})
        fits.append(await pg.evaluate(FIT)); await pg.screenshot(path=os.path.join(OUT, 'kvfull_lukket_liggende.png'))
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(300); await pg.evaluate("PHONE.render()"); await pg.wait_for_timeout(200); fits.append(await pg.evaluate(FIT))
        await pg.screenshot(path=os.path.join(OUT, 'kvfull_lukket_staaende.png')); await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(200)
        await pg.evaluate("GUIDE.st.tab = 'mnd'; GUIDE.st.sp = 'torsk'"); await pg.click('#kvFull [data-pa="open"][data-a="guide"]'); await pg.wait_for_timeout(300)
        g2 = await pg.evaluate("(() => { const r = {tab:GUIDE.st.tab, txt:(document.querySelector('#phone .gd') || {textContent:''}).textContent.slice(0, 600)}; PHONE.open('kvote'); return r; })()")
        check(g2['tab'] == 'red' and 'Vil du unngå torsk' in g2['txt'], 'knappen åpner Fiskeguiden på fanen Redskap, med «Vil du unngå torsk?»', g2['txt'][:160])
        k2 = await pg.evaluate(LIC + "(0.5, 0)"); k3 = await pg.evaluate(LIC + "(0.98, 0)"); lim = k['lim']
        k4 = await pg.evaluate("(() => { const q = quotaState(), lim = licQ(S.lic, S.t / 60).torsk; q.torsk = lim - 1000; S.hold = [{sp:'torsk', kg:1200, t:S.t, q:1}]; PHONE.render(); const a = (document.querySelector('#kvFull') || {}).textContent || ''; S.hold = []; return a; })()")
        check(not k2['full'] and not k3['full'] and 'Torsken om bord fyller kvoten' in k4 and 'Torsken om bord fyller fartøykvoten' in k4 and 'brukt opp' not in k4, 'halv kvote og 98 % viser ikke kortet; 1 000 kg igjen og 1 200 kg om bord viser «Torsken om bord fyller kvoten»', [bool(k2['full']), bool(k3['full']), k4[:80]])
        # (steg 298) «left» on the card is the strip's (rmMeters), and what the card says may be landed over the quota is what the landing takes;
        # the company's card goes by the same quota
        ti = await pg.evaluate("""(() => { const H = S.t / 60, q = quotaState(), own = licQ(S.lic, H).torsk, over = codOver(S.lic, H), out = {own, over};
          const at = (torsk, ab) => { q.torsk = torsk; S.hold = ab ? [{sp:'torsk', cls:1, kg:ab, n:1, hr:0, fresh:100}] : []; PHONE.render(); const a = ((document.querySelector('#kvFull') || {}).textContent || '').split(String.fromCharCode(160)).join(' '), m = rmMeters(H).find(r => r.sp === 'torsk'), C = landConf(H, q, access()); S.hold = [];
            return {a, left:Math.round(m.left), conf:Math.round(C.codConf)}; };
          out.near = at(own - 200, 900); out.full = at(own, 0); out.fullAb = at(own, over); out.some = at(own + 500, 0); out.ten = at(own + over, 300);
          q.torsk = own; PHONE.open('rederi'); PHONE.render(); out.red = ((document.querySelector('#phone') || {}).textContent || '').includes('Torskekvoten er fisket opp'); PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render(); return out; })()""")
        T = lambda v: ('%.1f' % (v / 1000)).replace('.', ',')
        check(ti['near']['left'] == 200 and 'igjen på kvoten 200 kg' in ti['near']['a'] and ti['near']['conf'] == 0, 'kortet og stripa har samme «igjen»: 200 kg, og 900 kg torsk om bord kan landes på de 10 prosentene', ti['near'])
        check(ti['full']['left'] == 0 and 'Torskekvoten er full' in ti['full']['a'] and ('inntil %s tonn over kvoten' % T(ti['over'])) in ti['full']['a'] and ti['fullAb']['conf'] == 0, 'kvoten brukt opp: kortet står der og sier hvor mye som kan landes over, og leveringen tar det', [ti['full'], ti['fullAb']['conf']])
        check(('Fisket over, trekkes neste år0,5 / %s t' % T(ti['over'])) in ti['some']['a'] and ('inntil %s tonn over kvoten' % T(ti['over'] - 500)) in ti['some']['a'], '500 kg over: kortet sier hva som er fisket over og hva som er igjen av de 10 prosentene', ti['some']['a'][:400])
        check('De 10 prosentene' in ti['ten']['a'] and 'er også brukt' in ti['ten']['a'] and ti['ten']['conf'] == 300, 'de 10 prosentene brukt: kortet sier at mer torsk blir inndratt, og leveringen gjør det', ti['ten'])
        check(ti['red'], 'Rederi sier «Torskekvoten er fisket opp» når kvoten er fisket, ikke når de 10 prosentene også er det')
        # the open group in 2027: the saithe has a cap, and the card does not call it free
        op = await pg.evaluate("""(() => { const t0 = S.t, lic0 = S.lic; S.lic = null; const at = (y, sei) => { S.t = Math.round(hOfDoy(y, 60) * 60); const q = freshQuota(), H = S.t / 60; q.torsk = codLimitNow(H); q.sei = sei; PHONE.render(); return ((document.querySelector('#kvFull') || {}).textContent || '').split(String.fromCharCode(160)).join(' '); };
          const r = {a26:at(2026, 40000), a27:at(2027, 10000), f27:at(2027, 30000)}; S.t = t0; S.lic = lic0; S.quota = null; freshQuota(); PHONE.render(); return r; })()""")
        check('Hyse og seifritt fiske' in op['a26'] and 'Hysefritt fiske' in op['a27'] and 'Seiigjen på kvoten 20,0 t' in op['a27'] and 'Seibifangst, inntil 20 % av landingen' in op['f27'] and 'Fisk hyse og andre arter' in op['f27'] and 'Fisk hyse, sei og andre arter' in op['a27'],
              'åpen gruppe: seien er fri i 2026, og i 2027 sier kortet hva som er igjen av de 30 tonnene, og at den er bifangst etter dem', {k: v[:200] for k, v in op.items()})
        # the bycatch rows against the landing itself: the saithe's maximum used, 1 000 kg saithe in a landing of 2 500 kg: the card says 20 %,
        # and the landing confiscates what is over 20 %; and with the fresh-fish scheme on (1 August) the card says what goes outside the quota
        by = await pg.evaluate("""(() => { const H = S.t / 60, q = quotaState(), LQ = licQ(S.lic, H); q.torsk = codLimitNow(H); q.sei = LQ.sei[0]; PHONE.render(); const a = (document.querySelector('#kvFull') || {}).textContent || '';
          S.hold = [{sp:'sei', kg:1000, t:S.t, q:1, fresh:100}, {sp:'lange', kg:1500, t:S.t, q:1, fresh:100}]; const r = landConf(H, q, access()); S.hold = []; q.sei = 0; const tons = (LQ.sei[0] / 1000).toFixed(1).replace('.', ',');
          PHONE.render(); const b = (document.querySelector('#kvFull') || {}).textContent || ''; return {a, conf:r.confBy && r.confBy.sei, tons, b, hyseInf:!isFinite(LQ.hyse[0])}; })()""")
        ax = by['a'].replace('\u00a0', ' '); bx = by['b'].replace('\u00a0', ' ')
        check('Seibifangst, inntil 20 % av landingen' in ax and abs((by['conf'] or 0) - 0.5) < 0.01 and ('Seiigjen på kvoten ' + by['tons'] + ' t') in bx and (not by['hyseInf'] or 'Hysefritt fiske' in bx),
              'seien: maksimalkvoten brukt gir «bifangst, inntil 20 %», og leveringen inndrar det over 20 % (halvparten av 1 000 kg i 2 500); ellers tonnene som er igjen', {'conf': by['conf'], 'tons': by['tons'], 'a': ax[:120]})
        ff2 = await pg.evaluate("(() => { const t0 = S.t, y = yearH(S.t / 60); S.t = Math.round(hOfDoy(y, doyOf(y, 8, 1)) * 60); const q = freshQuota(), H = S.t / 60, pct = ffPct(H); q.torsk = codLimitNow(H); PHONE.render(); const a = (document.querySelector('#kvFull') || {}).textContent || ''; S.t = t0; S.quota = null; freshQuota(); PHONE.render(); return {a, pct}; })()")
        check(ff2['pct'] > 0 and 'går utenom kvoten' in ff2['a'] and ('nå: %d' % round(ff2['pct'] * 100)) in ff2['a'].replace('\u00a0', ' ') and 'Når ferskfiskordningen starter' not in ff2['a'], 'lukket gruppe 1. august: kortet sier at torsk innenfor ferskfiskordningen går utenom kvoten', {'pct': ff2['pct'], 'a': ff2['a'][:200]})
        kr = await pg.evaluate("(() => { const keep = S.lic; S.lic = {id:'konv', kf:3.49, hl:'x'}; const q = freshQuota(); q.torsk = codLimitNow(S.t / 60); let r; try { PHONE.render(); r = !!document.querySelector('#kvFull'); } catch (e){ r = String(e); } S.lic = keep; S.quota = null; freshQuota(); return r; })()")
        check(kr is False, 'en havtillatelse uten hav-merket (eldre lagring) får heller ikke kortet', kr)
        hv = await pg.evaluate("(() => { S.lic = {id:'konv', hav:true, kf:3.49, hl:'Konvensjonell havfisketillatelse'}; const q = freshQuota(); q.torsk = codLimitNow(S.t / 60); PHONE.render(); const r = !!document.querySelector('#kvFull'); S.lic = null; S.quota = null; S.hold = []; PHONE.render(); return r; })()")
        check(not hv, 'en havtillatelse får ikke kortet (ingen bifangst av torsk der, og egen side)', hv)
        check(all(not x for x in fits), 'ingenting stikker ut av telefonen i 1280×800, 800×1280 eller 390×844', fits)
        await pg.evaluate("PHONE.show(false)")
        print('errors:', errs[:5]); await br.close()

asyncio.run(main())
