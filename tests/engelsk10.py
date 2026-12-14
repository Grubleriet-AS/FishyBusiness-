"""The first ten minutes in English (steg 234, CB2, The Cold Blue): a new game on the English door (index-en.html?site=com, as
thecoldbluegame.com has it) is played as tut.py plays the first trip: Father's letter, the start, «First trip» to the first landing,
then the plant, the tackle shop, its ice and the phone's home screen. At every turn of the guide, and on each of those pages, the
text a player can see is read, and every word with æ, ø or å is a finding unless it is a place name, a boat's name or a Norwegian word
the English game keeps on purpose (ALLOW and the place names the game knows, below). The 3D signs are drawn in the 3D view, not in the
page, so they are never read. Both formats, or one with KYST_TUT_ONE=liggende|staaende.

Checks: one line per format, OK when nothing Norwegian was seen, FEIL with each word, where it stood and its sentence. Screenshots
en10_<format>_<page>.png in tests/out/. Ends with the page errors."""
from _env import BASE, SEED
import asyncio, json, os, re, time
from playwright.async_api import async_playwright

# the English door, the calm off (the calm is tut.py's to test). With 3D as tut.py plays it: without it the guide's way home waited on
# the little chart for ever (route2, 14.12.2026); the 3D signs are drawn in the 3D view, not in the page, so they are never read
GAME_EN = BASE + 'index-en.html?site=com#qfix,bw0,ro0' + (',seed=' + SEED if SEED != '0' else '')

# Words the English game keeps in Norwegian on purpose (Jonas 11.12.2026: the world is the Norwegian coast; its place names, boat
# names and signs stay Norwegian). Place names the game knows (the harbours, the rorbuer, the berths, the start's list) are taken from
# the page as it runs; this is the rest: names written in the guide's own text, and Norwegian words used as names (lower case here).
ALLOW = {
    # places named in the guide and on the chart near Vangshamn and Botnhamn (Senja), and the coast's regions as the start lists them
    'gisundet', 'husøy', 'sørøya', 'sommarøy', 'frovåg', 'løksfjord', 'malangen', 'bjarkøy', 'grøtfjord', 'kvaløya', 'tromsø',
    'sørlandet', 'møre', 'trøndelag', 'råfisklaget', 'vesterålen',
    # Father's boat class and names a player can give a boat (the boat's own name is added from the page)
    'kvalbåt',
}
# names of more than one word that hold a Norwegian word (the county is «Møre og Romsdal» in English too): taken out before the scan
ALLOW_PHRASES = ['Møre og Romsdal']
# (the shops, yards and plants carry the place's name and a Norwegian word, «Tussøy utstyrsbutikk», «Botnhamn fiskemottak», as on
# their signs in 3D: a name, left as it is)
# the chart's own names (the map data's towns, waters, grounds, land and peaks) and the AIS names of the other boats: place names and
# boats' names, whatever language the game speaks. The game's own labels on the chart (Father's boathouse, the plants) are read
NAME_CLASSES = ['lbl-town', 'lbl-water', 'lbl-ground', 'lbl-land', 'lbl-peak', 'lbl-ais']
# A few Norwegian words without æ, ø or å that have leaked into English before (F6 in docs/planer/driftsplan-2/03-gui-gjennomgang.md:
# «Bankline», «hyseline», «8 t»). Whole words, any case
NO_WORDS = {'og', 'ikke', 'eller', 'bankline', 'hyseline', 'juksa', 'sløy', 'mottaket', 'naustet', 'kaia', 'skjønner', 'neste', 'kast', 'loss', 'levert',
            # the phone's apps by their Norwegian names in English text («the Oppdrag app», steg 234; the app is «Orders» in English)
            'oppdrag', 'sesong', 'regler', 'redning', 'kvote', 'rederi', 'driftsplan', 'venner', 'merker', 'fellesskap', 'håndboka'}

