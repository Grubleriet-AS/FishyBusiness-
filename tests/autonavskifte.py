"""The share of Autonav 2.0 changed while a boat is on her way (steg 146, core/17c-plan.js planShare; «Ferdig når» 4 in
docs/planer/start/146.md: a trip begun with the one is finished safely when the share changes). From Husøy to Senjahopen on Senja:
1. begun with the new one, the share taken back half way with the game open (the boat model's tick): she follows her bane to the quay,
2. begun with the new one with the game shut, and the game opened again half way: with the new one still on she has the same bane and
   nothing is searched, and with the share at 0 she follows it to the quay all the same (till 02.01.2027 the start moved the berth, and
   she was off it: seen red),
3. begun with the old one, and the game opened again half way with the new one: she goes on and lies in port,
4. under way to, and lying at, a place that is too shallow for her with the chart's own depths, which the new one has on: she goes to, and is
   moved to, the nearest that takes her,
5. begun with the new one, the share taken back half way, and the player turns back: she goes home along the way she came.
Each: in the right port, never aground, and nothing touched that the catch sees (core/16e-anvtreff.js), which also says who steered.
Without #autonav2 in the address: it is the share that gives the new one. Needs dist-vec/. Prints OK or FEIL per check."""
import asyncio, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
from _env import GAME, boot
from playwright.async_api import async_playwright

FRA, TIL = 'husoy', 'senjahopen'
SILDA = ('sv234348_1140404', 'sb238313_1135618')   # Raudeberg storbåtverft to Silda utstyrsbutikk


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''))


READY = "typeof S === 'object' && !!S && !!S.boat && typeof TAB === 'object' && document.getElementById('modal') && simAreaReady()"
# (TAB.held: the test plays the minutes and the frames itself, as tests/autonav2.py; window.SK: the catch's events)
COMMON = """() => { TAB.held = true; window.SK = []; cloudEv = (k, d) => { if (/^anv_/.test(k)) SK.push([k, d.ph, d.a, d.w || null, d.end || null]); };
  window.skGo = async (eng, until) => { const b = S.boat, pl = S.plan; DYN.on = eng === 'modell'; let n = 0, on = 0, waits = 0; acc = 0; lastWall = Date.now(); const T0 = S.t;
    while (S.plan === pl && b.status !== 'aground' && S.t - T0 < 400 && !(until && until(pl))){ if (!simAreaReady() || (sailWaiting() || STYR_PENDING.size) && waits++ < 6000){ await mapNeed(b.pos, 4); await new Promise(q => setTimeout(q, 20)); continue; }
      n++; if (styrOn(pl)) on++; if (eng === 'modell'){ dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; } } else step(); }
    return {n, on, min:S.t - T0}; };
  window.skState = () => ({ny:planOn(), st:S.boat.status, port:S.boat.port, plan:!!S.plan, b2:!!(S.plan && S.plan.b2), idx:S.plan && S.plan.idx, n:S.plan && S.plan.wps.length, inc:(S.incidents || []).length, share:localStorage.getItem('dsb_autonav'), ev:SK}); }"""
BEGIN = """async ([fra, til, eng]) => { const b = S.boat, A = portById(fra), Z = portById(til); S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.plan = null; S.sleep = null; S.energy = 100; S.incidents = [];
  await mapNeed(A.p, 6); await mapNeed(Z.p, 6); b.status = 'port'; b.port = fra; b.berth = 'main'; b.pos = {x:A.p.x, y:A.p.y}; S.trail = [{x:A.p.x, y:A.p.y, port:fra}]; b.dyn = null; b.fuel = BOAT.fuelCap; b.landQ = null; if (typeof shipBerthSnap === 'function') shipBerthSnap(b);
  let wps = [{x:Z.p.x, y:Z.p.y, port:til, fish:0}];
  if (!planOn()){ const r = await leiaRoute(quayPos(b), {x:Z.p.x, y:Z.p.y}, fra, til); if (!r || r.why) return {why:r && r.why}; wps = r.wps.map(w => ({...w, leia:true})); wps[wps.length - 1].port = til; for (const w of wps) await mapNeed(w, 2); }
  S.plan = {wps, idx:0, speed:BOAT.vcruise, returning:false, depAt:null}; const pl = S.plan; depart(); const t0 = performance.now(); while (pl.b2w && performance.now() - t0 < 120000) await new Promise(q => setTimeout(q, 50));
  for (let k = 0; k < 6 && ['port', 'unmooring'].includes(b.status); k++) step();
  const d0 = dist(b.pos, Z.p), g = await skGo(eng, () => dist(b.pos, Z.p) < d0 / 2); return {...skState(), ...g, n0:S.plan && S.plan.wps.length, km:+d0.toFixed(1)}; }"""
