"""Own experiment for PR #883 (the kg an hour over the catch cards): many screen sizes, portrait and landscape, Norwegian and English,
three states (the rate alone between fish, one card, four cards and a record), and what lies under the list. Synthetic data only.
usage: KYST_DIST=<dist> exp883.py <label> <shots-dir>"""
import asyncio, json, os, sys
sys.path.insert(0, '/home/user/FishyBusiness-/tests')
from _env import boot, GAME3D_MIN
from playwright.async_api import async_playwright

LABEL, SHOTS = sys.argv[1], sys.argv[2]
os.makedirs(SHOTS, exist_ok=True)
SIZES = [(320, 480), (320, 568), (360, 560), (360, 640), (384, 560), (384, 640), (390, 664), (390, 844), (412, 915), (430, 932), (600, 960), (800, 1280),
         (480, 320), (568, 320), (640, 360), (740, 360), (844, 390), (854, 384), (915, 412), (932, 430), (960, 600), (1280, 800)]
if os.environ.get('SIZES'): SIZES = [tuple(int(v) for v in s.split('x')) for s in os.environ['SIZES'].split(',')]
FISH = "S.tut = 0; S.boat.status = 'fishing'; S.fsess = {t0:S.t - 60, kg:%d};"
ONE = "() => { " + FISH % 98765 + " CFEED.add('torsk', 3.2); return 1; }"
FOUR = "() => { " + FISH % 120 + " for (const sp of ['hyse', 'sei', 'lyr', 'torsk']) CFEED.add(sp, 3.2); CFEED.rec('torsk', 9); return 1; }"
KEEP = "() => { " + FISH % 120 + " return CFEED.cards.length; }"
MEASURE = """() => { const e = document.getElementById('catchFeed'), q = e.getBoundingClientRect(), R = r => ({l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom)});
  const hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
  // what lies under the list: every element a tap could reach at a grid of points inside it (the list itself lets taps through)
  const under = {};
  if (!e.hidden && q.height) for (let i = 0; i <= 6; i++) for (let j = 0; j <= 6; j++){
    const x = q.left + 1 + (q.width - 2) * i / 6, y = q.top + 1 + (q.height - 2) * j / 6;
    for (const z of document.elementsFromPoint(x, y)){ if (z === document.documentElement || z === document.body || z.id === 'app' || z.id === 'gl' || z.id === 'view3d' || z.id === 'mapwrap' || z.tagName === 'MAIN' || z.tagName === 'CANVAS' && z.getBoundingClientRect().width >= innerWidth * 0.95 || e.contains(z)) continue;
      const k = z.id ? '#' + z.id : z.tagName.toLowerCase() + '.' + String(z.className).split(' ')[0]; under[k] = (under[k] || 0) + 1; } }
  // every visible element with an id whose box crosses the list's (also those a tap goes through)
  const cross = [];
  for (const z of document.querySelectorAll('#app [id]')){ if (z === e || e.contains(z) || z.contains(e)) continue; const r = z.getBoundingClientRect(), cs = getComputedStyle(z);
    if (!r.width || !r.height || cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    if (r.width >= innerWidth * 0.95 && r.height >= innerHeight * 0.9) continue;   // (the picture itself and full-screen layers)
    if (hit(q, r)) cross.push(z.id); }
  const cards = [...e.querySelectorAll('.cf-c')], clip = cards.filter(c => c.scrollWidth > c.clientWidth + 1 || c.getBoundingClientRect().right > innerWidth || c.getBoundingClientRect().left < 0).length;
  const hard = ['compass3d', 'camBtn', 'kinoBtn', 'kbBtn'].map(id => { const z = document.getElementById(id), r = z && z.getBoundingClientRect(); return r && r.height ? Object.assign({id}, R(r)) : null; }).filter(Boolean);
  return {hidden:e.hidden, box:R(q), h:Math.round(q.height), n:cards.length, own:!!e.querySelector('.cf-rate'), rin:!!e.querySelector('.cf-rin'), rec:!!e.querySelector('.cf-rec'),
    rate:/ kg\\/[th]/.test(e.textContent), txt:e.textContent.slice(0, 120), vw:innerWidth, vh:innerHeight, under, cross, clip, hard, body:document.body.className, lang:S.lang, st:S.boat.status}; }"""

rows, bad = [], []


def note(ok, what, r):
    if not ok: bad.append(what); print('FEIL [%s] %s  %s' % (LABEL, what, json.dumps(r, ensure_ascii=False)[:700]), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 384, 'height': 560}, has_touch=True, is_mobile=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=180000)
        for lang in (os.environ.get('LANGS') or 'no,en').split(','):
            await pg.evaluate("(l) => { S.lang = l; refreshAll(); }", lang)
            for vw, vh in SIZES:
                nm = '%s %dx%d %s' % ('staaende' if vh > vw else 'liggende', vw, vh, lang)
                await pg.set_viewport_size({'width': vw, 'height': vh}); await pg.wait_for_timeout(900)
                for state, js in (('ett', ONE), ('fire', FOUR), ('rate', KEEP)):
                    if state == 'rate':
                        for _ in range(30):   # (until the cards have gone: 4.2 s, the record's 6.7 s)
                            if await pg.evaluate(KEEP) == 0: break
                            await pg.wait_for_timeout(500)
                        await pg.wait_for_timeout(900); await pg.evaluate(KEEP)
                    else:
                        await pg.evaluate(js)
                    await pg.wait_for_timeout(950)
                    r = await pg.evaluate(MEASURE); r.update(nm=nm, state=state, label=LABEL); rows.append(r)
                    print(json.dumps({k: r[k] for k in ('nm', 'state', 'box', 'n', 'own', 'rin', 'rec', 'rate', 'under', 'cross', 'clip', 'txt')}, ensure_ascii=False), flush=True)
                    over = [x['id'] for x in r['hard'] if x['l'] < r['box']['r'] and x['r'] > r['box']['l'] and x['b'] > r['box']['t']]
                    note(r['st'] == 'fishing', nm + ' ' + state + ': båten fisker (oppsettet)', r)
                    note(not r['hidden'] and r['rate'], nm + ' ' + state + ': kg i timen vises', r)
                    if state != 'rate': note(r['n'] >= 1, nm + ' ' + state + ': det nyeste kortet vises', r)
                    note(not over, nm + ' ' + state + ': lista står ikke under kompassbåndet eller knappene øverst', dict(r, over=over))
                    note(r['box']['t'] >= 0 and r['box']['l'] >= 0 and r['box']['r'] <= vw and r['box']['b'] <= vh, nm + ' ' + state + ': lista er inne på skjermen', r)
                    note(not r['clip'], nm + ' ' + state + ': ingen kort er klippet', r)
                    note(not r['under'], nm + ' ' + state + ': ingenting som kan trykkes ligger under lista', r)
                    if state != 'rate' and lang == 'no' or (vw, vh) in ((384, 560), (800, 1280), (1280, 800), (640, 360)):
                        await pg.screenshot(path=os.path.join(SHOTS, '%s-%dx%d-%s-%s.png' % (LABEL, vw, vh, lang, state)))
        print('sidefeil:', errs[:3])
        await b.close()
    json.dump(rows, open(os.path.join(SHOTS, LABEL + '.json'), 'w'), ensure_ascii=False)
    print('SUM [%s] %d målinger, %d FEIL' % (LABEL, len(rows), len(bad)))

asyncio.run(main())