# every visible text in the page: text nodes whose element the browser shows (checkVisibility with opacity and visibility), the
# placeholders and values of visible inputs, and each word in them with æ, ø or å or among NO_WORDS. Returns [word, where, sentence]
SCAN = r"""(([noWords, phrases, nameCls]) => {
  const out = [], rx = /[A-Za-zÆØÅæøåÀ-ÿ'’-]*[æøåÆØÅ][A-Za-zÆØÅæøåÀ-ÿ'’-]*/g, nw = new RegExp('(?:^|[^A-Za-zÆØÅæøå])(' + noWords.join('|') + ')(?=$|[^A-Za-zÆØÅæøå])', 'gi');
  const where = el => { const a = []; for (let e = el; e && e !== document.body && a.length < 3; e = e.parentElement) a.unshift(e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.classList[0] ? '.' + e.classList[0] : '')); return a.join(' ');};
  const seen = el => el && el.checkVisibility && el.checkVisibility({checkOpacity:true, checkVisibilityCSS:true}) && el.getClientRects().length;
  const take = (txt, el) => {
    let t = txt.replace(/\s+/g, ' ').trim(); for (const ph of phrases) t = t.split(ph).join(' '); if (!t.trim()) return;
    for (const m of t.matchAll(rx)) out.push([m[0], where(el), t.slice(Math.max(0, m.index - 50), m.index + m[0].length + 50)]);
    for (const m of t.matchAll(nw)) out.push([m[1], where(el), t.slice(Math.max(0, m.index - 50), m.index + m[0].length + 50)]);
  };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());){
    const el = n.parentElement; if (!el || /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA)$/.test(el.tagName) || !n.data.trim() || !seen(el)) continue;
    if (el.closest && el.closest('text') && nameCls.some(c => el.closest('text').classList.contains(c))) continue;
    take(n.data, el);
  }
  for (const el of document.querySelectorAll('input, textarea')) if (seen(el)) take((el.placeholder || '') + ' ' + (el.type === 'text' ? '' : ''), el);
  return out;
})"""

# the names the game knows, from the page: every harbour, rorbu and berth, the start's list, the boat's own name, Father's naust
NAMES = r"""(() => {
  const s = new Set(), add = t => { for (const w of String(t || '').toLowerCase().split(/[^a-zæøåà-ÿ'’-]+/)) if (w) s.add(w); };
  for (const p of PORTS) { add(p.name); add(portLabel(p)); }
  for (const p of RBID.values()) add(p.name);
  for (const e of document.querySelectorAll('#startPick .st-it[data-id]')) { const q = portById(e.dataset.id); if (q) add(q.name); }
  if (S.boat) { add(S.boat.name); const q = S.boat.port && portById(S.boat.port); if (q) add(q.name); }
  if (S.home) { const q = portById(S.home); if (q) add(q.name); }
  if (S.tutStart) for (const k of ['land', 'home', 'from']) { const q = S.tutStart[k] && portById(S.tutStart[k]); if (q) add(q.name); }
  return [...s];
})()"""

STATE = """JSON.stringify((() => { const st = tutOn() ? tutStep() : null, q = st && !$('tutRing').hidden ? tutRect(tutTip(st)).R : null;
  return {id:st ? st.id : null, ring:q && {x:q.x + q.w / 2, y:q.y + q.h / 2, w:q.w}, ok:!$('tipOk').hidden && !$('tip').hidden, okText:$('tipOk').textContent,
    tip:$('tip').hidden ? '' : $('tipText').textContent, rod:!!window.jigActive, book:BOOK.isOpen(), st:S.boat.status, busy:LEIA_BUSY,
    sleep:!$('sleep').hidden, wake:!$('sleep').hidden && !$('slSkip').hidden && !$('slSkip').disabled, ack:!$('slAck').hidden, lang:S.lang}; })())"""
