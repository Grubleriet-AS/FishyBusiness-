"""Put the game on the home screen (ui/10p-install.js, Jonas 11.10.2026): on an iPhone the steps with «Del» and «Legg til på Hjem-skjerm» (in the
card in Settings and in the card after the first landing), on Android the browser's own install dialog when it offers one, nothing when the
game already runs as the app. Steg PWA1 (15.12.2026): iOS 26 shows «···» then «Del», an older iOS the Share button; an iPhone guest is
asked too, with «Registrer meg» first; «Senere» is counted (install_later); the phone's home screen has the card; the first start
from the icon is counted (install_app) and gives APP_GIFT kr once, booked as «Velkommen til appen».
Pictures of Settings upright and on its side go to tests/out/install_*.png."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1'
# Safari 26 keeps the OS frozen at 18_6 in its user agent, only Version/26 says what runs (WebKit bug 298473)
IOS26 = IOS.replace('17_4', '18_6').replace('17.4', '26.1')
# the events the game sends, caught on the page
# (without a session in the cloud the game puts them in the page's queue, cloudEvAny -> cloudEvLater; both are caught)
CATCH = "window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d || {}]); cloudEvLater = (k, d) => window.__ev.push([k, d || {}]);"
AND = 'Mozilla/5.0 (Linux; Android 14; SM-A526B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36'
OUT = __file__.rsplit('/', 1)[0] + '/out/'
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False)[:300])
    if not c: bad.append(msg)

async def new(br, ua, w=390, h=844, init=''):
    ctx = await br.new_context(user_agent=ua, viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script("document.addEventListener('DOMContentLoaded', () => { if (!document.querySelector('link[rel=manifest]')) { const l = document.createElement('link'); l.rel = 'manifest'; l.href = 'manifest.webmanifest'; document.head.appendChild(l); } });" + init)
    await boot(pg); return ctx, pg, errs

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        # iPhone: steps in Settings and in the card after the first landing
        ctx, pg, errs = await new(br, IOS)
        r = await pg.evaluate("(() => { S.tut = 0; (PHONE.open('innst'), PHONE.dact('innst', 'sub', {s:'konto'}), PHONE.render()); const t = document.getElementById('phView').innerText; PHONE.show(false); return {can:INSTALL.can(), t}; })()")
        check(r['can'] and 'Hjem-skjerm' in r['t'] and 'Del' in r['t'], 'iPhone: Settings has the card with Share and Add to Home Screen', r)
        await pg.evaluate("localStorage.removeItem('dsb_install'); S.tut = 0; S.landN = 1; S.regAsk = 1; INSTALL.ask('test')")
        m = await pg.evaluate("(() => { const m = document.getElementById('modal'); return {open:!m.hidden, t:m.innerText}; })()")
        check(m['open'] and 'Legg til på Hjem-skjerm' in m['t'] and 'Senere' in m['t'], 'iPhone: the card after the first landing says how, with «Senere»', m)
        await pg.screenshot(path=OUT + 'install_ios_stående.png')
        await pg.evaluate("document.getElementById('modal').hidden = true")
        # the card is not there in the app
        await pg.evaluate("window.matchMedia = q => ({matches:/standalone/.test(q), addEventListener(){}, removeEventListener(){}, addListener(){}, removeListener(){}})")
        check(await pg.evaluate("!INSTALL.can() && INSTALL.card() === ''"), 'as the app on the home screen nothing is recommended')
        check(errs == [], 'sidefeil iPhone', errs); await ctx.close()
        # iOS 26: «···» then «Del»; «Senere» is counted; the phone's home screen has the card
        ctx, pg, errs = await new(br, IOS26)
        await pg.evaluate(CATCH + "localStorage.removeItem('dsb_install'); S.tut = 0; S.landN = 1; S.regAsk = 1; INSTALL.ask('test')")
        m = await pg.evaluate("document.getElementById('modal').innerText")
        check('···' in m and 'Del' in m and 'Legg til på Hjem-skjerm' in m and 'Varsel' in m, 'iOS 26: the card says «···» then «Del», and why (the notifications)', m)
        await pg.click('.inst .inst-fr')
        t = await pg.evaluate("document.getElementById('toast').innerText")
        check('Safari' in t and 'install_pic' in await pg.evaluate("window.__ev.map(e => e[0]).join(' ')"), 'a tap on the drawing says the button is in Safari (install_pic)', t)
        await pg.click('#instLater')
        r = await pg.evaluate("({hidden:document.getElementById('modal').hidden, ev:window.__ev.map(e => e[0])})")
        check(r['hidden'] and 'install_later' in r['ev'], '«Senere» closes the card and is counted (install_later)', r)
        r = await pg.evaluate("(() => { PHONE.show(true); const c = document.querySelector('#phView .ph-inst'); const t = c ? c.innerText : ''; if (c) c.click(); const m = document.getElementById('modal'); const o = {t, open:!m.hidden, mt:m.innerText, ev:window.__ev.map(e => e[0] + ':' + (e[1].src || ''))}; m.hidden = true; PHONE.show(false); return o; })()")
        check('app' in r['t'] and r['open'] and '···' in r['mt'] and 'install_go:home' in r['ev'], 'the phone\'s home screen has the card, and a tap shows the steps (install_go from home)', r)
        # an iPhone guest: asked too, with «Registrer meg» first
        r = await pg.evaluate(CATCH + "(() => { CLOUD.on = true; CLOUD.guest = true; window.__reg = 0; guestRegister = () => { window.__reg = 1; }; localStorage.removeItem('dsb_install'); const ok = INSTALL.ask('test'); const m = document.getElementById('modal'); const t = m.innerText; const b = document.getElementById('instReg'); if (b) b.click(); const o = {ok, t, reg:window.__reg, ev:window.__ev.map(e => e[0]), keep:JSON.parse(localStorage.getItem('dsb_install') || '{}')}; CLOUD.on = false; CLOUD.guest = false; return o; })()")
        check(r['ok'] and 'Registrer meg' in r['t'] and 'spillet ditt med' in r['t'] and r['reg'] == 1 and 'install_reg' in r['ev'] and r['keep'].get('reg') == 1, 'iPhone guest: asked with «Registrer meg» first, which opens the registration', r)
        # the first start from the icon: counted once, APP_GIFT kr once, booked
        r = await pg.evaluate(CATCH + "(async () => { window.matchMedia = q => ({matches:/standalone/.test(q), addEventListener(){}, removeEventListener(){}, addListener(){}, removeListener(){}}); document.getElementById('modal').hidden = true; S.tut = 0; delete S.appGift; localStorage.removeItem('dsb_install'); const c0 = S.cash; INSTALL.start(); await new Promise(r => setTimeout(r, 6500)); const c1 = S.cash; INSTALL.start(); await new Promise(r => setTimeout(r, 6500)); const L = S.ledger[S.ledger.length - 1] || {}; return {d1:c1 - c0, d2:S.cash - c1, gift:S.appGift, ev:window.__ev.map(e => e[0]), led:L.no, home:INSTALL.homeCard()}; })()")
        check(r['d1'] == 5000 and r['d2'] == 0 and r['gift'] == 1 and r['ev'].count('install_app') == 1 and r['ev'].count('install_gift') == 1 and r['led'] == 'Velkommen til appen' and r['home'] == '', 'first start from the icon: install_app once, 5 000 kr once, booked, no card in the app', r)
        check(errs == [], 'sidefeil iOS 26', errs); await ctx.close()
        # landscape tablet
        ctx, pg, errs = await new(br, IOS, 1280, 800)
        await pg.evaluate("S.tut = 0; (PHONE.open('innst'), PHONE.dact('innst', 'sub', {s:'konto'}), PHONE.render())"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT + 'install_ios_liggende.png'); await ctx.close()
        # Android: the browser's install dialog
        ctx, pg, errs = await new(br, AND)
        await pg.evaluate("(() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { window.__prompted = 1; }; e.userChoice = Promise.resolve({outcome:'accepted'}); dispatchEvent(e); })()")
        r = await pg.evaluate("(() => { S.tut = 0; (PHONE.open('innst'), PHONE.dact('innst', 'sub', {s:'konto'}), PHONE.render()); const b = document.querySelector('#phView [data-pa=installGo]'); const has = !!b; if (b) b.click(); PHONE.show(false); return {has}; })()")
        await pg.wait_for_timeout(300)
        check(r['has'] and await pg.evaluate("window.__prompted === 1"), 'Android: the card has an install button that opens the browser\'s own dialog', r)
        await pg.screenshot(path=OUT + 'install_android.png')
        check(errs == [], 'sidefeil Android', errs); await ctx.close(); await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
