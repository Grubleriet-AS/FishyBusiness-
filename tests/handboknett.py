"""Håndbokas nettsider (OV4, steg 243, tools/handbok/nett.mjs): every page of src/handbok/ as a web page in both languages, at the
address the core's switch names (HB_WEB, core/00b-game-site.js: detstorebla.no/handbok/<id> and thecoldbluegame.com/handbook/<id>),
with a front page a language, the canonical address, hreflang both ways and x-default the English, sitemap.xml and robots.txt; the
test edition's (KYST_CHANNEL=test) with noindex on every page and no sitemap. Then in a browser: the pages are read without a script,
served as the server serves them (tools/server/Caddyfile: try_files {path} {path}.html), «Åpne i spillet» opens the game with the
handbook on the page (?hb=, ui/11-boot.js), and «Del lenke» in the handbook gives the page's web address in the player's language.
Seen red 14.12.2026: a copy of the pages with a mark the game does not know, built with the build's own check of the marks taken out of
tools/handbok/nett.mjs: the copy was built with «Et tall ? her.» and exit 0, so the check of the copy here said FEIL; with the check in,
the build stops and names the mark. Prints OK or FEIL per check;
screenshots of a page of each type and the front page, in both languages, in 390×844, 800×1280 and 1280×800."""
from _env import boot, GAME, BASE
import asyncio, functools, http.server, json, os, re, shutil, subprocess, tempfile, threading
from playwright.async_api import async_playwright

OUT = 'handboknett'   # (_env chdirs to tests/out)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRCH = os.path.join(ROOT, 'src', 'handbok')
NOR, ENG = ('detstorebla.no', 'handbok'), ('thecoldbluegame.com', 'handbook')
TYPER = ['fakta', 'sideomside', 'veivalg', 'sporsmaal']
MAKS = 50000


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


def nett(ut, *a):
    return subprocess.run(['node', os.path.join(ROOT, 'tools', 'handbok', 'nett.mjs'), ut, *a], capture_output=True, text=True, cwd=ROOT)


def sider():
    return {f[:-5]: json.load(open(os.path.join(SRCH, f), encoding='utf8')) for f in sorted(os.listdir(SRCH)) if f.endswith('.json')}


def les(p):
    return open(p, encoding='utf8').read()


def utenSvg(h):
    return re.sub(r'<svg[\s\S]*?</svg>', '', h)


