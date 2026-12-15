"""«Hvorfor?» by the refusals and «Les mer» in Ordboka (OV5, steg 244, ui/07e-hjelpknapp.js HVORFOR, HJQ.hvorfor, HJQ.toastHvorfor,
HJQ.lesMer; ui/05k-ordbok.js ORDBOK's fifth field). One check per link: the tap opens the right page in Håndboka, is counted as
hjelp {s:'hvorfor:<place>' or 'ord:<word>', a:<page>}, the button is at least 48 px high, and ‹ goes back where the player was: to
the app when it stood in a phone app, else the phone closes (the drawer or the chart under it).
The six places: Autonav's no (a toast in the chart plotter), the plan's no (the drawer «Driftsplan»), the quota full and what was
confiscated (the Kvote app), the plant's no (a toast at the quay) and the wave limit (the Weather app in yellow or red). The words:
åpen gruppe, hjemmel, lott, sløyd and rund vekt.
HVF_ROD=1 points every place and word at a page that does not exist, as the test was seen red. Prints OK or FEIL per check, and
screenshots in both formats and a phone, Norwegian and English (tests/out/hvorfortest/)."""
from _env import boot
import asyncio, os
from playwright.async_api import async_playwright

OUT = 'hvorfortest'   # (_env chdirs to tests/out)
ROD = os.environ.get('HVF_ROD') == '1'


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def tap(pg, sel):
    await pg.evaluate("(s => document.querySelector(s).click())", sel); await pg.wait_for_timeout(350)


SIZE = "(s => { const e = document.querySelector(s); if (!e || e.offsetParent === null && getComputedStyle(e).position !== 'fixed') return null; const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })"
LAST = "(() => window.__ev.filter(e => e[0].startsWith('hjelp')).slice(-1)[0] || null)"
STATE = "(id => ({open:PHONE.isOpen(), app:PHONE.app, side:!!document.querySelector('#phView #hbs-' + id)}))"


async def follow(pg, tag, sel, s, page, back, shot=None):
    """the link at sel: 48 px, opens page, counted as hjelp {s, a:page}; ‹ then goes back to back (an app id, or None: the phone closes)"""
    sz = await pg.evaluate(SIZE, sel)
    check(sz is not None and sz[1] >= 48, tag + ': ' + s + ' er minst 48 px høy', sz)
    if shot:
        await pg.evaluate("(s => document.querySelector(s).scrollIntoView({block:'center'}))", sel); await pg.wait_for_timeout(200)
        await pg.screenshot(path=os.path.join(OUT, shot))
    await tap(pg, sel)
    st = await pg.evaluate(STATE, page)
    check(st['open'] and st['app'] == 'handbok' and st['side'], tag + ': ' + s + ' åpner siden ' + page, st)
    check(await pg.evaluate(LAST) == ['hjelp', {'s': s, 'a': page}], tag + ': ' + s + ' telles som hjelp {s, a}', await pg.evaluate(LAST))
    if not st['side']:   # (a grey tap: no page opened; the player stays where he was, in the app or with the phone shut)
        if not back: await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(300)
        return
    await tap(pg, '#phView .hb-up')
    st = await pg.evaluate("({open:PHONE.isOpen(), app:PHONE.app})")
    check((st['open'] and st['app'] == back) if back else not st['open'], tag + ': ‹ går tilbake ' + ('til ' + back if back else 'dit spilleren var (telefonen lukkes)'), st)