SHARE = "([p, b]) => { planShareTold({p, b}); return skState(); }"
REST = "async eng => { await mapNeed(S.boat.pos, 6); const g = await skGo(eng); anvTick(); return {...skState(), ...g}; }"
# (a boat of another type, as a start with her gives it)
TYPE = "ty => { S.boat.type = ty; applyVessel(); S.boat.fuel = BOAT.fuelCap; S.log = []; }"
LOG = "S.log.map(l => l.no).filter(x => /i stedet|flyttet/.test(x))"
LIE = """async pid => { const b = S.boat, A = portById(pid); S.plan = null; b.status = 'port'; b.port = pid; b.berth = 'main'; b.pos = {x:A.p.x, y:A.p.y}; b.dyn = null; S.log = []; }"""
UT = """async til => { const b = S.boat, t = portById(til); if (b.status !== 'port') return null; await mapNeed(portById(b.port).p, 6); await mapNeed(t.p, 6); const r = await autoVei(quayPos(b), t.p, b.port, til); return {nm:r && r.nm, why:r && r.why}; }"""
STORE = "p => { localStorage.setItem('dsb_autonav', JSON.stringify({b:5, p})); S.lastReal = Date.now(); save(); }"


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))

        async def again(share):   # the game closed and opened, with the share the server gave last
            await pg.evaluate(STORE, share); await pg.reload(); await pg.wait_for_function(READY, timeout=90000); await pg.evaluate(COMMON)
        fine = lambda r: r['st'] == 'port' and r['port'] == TIL and not r['plan'] and r['inc'] == 0 and not [e for e in r['ev'] if e[0] == 'anv_hit']

        await again(100)
        a = await pg.evaluate(BEGIN, [FRA, TIL, 'modell']); print('1 begynt', json.dumps(a))
        check(a.get('ny') and a['b2'] and a['on'] and a['st'] == 'sailing', '1: andelen alene gir den nye, og hun er halvveis på banen sin', [a.get('ny'), a.get('b2'), a.get('km')])
        m = await pg.evaluate(SHARE, [0, 5]); r = await pg.evaluate(REST, 'modell'); print('1 andel 0', json.dumps(m), json.dumps(r))
        check(not m['ny'] and m['b2'], '1: andelen 0 midt i turen: nye veier er dagens, og turen har fortsatt banen sin')
        check(fine(r) and r['on'] >= 0.98 * r['n'], '1: hun følger banen til kai uten å røre noe', [r['st'], r['port'], r['on'], r['n'], r['ev']])
        check([e[:3] for e in r['ev']] == [['anv_trip', 'start', 'ny'], ['anv_trip', 'end', 'ny']], '1: fangsten sier den nye hele turen', r['ev'])

        await again(100)
        a = await pg.evaluate(BEGIN, [FRA, TIL, 'bakgrunn']); print('2 begynt', json.dumps(a))
        await again(100); m = await pg.evaluate("({...skState(), on:styrOn(S.plan), wait:!!S.plan.b2w})"); check(m['ny'] and m['on'] and not m['wait'] and m['n'] == a['n0'], '2: spillet åpnet på nytt med den nye fortsatt på: samme bane, uten et nytt søk', [m['on'], m['wait'], m['n'], a['n0']])
        await again(0); m = await pg.evaluate('skState()'); r = await pg.evaluate(REST, 'modell'); print('2 åpnet på nytt', json.dumps(m), json.dumps(r))
        check(a.get('ny') and not m['ny'] and m['b2'] and m['st'] == 'sailing', '2: åpnet på nytt med andelen 0: dagens Autonav, og turen har fortsatt banen sin', [a.get('ny'), m['ny'], m['b2'], m['st']])
        check(fine(r) and r['on'] >= 0.98 * r['n'] and all(e[2] == 'ny' for e in r['ev']), '2: båtmodellen fører henne langs banen til kai uten å røre noe', [r['st'], r['port'], r['on'], r['n'], r['ev']])

        await again(0)
        a = await pg.evaluate(BEGIN, [FRA, TIL, 'bakgrunn']); print('3 begynt', json.dumps(a))
        await again(100); m = await pg.evaluate('skState()'); r = await pg.evaluate(REST, 'bakgrunn'); print('3 åpnet på nytt', json.dumps(m), json.dumps(r))
        check(a.get('ny') is False and not a['b2'] and m['ny'] and m['st'] == 'sailing', '3: begynt med dagens, åpnet på nytt med den nye', [a.get('ny'), m['ny'], m['st']])
        check(fine(r) and r['on'] >= 0.9 * r['n'], '3: hun får en bane der hun er, og følger den til kai uten å røre noe', [r['st'], r['port'], r['on'], r['n'], r['ev']])
        # 4: a place the chart's own depths shut to her (core/06c-steder.js shallowOut): the small longliner and the shop at Silda, where the
        # way in is too shallow for her with them. Under way there at the start with the new one, and lying there
        await again(0); await pg.evaluate(TYPE, 'sjark')
        a = await pg.evaluate(BEGIN, [*SILDA, 'bakgrunn']); print('4 begynt', json.dumps(a))
        await again(100); m = await pg.evaluate('skState()'); g = await pg.evaluate(LOG); r = await pg.evaluate(REST, 'bakgrunn'); print('4 åpnet på nytt', json.dumps(m), json.dumps(g, ensure_ascii=False), json.dumps(r))
        check(a.get('ny') is False and a['st'] == 'sailing' and m['ny'] and m['st'] == 'sailing' and len(g) == 1 and 'Ruta går til Raudeberg' in g[0], '4: på vei til et sted som er for grunt med den nye: ruta går til det nærmeste som tar henne, og loggen sier det', [a.get('st'), m['st'], g])
        check(r['st'] == 'port' and r['port'] == 'mSF98' and r['on'] >= 0.9 * r['n'] and not r['plan'] and r['inc'] == 0 and not [e for e in r['ev'] if e[0] == 'anv_hit'], '4: og hun følger en bane til kai der uten å røre noe', [r['st'], r['port'], r['on'], r['n'], r['ev']])
        await again(0); await pg.evaluate(LIE, SILDA[1]); await again(0); m0 = await pg.evaluate('S.boat.port')
        await again(100); m = await pg.evaluate('skState()'); g = await pg.evaluate(LOG); u = await pg.evaluate(UT, SILDA[0]); print('4 lå der', m0, json.dumps(m), json.dumps(g, ensure_ascii=False), json.dumps(u))
        check(m0 == SILDA[1] and m['st'] == 'port' and m['port'] == 'mSF98' and len(g) == 1 and 'er flyttet til Raudeberg' in g[0] and u and u['nm'] and u['nm'] > 1, '4: en båt som ligger der, blir liggende med dagens Autonav, og flyttes til det nærmeste som tar henne med den nye, med en vei ut', [m0, m['port'], g, u])
        # 5: taken out under way, and the player turns back: the old one sails home along her track, which the new one's own points make (17b-bane.js baneTrail)
        await pg.close(); pg = await br.new_page(viewport={'width': 1280, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d')); await again(100)
        a = await pg.evaluate(BEGIN, [FRA, TIL, 'bakgrunn']); m = await pg.evaluate(SHARE, [0, 5]); h = await pg.evaluate("() => { const n = S.trail.length; startReturn(false); return {n, wps:S.plan.wps.length, b2:!!S.plan.b2, to:S.plan.wps[S.plan.wps.length - 1].port}; }")
        r = await pg.evaluate(REST, 'bakgrunn'); print('5 snudd', json.dumps(a), json.dumps(m), json.dumps(h), json.dumps(r))
        check(a.get('ny') and a['b2'] and not m['ny'] and not h['b2'] and h['to'] == FRA, '5: andelen 0 midt i turen, og hun snur: dagens Autonav fører henne hjem samme vei', [a.get('ny'), m['ny'], h])
        check(r['st'] == 'port' and r['port'] == FRA and not r['plan'] and r['inc'] == 0 and not [e for e in r['ev'] if e[0] == 'anv_hit'], '5: hun er hjemme uten å røre noe', [r['st'], r['port'], r['ev']])
        q = await pg.evaluate("""async () => { const asked = [], keep = cloudRpc, st = setTimeout, was = {on:CLOUD.on, ready:CLOUD.ready, user:CLOUD.user}, url = CLOUD_CFG.supabaseUrl, later = []; cloudRpc = async (f, a, o) => { if (f === 'autonav_share') asked.push([f, !!(o && o.anon)]); return {p:10, b:7}; }; window.setTimeout = (f, ms) => { later.push(ms); return st(f, 0, later.length > 3 && (CLOUD.ready = true, CLOUD.user = {id:'x'})); };
          try { CLOUD_CFG.supabaseUrl = 'http://x'; CLOUD.on = true; CLOUD.ready = false; CLOUD.user = null; await UPDATE.share(); const n0 = asked.length; await new Promise(r => st(r, 400)); CLOUD.user = null; const n1 = asked.length; await UPDATE.share(); return {n0, later, asked, uten:asked.length - n1, kept:JSON.parse(localStorage.getItem('dsb_autonav'))}; }
          finally { cloudRpc = keep; window.setTimeout = st; Object.assign(CLOUD, was); CLOUD_CFG.supabaseUrl = url; } }"""); print('spørsmålet', json.dumps(q))
        check(q['n0'] == 0 and len(q['asked']) == 1 and q['asked'][0] == ['autonav_share', False] and q['kept'] == {'b': 7, 'p': 10}, 'spørsmålet om andelen venter på innloggingen, og plassen er kontoens', q)
        check(q['uten'] == 0, 'uten konto spørres det ikke, og det som sist ble sagt, står', q['uten'])
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