def statisk(tmp):
    S = sider(); ids = list(S)
    r = nett(os.path.join(tmp, 'prod'))
    check(r.returncode == 0, 'nettbygget går', (r.stdout + r.stderr).strip()[-300:])
    if r.returncode: return
    P = os.path.join(tmp, 'prod')
    # 1: one page a language for every page, and a front page a language
    mangler = [d + '/' + i for d in ('handbok', 'handbook') for i in ids + ['index'] if not os.path.exists(os.path.join(P, d, i + '.html'))]
    check(not mangler and len(ids) >= 31, 'hver side på norsk og engelsk, og en forside per språk (%d sider)' % len(ids), mangler[:5])
    alle = {(d, i): les(os.path.join(P, d, i + '.html')) for d in ('handbok', 'handbook') for i in ids + ['index']}
    # no mark left, no «?» for a number the game does not know (a «?» in the text is the end of a question; never alone in a number's place)
    igjen = [d + '/' + i for (d, i), h in alle.items() if re.search(r'\[\[|\]\]|@@', utenSvg(h)) or re.search(r'(?<![\w?])\?(?= (?:kg|tonn|tonnes|t|%|kr|knop|knots|m|timer|hours|cm)\b)', h)]
    check(not igjen, 'ingen merker står igjen, og ingen «?» der et tall skulle stått', igjen[:5])
    # The footer must reach the published pages in the reader's language, even on the front page.
    legal = {'handbok': [('personvern', 'Personvern'), ('vilkar', 'Vilkår'), ('kontakt', 'Kontakt')],
             'handbook': [('privacy', 'Privacy'), ('terms', 'Terms'), ('contact', 'Contact')]}
    wrong = []
    for (d, i), h in alle.items():
        footer = h.partition('<footer>')[2].partition('</footer>')[0]
        links = re.findall(r'<a href="/([^"]+)">([^<]+)</a>', footer)
        if links != legal[d]: wrong.append((d, i, links))
    check(not wrong, 'personvern, vilkår og kontakt i bunnteksten følger språket på alle sider', wrong[:2])
    # 2: canonical to itself, hreflang both ways, x-default the English
    def url(host_dir, i): return 'https://%s/%s/%s' % (host_dir[0], host_dir[1], '' if i == 'index' else i)
    feil = []
    for (d, i), h in alle.items():
        egen = url(NOR if d == 'handbok' else ENG, i)
        can = re.findall(r'<link rel="canonical" href="([^"]+)">', h)
        alt = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', h))
        if can != [egen]: feil.append(d + '/' + i + ' kanonisk ' + str(can))
        if alt != {'no': url(NOR, i), 'en': url(ENG, i), 'x-default': url(ENG, i)}: feil.append(d + '/' + i + ' hreflang ' + str(alt))
        if 'noindex' in h: feil.append(d + '/' + i + ' noindex i produksjonen')
    check(not feil, 'hver side er kanonisk for seg selv, med paret begge veier og x-default til den engelske', feil[:4])
    sm, rb = les(os.path.join(P, 'sitemap.xml')), les(os.path.join(P, 'robots.txt'))
    locs = set(re.findall(r'<loc>([^<]+)</loc>', sm))
    ute = [u for i in ids + ['index'] for u in (url(NOR, i), url(ENG, i)) if u not in locs]
    check(not ute and 'https://detstorebla.no/' in locs and 'https://thecoldbluegame.com/' in locs, 'sitemap.xml har alle sidene på begge språk og spillets to dører (%d adresser)' % len(locs), ute[:4])
    check('Sitemap: https://detstorebla.no/sitemap.xml' in rb and 'Sitemap: https://thecoldbluegame.com/sitemap.xml' in rb and 'Disallow: /\n' not in rb, 'robots.txt peker på sitemap.xml på begge domenene', rb.replace('\n', ' | '))
    # 3: every link between the pages answers (a page beside it in the same folder), and every page is under 50 KB
    brutt = []
    for (d, i), h in alle.items():
        for href in re.findall(r'<a href="([a-z0-9-]+)"', utenSvg(h).split('<main>')[1]):
            if not os.path.exists(os.path.join(P, d, href + '.html')): brutt.append(d + '/' + i + ' -> ' + href)
    check(not brutt, 'lenkene mellom sidene svarer', brutt[:5])
    tung = max(((len(h.encode()), d + '/' + i) for (d, i), h in alle.items()))
    check(tung[0] < MAKS, 'hver side er under 50 KB (den tyngste: %s, %d byte)' % (tung[1], tung[0]))
    check(all('<script' not in h for h in alle.values()), 'ingen side har skript')
    # the numbers that follow the year say the year: the quota page's table stands under «Kvoten for <year>», and the line of the age
    # addition says the game year
    tk = utenSvg(alle[('handbok', 'torskekvoten')])
    aar = re.search(r'<h2>Kvoten for (\d{4})</h2>', tk)
    check(bool(aar) and '(spillåret %s)' % aar.group(1) in tk and 'Spillåret %s' % aar.group(1) in utenSvg(alle[('handbok', 'hjemmel')]) and 'Game year' in utenSvg(alle[('handbook', 'hjemmel')]),
          'tall som følger året, står med spillåret (%s)' % (aar.group(1) if aar else '?'))
    # «Åpne i spillet» on every page, to this page
    uten = [d + '/' + i for (d, i), h in alle.items() if i != 'index' and ('rel="nofollow" href="/?hb=' + i + '"') not in h]
    check(not uten, '«Åpne i spillet» på hver side, med siden i lenka og nofollow (spillsiden skal ikke få 62 adresser hos Google)', uten[:4])
    # the build writes them beside the game (dist/), and they are a part of the version: the production makes a new edition only for a
    # new version (tools/server/utgave.py), so a change to a web page alone must change it (the kontroll 14.12.2026)
    D = os.path.join(ROOT, 'dist')
    check(all(os.path.exists(os.path.join(D, d, i + '.html')) for d in ('handbok', 'handbook') for i in ids + ['index']) and os.path.exists(os.path.join(D, 'robots.txt')),
          'bygget (node build.mjs) har skrevet sidene og robots.txt i dist/')
    bm = les(os.path.join(ROOT, 'build.mjs'))
    a1 = re.search(r'avtrykk (\w+)', r.stdout)
    K2 = os.path.join(tmp, 'kopi2'); shutil.copytree(SRCH, K2)
    s2 = json.load(open(os.path.join(K2, 'spilltid.json'), encoding='utf8')); s2['blokker'].append(['Et avsnitt til.', 'One more paragraph.'])
    json.dump(s2, open(os.path.join(K2, 'spilltid.json'), 'w', encoding='utf8'), ensure_ascii=False)
    r2 = nett(os.path.join(tmp, 'kopi2ut'), '--sider', K2)
    a2 = re.search(r'avtrykk (\w+)', r2.stdout)
    check('.update(HANDBOK_NETT)' in bm and 'HANDBOK_NETT = r.hash' in bm and a1 and a2 and a1.group(1) != a2.group(1),
          'nettsidenes avtrykk er med i versjonen, og det endres når bare nettsidene endres', (a1 and a1.group(1), a2 and a2.group(1)))
    # the test edition: noindex on every page, one host, no sitemap
    r = nett(os.path.join(tmp, 'test'), '--kanal', 'test'); T = os.path.join(tmp, 'test')
    th = [les(os.path.join(T, d, i + '.html')) for d in ('handbok', 'handbook') for i in ids + ['index']] if r.returncode == 0 else []
    lenk = lambda h: re.findall(r'<link rel="(?:canonical|alternate)"[^>]* href="https://([^/]+)/', h)
    check(r.returncode == 0 and th and all('<meta name="robots" content="noindex">' in h for h in th) and all(set(lenk(h)) == {'test.detstorebla.no'} for h in th),
          'testkanalen: noindex på hver side, og adressene er testutgavens', r.stderr[-200:])
    rbt = les(os.path.join(T, 'robots.txt')) if r.returncode == 0 else ''
    check(r.returncode == 0 and 'Sitemap' not in rbt and not os.path.exists(os.path.join(T, 'sitemap.xml')), 'testkanalen: ingen sitemap.xml, og robots.txt nevner ingen', rbt.replace('\n', ' | '))
    # a mark the game does not know, in a copy of the pages: the build stops and names it (seen red, the docstring)
    K = os.path.join(tmp, 'kopi'); shutil.copytree(SRCH, K)
    s = json.load(open(os.path.join(K, 'spilltid.json'), encoding='utf8'))
    s['blokker'].insert(0, ['Et tall [[baat.sjark.finnesikke]] her.', 'A number [[baat.sjark.finnesikke]] here.'])
    json.dump(s, open(os.path.join(K, 'spilltid.json'), 'w', encoding='utf8'), ensure_ascii=False)
    r = nett(os.path.join(tmp, 'kopiut'), '--sider', K)
    check(r.returncode != 0 and 'baat.sjark.finnesikke' in r.stderr, 'et ukjent merke i en kopi stopper nettbygget og nevnes', (r.stderr or r.stdout).strip()[-160:])
    return ids, S


