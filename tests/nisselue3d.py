"""Christmas's red hat on the new people (tilbakemelding #1750, 23.12.2026): the players' figures are folk2's, and the hat was made only among the old worker
file's parts, so everyone on deck had the hair's hat version (nothing on top of the head) and no hat, and looked bald. With #folk2 and the Christmas clock,
people drawn at sea on a small sjark: the whole look of you, a man and a woman, with every hairstyle, is there with no part missing, the hat has its corners in
the mesh, and it covers the crown (from the hat's middle out through every corner of the head and the hair above the brim, the hat is outside it).

  python3 tests/nisselue3d.py                the checks (prints OK or FEIL)
  python3 tests/nisselue3d.py bilder <dir>   and the pictures, both formats, to <dir>/staaende.jpg and liggende.jpg
"""
from _env import boot, GAME, GAME3D_MIN
from lemmer import SET, frames, check
import asyncio, json, os, sys
from playwright.async_api import async_playwright

ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
PICS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), sys.argv[2]) if sys.argv[1:2] == ['bilder'] else None
JUL = lambda url: url.replace(',bw0', '') + ',folk2#jul=2912-1200'

# the corners of the head and the hair above the brim that no triangle of the hat is outside of, seen from the middle of the hat's rim
COVER = """() => { const out = [], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  for (const b of ['m', 'f']) for (const h of LOOK_HAIR){ const M = figMesh(julaLook(Object.assign(lookDefault(), {b, hs:h[0]}))), r = {b, hs:h[0], miss:M.miss, hat:0, n:0, out:0}; out.push(r);
    const P = M.parts.find(q => q[0] === 'hat_nisse'); if (!P) continue; r.hat = P[2]; const at = i => [M.p[i * 3], M.p[i * 3 + 1], M.p[i * 3 + 2]], T = []; for (let i = P[1]; i < P[1] + P[2]; i += 3) T.push([at(i), at(i + 1), at(i + 2)]);
    const J = figSkelOf(b), j = J.rest[J.ix.head], O = [j[0], j[1] + 0.101, j[2] - 0.023], U = [0, 0.977, 0.213], C = O.map((v, i) => v + U[i] * 0.03);
    for (const q of M.parts) if (/^(body|hair)/.test(q[0])) for (let i = q[1]; i < q[1] + q[2]; i += 5){ const v = at(i), d = sub(v, C); if (dot(sub(v, O), U) < 0.05) continue; r.n++;
      let hit = false; for (const t of T){ const e1 = sub(t[1], t[0]), e2 = sub(t[2], t[0]), p = cross(d, e2), k = dot(e1, p); if (Math.abs(k) < 1e-12) continue; const s = sub(C, t[0]), u = dot(s, p) / k; if (u < 0 || u > 1) continue; const c = cross(s, e1), w = dot(d, c) / k; if (w < 0 || u + w > 1) continue; if (dot(e2, c) / k >= 1){ hit = true; break; } }
      if (!hit) r.out++; } }
  return out; }"""


async def deck(pg, t, dist):
    await pg.evaluate(SET, [t, 'pause', 1, -0.9, 0.32, dist]); await frames(pg, t, 3)
    try: await pg.wait_for_function("CREW3D.agents().filter(a => a.mode === 'at').length >= 1", timeout=240000)
    except Exception: pass


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=ARGS); errs = []
        pg = await br.new_page(viewport={'width': 240, 'height': 150}); pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, JUL(GAME if PICS else GAME3D_MIN)); await pg.wait_for_function("G3.isActive() && glbHas('folk2')", timeout=90000); await pg.wait_for_timeout(3000)
        t = await pg.evaluate("Object.keys(VESSELS).filter(t => VESSELS[t].cls !== 'hav' && VESSELS[t].hold.kind === 'rom').sort((a, b) => VESSELS[a].len - VESSELS[b].len)[0]")
        await pg.evaluate("G3._debug.figStat(true)"); await deck(pg, t, 9)
        s = await pg.evaluate("G3._debug.figStat()"); check(s['figs'] > 0 and await pg.evaluate("julaLook(lookMe()).ht === 'nisse'"), 'jul til sjøs på ' + t + ': de nye folkene er tegnet, og alle skal ha nisselue', s)
        R = await pg.evaluate(COVER); bad = [r for r in R if r['miss'] or not r['hat']]
        check(len(R) == 20 and not bad, 'nisselua er med på figuren, for mann og kvinne og hver frisyre', json.dumps(bad[:2]))
        bare = [r for r in R if not r['hat'] or r['n'] < 20 or r['out']]
        check(not bare, 'og den dekker issen og håret over kanten', json.dumps(bare[:4]) if bare else '')
        gerr = await pg.evaluate("G3._debug.glErr()"); check(gerr == 0, 'ingen GL-feil', gerr)
        if PICS:
            os.makedirs(PICS, exist_ok=True)
            for w, h, name in ((800, 1280, 'staaende'), (1280, 800, 'liggende')):
                await pg.set_viewport_size({'width': w, 'height': h}); await deck(pg, t, 6 if h > w else 4.5); await frames(pg, t, 2)
                await pg.screenshot(path=os.path.join(PICS, name + '.jpg'), type='jpeg', quality=70); print(name, flush=True)
        print('sidefeil', errs); check(not errs, 'ingen sidefeil', errs[:3]); await br.close()

asyncio.run(main())
