"""The paint shop (ui/10j-paint.js, vessel3d.js HULLPAL/hullLiv; Jonas 06.10.2026): a button of its own under Verft; the page shows the
hull colours, a tapped colour shows on the boat (hullLiv) before anything is paid; the first choice on a boat is free, the next costs
about 1 % of the boat's price (at least 1 500 kr); the paint is kept in the save; closing the drawer ends the trying; a boat bought in
trade starts unpainted with a free first choice again. Prints OK or FEIL per check."""
from _env import GAME, boot, HAV, models
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg); await models(pg, *HAV)
        await pg.evaluate("(() => { S.boat.status = 'port'; S.cash = 50000; DOCK.render(); })()")
        fan = await pg.evaluate("DOCK.items('verft').map(x => x.id)")
        check('maler' in fan, 'Verft has a button of its own for the paint shop', fan)
        # the page: the colours, the first choice free
        await pg.evaluate("DOCK.open('maler')"); await pg.wait_for_selector('#drawerBody .pnt-sw')
        pgv = await pg.evaluate("""(() => { const sw = [...document.querySelectorAll('#drawerBody .pnt-sw[data-pa=pntsel]')], btn = document.querySelector('#drawerBody [data-pa=pntgo]');
          return {n:sw.length, title:document.getElementById('drawerTitle') ? document.getElementById('drawerTitle').textContent : '', btn:btn.textContent, dis:btn.disabled, painting:G3.painting}; })()""")
        check(pgv['n'] == 17 and pgv['dis'] and pgv['painting'], 'the paint shop shows the original and 16 hull colours, nothing to paint until one is chosen, and the 3D view turns round the boat', pgv)
        # (28.12.2026) the open wooden boat's two other zones by their own names, not a wheelhouse and a deck she has not got
        zn = await pg.evaluate("(() => { const t = document.getElementById('drawerBody').innerText; return {type:S.boat.type, own:['Innredningen', 'Dørken og ripa'].every(x => t.toLowerCase().includes(x.toLowerCase())), house:/rufftak|kahytten og overbygget/i.test(t) || [...document.querySelectorAll('#drawerBody h4')].some(h => /^(Overbygg|Dekk)$/i.test(h.textContent.trim())), pick:['house', 'deck'].map(k => document.querySelectorAll('#drawerBody .pnt-sw[data-pa=pntz][data-d=' + k + ']').length)}; })()")
        check(zn['type'] == 'trebat' and zn['own'] and not zn['house'], 'the open boat offers the fittings and the floor by those names', zn)
        # trying a colour: on the boat, nothing paid
        cash0 = await pg.evaluate("S.cash")
        t = await pg.evaluate("""(() => { document.querySelector('#drawerBody .pnt-sw[data-k=kobolt]').click(); const btn = document.querySelector('#drawerBody [data-pa=pntgo]');
          return {pre:PAINTPRE, liv:hullLiv(S.boat), btn:btn.textContent, dis:btn.disabled, cash:S.cash, own:S.boat.liv || null}; })()""")
        check(t['pre'] and t['pre'].get('hull') == 'kobolt' and t['liv'] and abs(t['liv']['hull'][2] - 0.55) < 1e-6 and 'gratis' in t['btn'] and not t['dis'] and t['cash'] == cash0 and t['own'] is None,
              'a tapped colour shows on the boat at once, nothing is paid, and the first choice says free', t)
        # painting: free the first time
        await pg.evaluate("document.querySelector('#drawerBody [data-pa=pntgo]').click()")
        a = await pg.evaluate("({liv:S.boat.liv, cash:S.cash, log:S.log.slice(-1)[0].no})")
        check(a['liv'] == {'hull': 'kobolt'} and a['cash'] == cash0 and 'koboltblå' in a['log'], 'the first paint job is free and the boat keeps the colour', a)
        # the next costs about 1 % of the boat's price, at least 1 500 kr
        b = await pg.evaluate("""(() => { document.querySelector('#drawerBody .pnt-sw[data-k=oksblod]').click(); const btn = document.querySelector('#drawerBody [data-pa=pntgo]').textContent, pr = PAINT.price(S.boat);
          document.querySelector('#drawerBody [data-pa=pntgo]').click(); return {btn, pr, want:Math.max(1500, Math.round(VESSELS[S.boat.type].price / 10000) * 100), paid:%d - S.cash, liv:S.boat.liv}; })()""" % cash0)
        check(b['pr'] == b['want'] and b['paid'] == b['pr'] and b['liv'] == {'hull': 'oksblod'} and 'gratis' not in b['btn'], "painting again costs about 1 % of the boat's price, at least 1 500 kr", b)
        # a design: tried on before it is bought (shows on the boat, a buy button with the price), bought (a test here, no payment), then
        # the boat's and yours on every boat, and it goes to the others with the paint; its line is cut into the hull
        dz = await pg.evaluate("""(() => { const q = s => document.querySelector('#drawerBody ' + s);
          q('.pnt-sw[data-pa=pntd][data-d=ripe][data-k=hvit]').click(); const tried = {liv:hullLiv(S.boat), note:document.getElementById('drawerBody').innerText.includes('Du prøver ripestripe'), buy:!!q('[data-pa=pntbuy][data-d=ripe]'), own:PAINT.owned('ripe')};
          q('[data-pa=pntbuy][data-d=ripe]').click(); const after = {own:PAINT.owned('ripe'), liv:JSON.parse(JSON.stringify(S.boat.liv)), str:livStr(S.boat)};
          const base = buildVesselModel('sjark', 1, {hull:[0.1, 0.25, 0.55, 0.6]}), cut = buildVesselModel('sjark', 1, {hull:[0.1, 0.25, 0.55, 0.6], ripe:[0.93, 0.94, 0.93]});
          let white = 0; for (let i = 0; i < cut.o.c.length; i += 4) if (cut.o.c[i] > 0.3 && Math.abs(cut.o.c[i] - cut.o.c[i + 2]) < 0.02 && cut.o.c[i + 1] > 0.3) white++;
          return {tried, after, nBase:base.o.p.length / 3, nCut:cut.o.p.length / 3, white, fits:Object.keys(VESSELS).map(t => [t, DESIGNS.filter(k => designFits(t, k)).join(',')])}; })()""")
        tr, af = dz['tried'], dz['after']
        check(tr['liv'] and tr['liv'].get('ripe') and tr['note'] and tr['buy'] and not tr['own'] and af['own'] and af['liv'].get('d', {}).get('ripe') == 'hvit' and 'r:hvit' in af['str']
              and dz['nCut'] > dz['nBase'] and dz['white'] > 30 and all(f for t, f in dz['fits']),
              'a design is tried on the boat before it is bought, then it is yours, on the boat and in what the others see; its stripe is cut into the hull, and every type can wear some', {'tried': tr, 'after': af, 'n': [dz['nBase'], dz['nCut'], dz['white']], 'fits': dz['fits']})
        # the flag: Norway's rectangle as she came; another nation and shape tried, then the flags bought (a test), on the boat and in what the
        # others see; Norway's swallowtail is not offered (lov om Norges flagg); the picture keeps the notch clear
        fl = await pg.evaluate("""(() => { const q = s => document.querySelector('#drawerBody ' + s); const n0 = q('[data-pa=pntfs][data-k=splitt]').disabled;
          q('.pnt-fl[data-k=SE]').click(); q('[data-pa=pntfs][data-k=vimpel]').click(); const tried = {f:flagOf(PAINTPRE), buy:!!q('[data-pa=pntbuy][data-d=flagg]'), price:(q('[data-pa=pntbuy][data-d=flagg]') || {}).textContent};
          q('[data-pa=pntbuy][data-d=flagg]').click(); const after = {own:PAINT.owned('flagg'), flag:S.boat.liv && S.boat.liv.flag, str:livStr(S.boat)};
          const cv = document.createElement('canvas'); cv.width = 100; cv.height = 75; flagCanvas(cv, 'DK', 'splitt'); const g = cv.getContext('2d'), notch = g.getImageData(95, 37, 1, 1).data[3], body = g.getImageData(20, 10, 1, 1).data[3];
          return {n0, tried, after, notch, body, n:Object.keys(FLAGS).length}; })()""")
        check(fl['n0'] and fl['tried']['f'] == {'code': 'SE', 'shape': 'vimpel'} and fl['tried']['buy'] and fl['after']['own'] and fl['after']['flag'] == {'c': 'SE', 's': 'vimpel'}
              and 'f:SE.vimpel' in fl['after']['str'] and fl['notch'] == 0 and fl['body'] == 255 and fl['n'] >= 40,
              "the flag: Norway's swallowtail is not offered, another nation and shape show on the boat when tried, and once the flags are yours she flies it and the others see it", fl)
        # the registration mark: the home harbour's municipality's letters and a number no real vessel there has; a real boat's number is
        # refused; one's own number (a test purchase) goes on the boat, on the permit and to the others; Ø travels as 2 and comes back
        rg = await pg.evaluate("""(() => { const r0 = Object.assign({}, regOf(S.boat)), real = REGM.k.senja[2][2], q = s => document.querySelector('#drawerBody ' + s);
          const card = document.getElementById('drawerBody').innerText.includes(regText(r0));
          q('#pntNum').value = real; q('[data-pa=pntreg]').click(); const refused = regOf(S.boat).n === r0.n;
          let n = 777; while (REGM.k.senja[2].includes(n)) n++; q('#pntNum').value = n; q('[data-pa=pntreg]').click();
          return {r0, used:REGM.k.senja[2].includes(r0.n), card, refused, n, r1:regOf(S.boat), own:PAINT.owned('reg'), str:livStr(S.boat), back:livMark(livStr(S.boat)), oe:livMark('m:N.12.B2'),
            nostrip:Object.keys(VESSELS).filter(t => !markStrips(t))}; })()""")
        await pg.wait_for_function("regOf(S.boat).n !== %d" % rg['r0']['n'], timeout=10000)
        rg2 = await pg.evaluate("({r:regOf(S.boat), papers:(PHONE.open('kvote'), document.getElementById('phView').innerText)})")
        await pg.evaluate("PHONE.show(false)")
        want = 'T-%d-LK' % rg['n']
        check(rg['r0']['f'] == 'T' and rg['r0']['k'] == 'LK' and not rg['used'] and rg['card'] and rg['refused'] and rg2['r']['n'] == rg['n'] and want in rg2['papers']
              and rg['back'] in (want, 'T-%d-LK' % rg['r0']['n']) and rg['oe'] == 'N-12-BØ' and rg['nostrip'] == [],
              "the registration mark: Senja's letters (T-..-LK) and a number no real boat there has; a real boat's number is refused, one's own goes on the boat and the permit; it travels to the others; every type has its place on her hull", {'rg': rg, 'r': rg2['r']})
        # the name and the mark never on each other (tilbakemelding #76: on the havsjark the model's name boards lay where the mark stands on
        # the bows): on every type the side name strips and the mark's strips do not overlap on the same side, beyond their margins
        lap = await pg.evaluate("""(() => { const out = {}, box = s => { const P = s[0].concat(s[1]); return {sd:Math.sign(P.reduce((a, p) => a + p[0], 0)), y0:Math.min(...P.map(p => p[1])), y1:Math.max(...P.map(p => p[1])), z0:Math.min(...P.map(p => p[2])), z1:Math.max(...P.map(p => p[2]))}; };
          for (const t of Object.keys(VESSELS)){ const N = nameStrips(t), M = markStrips(t); if (!N || !M) continue;
            for (const n of N.map(box)) for (const m of M.map(box)) if (n.sd === m.sd && n.z1 - n.z0 > 0.05 && Math.min(n.z1, m.z1) - Math.max(n.z0, m.z0) > 0.05 && Math.min(n.y1, m.y1) - Math.max(n.y0, m.y0) > 0.08)
              out[t] = Math.round((Math.min(n.z1, m.z1) - Math.max(n.z0, m.z0)) * 100) / 100 + ' x ' + Math.round((Math.min(n.y1, m.y1) - Math.max(n.y0, m.y0)) * 100) / 100 + ' m'; }
          return out; })()""")
        check(not lap, 'the name and the registration mark never lie on each other on any hull', lap)
        # the company logo: made from a sign, letters and two colours, tried on the boat and as the house flag before it is bought; bought (a
        # test), it is the company's and goes to the others in the paint code; a picture uploaded is made 256 px and small enough to share;
        # one the admin took away is gone from the boat at the next start, and the player is told why
        lg = await pg.evaluate("""(async () => { const q = s => document.querySelector('#drawerBody ' + s);
          const nSym = document.querySelectorAll('#drawerBody [data-pa=pntlg]').length; q('[data-pa=pntlg][data-k=fisk]').click(); q('#pntLogoTxt').value = 'jh'; q('[data-pa=pntlgt]').click();
          q('.pnt-sw[data-pa=pntlgc][data-d=c1][data-k=oksblod]').click(); const tried = {L:PAINTPRE.logo, own:PAINT.owned('logo'), buy:!!q('[data-pa=pntbuy][data-d=logo]'), house:!!q('.pnt-fl[data-k=LOGO]'), nostrip:Object.keys(VESSELS).filter(t => !logoStrips(t))};
          q('.pnt-fl[data-k=LOGO]').click(); tried.flag = flagOf(PAINTPRE).code;
          q('[data-pa=pntbuy][data-d=logo]').click(); await new Promise(r => setTimeout(r, 50)); q('[data-pa=pntgo]') && !q('[data-pa=pntgo]').disabled && q('[data-pa=pntgo]').click();
          const after = {own:PAINT.owned('logo'), L:S.logo, flag:S.boat.liv && S.boat.liv.flag, str:livStr(S.boat), back:logoParse(livStr(S.boat))};
          const cv = document.createElement('canvas'); cv.width = 900; cv.height = 500; const g = cv.getContext('2d'); for (let i = 0; i < 400; i++){ g.fillStyle = 'hsl(' + (i * 37 % 360) + ',70%,50%)'; g.fillRect(Math.random() * 900, Math.random() * 500, 60, 40); }
          const blob = await new Promise(r => cv.toBlob(r, 'image/png')), dt = new DataTransfer(); dt.items.add(new File([blob], 'logo.png', {type:'image/png'}));
          DOCK.open('maler'); const inp = q('#pntLogoFile'); inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles:true}));
          for (let i = 0; i < 50 && !(PAINTPRE && PAINTPRE.logo && PAINTPRE.logo.kind === 'u'); i++) await new Promise(r => setTimeout(r, 100));
          const up = PAINTPRE && PAINTPRE.logo; const upInfo = up ? {kind:up.kind, len:(up.img || '').length, type:(up.img || '').slice(0, 15)} : null;
          let wh = null; if (up && up.img){ const im = new Image(); im.src = up.img; await im.decode(); wh = [im.naturalWidth, im.naturalHeight]; }
          q('[data-pa=pntgo]').click(); await new Promise(r => setTimeout(r, 50)); const upSet = S.logo && S.logo.kind;
          const rpc0 = cloudRpc, on0 = CLOUD.on, u0 = CLOUD.user, msgs0 = S.msgs.length; CLOUD.on = true; CLOUD.user = {id:'x'}; window.cloudRpc = async fn => fn === 'logo_mine' ? {ver:3, removed:true, reason:'Støtende innhold'} : null;
          await logoCheck(); const removed = {L:S.logo, flag:S.boat.liv && S.boat.liv.flag || null, msg:(S.msgs.slice(msgs0)[0] || {}).no || '', own:PAINT.owned('logo')};
          window.cloudRpc = rpc0; CLOUD.on = on0; CLOUD.user = u0; DOCK.open('maler');
          return {nSym, nLogo:Object.keys(LOGOSYM).length, tried, after, upInfo, wh, upSet, removed}; })()""")
        tr, af, rm = lg['tried'], lg['after'], lg['removed']
        check(lg['nSym'] == lg['nLogo'] and tr['L'] == {'kind': 'g', 'sym': 'fisk', 'txt': 'JH', 'c1': 'oksblod', 'c2': 'hvit'} and not tr['own'] and tr['buy'] and tr['house'] and tr['flag'] == 'LOGO'
              and tr['nostrip'] == [] and af['own'] and af['L'] and af['L'].get('sym') == 'fisk' and (af['flag'] or {}).get('c') == 'LOGO' and 'l:g.fisk.JH.oksblod.hvit' in af['str'] and af['back'] and af['back'].get('txt') == 'JH',
              'the company logo: a sign, letters and colours tried on the boat and as the house flag, then bought it is the company\'s, flies as her flag and goes to the others; every type has a place for it on her hull (all of them since 07.11.2026: the ringnotbåt had none)', {'tried': tr, 'after': af})
        check(lg['upInfo'] and lg['upInfo']['kind'] == 'u' and lg['upInfo']['len'] <= 58000 and lg['upInfo']['type'].startswith('data:image/') and lg['wh'] == [256, 256] and lg['upSet'] == 'u',
              'an uploaded picture is made 256 × 256 and small enough to share, tried on the boat and then put on', {k: lg[k] for k in ('upInfo', 'wh', 'upSet')})
        check(rm['L'] is None and rm['flag'] == {'c': 'NO', 's': 'rekt'} and 'Støtende innhold' in rm['msg'] and 'uten å betale' in rm['msg'] and rm['own'],
              'a picture the admin took away is gone from the boat and the flag at the next start, the player is told why and may upload another without paying', rm)
        # the name's lettering and ink (TP2, steg 109): three letterings and the inks on a card of its own, tried on the boat before it is
        # bought (nothing on the boat, a buy button with the price), bought (a test) it is the account's, on the boat and in what the others
        # see with the home port; an ink that does not read against the paint under some of the name says so; automatic takes it off
        nv = await pg.evaluate("""(async () => { const q = s => document.querySelector('#drawerBody ' + s), txt = () => document.getElementById('drawerBody').innerText;
          const card = {fonts:[...document.querySelectorAll('#drawerBody [data-pa=pntnf]')].map(e => e.dataset.k), inks:document.querySelectorAll('#drawerBody [data-pa=pntnc]').length,
            on:(q('[data-pa=pntnf].on') || {}).dataset, auto:!!q('[data-pa=pntnc][data-k=auto].on'), price:(q('#pnt-navn .pnt-own') || {}).textContent};
          q('[data-pa=pntnf][data-k=a]').click(); q('.pnt-sw[data-pa=pntnc][data-k=gull]').click();
          const tried = {pre:{nf:PAINTPRE.nf, nc:PAINTPRE.nc}, own:PAINT.owned('navn'), buy:!!q('[data-pa=pntbuy][data-d=navn]'), note:txt().includes('Du prøver navnet'), boat:S.boat.liv && S.boat.liv.nf || null, on:(q('[data-pa=pntnf].on') || {dataset:{}}).dataset.k};
          q('[data-pa=pntbuy][data-d=navn]').click(); await new Promise(r => setTimeout(r, 50));
          const after = {own:PAINT.owned('navn'), nf:S.boat.liv && S.boat.liv.nf, nc:S.boat.liv && S.boat.liv.nc, str:livStr(S.boat), home:S.home, seen:livName(livStr(S.boat))};
          q('.pnt-sw[data-pa=pntnc][data-k=' + S.boat.liv.hull + ']').click(); const weak = txt().includes('leses dårlig');
          q('[data-pa=pntnc][data-k=auto]').click(); q('[data-pa=pntnf][data-k=s]').click(); const noWeak = !txt().includes('leses dårlig');
          q('[data-pa=pntgo]').click(); const go = {nf:S.boat.liv.nf, nc:S.boat.liv.nc || null, str:livStr(S.boat)};
          return {card, tried, after, weak, noWeak, go}; })()""")
        cd, tr, af, go = nv['card'], nv['tried'], nv['after'], nv['go']
        check(cd['fonts'] == ['b', 's', 'a'] and cd['inks'] >= 18 and cd['on'] and cd['on'].get('k') == 'b' and cd['auto'] and '29 kr' in (cd['price'] or '')
              and tr['pre'] == {'nf': 'a', 'nc': 'gull'} and not tr['own'] and tr['buy'] and tr['note'] and tr['boat'] is None and tr['on'] == 'a'
              and af['own'] and af['nf'] == 'a' and af['nc'] == 'gull' and 'n:a.gull' in af['str'] and ('k:' + af['home']) in af['str'] and af['seen'] == {'f': 'a', 'c': 'gull'}
              and nv['weak'] and nv['noWeak'] and go['nf'] == 's' and go['nc'] is None and 'n:s.auto' in go['str'],
              "the name: three letterings and the inks (automatic, white, black, gold and the palette's), tried on the boat before it is bought (29 kr), then the account's, on the boat and in what the others see with the home port; an ink that does not read says so; automatic takes the ink off", nv)
        # too little money (with the overdraft used up, Økonomi 2): the button is off
        c = await pg.evaluate("""(() => { S.cash = 100 - kkLimit(); document.querySelector('#drawerBody .pnt-sw[data-k=gul]').click(); const btn = document.querySelector('#drawerBody [data-pa=pntgo]');
          return {dis:btn.disabled, note:document.getElementById('drawerBody').innerText.includes('ikke nok penger')}; })()""")
        check(c['dis'] and c['note'], 'without the money the button is off and says so', c)
        # closing the drawer ends the trying; the paint is in the save
        d = await pg.evaluate("""(() => { DOCK.close(); save(); const sv = JSON.parse(localStorage.getItem('kystfiske_v2') || '{}'), v = (sv.fleet || []).find(x => x.id === sv.cur) || {};
          return {pre:PAINTPRE, painting:G3.painting, liv:hullLiv(S.boat), saved:(v.boat && v.boat.liv) || (sv.boat && sv.boat.liv) || null}; })()""")
        check(d['pre'] is None and not d['painting'] and d['liv'] and abs(d['liv']['hull'][0] - 0.42) < 1e-6 and d['saved'] and d['saved'].get('hull') == 'oksblod',
              'closing the drawer ends the trying and the turning camera; the boat keeps her paint, and it is in the save', d)
        # a boat bought in trade starts unpainted, with a free first choice
        e = await pg.evaluate("""(() => { PHONE.switchVessel('sjark'); return {type:S.boat.type, liv:S.boat.liv || null}; })()""")
        check(e['type'] == 'sjark' and e['liv'] is None, 'a boat taken in trade starts in her own colour with a free first choice', e)
        # the superstructure and the decks (paint zones 3 and 4) on the snekke from the Blender round: the model has them, the colours reach
        # the painter and go to the others with the paint. The wooden boat has had them since 28.12.2026 (built again so she can be painted part by
        # part): the fittings and the floor, each repainted in her model with the tiller and the rudder following the hull, and called by their
        # own names in the shop (an open boat has no wheelhouse). Before then this check held that she had none
        z = await pg.evaluate("""(() => { const Z = glbZones('snekke'), W = glbZones('trebat'), sk = glbZones('skiff'), m = modelLiv({hull:'hvit', house:'marine', deck:'lysgra'}), str = livStr({liv:{hull:'hvit', house:'marine', deck:'lysgra'}}), L = livParse(str);
          const G = glbLoad('trebat'), same = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > 1e-4) n++; return n; }, LV = {hull:[0.1, 0.1, 0.5], house:[0.5, 0.1, 0.1], deck:[0.1, 0.5, 0.1]}, moved = {};
          for (const k of ['hull', 'house', 'deck']) for (const pn of ['lod0', 'lodm', 'lod1', 'tiller']){ const P = G.parts[pn]; if (P) moved[k + ':' + pn] = same(P.c, glbPaint(P, {[k]:LV[k]}).c); }
          const shades = new Set(); { const P = G.parts.lod0; for (let i = 0; i < P.zone.length; i++) if (P.zone[i] === 1) shades.add(Math.round(P.ao[i] * 50)); }
          return {z3:!!Z[3], z4:!!Z[4], w:[1, 2, 3, 4].map(k => !!W[k]), sk3:!!sk[3], moved, shades:shades.size, house:m && m.house, deck:m && m.deck, str, back:!!(L && L.house && L.deck), key:livKey(m)}; })()""")
        mv = z['moved']
        check(z['w'] == [True] * 4 and all(mv[k + ':' + p] > 0 for k in ('hull', 'house', 'deck') for p in ('lod0', 'lodm')) and mv['hull:lod1'] > 0 and mv['hull:tiller'] > 0 and mv['house:tiller'] == 0 and z['shades'] >= 12,
              'the wooden boat is painted part by part: the hull, the fittings and the floor each change their own faces, near and at a distance, the rudder with the hull; the planks keep their shades under the paint', z)
        check(z['z3'] and z['z4'] and z['house'] and z['deck'] and z['str'] == 'h:hvit;o:marine;d:lysgra' and z['back'] and 'marine' not in z['key'] and len(z['key']) > 10,
              'the snekke has the superstructure and deck zones, and their colours are shared with the paint and come back', z)
        check(errs == [], 'sidefeil', errs)
        await br.close()

asyncio.run(main())