class TryFiles(http.server.SimpleHTTPRequestHandler):
    """As the server: try_files {path} {path}.html (tools/server/Caddyfile)."""
    def log_message(self, *a): pass

    def translate_path(self, path):
        p = super().translate_path(path)
        if not os.path.exists(p) and os.path.exists(p + '.html'): return p + '.html'
        return p


def tjener(d):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(TryFiles, directory=d))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % srv.server_port


async def nettleser(b, base, S):
    # a page of each type and the front pages, read without a script, in the three sizes; every page in both languages
    pr = {t: next(i for i, s in S.items() if s['type'] == t) for t in TYPER}
    for (w, h) in ((390, 844), (800, 1280), (1280, 800)):
        ctx = await b.new_context(viewport={'width': w, 'height': h}, java_script_enabled=False); pg = await ctx.new_page()
        for d in ('handbok', 'handbook'):
            for navn, i in [('forside', '')] + [(t, pr[t]) for t in TYPER]:
                r = await pg.goto(base + d + '/' + i)
                ok = r.status == 200 and await pg.evaluate("document.querySelectorAll('main a').length") > 0
                bred = await pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                if w == 390 or navn == 'forside': check(ok and bred, '%s/%s uten skript i %d×%d: svarer uten .html, har lenker, og siden er ikke bredere enn skjermen' % (d, i or '(forside)', w, h))
                await pg.screenshot(path='%s/%s-%s-%dx%d.png' % (OUT, d, navn, w, h), full_page=True)
        if w == 390:
            # the table: wider than the screen, it is drawn sideways in its box, with the first column standing still
            await pg.goto(base + 'handbok/' + pr['sideomside'])
            t = await pg.evaluate("(() => { const w = document.querySelector('.tw'), th = w && w.querySelector('tbody th'); return w && th ? [w.scrollWidth > w.clientWidth, getComputedStyle(th).position] : null; })()")
            check(t == [True, 'sticky'], 'den store tabellen dras sidelengs i sin egen boks, og første kolonne står stille', t)
            # the language switch goes to the same page in the other language (here: the address it names)
            await pg.goto(base + 'handbok/' + pr['fakta'])
            a = await pg.evaluate("[...document.querySelectorAll('header nav a')].map(a => a.getAttribute('href'))")
            check(a == ['./', 'https://%s/%s/%s' % (ENG[0], ENG[1], pr['fakta'])], 'språkbryteren peker på samme side på engelsk', a)
            # «Se også» and the links in the text go to pages that answer
            hrefs = await pg.evaluate("[...new Set([...document.querySelectorAll('main a[href]')].map(a => a.getAttribute('href')).filter(h => /^[a-z0-9-]+$/.test(h)))]")
            st = []
            for x in hrefs:
                r = await pg.goto(base + 'handbok/' + x); st.append(r.status)
            check(hrefs and all(s == 200 for s in st), 'lenkene på en side svarer i nettleseren (%d)' % len(hrefs), list(zip(hrefs, st))[:4])
        await ctx.close()


