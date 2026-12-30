"""Less noise on the chart (docs/planer/kart-etiketter.md, E1 and E2, 02.11.2026): in the build with the vec packs (dist-vec), at Hammerfest
(Jonas' picture: Rypefjord), Bergen and Tromsø, zoomed in as far as the harbour names show, in landscape and portrait: no two names
on the chart overlap (the text's boxes as drawn, over the static and the AIS layer, the players' names left out as they may stand
over), the fishing boats in port carry no name, and a tap on an icon whose name was left out shows the name for a moment.
Screenshots in tests/out/etikett-<place>-<format>.png.

No anchors (24.12.2026, Jonas: «Ja, fjern alle ankrene»; the harbours are shut to the players, core/07e-havn.js HAVN.shut): by a yard, a
shop and a plant with one of the coast's harbours at their sign, from Egersund to Hammerfest, and at Tunstad (his picture), at view.z 2.6,
4, 10 and 40 no harbour's sign or name on the chart, and the place's own sign there; the anchors back when the harbours are opened again;
a tap at the harbour itself still says why, one on the water 0.3 km off it says nothing. Screenshots in tests/out/etikett-anker-*.png.

The ground names (Ø14 F4, docs/planer/fangstfelt.md, 08.11.2026; Jonas 07.11.2026: «navnet på feltet kan stå men aldri tettheten på
fisken»): at view.z 2 and 4 over Bergen, Henningsvær, Bodø and Båtsfjord, on a phone (390 × 844), the tablet both ways (800 × 1280,
1280 × 800) and Pad 3 both ways (915 × 1208, 1293 × 830), how many ground names stand, how much of the screen they cover, and that none
covers another name; under view.z 2 no ground name anywhere, Senja too, and Senja's six names (GROUNDS) never drawn for themselves; the
spawning and nursery grounds after the fishing grounds; a tap on a shortened name gives the whole name and its kind with the source,
and nothing of fish, species or months. Screenshots in tests/out/etikett-felt-<place>-z<z>-<w>x<h>.png."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

def check(ok, what, extra=''):
    print(('OK   ' if ok else 'FEIL ') + what, ('' if extra == '' else ' ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]))

PLACES = [('hammerfest', 70.6235, 23.665), ('bergen', 60.398, 5.318), ('tromso', 69.649, 18.96)]
GO = """async ([la, lo]) => { const c = P(la, lo); let q = null;
  for (let r = 0; r <= 60 && !q; r++) for (let a = 0; a < Math.max(1, r * 6); a++){ const t = a / Math.max(1, r * 6) * 2 * Math.PI, p = {x:c.x + Math.cos(t) * r * 0.05, y:c.y + Math.sin(t) * r * 0.05}; if (!isLandFar(p)){ q = p; break; } }
  await mapNeed(q, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; S.draft = []; b.v = 0;
  S.t = Math.round((Date.UTC(2027, 1, 15, 12) - EPOCH) / 6e4); WX_FORCE = {w:5, d:200}; COASTM.k = ''; HAV.k = '';
  if (typeof G3 !== 'undefined' && G3.show) G3.show(false); view.cx = c.x; view.cy = c.y; view.z = MAP_H / 3; applyView(); scheduleStatic(); return q; }"""
# the ground names' views (F4): a place at a given view.z, the boat moved away so its own labels do not count
GOZ = """async ([la, lo, z]) => { const c = P(la, lo); let q = null;
  for (let r = 0; r <= 60 && !q; r++) for (let a = 0; a < Math.max(1, r * 6); a++){ const t = a / Math.max(1, r * 6) * 2 * Math.PI, p = {x:c.x + Math.cos(t) * r * 0.05, y:c.y + Math.sin(t) * r * 0.05}; if (!isLandFar(p)){ q = p; break; } }
  await mapNeed(q, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; S.draft = []; b.v = 0;
  S.t = Math.round((Date.UTC(2027, 1, 15, 12) - EPOCH) / 6e4); WX_FORCE = {w:5, d:200}; COASTM.k = ''; HAV.k = '';
  if (typeof G3 !== 'undefined' && G3.show) G3.show(false); view.cx = c.x; view.cy = c.y; view.z = z; applyView(); scheduleStatic(); renderStatic(); renderDyn(); return q; }"""
# the ground names drawn (lbl-felt) and every other name, with their boxes on the screen; the share of the screen the ground names cover
FELTM = """(() => { const W = innerWidth, H = innerHeight, F = [], O = [], gn = new Set(GROUNDS.flatMap(g => [g.name.no, g.name.en]));
  for (const e of document.querySelectorAll('#map text')){ const c = e.getAttribute('class') || ''; if (!/lbl-/.test(c) || /lbl-depth/.test(c)) continue;
    const r = e.getBoundingClientRect(); if (r.width < 1 || r.right < 0 || r.bottom < 0 || r.left > W || r.top > H) continue;
    const o = {t:e.textContent, k:e.getAttribute('data-k') || '', b:[r.left, r.top, r.right, r.bottom]}; (/lbl-felt/.test(c) ? F : O).push(o); }
  let area = 0; for (const f of F){ const b = f.b; area += Math.max(0, Math.min(b[2], W) - Math.max(b[0], 0)) * Math.max(0, Math.min(b[3], H) - Math.max(b[1], 0)); }
  const hit = (a, c) => a[0] < c[2] - 2 && a[2] > c[0] + 2 && a[1] < c[3] - 2 && a[3] > c[1] + 2, ov = [];
  for (let i = 0; i < F.length; i++){ for (let j = i + 1; j < F.length; j++) if (hit(F[i].b, F[j].b)) ov.push([F[i].t, F[j].t]); for (const o of O) if (hit(F[i].b, o.b)) ov.push([F[i].t, o.t]); }
  return {n:F.length, f:F.filter(q => q.k === 'f').length, go:F.filter(q => q.k === 'g' || q.k === 'o').length, share:area / (W * H), ov,
    grounds:[...document.querySelectorAll('#map text')].filter(e => gn.has(e.textContent)).length, names:F.slice(0, 6).map(q => q.t)}; })()"""
FELTPLACES = [('bergen', 60.398, 5.318), ('henningsvaer', 68.152, 14.205), ('bodo', 67.283, 14.38), ('batsfjord', 70.634, 29.72), ('senja', 69.47, 17.35)]
FELTVW = [(390, 844), (800, 1280), (1280, 800), (915, 1208), (1293, 830)]
SHOTS = {(390, 844), (800, 1280), (1280, 800)}

async def felt(b, errs):
    tapped = False
    for vw in FELTVW:
        pg = await (await b.new_context(viewport={'width': vw[0], 'height': vw[1]})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg); fm = f'{vw[0]}x{vw[1]}'; low = []
        for name, la, lo in FELTPLACES:
            for z in (1, 1.5, 1.95):
                await pg.evaluate(GOZ, [la, lo, z]); m = await pg.evaluate(FELTM); low.append((name, z, m['n'], m['grounds']))
            for z in (2, 4):
                await pg.evaluate(GOZ, [la, lo, z]); await pg.wait_for_timeout(300); await pg.evaluate("(() => { renderStatic(); renderDyn(); })()")
                m = await pg.evaluate(FELTM); low.append((name, z, 0, m['grounds']))
                print(f'     {name} z{z} {fm}: {m["n"]} feltnavn ({m["f"]} fiskeplasser, {m["go"]} gyte/oppvekst), {m["share"] * 100:.1f} % av skjermen; {", ".join(m["names"])}')
                lim = 0.05
                check(not m['ov'] and m['share'] <= lim and (m['n'] >= 1 or (name == 'batsfjord' and z == 4)) and (m['f'] >= 1 or name != 'senja' or z == 4), f'{name} z{z} ({fm}): feltnavnene overlapper ingen andre navn og dekker høyst {lim * 100:.0f} % av skjermen',
                      {'n': m['n'], 'andel': round(m['share'], 4), 'overlapp': m['ov'][:3]})
                if vw in SHOTS and name in ('bergen', 'batsfjord'): await pg.screenshot(path=os.path.join(ROOT, 'tests', 'out', f'etikett-felt-{name}-z{z}-{fm}.png'))
                if not tapped and vw == (800, 1280):
                    # a tap on a shortened name: the whole name and its kind with the source, nothing of the fish
                    tp = await pg.evaluate("""(() => { if (typeof LBLFELT === "undefined") return null; const q = LBLFELT.find(e => e.box && e.f.n !== e.f.nf); if (!q) return null; const mp = {x:(q.box[0] + q.box[2]) / 2, y:(q.box[1] + q.box[3]) / 2};
                      tapName(mp, 16 / view.px); renderDyn(); const el = [...document.querySelectorAll('.lbl-tapname')].map(e => e.textContent).join(' | ');
                      const r = {n:q.f.n, nf:q.f.nf, k:q.f.k, shown:el}; TAPNAME = null; renderDyn(); return r; })()""")
                    if tp:
                        tapped = True; kind = {'f': 'Fiskeplass', 'g': 'Gyteområde', 'o': 'Oppvekst- og beiteområde'}[tp['k']]
                        bad = [w for w in ('torsk', 'sei', 'hyse', 'januar', 'mars', 'kg', 'tetthet') if w in tp['shown'].lower().split()]
                        check(tp['nf'] in tp['shown'] and kind in tp['shown'] and 'Fiskeridirektoratet' in tp['shown'] and not bad, f'{name} z{z}: et trykk på et kortet feltnavn viser hele navnet og slaget med kilden, ingenting om fisken', tp)
                        await pg.evaluate("(() => { const q = LBLFELT.find(e => e.box && e.f.n !== e.f.nf); tapName({x:(q.box[0] + q.box[2]) / 2, y:(q.box[1] + q.box[3]) / 2}, 16 / view.px); renderDyn(); })()")
                        await pg.screenshot(path=os.path.join(ROOT, 'tests', 'out', f'etikett-felt-trykk-{fm}.png'))
        check(all(q[2] == 0 for q in low), f'{fm}: ingen feltnavn under view.z 2 (Bergen, Henningsvær, Bodø, Båtsfjord, Senja)', [q for q in low if q[2]][:4])
        check(all(q[3] == 0 for q in low), f'{fm}: Senjas seks navn (GROUNDS) tegnes ikke for seg ved noen view.z', [q for q in low if q[3]][:4])
        await pg.close()
    check(tapped, 'fant et kortet feltnavn å trykke på')

# the harbours' anchors (24.12.2026): the harbours in the view (so the check is not empty), their signs and names drawn, the place's own sign
# over its point, and the signs when the harbours are open to the players
ANKERPL = ['Tunstad småbåtverft', 'Egersund', 'Bergen', 'Ålesund', 'Bodø', 'Hammerfest']
ANKERGO = """async (nm) => { const L = PORTS.filter(p => p.name.startsWith(nm)); if (!L.length) return null;
  // (the boat and the view first: the game lets go of the vec tiles far from both, vecPrune)
  const c = L[0].p, b = S.boat, at = {x:c.x + 6, y:c.y}; await mapNeed(at, MAPD.simR); await mapNeed(c, MAPD.simR); b.status = 'idle'; b.port = null; b.pos = at; S.plan = null; S.draft = []; b.v = 0; if (typeof G3 !== 'undefined' && G3.show) G3.show(false);
  view.cx = c.x; view.cy = c.y; view.z = 4; applyView(); scheduleStatic();
  for (let k = 0; k < 80; k++){ vecWant(c.x - 8, c.y - 8, c.x + 8, c.y + 8); const pk = mapPacksIn('vec', c.x - 8, c.y - 8, c.x + 8, c.y + 8); if (pk.length && pk.every(q => VEC.tiles.has(q.tile[0] + ':' + q.tile[1]))) break; await new Promise(r => setTimeout(r, 250)); }
  const q = PORTS.filter(p => portKind(p) && dist(p.p, c) < 8).map(p => ({p, H:havnsNear(p.p, 3)[0]})).filter(o => o.H).sort((a, b) => dist(a.p.p, a.H) - dist(b.p.p, b.H))[0]; if (!q) return null;
  window.ANKQ = q; return {name:q.p.name, kind:portKind(q.p), m:Math.round(dist(q.p.p, q.H) * 1000)}; }"""
ANKERLOOK = """(z) => { const q = ANKQ; view.cx = q.p.p.x; view.cy = q.p.p.y; view.z = z; applyView(); scheduleStatic(); renderStatic();
  const vr = svg.getBoundingClientRect(), hh = MAP_H / z / 2, ww = hh * vr.width / vr.height, inn = havnsNear(q.p.p, Math.hypot(hh, ww)).filter(H => Math.abs(H.x - q.p.p.x) < ww && Math.abs(H.y - q.p.p.y) < hh);
  const signs = () => document.querySelectorAll('#map .havn, #map .havn-l').length, T = [...document.querySelectorAll('#map text')].map(e => e.textContent), nms = new Set(inn.map(havnNm).filter(n => / havn$/.test(n)));
  const pt = svg.createSVGPoint(); pt.x = q.p.p.x; pt.y = q.p.p.y; const s = pt.matrixTransform(svg.getScreenCTM()); let own = null;
  for (const e of document.querySelectorAll('#map .pi')){ const r = e.getBoundingClientRect(); if (Math.hypot((r.left + r.right) / 2 - s.x, (r.top + r.bottom) / 2 - s.y) < 4) own = e.getAttribute('class'); }
  const r = {z, harbours:inn.length, signs:signs(), names:T.filter(t => nms.has(t)), own}; const was = HAVN.shut; HAVN.shut = false; try { renderStatic(); r.open = signs(); } finally { HAVN.shut = was; renderStatic(); } return r; }"""
# (what a tap says: the harbour's own point, and the water 0.3 km off every harbour and every place of the game)
ANKERTAP = """() => { const H = ANKQ.H, P0 = {x:H.x, y:H.y}, r = 22 / (innerHeight / (MAP_H / 4)); let far = null;
  for (let k = 0; k < 4000 && !far; k++){ const a = k * 2.399963, d = 0.05 * Math.sqrt(k), p = {x:H.x + Math.cos(a) * d, y:H.y + Math.sin(a) * d}, n = havnsNear(p, 1)[0]; if (n && n.d > 0.28 && n.d < 0.34 && !isLandUI(p)) far = p; }
  return {at:havnShutAt(P0, r), far:far ? havnShutAt(far, r) : null, r:+r.toFixed(2)}; }"""

async def anker(b, errs):
    for vw in ((1280, 800), (800, 1280)):
        pg = await (await b.new_context(viewport={'width': vw[0], 'height': vw[1]})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg); fm = f'{vw[0]}x{vw[1]}'
        for nm in ANKERPL:
            q = await pg.evaluate(ANKERGO, nm)
            if not q: check(False, f'{nm} ({fm}): et sted med en av kystens havner ved seg'); continue
            R = [await pg.evaluate(ANKERLOOK, z) for z in (2.6, 4, 10, 40)]
            check(all(r['signs'] == 0 and not r['names'] for r in R) and R[1]['harbours'] > 0, f'{q["name"]} ({fm}): ingen havneankre og ingen havnenavn i kartet (havna {q["m"]} m unna)', [(r['z'], r['harbours'], r['signs'], r['names'][:2]) for r in R])
            check(all(r['own'] for r in R), f'{q["name"]} ({fm}): stedets eget ikon står der', [r['own'] for r in R])
            check(R[1]['open'] > 0, f'{q["name"]} ({fm}): ankrene er tilbake når havnene er åpne (HAVN.shut false)', R[1]['open'])
            if nm in ('Tunstad småbåtverft', 'Bodø', 'Hammerfest'):
                await pg.evaluate(ANKERLOOK, 14); await pg.wait_for_timeout(1500)
                await pg.screenshot(path=os.path.join(ROOT, 'tests', 'out', f'etikett-anker-{nm.split()[0].lower().replace("ø", "o")}-{fm}.png'))
            if vw == (800, 1280):
                t = await pg.evaluate(ANKERTAP); check(t['at'] is True and t['far'] is not True, f'{q["name"]}: et trykk på havna sier hvorfor, et på vannet 300 m unna sier ingenting', t)
        await pg.close()

# the names drawn: every text of a label class with its box on the screen
BOXES = """(() => { const out = []; for (const e of document.querySelectorAll('#map text')){ const c = e.getAttribute('class') || ''; if (!/lbl-/.test(c) || /lbl-depth/.test(c)) continue;
  const r = e.getBoundingClientRect(); if (r.width < 1 || r.right < 0 || r.bottom < 0 || r.left > innerWidth || r.top > innerHeight) continue; out.push({c, t:e.textContent, b:[r.left, r.top, r.right, r.bottom]}); } return out; })()"""

async def main():
    if not os.path.exists(os.path.join(ROOT, 'tools', 'map', 'out', 'game', 'manifest.json')):
        check(False, 'hele kysten i tools/map/out/game'); return
    if os.environ.get('KYST_VEC_BUILT'): check(True, 'dist-vec/ bygd av run.py før testene')
    else:
        r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=dict(os.environ, KYST_VEC='1', KYST_DIST=os.path.join(ROOT, 'dist-vec')), capture_output=True, text=True)
        check(r.returncode == 0, 'dist-vec/ bygges med vec-pakkene', r.stderr[-200:])
    os.makedirs(os.path.join(ROOT, 'tests', 'out'), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing']); errs = []
        want = sys.argv[1:] or ['steder', 'anker', 'felt']   # (one part alone: python3 tests/etikett.py anker, about a minute)
        for fmt, vw in (('liggende', (1280, 800)), ('staaende', (800, 1280))) if 'steder' in want else ():
            pg = await (await b.new_context(viewport={'width': vw[0], 'height': vw[1]})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            for name, la, lo in PLACES:
                await pg.evaluate(GO, [la, lo])
                try: await pg.wait_for_function("(() => { COASTM.k = ''; npcStates(S.t / 60); const b = S.boat.pos; return mapPacksIn('vec', b.x - 6, b.y - 6, b.x + 6, b.y + 6).every(pk => VEC.tiles.has(pk.tile[0] + ':' + pk.tile[1])); })()", timeout=120000)
                except Exception: pass
                await pg.wait_for_timeout(2500)
                # as the players have it, the harbours shut and off the chart (24.12.2026), and with the harbours open (HAVN.shut false), where
                # their signs and names crowd the chart as they did before
                for opn in (False, True):
                    fo = fmt + (', havnene åpne' if opn else '')
                    await pg.evaluate("o => { HAVN.shut = !o; scheduleStatic(); renderStatic(); renderDyn(); }", opn)
                    await pg.wait_for_timeout(500)
                    L = await pg.evaluate(BOXES)
                    ov = []
                    for i in range(len(L)):
                        for j in range(i + 1, len(L)):
                            a, c = L[i]['b'], L[j]['b']
                            if 'pl' in L[i]['c'].split() or 'pl' in L[j]['c'].split(): continue
                            # (2 px of slack: the boxes are the glyphs' with their outline)
                            if a[0] < c[2] - 2 and a[2] > c[0] + 2 and a[1] < c[3] - 2 and a[3] > c[1] + 2: ov.append((L[i]['t'], L[j]['t']))
                    port = await pg.evaluate("(() => { const out = new Set(AISNOW.filter(n => n.st !== 'port' || n.player).map(n => n.name)), names = new Set(AISNOW.filter(n => (n.coast || n.fleet || n.hav) && n.st === 'port' && AISSEL !== n.id && !out.has(n.name)).map(n => n.name)); return {inPort:names.size, named:[...document.querySelectorAll('.lbl-ais')].filter(e => names.has(e.textContent)).length}; })()")
                    if not opn: await pg.screenshot(path=os.path.join(ROOT, 'tests', 'out', f'etikett-{name}-{fmt}.png'))
                    check(len(L) >= (5 if opn else 3) and not ov, f'{name} ({fo}): ingen navn i kartet overlapper hverandre', {'navn': len(L), 'overlapp': ov[:4]})
                    check(port['named'] == 0, f'{name} ({fo}): fiskebåtene i havn står uten navn', port)
                    if name == 'hammerfest':
                        # (shut: the first zoom out from here where a trading place's or a rorbu's own name had no room)
                        tp = await pg.evaluate("""(o => { const z0 = view.z; if (!o) for (const z of [4, 3, 2, 1.5, 1.2, 1, 0.8]){ if (LBLHID.length) break; view.z = z; applyView(); renderStatic(); }
                          const q = LBLHID[0], z = view.z; let r = {none:true}; if (q){ tapName({x:q.x, y:q.y}, 0.05); renderDyn();
                            const el = document.querySelector('.lbl-tapname'); r = {hid:LBLHID.length, n:q.n, shown:el ? el.textContent : null, z:+z.toFixed(1)}; } view.z = z0; applyView(); renderStatic(); return r; })""", opn)
                        check(tp.get('shown') == tp.get('n') and tp.get('n'), f'hammerfest ({fo}): et trykk på et ikon uten navn viser navnet', tp)
                        await pg.wait_for_timeout(2800); await pg.evaluate("renderDyn()")
                        gone = await pg.evaluate("!document.querySelector('.lbl-tapname')")
                        check(gone, f'hammerfest ({fo}): navnet forsvinner igjen etter et par sekunder')
                await pg.evaluate("HAVN.shut = true")
            await pg.close()
        if 'anker' in want: await anker(b, errs)
        if 'felt' in want: await felt(b, errs)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

if __name__ == "__main__": asyncio.run(main())