async def run(b, w, h, tag, lang, full):
    pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    await pg.evaluate("window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d]); S.lang = '" + lang + "'; refreshAll()")
    await pg.evaluate("OPPSLAG.hent()"); await pg.wait_for_function("OPPSLAG.klar()", timeout=10000)
    if ROD: await pg.evaluate("for (const k in HJQ.HVORFOR) HJQ.HVORFOR[k] = 'finnes-ikke'; for (const w of ORDBOK) if (w[4]) w[4] = 'finnes-ikke'")
    p = tag + '-' + lang
    # 1 the quota full (the Kvote app, «Mine kvoter»): the open group's cod quota landed in full
    await pg.evaluate("(() => { const H = S.t / 60, q = quotaState(); q.torsk = codLimitNow(H); q.conf = 120; q.confKr = 2400; })(); PHONE.show(true)")
    await tap(pg, '#phView [data-pa=open][data-a=kvote]')
    has = await pg.evaluate("!!document.querySelector('#kvFull .hj-why')")
    check(has, p + ': kortet «Torskekvoten er full» har «Hvorfor?»')
    if has: await follow(pg, p, '#kvFull .hj-why', 'hvorfor:kvotefull', 'kvota-er-full', 'kvote', p + '-kvotefull.png' if full else None)
    # 2 what was confiscated this year (the same app, the card «Inndratt i år»)
    sel = "#phView .hj-why[data-hjs='hvorfor:inndratt']"
    has = await pg.evaluate("(s => !!document.querySelector(s))", sel)
    check(has, p + ': kortet «Inndratt i år» har «Hvorfor?»')
    if has: await follow(pg, p, sel, 'hvorfor:inndratt', 'inndratt', 'kvote', p + '-inndratt.png' if full else None)
    # 3 the wave limit (the Weather app): the boat's limits made small, so the forecast is yellow and red
    await pg.evaluate("window.__risk = BOAT.risk.slice(); BOAT.risk = [0.01, 0.02, 0.5, 1]"); await tap(pg, '#phone .ph-nav [data-pa=home]'); await tap(pg, '#phView [data-pa=open][data-a=vaer]')
    sel = "#phView .hj-why[data-hjs='hvorfor:bolge']"
    has = await pg.evaluate("(s => !!document.querySelector(s))", sel)
    check(has, p + ': Vær-varselet i gult og rødt har «Hvorfor?»')
    if has: await follow(pg, p, sel, 'hvorfor:bolge', 'vaeret-og-bolgene', 'vaer', p + '-bolge.png' if full else None)
    await pg.evaluate("BOAT.risk = window.__risk")
    await tap(pg, '#phone .ph-nav [data-pa=home]')
    await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(300)
    # 4 the plan's no (the drawer «Driftsplan»): a new plan without a place is not ready
    await pg.evaluate("DOCK.open('drift')"); await pg.wait_for_timeout(400)
    if await pg.evaluate("!!document.querySelector('#drawerBody [data-pa=p2-new]')"): await tap(pg, '#drawerBody [data-pa=p2-new]')
    await pg.evaluate("DOCK.open('drift')"); await pg.wait_for_timeout(400)
    sel = "#drawerBody .hj-why[data-hjs='hvorfor:drift']"
    has = await pg.evaluate("(s => !!document.querySelector(s))", sel)
    check(has, p + ': driftsplanen som ikke er klar, har «Hvorfor?»', await pg.evaluate("document.querySelector('#drawerBody').innerText.slice(0, 160)"))
    if has:
        await follow(pg, p, sel, 'hvorfor:drift', 'driftsplanen-stopper', None, p + '-drift.png' if full else None)
        check(await pg.evaluate("!document.getElementById('drawer').hidden"), p + ': skuffen står der spilleren forlot den')
    await pg.evaluate("DOCK.close()"); await pg.wait_for_timeout(300)
    # 5 the plant's no (a toast at the quay): sell() at a plant that does not take the boat (portWhy says why; here made to say no)
    await pg.evaluate("(() => { const m = PORTS.find(q => q.mottak); S.boat.status = 'port'; S.boat.port = m.id; window.__pw = portWhy; portWhy = () => ['Mottaket her tar bare imot fra havfiskefartøy.', 'The plant here takes only ocean vessels.']; sell(); portWhy = window.__pw; })()")
    await pg.wait_for_timeout(200)
    sel = "#toast .hj-why[data-hjs='hvorfor:levering']"
    has = await pg.evaluate("(s => !!document.querySelector(s) && document.getElementById('toast').classList.contains('on'))", sel)
    check(has, p + ': mottakets nei i meldingen har «Hvorfor?»')
    if has: await follow(pg, p, sel, 'hvorfor:levering', 'levere-fisken', None, p + '-levering.png' if full else None)
    # 6 Autonav's no (a toast in the chart plotter): a tap Autonav finds no route to (the search made to find none)
    # (the boat in port, where the chart plotter plans; the tap 4 km out on water, the search made to find no way)
    await pg.evaluate("(() => { S.draft = []; window.__dw = draftWay; window.__il = isLandUI; window.__dn = deepNear; draftWay = async () => ({why:['Fant ingen rute dit.', 'Found no route there.'], st:{}}); isLandUI = () => false; deepNear = q => q; })()")
    await pg.evaluate("(async () => { const b = S.boat.pos; await leiaTo({x:b.x + 3, y:b.y + 3}); draftWay = window.__dw; isLandUI = window.__il; deepNear = window.__dn; })()")
    await pg.wait_for_timeout(400)
    sel = "#toast .hj-why[data-hjs='hvorfor:autonav']"
    has = await pg.evaluate("(s => !!document.querySelector(s) && document.getElementById('toast').classList.contains('on'))", sel)
    check(has, p + ': Autonavs nei i meldingen har «Hvorfor?»', await pg.evaluate("document.getElementById('toast').innerText"))
    if has: await follow(pg, p, sel, 'hvorfor:autonav', 'autonav-nei', None, p + '-autonav.png' if full else None)
    # the words: «Les mer» in Ordboka's explanation
    # (one sentence a paragraph: Ordboka marks at most one word in a piece of text)
    txt = ["Båten er i åpen gruppe.", "Den har ingen hjemmel.", "Mannskapet får lott.", "Sløyd fisk veier mindre.", "Fisken veies i rund vekt."] if lang == 'no' else ["The boat is in the open group.", "It has no participation right.", "The crew get shares.", "Gutted fish weighs less.", "The fish is weighed in round weight."]
    await pg.evaluate("(t => { let d = document.getElementById('hvfOrd'); if (!d){ d = document.createElement('div'); d.id = 'hvfOrd'; d.style.cssText = 'position:fixed;left:16px;top:120px;right:16px;background:#fff;color:#000;padding:12px;z-index:50;font-size:16px'; document.body.appendChild(d); } d.innerHTML = t.map(x => '<p>' + x + '</p>').join(''); ordbok(d); })", txt)
    words = [('åpen gruppe', 'hjemmel'), ('hjemmel', 'hjemmel'), ('lott', 'lott'), ('sløy', 'lasterommet-fullt'), ('rund vekt', 'lasterommet-fullt')]
    for i, (wd, page) in enumerate(words):
        n = await pg.evaluate("(k => { for (const e of document.querySelectorAll('#hvfOrd .ordw')){ const w = ORDBOK[+e.dataset.gl]; if (ordNavn(w) === k) return +e.dataset.gl; } return null; })", wd)
        check(n is not None, p + ': ordet «' + wd + '» er stiplet')
        if n is None: continue
        await pg.evaluate("(n => document.querySelector('#hvfOrd .ordw[data-gl=\"' + n + '\"]').click())", n); await pg.wait_for_timeout(250)
        await follow(pg, p, '#ordTip .hj-mer', 'ord:' + wd, page, None, p + '-ord.png' if full and i == 0 else None)
    await pg.evaluate("document.getElementById('hvfOrd').remove()")
    # a word on a page of the handbook: «Les mer» opens its page on top, and ‹ goes back to the page that was read (not out of the
    # handbook); a word for the page that is open has no «Les mer»
    await pg.evaluate("HJQ.apne('torskekvoten', true)"); await pg.wait_for_timeout(500)
    w = await pg.evaluate("(() => { for (const e of document.querySelectorAll('#phView .ordw')){ const r = ORDBOK[+e.dataset.gl]; if (r[4] && r[4] !== 'torskekvoten') return [+e.dataset.gl, r[4], ordNavn(r)]; } return null; })()")
    check(w is not None, p + ': siden «torskekvoten» har et stiplet ord med en annen side', w)
    if w:
        await pg.evaluate("(n => document.querySelector('#phView .ordw[data-gl=\"' + n + '\"]').click())", w[0]); await pg.wait_for_timeout(250)
        await tap(pg, '#ordTip .hj-mer')
        st = await pg.evaluate(STATE, w[1])
        check(st['app'] == 'handbok' and st['side'], p + ': «Les mer» i Håndboka åpner ' + w[1], st)
        await tap(pg, '#phView .hb-up')
        check(await pg.evaluate("!!document.querySelector('#phView #hbs-torskekvoten') && PHONE.app === 'handbok'"), p + ': ‹ går tilbake til siden som ble lest (torskekvoten)')
    own = await pg.evaluate("(() => { for (const e of document.querySelectorAll('#phView .ordw')){ if (ORDBOK[+e.dataset.gl][4] === 'torskekvoten'){ e.click(); return !!document.querySelector('#ordTip:not([hidden]) .hj-mer'); } } return null; })()")
    check(own is not True, p + ': et ord som peker på siden som er åpen, har ingen «Les mer»', own)
    await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(300)
    # the warning at the plant (landWarn): cod over the full quota aboard; «Hvorfor?» to the full quota's page
    lw = await pg.evaluate("(() => { const H = S.t / 60, q = quotaState(); q.torsk = codLimitNow(H); S.hold = [{sp:'torsk', kg:800, t:S.t, q:1, fresh:1}]; const m = PORTS.find(x => x.mottak); const h = landWarn(m); S.hold = []; return h.includes('data-hjs=\"hvorfor:kvotefull\"') ? 'kvotefull' : h.includes('data-hjs=\"hvorfor:inndratt\"') ? 'inndratt' : h.slice(0, 80); })()")
    check(lw == 'kvotefull', p + ': varselet ved levering med torsk over full kvote har «Hvorfor?» til kvota full', lw)
    check(errs == [], p + ': sidefeil', errs)
    await pg.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await run(b, 800, 1280, 'staaende', 'no', True)
        await run(b, 1280, 800, 'liggende', 'en', True)
        await run(b, 390, 844, 'telefon', 'no', True)
        await run(b, 390, 844, 'telefon', 'en', False)
        await b.close()

asyncio.run(main())