async def spillet(b, ids):
    # «Åpne i spillet»: a started game opened with ?hb=<id> has the handbook open on that page, and the address is cleaned
    for (w, h, tag) in ((800, 1280, 'staaende'), (1280, 800, 'liggende')):
        ctx = await b.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("S.boatName = S.boatName || 'Prøven'; save()")
        await pg.goto(GAME.replace('index.html#', 'index.html?hb=torskekvoten#'))
        await pg.wait_for_function("typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'handbok' && !!document.getElementById('hbs-torskekvoten')", timeout=60000)
        st = await pg.evaluate("[HBUI.side, location.search, !!document.querySelector('.hb-del [data-pa=hbdel]')]")
        check(st == ['torskekvoten', '', True], '«Åpne i spillet» (%s): Håndboka åpner på siden, adressen er renset, og siden har «Del lenke»' % tag, st)
        # (the loading screen lies over the game until the models are in: the picture is taken when it is gone)
        await pg.wait_for_function("(document.getElementById('loader') || {classList:{contains:() => true}}).classList.contains('gone')", timeout=180000)
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='%s/spill-aapnet-%s.png' % (OUT, tag))
        # «Del lenke»: the share sheet where there is one, else copied; the address on the player's language (the local build has no channel)
        await pg.evaluate("window.__t = []; const t0 = toast; toast = (m, ms) => { window.__t.push(m); t0(m, ms); }")
        await pg.evaluate("window.__del = []; Object.defineProperty(navigator, 'share', {value:d => { window.__del.push(['share', d.url, d.title]); return Promise.resolve(); }, configurable:true})")
        await pg.evaluate("document.querySelector('.hb-del [data-pa=hbdel]').click()"); await pg.wait_for_timeout(300)
        await pg.evaluate("delete navigator.share; Object.defineProperty(navigator, 'share', {value:undefined, configurable:true}); Object.defineProperty(navigator, 'clipboard', {value:{writeText:t => { window.__del.push(['kopi', t]); return Promise.resolve(); }}, configurable:true})")
        await pg.evaluate("S.lang = 'en'; PHONE.render()"); await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('.hb-del [data-pa=hbdel]').click()"); await pg.wait_for_timeout(400)
        d = await pg.evaluate("window.__del")
        check(len(d) == 2 and d[0][:2] == ['share', 'https://detstorebla.no/handbok/torskekvoten'] and d[1] == ['kopi', 'https://thecoldbluegame.com/handbook/torskekvoten'],
              '«Del lenke» (%s): delingen på norsk, kopien på engelsk, hver med sin nettadresse' % tag, d)
        t = await pg.evaluate("window.__t")
        check(any(isinstance(x, str) and x.startswith('The link is copied') and 'thecoldbluegame.com/handbook/torskekvoten' in x for x in t), '«Del lenke» sier at lenka er kopiert, med adressen', t[-2:])
        await pg.evaluate("document.querySelector('.hb-del').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='%s/spill-dellenke-%s.png' % (OUT, tag))
        # the start reloads itself for a map pack it lacked, with the address clean by then: the link is kept in the tab (sessionStorage) until used
        if tag == 'staaende':
            await pg.evaluate("sessionStorage.setItem('dsb_hb', 'kvota-er-full')")
            await pg.reload()
            try: await pg.wait_for_function("typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'handbok' && !!document.getElementById('hbs-kvota-er-full')", timeout=60000)
            except Exception: pass   # (seen red this way: the link was gone, and the check below says FEIL)
            st = await pg.evaluate("[typeof HBUI !== 'undefined' && HBUI.side, sessionStorage.getItem('dsb_hb')]")
            check(st == ['kvota-er-full', None], 'lenka overlever at oppstarten laster siden på nytt, og brukes bare én gang', st)
        # a new game (no boat name yet: the letter and the first trip first) lets the link go
        if tag == 'liggende':
            p2 = await (await b.new_context(viewport={'width': w, 'height': h})).new_page()
            await p2.goto(GAME.replace('index.html#', 'index.html?hb=torskekvoten#')); await p2.wait_for_selector('#obGo', state='visible', timeout=90000)
            st = await p2.evaluate("[typeof PHONE !== 'undefined' && PHONE.isOpen(), location.search]")
            check(st == [False, ''], 'et nytt spill (ikke startet) åpner ikke telefonen, og adressen er renset', st)
        check(errs == [], 'sidefeil (%s): %s' % (tag, errs))
        await ctx.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        r = statisk(tmp)
        if not r: return
        ids, S = r
        base = tjener(os.path.join(tmp, 'prod'))
        async with async_playwright() as p:
            b = await p.chromium.launch()
            await nettleser(b, base, S)
            await spillet(b, ids)
            await b.close()


asyncio.run(main())