OK_RING = ('deck', 'chip', 'slip', 'goal', 'hud', 'apps', 'vaer', 'salg', 'regler', 'redning', 'legs', 'beh', 'intro', 'n1')


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def play(b, W, H, tag):
    ctx = await b.new_context(viewport={'width': W, 'height': H}, has_touch=True)
    pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
    pg.set_default_timeout(120000)
    errs = []
    pg.on('pageerror', lambda e: (errs.append(str(e)), print('    sidefeil · ' + tag + ' · ' + str(e)[:300], flush=True)))
    pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
    found, names = {}, set(ALLOW)

    async def tap(x, y):
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 0}]}); await asyncio.sleep(0.05)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await asyncio.sleep(0.25)

    async def tap_el(sel):
        r = await pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const q = e.getBoundingClientRect(); return {x:q.x + q.width / 2, y:q.y + q.height / 2}; }", sel)
        if r: await tap(r['x'], r['y'])
        return r

    async def scan(page):
        try:
            for w in await pg.evaluate(NAMES): names.add(w)
        except Exception: pass
        for word, where, ctxt in await pg.evaluate(SCAN + '(%s)' % json.dumps([sorted(NO_WORDS), ALLOW_PHRASES, NAME_CLASSES])):
            if word.lower() in names: continue
            k = (word, where.split(' ')[0])
            if k not in found: found[k] = (page, where, ctxt)

    async def shot(name):
        await pg.screenshot(path='en10_%s_%s.png' % (tag, name))

    await pg.goto(GAME_EN)
    try:   # the loading screen, while it is there (its line was thought too weak in sun in steg 233; the picture goes to Gemini)
        await pg.wait_for_selector('.ld-s', state='visible', timeout=8000); await scan('loading'); await shot('0-loading')
    except Exception: pass
    # Father's letter: a tap on the envelope, the letter unfolds, the button goes on to the start
    await pg.wait_for_selector('#ltEnv', timeout=90000); await pg.wait_for_timeout(2200); await scan('loading'); await tap_el('#ltEnv')
    await pg.wait_for_selector('#ltGo.on', timeout=40000); await pg.wait_for_timeout(300); await scan('letter'); await shot('1-letter')
    lang = await pg.evaluate("S.lang")
    check(lang == 'en', tag + ': the English door starts a new game in English', lang)
    await tap_el('#ltGo'); await pg.wait_for_selector('#stGo', state='visible', timeout=20000); await pg.wait_for_timeout(300)
    await scan('start'); await shot('2-start')
    await pg.evaluate("document.querySelector('#startPick .st-it[data-id=vangshamn]').click()"); await pg.wait_for_timeout(200); await scan('start')
    await tap_el('#stGo'); await pg.wait_for_selector('#obGo', state='visible', timeout=60000); await pg.wait_for_timeout(300)
    await scan('boatname'); await shot('3-boatname')
    await pg.wait_for_timeout(400); await tap_el('#obGo'); await pg.wait_for_timeout(600)
    await pg.wait_for_function("G3.isActive() || document.body.classList.contains('vplot')", timeout=90000); await pg.wait_for_timeout(800)
    await pg.evaluate("S.mult = 30; save()")
    seen, stuck, shots = [], 0, set()
    for it in range(900):
        await pg.evaluate("if (!asleep() && S.energy < 60) S.energy = 60")
        s = json.loads(await pg.evaluate(STATE))
        sid = s['id']
        if not seen or seen[-1] != sid:
            seen.append(sid); stuck = -1; print('   ', tag, sid, '·', s['tip'][:70], flush=True)
            await pg.wait_for_timeout(300); await scan('tut:' + str(sid))
            if sid in ('gps', 'fish', 'land', 'slip', 'goal') and sid not in shots: shots.add(sid); await shot('4-tut-' + sid)
        if sid is None: break
        stuck += 1
        if stuck and stuck % 10 == 0: await scan('tut:' + str(sid))   # the messages and toasts that come and go while a step waits
        if stuck and stuck % 30 == 0:
            under = await pg.evaluate("r => { if (!r) return null; const e = document.elementFromPoint(r.x, r.y), h = e && e.closest('[id]'); return e && (e.tagName + (h ? ' in #' + h.id : '')); }", s['ring'])
            print('    ', tag, 'still', sid, json.dumps({k: s[k] for k in ('ring', 'ok', 'okText', 'st')}), 'under the ring:', under, flush=True)
            if stuck == 60: await shot('stuck-' + str(sid))
        if stuck >= 150:   # a step that does not move in 150 turns is a hang, not a slow boat: said, and the rest is still read
            check(False, tag + ': the guide hangs on ' + str(sid), s); break
        if s['sleep']:
            if s['ack']: await tap_el('#slAck')
            elif s['wake']: await tap_el('#slSkip')
            await pg.wait_for_timeout(500); continue
        if s['book']:
            await pg.wait_for_timeout(600); await scan('tut:book'); await pg.evaluate("BOOK.close()"); await pg.wait_for_timeout(300); continue
        if s['rod'] and sid != 'fish':
            await pg.evaluate("JIGG.stop(); renderActs()"); continue
        if sid == 'route2' and s['busy']:
            await pg.wait_for_timeout(300); continue
        if s['ok'] and (not s['ring'] or sid in OK_RING) and not (sid == 'slip' and not s['ring'] and s['okText'].startswith('Got it')):
            await tap_el('#tipOk'); await pg.wait_for_timeout(400); continue
        if s['ring']:
            await tap(s['ring']['x'], s['ring']['y']); await pg.wait_for_timeout(350 if sid != 'route2' else 700); continue
        await pg.wait_for_timeout(500)
    done = await pg.evaluate("S.tut")
    check(done == 0, tag + ': the first trip played to the end in English', [x for x in seen if x])
    # the plant, the tackle shop (gear), its ice and the phone's home after the first trip (the player stands at the plant)
    for name, js in (('lever', "PHONE.show(false); DOCK.open('lever')"), ('fiske', "PHONE.show(false); DOCK.open('fiske')"),
                     ('is', "PHONE.show(false); DOCK.open('is')"), ('home', "PHONE.show(true, 'home')")):
        try:
            await pg.evaluate(js); await pg.wait_for_timeout(900); await scan(name); await shot('5-' + name)
        except Exception as e: print('    ', tag, name, 'kunne ikke åpnes', str(e)[:200])
    words = sorted(found.items(), key=lambda kv: (kv[1][0], kv[0][0]))
    # the scan itself: the same home screen in Norwegian must give findings, or a green line above says nothing (steg 234: the build
    # of steg 233 had no Norwegian word left in the first ten minutes, so this is what shows the scan sees one)
    eng = dict(found); found.clear()
    await pg.evaluate("S.lang = 'no'; refreshAll(); PHONE.show(true, 'home')"); await pg.wait_for_timeout(900); await scan('home-no')
    check(len(found) >= 5, tag + ': the scan sees the Norwegian words when the same screen is in Norwegian', sorted({k[0] for k in found})[:8])
    await pg.evaluate("S.lang = 'en'; refreshAll()"); found.clear(); found.update(eng)
    check(not words, tag + ': no Norwegian word in the English first ten minutes (place names, boat names and 3D signs excepted)', len(words))
    for (word, _), (page, where, ctxt) in words:
        print('       %-14s %-12s %-34s «%s»' % (word, page, where[:34], ctxt))
    await ctx.close()
    return errs


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        one, errs = os.environ.get('KYST_TUT_ONE', ''), []
        if one != 'staaende': errs += await play(b, 1280, 800, 'liggende')
        if one != 'liggende': errs += await play(b, 800, 1280, 'staaende')
        print(errs)
        await b.close()

asyncio.run(main())
