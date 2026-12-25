from _env import GAME, boot
# Passive gear (R1–R7): nets, line and pots that stand in the sea. Buying and room aboard, rules at setting (two aboard for nets, the fjord
# line's 80 nets and 5,000 hooks), where the string goes, soak curves (line: more over a day, amphipods after; pots: 20 hours, dying after
# 48; nets: fish spoils faster in summer), mesh size, hauling into the deck-work pipeline, king crab kept and sorted by class, dead crab worth nothing, storm loss
# and reporting, tending reminders, wear, mending and the net loft, baiting at the shed and by the crew, the standing plan's stations,
# save and reload, the chart's buoys, 3D without page errors, and the calibration numbers. Math.random is seeded so the runs repeat.
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
SEED = """(()=>{ let a = 20260930; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })()"""
PREP = """(()=>{ S.tut = 0; S.cash = 1e7; S.settings.autoOn = false; S.stock = initStock();
  window.hand = () => Object.assign(genCrew(), {bi:false, off:false});
  window.dry = (kind, extra, p, H0, hours) => { const s = Object.assign({kind, n:1, a:{x:p.x, y:p.y}, b:{x:p.x + 0.3, y:p.y}, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, cond:1}, extra); const t0 = S.t; for (let h = 1; h <= hours; h++){ S.t = Math.round((H0 + h) * 60); soakHour(s, H0 + h); } S.t = t0; return s; };
  window.kgOf = s => Object.values(s.acc).reduce((a, x) => a + x.kg, 0);
  window.atSea = p => { const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {...p}; b.heading = 1.2; b.gop = null; };
  window.hStep = (n) => { for (let i = 0; i < n && S.boat.gop; i++) step(); };
  window.HOUR = (y, m, d, h) => (Date.UTC(y, m, d, h) - EPOCH) / 3.6e6;
})()"""
# a king crab spot in West Finnmark (free fishing west of 26° E), 40-150 m deep near 71°03' N 24°54' E; its tiles are loaded before each use
CRABP = """async () => { const c = P(71.05, 24.9); await mapNeed(c, MAPD.simR); let spot = null;
  for (let r = 0; r <= 40 && !spot; r++) for (let k = 0; k < Math.max(1, r * 6); k++){ const t = k / Math.max(1, r * 6) * 2 * Math.PI, q = {x:c.x + Math.cos(t) * r * 0.1, y:c.y + Math.sin(t) * r * 0.1}; if (!isLand(q) && depthF(q) > 40 && depthF(q) < 150){ spot = q; break; } }
  window.CRABSPOT = spot; window.crabReady = () => mapNeed(window.CRABSPOT, MAPD.simR); }"""

async def fresh(br):
    pg = await (await br.new_context(viewport={'width':1100, 'height':800})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    await pg.evaluate(SEED); await pg.evaluate(PREP); await pg.evaluate(CRABP)
    return pg, errs

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await fresh(br)

        # 1. crab is not a fish: the jig never takes it; buying in the phone app, sized to the room aboard
        await pg.evaluate("crabReady()")
        r = await pg.evaluate("""(()=>{ const R = {};
          R.spNoCrab = !SP.includes('krabbe') && ALLSP.includes('krabbe') && SPECIES.krabbe.shell;
          S.t = Math.round(HOUR(2028, 7, 10, 6) * 60); const b = S.boat; b.gear = true;
          const spot = window.CRABSPOT; atSea(spot); b.status = 'fishing'; b.fishUntil = S.t + 480; for (let i = 0; i < 480; i++) step();
          R.jigCrab = S.hold.filter(x => x.sp === 'krabbe').length; R.jigKg = Math.round(holdTotal()); S.hold = [];
          b.status = 'port'; b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p}; S.pgear = newPGear(); const c0 = S.cash;
          S.equip.linehaler = S.equip.garnhaler = S.equip.teinehaler = true; DOCK.open('fiske');
          const click = sel => { const e = document.querySelector(sel); if (e && !e.disabled) e.click(); return !!(e && !e.disabled); };
          R.clicked = [click('[data-pa=grbuy][data-w=net][data-s="156"]'), click('[data-pa=grbuy][data-w=stamp][data-s=hyse]'), click('[data-pa=grbuy][data-w=pot][data-s=big]'), click('[data-pa=grbuy][data-w=kit]')];
          // the bait is bought at the plant, not in the shop (Jonas 07.10.2026): over to Botnhamn for it, and the page is drawn again
          const q = portById('botnhamn'); b.port = 'botnhamn'; b.pos = {x:q.p.x, y:q.p.y}; DOCK.open('fiske'); PHONE.open('agn'); R.clicked.push(click('[data-pa=grbuy][data-w=bait][data-n="20"]'));
          b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p}; DOCK.open('fiske');
          R.pg = {nets:S.pgear.nets.map(l => l.n), hyse:S.pgear.lines.hyse.n, pots:S.pgear.pots.big, kits:S.pgear.kits.n, bait:baitKg(S.pgear)};
          R.spent = Math.round(c0 - S.cash); R.potRoom = BOAT.gearMax.teine || 0; R.potWhy = (buyGate('pot', 'big') || [''])[0]; R.expect = 6 * GPRICE.net + 4 * LINE_KINDS.hyse.price + R.potRoom * POTS.big.price + GPRICE.kit + 20 * GPRICE.bait;
          R.fullNets = document.querySelector('[data-pa=grbuy][data-w=net]').disabled;
          // haulers: the small electric one is not for a sjark
          PHONE.open('utstyrb'); R.elSkiff = document.body.innerHTML.includes('Linehaler') && !document.body.innerHTML.includes('Elektrisk haler') && !document.body.innerHTML.includes('Hydraulisk');
          b.type = 'sjark'; applyVessel(); PHONE.open('utstyrb'); R.elSjark = document.getElementById('drawerBody').innerHTML.includes('Elektrisk haler'); R.garnhalerSjark = document.getElementById('drawerBody').innerHTML.includes('Garnhaler');
          PHONE.show(false); b.type = 'skiff'; applyVessel(); return R; })()""")
        print('buy:', json.dumps(r, ensure_ascii=False))
        print(ok(r['spNoCrab'] and r['jigCrab'] == 0 and r['jigKg'] > 0), 'king crab is outside the fish list, and a day of jigging on a crab spot takes no crab')
        # (OB1, Jonas 09.11.2026: no pots on the wooden boat, «Det har den åpenbart ikke plass til»: the pot button is not there, and the
        # shop says why; the rest as before)
        print(ok(r['clicked'] == [True, True, False, True, True] and r['pg'] == {'nets':[6], 'hyse':4, 'pots':0, 'kits':1, 'bait':20} and r['potRoom'] == 0 and 'ikke plass til teiner' in r['potWhy'] and r['spent'] == r['expect'] and r['fullNets']),
              'buying in the Gear app: nets, tubs, a buoy set and bait, sized to the wooden boat’s room, paid exactly; no pots, there is no room for them (OB1)')
        print(ok(r['elSkiff'] and not r['elSjark'] and r['garnhalerSjark']), 'the line hauler fits every boat and is just called a line hauler; the net hauler is for the sjark')

        # 2. rules at setting: two aboard for nets, the fjord line's limits, both ends at sea
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; b.type = 'sjark'; applyVessel(); S.pgear = newPGear(); S.sets = [];
          S.pgear.nets.push({id:'na', mesh:156, n:40, cond:1}, {id:'nb', mesh:156, n:40, cond:1}, {id:'nc', mesh:156, n:1, cond:1}); S.pgear.kits.n = 9; S.pgear.lines.hyse = {n:8, baited:8};
          const inside = GROUNDS.find(g => insideFjord(g.p) && depthF(g.p) > 20).p; window.INSIDE = inside;
          S.crew = []; S.me = S.cur; atSea(inside); b.rig = 'garn'; R.alone = !!gearRules('garn', {nid:'na'}, b.pos);
          S.crew = [hand()]; R.withOne = gearRules('garn', {nid:'na'}, b.pos); S.me = 'nobody'; S.crew = [hand(), hand()]; R.twoCrew = gearRules('garn', {nid:'na'}, b.pos); S.me = S.cur; S.crew = [hand()];
          R.set1 = startSet('garn', {nid:'na'}, 0); hStep(400); b.pos = {x:inside.x + 1.2, y:inside.y + 0.6}; if (isLand(b.pos) || !insideFjord(b.pos)) b.pos = {x:inside.x - 1.2, y:inside.y - 0.6};
          R.set2 = startSet('garn', {nid:'nb'}, 0); hStep(400); b.status = 'idle';
          R.set81 = gearRules('garn', {nid:'nc'}, b.pos); R.nets = mySets().filter(s => insideFjord(setMid(s))).reduce((a, s) => a + s.n, 0);
          b.rig = 'line'; R.hooks8 = gearRules('line', {lk:'hyse', n:9}, b.pos); R.hooks7 = gearRules('line', {lk:'hyse', n:8}, b.pos);
          R.geo = mySets().map(s => [!isLand(s.a), !isLand(s.b), legClear(s.a, s.b), depthF(s.a) >= 5 && depthF(s.b) >= 5, Math.round(dist(s.a, s.b) * 1000)]);
          return R; })()""")
        print('rules:', json.dumps(r, ensure_ascii=False))
        print(ok(r['alone'] and r['withOne'] is None and r['twoCrew'] is None), 'nets need two aboard: not alone; you and one crew, or two crew without you')
        print(ok(r['set1'] is None and r['set2'] is None and r['nets'] == 80 and r['set81'] and r['hooks8'] and r['hooks7'] is None), 'inside the fjord line: 80 nets and no more, 5,000 hooks (8 tubs of haddock line at 600 hooks, not 9)')
        print(ok(all(all(g[:4]) for g in r['geo']) and all(1070 <= g[4] <= 1170 for g in r['geo'])), 'each string lies at sea between its buoys, clear of land, on at least 5 m, 28 m a net')

        # 3. soak curves and mesh size (dry sets, no stock taken)
        await pg.evaluate("crabReady()")
        r = await pg.evaluate("""(()=>{ const R = {}, Hf = HOUR(2028, 1, 10, 6), Hs = HOUR(2028, 6, 10, 6), Hc = HOUR(2028, 8, 10, 6);
          let best = null, bd = 0; for (const g of GROUNDS) for (let k = 0; k < 60; k++){ const a = k * 2.4, r0 = g.r * (k % 6) / 5, q = {x:g.p.x + Math.cos(a) * r0, y:g.p.y + Math.sin(a) * r0}; if (isLand(q)) continue; const d = density('hyse', q, Hf); if (d > bd){ bd = d; best = q; } }
          const L = h => dry('line', {lk:'hyse', hooks:700, n:1}, best, Hf, h); R.line = [4, 12, 24, 48].map(h => Math.round(kgOf(L(h))));
          const age = s => { const A = s.acc.hyse; return A ? (Hf + 0) : 0; };
          // freshness at haul from the mean catch age: line after 4 h and after 30 h
          const fr = (s, h) => { let kg = 0, ts = 0; for (const k in s.acc){ kg += s.acc[k].kg; ts += s.acc[k].ts; } const ag = Hf + h - ts / kg; return 100 - 2.5 * Math.max(0, ag - 5) - 4 * Math.max(0, h - 24); };
          R.fresh = [Math.round(fr(L(4), 4)), Math.round(fr(L(30), 30))];
          const g0 = GROUNDS[2].p, N = (H0) => { const s = dry('garn', {mesh:156, n:20}, g0, H0, 20); let kg = 0, ts = 0; for (const k in s.acc){ kg += s.acc[k].kg; ts += s.acc[k].ts; } const ag = H0 + 20 - ts / kg; return 84 - (1 + 0.3 * Math.max(0, seasonal(SST, H0) - 3)) * ag; };
          R.netFresh = {winter:Math.round(N(Hf)), summer:Math.round(N(Hs))};
          const P = h => dry('teine', {pot:'big', n:50}, window.CRABSPOT, Hc, h); R.pots = [20, 48].map(h => Math.round(kgOf(P(h)))); R.dead60 = Math.round(P(60).dead);
          // 8 000 fish a mesh (22.12.2026, steg 278; 400 before: the true ratio is 1.36, and with 400 the draw alone put it under 1.3 in
          // 5-7 % of the runs, while a net that chose as 185 mm (1.26) still passed in one of eight; now none and none)
          const mean = (mesh) => { let s = 0; for (let i = 0; i < 8000; i++) s += sampleSel('torsk', 'garn', mesh, g0, HOUR(2028, 2, 5, 6)); return s / 8000; };
          R.mesh = [+mean(156).toFixed(2), +mean(200).toFixed(2)];
          return R; })()""")
        print('soak:', json.dumps(r))
        # (ST1, 30.11.2026, Jonas: «Line og garn»: the bait is eaten off the hooks in a few hours, so four hours give most of what twelve do
        # and twelve as good as a day; before, a day gave more than twice four hours)
        print(ok(0.55 * r['line'][1] < r['line'][0] < r['line'][1] and r['line'][2] <= 1.05 * r['line'][1] and r['line'][3] < 0.6 * r['line'][2]), 'line: four hours give over half of twelve, a day no more than twelve; after two days the amphipods have taken much of it', r['line'])
        print(ok(r['fresh'][0] >= 85 and r['fresh'][1] < 85), 'line: after 4 hours the fish is alive and top grade, after 30 hours it is not')
        print(ok(r['netFresh']['winter'] > r['netFresh']['summer']), 'nets: the fish keeps better in cold water than in summer')
        print(ok(r['pots'][0] >= 0.45 * r['pots'][1] and r['dead60'] > 0), 'pots: half the catch by 20 hours, and crab dies after two days')
        print(ok(r['mesh'][1] >= 1.3 * r['mesh'][0]), '200 mm nets take bigger cod than 156 mm')

        # 4. hauling: into the deck work, hook flags, wear; king crab kept and sorted, paid by class while alive; crab outside the fresh-fish scheme
        await pg.evaluate("crabReady()")
        # (on the new speed sjark: the havsjark has no room for pots since OB16, valg 25 A)
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; b.type = 'sjarkny'; applyVessel(); S.sets = []; S.hold = []; S.pgear = newPGear(); S.pgear.kits.n = 4; S.crew = [hand()]; S.me = S.cur;
          S.equip.garnhaler = true; S.equip.linehaler = true; S.equip.teinehaler = true; S.t = Math.round(HOUR(2028, 2, 5, 6) * 60); S.settings.gut = true; S.settings.ice = true; b.ice = 500;
          S.pgear.nets.push({id:'n1', mesh:180, n:10, cond:1}); S.pgear.lines.hyse = {n:2, baited:2};
          const g0 = GROUNDS[2].p; atSea(g0); b.rig = 'garn'; startSet('garn', {nid:'n1'}, 0); hStep(300); b.status = 'idle'; b.pos = {x:g0.x + 1.5, y:g0.y}; if (isLand(b.pos)) b.pos = {x:g0.x - 1.5, y:g0.y};
          b.rig = 'line'; startSet('line', {lk:'hyse', n:2}, 0); hStep(300); b.status = 'idle';
          for (let k = 0; k < 18 * 60; k++) step();
          const sn = S.sets.find(s => s.kind === 'garn'), sl = S.sets.find(s => s.kind === 'line');
          atSea(sn.a); startHaul(sn.id); hStep(900); R.afterNet = {hook:S.hold.filter(x => x.sp !== 'krabbe').every(x => x.hook === false), pend:Math.round(deckPending()), kg:Math.round(holdTotal()), nets:S.pgear.nets.map(l => [l.n, l.cond]), left:S.sets.length};
          S.hold = []; atSea(sl.a); startHaul(sl.id); hStep(900); R.afterLine = {hook:S.hold.every(x => x.hook === true), kg:Math.round(holdTotal()), un:S.pgear.lines.hyse.n - S.pgear.lines.hyse.baited};
          // king crab: all that comes up is kept (J-138-2026 § 5), in Råfisklaget's classes by sex, weight and damage
          S.hold = []; S.t = Math.round(HOUR(2028, 8, 10, 6) * 60); S.pgear.pots.big = 40; S.pgear.bait = 60;
          atSea(window.CRABSPOT); b.heading = Math.PI / 2; b.rig = 'teiner'; R.potSet = startSet('teine', {pot:'big', n:40}, 0); hStep(400); for (let k = 0; k < 30 * 60; k++) step();
          { const s = S.sets.find(x => x.kind === 'teine'); atSea(s.a); startHaul(s.id); hStep(900); }
          const cr = S.hold.filter(x => x.sp === 'krabbe');
          R.crab = {n:cr.reduce((a, x) => a + x.n, 0), kg:+cr.reduce((a, x) => a + x.kg, 0).toFixed(1), cls:[...new Set(cr.map(x => x.cls))].sort(),
            clsOk:cr.every(x => { const w = x.kg / x.n; return [w >= 3.2, w >= 2.2 && w < 3.2, w >= 1.6 && w < 2.2, w >= 0.8 && w < 1.6, true, true, w < 0.8][x.cls]; })};
          R.marks = S.marks.filter(m => m.g).slice(-2).map(m => ({g:m.g, kgu:m.kgu, q:m.q}));   // kilos per line and per pot on the chart (tilbakemelding #33)
          // and a lot of crab that died in the hold (a lot of its own: lots caught in the same hour share their freshness)
          S.hold.push({sp:'krabbe', cls:1, kg:1.2, n:1, bled:true, iced:false, hr:-1, fresh:20, gut:false, hook:false}); { const h0 = S.hold; S.hold = h0.filter(x => x.sp === 'krabbe'); R.crabPend = deckPending(); S.hold = h0; } R.nonCrab = S.hold.filter(x => x.sp !== 'krabbe' && grade(x.fresh) !== 'V').reduce((a, x) => a + x.kg, 0);
          b.status = 'port'; b.port = 'senjahopen'; b.pos = {...portById('senjahopen').p}; const q = quotaState(), ff0 = q.ffTot, m0 = S.msgs.length; sell();
          const ls = S.lastSale, live = ls.lines.filter(r => r.sp === 'krabbe' && r.g !== 'X' && r.g !== 'V');
          R.sale = {fine:ls.crabFine, dead:+(ls.crabDead || 0).toFixed(2), minOk:live.length > 0 && live.every(r => r.sum >= r.kg * SPECIES.krabbe.cls[r.c][1] - 1), krPerKg:Math.round(live.reduce((a, r) => a + r.sum, 0) / Math.max(0.1, live.reduce((a, r) => a + r.kg, 0))),
            ffAdd:quotaState().ffTot - ff0, gear:ls.gear, msgs:S.msgs.slice(m0).map(m => m.from), why:ls.why};
          return R; })()""")
        print('haul:', json.dumps(r, ensure_ascii=False))
        print(ok(r['afterNet']['hook'] and r['afterNet']['kg'] > 50 and r['afterNet']['pend'] > 0 and r['afterNet']['left'] == 1 and r['afterNet']['nets'][0][1] < 1), 'nets come up: net fish is not hook-caught, it goes to the bleeding tub, the nets are aboard again and worn a little')
        print(ok(r['afterLine']['hook'] and r['afterLine']['kg'] > 20 and r['afterLine']['un'] == 2), 'line comes up hook-caught, and the tubs are unbaited')
        print(ok(r['potSet'] is None and r['crab']['n'] >= 20 and r['crab']['clsOk'] and len(r['crab']['cls']) >= 4), 'king crab: all of it is kept (J-138-2026 § 5) and sorted by sex, weight and damage into Fiskesalgslaget’s classes')
        mk = r.get('marks') or []
        print(ok(len(mk) == 2 and mk[0]['g'] == 'line' and mk[1]['g'] == 'teine' and -0.05 < mk[1]['kgu'] - r['crab']['kg'] / 40 < 0.6 and mk[0]['kgu'] >= mk[1]['kgu'] and all(m['q'] is not None for m in mk)),
              'the catch mark gives kilos per line (the whole line) and per pot', mk, r['crab']['kg'])
        # the trip's line (Ø8b S2): the three hauls (nets, line and pots: «Redskapet», after the jig's line, as the trip jigged too) against fair hauls for their soak, on the note and in the deck log
        print(ok(bool(r['sale']['why']) and any(w in r['sale']['why'][0] for w in ('Redskapet fisket bedre enn vanlig', 'Redskapet fisket omtrent som vanlig', 'Redskapet ga lite denne gangen'))), 'the landing note says how the three hauls fished against usual ones for the soak, in words (Ø8b S2)', r['sale']['why'])
        print(ok(r['crabPend'] == 0 and not r['sale']['fine'] and abs(r['sale']['dead'] - 1.2) < 0.02 and r['sale']['minOk'] and r['sale']['ffAdd'] <= r['nonCrab'] + 0.01 and 'Fiskeridirektoratet' not in r['sale']['msgs'] and 'teine' in r['sale']['gear']), 'live king crab is paid at least the minimum price of its class and dead crab nothing; no fine, and crab is outside the fresh-fish scheme')

        # 5. weather, deadlines, wear and mending, baiting
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; S.sets = []; S.hold = []; S.msgs = []; S.log = [];
          // a storm: force the loss, then report it
          S.pgear.nets.push({id:'ns', mesh:156, n:10, cond:1}); S.pgear.kits.n = 5; atSea(GROUNDS[0].p); b.rig = 'garn'; startSet('garn', {nid:'ns'}, 0); hStep(300); b.status = 'idle';
          const s = S.sets[0]; const r0 = Math.random; Math.random = () => 0; gearHour(S.t / 60); Math.random = r0;
          R.lost = !!s.lost; R.lostMsg = S.msgs.some(m => /Kystvakten/.test(m.no)); R.alert = PHONE.alerts().some(a => /tapt/.test(a.no));
          R.rep = reportLost(s.id); R.gone = !S.sets.includes(s); R.kv = S.msgs.some(m => m.from === 'Kystvakten');
          // deadlines: two days' warning and the fourth-day reminder
          S.pgear.nets.push({id:'nt', mesh:156, n:5, cond:1}); startSet('garn', {nid:'nt'}, 0); hStep(300); b.status = 'port'; b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p};
          const t = S.sets[0]; t.tSet -= 97 * 60; for (let h = 0; h < 2; h++){ S.t += 60; gearHour(S.t / 60); }
          R.warn48 = S.log.some(e => /to døgn/.test(e.no)); R.fdir = S.msgs.some(m => m.from === 'Fiskeridirektoratet' && /fjerde dag/.test(m.no));
          // wear: nets worn thin tear on the next haul; mending by the crew and at the net loft
          atSea(t.a); t.cond = 0.1; t.acc = {}; startHaul(t.id); hStep(900); R.tore = S.log.some(e => /i filler/.test(e.no)); R.left = S.pgear.nets.filter(l => l.id === 'nt').reduce((a, l) => a + l.n, 0);
          S.pgear.nets = [{id:'nm', mesh:156, n:10, cond:0.4}, {id:'nl', mesh:156, n:10, cond:0.3}];
          b.status = 'port'; b.port = 'husoy'; b.pos = {...portById('husoy').p}; S.crew = [hand()]; S.jobs = [];
          R.mend = mendSelf('nm'); R.mendH = S.jobs.length ? S.jobs[0].h : null; for (let i = 0; i < 2000 && S.jobs.length; i++) step(); R.mended = (S.pgear.nets.find(l => l.id === 'nm') || {}).cond;
          // (worn again: with time to spare the crew has mended this one too by now, now and then, and the loft had nothing to do: #318)
          S.pgear.nets.find(l => l.id === 'nl').cond = 0.3; S.jobs = [];
          R.botHusoy = !!botOrder('nl'); b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p}; const c0 = S.cash; R.bot = botOrder('nl'); R.botFee = Math.round(c0 - S.cash);
          for (let i = 0; i < 25 * 60; i++) step(); R.botBack = (S.pgear.nets.find(l => l.id === 'nl') || {}).cond;
          // baiting: the shed charges and has it ready later; the crew takes about hooks / 560 an hour each
          S.pgear.lines.hyse = {n:4, baited:0}; S.pgear.bait = 100; b.port = 'husoy'; b.pos = {...portById('husoy').p}; const c1 = S.cash;
          R.egn = egnOrder('hyse', 2); R.egnFee = Math.round(c1 - S.cash); R.egnExpect = 2 * (LINE_KINDS.hyse.egn + LINE_KINDS.hyse.baitKg * GPRICE.bait); R.beforeReady = S.pgear.lines.hyse.baited;
          for (let i = 0; i < 6 * 60; i++) step(); R.afterReady = S.pgear.lines.hyse.baited;
          S.jobs = []; R.self = egnSelf('hyse', 2); R.selfH = S.jobs.length ? S.jobs[0].h : null; R.selfExpect = Math.round(2 * LINE_KINDS.hyse.hooks / (560 * handsAboard() * teamEff(crewAboard(), meAboard(), 'line')) * 10) / 10;
          for (let i = 0; i < 600 && S.jobs.length; i++) step(); R.selfDone = S.pgear.lines.hyse.baited;
          return R; })()""")
        print('care:', json.dumps(r, ensure_ascii=False))
        print(ok(r['lost'] and r['lostMsg'] and r['alert'] and r['rep'] and r['gone'] and r['kv']), 'a storm takes the gear: a message and an alert, and reporting it to the Coast Guard clears it')
        print(ok(r['warn48'] and r['fdir']), 'two days in the sea brings a warning, the fourth day the Directorate’s reminder')
        print(ok(r['tore'] and r['left'] < 5), 'nets worn thin go to pieces when hauled')
        print(ok(r['mend'] is None and r['mendH'] and r['mended'] == 0.95 and r['botHusoy'] and r['bot'] is None and r['botFee'] > 0 and r['botBack'] == 0.95), 'mending: the crew in port, or the net loft in Finnsnes for a fee, back a day later')
        print(ok(r['egn'] is None and r['egnFee'] == r['egnExpect'] and r['beforeReady'] == 0 and r['afterReady'] == 2 and r['self'] is None and abs(r['selfH'] - r['selfExpect']) < 0.15 and r['selfDone'] == 4), 'baiting: the shed charges fee and bait and has it ready later; the crew baits at about 560 hooks an hour each')

        # 6. the standing plan: a net station set on day one, hauled and set again after that, and refused with one hand
        await pg.evaluate(SEED)   # a fresh seed: the plan's three days must not hang on how many random numbers the sections before used (gear is lost at random)
        # (its own seed, the generator of core/01-world.js: what the tests before it drew does not decide whether a net is lost in the
        # weather here, as it did when OB16 moved test 4 to another boat)
        r = await pg.evaluate("""(async ()=>{ { let a = 11; Math.random = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
          const b = S.boat; S.sets = []; S.hold = []; S.cash = 5e6; S.settings.autoW = 16; S.stock = initStock();
          let t0 = null; for (let d = 0; d < 60 && t0 == null; d++){ const H0 = HOUR(2028, 2, 1 + d, 5); let okw = true; for (let k = 0; k <= 60; k++) if (windAt(H0 + k) > 13 || hsOpen(H0 + k) > 2.2) okw = false; if (okw) t0 = H0; }
          S.t = Math.round(t0 * 60) - 30; b.type = 'sjark'; applyVessel(); S.equip.garnhaler = true; b.rig = 'garn'; b.fuel = BOAT.fuelCap; b.port = 'husoy'; b.pos = {...portById('husoy').p}; b.status = 'port'; b.gop = null;
          S.crew = [hand(), hand()]; setSkipper(S.crew[0].id); setMate(S.crew[1].id); S.me = 'nobody'; S.pgear = newPGear(); S.pgear.nets.push({id:'np', mesh:180, n:30, cond:1}); S.pgear.kits.n = 2;
          const rt = FLEET.find(f => f.home === 'husoy' && f.L < 15).rt[0], end = rt[rt.length - 1];
          const o = S.ops = plan2New({v:DRV3, home:'husoy', rig:'garn', jig:false, places:[{id:'g', k:'felt', x:end[0], y:end[1], n:30, soak:24}], dep:5, wx:{wind:16, hs:3.5}, land:{mode:'near', port:null, when:'trip'}});   // (Driftsplan 2 since Ø12 C 08.11.2026)
          const err = await new Promise(r => plan2Make(o, r)); o.on = true;
          // (nothing happens in the crew's lives ashore these days: a fever or a wedding, core/14-crewlife.js lifeDay, keeps the skipper at home and
          // the boat at the quay, and the draws are not the same from run to run: red now and then, #880, #597 and #255)
          const LD = lifeDay; lifeDay = () => {};
          const s0 = S.sales.length, days = []; for (let d = 0; d < 3; d++){ for (let i = 0; i < 1440; i++){ DYN.on = false; step(); if (i % 240 === 0) await new Promise(r => setTimeout(r, 0)); } days.push(S.sets.filter(s => !s.lost).map(s => Math.round((S.t - s.tSet) / 60))); }
          lifeDay = LD; const R = {err, days, off:S.crew.filter(c => c.off).length, sales:S.sales.slice(s0).map(x => x.kg), stop:o.stop};
          // you alone aboard: nets need two
          S.crew = []; S.me = S.cur; o.on = true; o.stop = null; o.hold = 0; o.run = null; const m0 = S.msgs.length, l0 = S.log.length, said = [];
          for (let i = 0; i < 1440; i++){ DYN.on = false; step(); const r = o.run; if (r && r.day) for (const x of r.day.skipped || []) said.push(x.no); if (r && r.wait) said.push(r.wait.no); }
          said.push(...S.msgs.slice(m0).map(m => m.no), ...S.log.slice(l0).map(e => e.no), o.stop && o.stop.no); R.oneHand = said.some(t => /to om bord/.test(t || '')); R.said = [...new Set(said.filter(Boolean))].slice(0, 6);
          S.ops = null; S.me = S.cur; return R; })()""")
        print('plan:', json.dumps(r))
        print(ok(len(r['sales']) >= 2 and all(k > 100 for k in r['sales']) and r['off'] == 0 and all(len(d) == 1 and d[0] <= 24 for d in r['days'])), 'standing plan: the net station is hauled and set again every day, and the catch is landed')
        print(ok(r['oneHand']), 'with one hand the skipper will not run a plan with nets')

        # 6b. the rig: one kind of fishing at a time, changed at the yard in port, free once the hauler is aboard, with the gear out of the sea
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; S.sets = []; S.hold = []; S.ops = null; S.me = S.cur; S.crew = [hand()]; b.type = 'skiff'; applyVessel(); b.gop = null;
          for (const k of ['linehaler', 'garnhaler', 'teinehaler']) S.equip[k] = false;
          b.status = 'port'; b.port = 'husoy'; b.pos = {...portById('husoy').p}; delete b.rig; R.def = rigOf();
          R.noHauler = (rigBlock('line') || [''])[0]; R.garnSkiff = (rigBlock('garn') || [''])[0]; R.juksa = rigBlock('juksa');
          S.equip.linehaler = true; R.toLine = rigSet('line'); R.line = rigOf();
          S.pgear = newPGear(); S.pgear.kits.n = 2; S.pgear.lines.hyse = {n:2, baited:2}; S.pgear.nets.push({id:'nr', mesh:156, n:5, cond:1}); S.pgear.pots.big = 5; S.pgear.bait = 5;
          R.choices = [...new Set(setChoices().map(c => c.kind))];
          atSea(GROUNDS[2].p); S.equip.teinehaler = true; R.atSea = rigBlock('garn'); R.potsSkiff = (rigBlock('teiner') || [''])[0]; R.netRule = (gearRules('garn', {nid:'nr'}, b.pos) || [''])[0];
          R.setLine = startSet('line', {lk:'hyse', n:1}, 0); hStep(300); b.status = 'idle';
          // fishing hours with a line rig: the jig still fishes. Up to ten hours, stopping at the first fish: a bite each minute is a
          // throw of the dice, and 50 minutes gave nothing on some seeds (16.12.2026: red with seed 1 after steg 260, with seed 3 before)
          S.hold = []; b.status = 'fishing'; b.fishUntil = S.t + 600; for (let i = 0; i < 600 && b.status === 'fishing' && holdTotal() === 0; i++) step(); R.jigKg = Math.round(holdTotal() * 10) / 10; endFishing('done');
          DOCK.render(); R.dockJig = DOCK.items().some(x => x.id === 'jigg' || x.id === 'jukse') ? 1 : 0;
          b.status = 'port'; b.port = 'husoy'; b.pos = {...portById('husoy').p}; R.inSea = (rigBlock('teiner') || [''])[0];
          // an old save with pots in the sea and no rig: rigged for pots
          S.sets[0].kind = 'teine'; delete b.rig; R.guess = rigOf(); S.sets = [];
          DOCK.open('rigg'); const dr = document.getElementById('drawerBody'); R.page = dr.querySelectorAll('[data-pa=rig]').length; R.pageOn = (dr.querySelector('.rig-r.on .rig-t') || {}).textContent || '';
          dr.querySelector('[data-pa=rig][data-r=line]').click(); R.byTap = rigOf(); DOCK.close();
          b.type = 'sjark'; applyVessel(); b.rig = 'juksa'; S.equip.linehaler = false; R.sjarkLine = (rigBlock('line') || [''])[0]; b.type = 'skiff'; applyVessel(); return R; })()""")
        print('rig:', json.dumps(r, ensure_ascii=False))
        # (OB1, valg 21 B and 23 A, 09.11.2026: the skiff draws nets by hand over the rail, and has no room for pots)
        print(ok(r['def'] == 'juksa' and r['juksa'] and 'haler' in r['noHauler'] and r['garnSkiff'] == '' and 'ikke plass til teiner' in r['potsSkiff']), 'a new boat is rigged for jigging; line needs a hauler; the skiff takes nets by hand, and no pots (no room)')
        print(ok(r['toLine'] is None and r['line'] == 'line' and r['choices'] == ['line'] and 'rigget for line' in r['netRule']), 'with the electric hauler the skiff rigs for line, and only line can be set')
        print(ok(r['atSea'] is None and r['setLine'] is None and r['jigKg'] > 0 and r['dockJig'] == 1), 'at sea the rig can be changed aboard when nothing is in the sea; fishing hours with a line rig still give a jig catch, and the Jig button stays')
        print(ok('Trekk alt' in r['inSea'] and r['guess'] == 'teiner'), 'gear in the sea blocks re-rigging; an old save takes the rig from the gear in the sea')
        print(ok(r['page'] == 2 and 'juksa' in r['pageOn'].lower() and r['byTap'] == 'line' and 'linehaler' in r['sjarkLine']), 'the Rig page in the drawer offers what the skiff can rig (line, and nets by hand; not pots) and re-rigs on a tap; a sjark needs the hydraulic line hauler')

        # 7. save and reload, and an old save with two vessels gets a gear locker on both
        r = await pg.evaluate("""(()=>{ const b = S.boat; b.status = 'port'; b.port = 'husoy'; b.pos = {...portById('husoy').p}; b.gop = null; S.sets = []; S.pgear = newPGear(); S.pgear.kits.n = 1; S.pgear.nets.push({id:'nz', mesh:200, n:5, cond:0.8});
          S.sets.push({id:'sz', vid:S.cur, kind:'teine', pot:'big', n:10, a:LG(30, 60), b:LG(30.2, 60), tSet:S.t, acc:{}, dead:0, lost:null, rep:false, warn:0, heavy:false, depth:20});
          const v2 = newVesselObj('snekke', 'husoy'); storeVessel(curVessel()); delete v2.pgear; save(); return {n:S.fleet.length}; })()""")
        await pg.reload(); await pg.wait_for_timeout(1800); await pg.evaluate(SEED); await pg.evaluate(PREP); await pg.evaluate(CRABP)
        r = await pg.evaluate("""(()=>({sets:S.sets.map(s => s.id), nets:S.pgear.nets.map(l => [l.id, l.n, l.cond]), v2:!!vget(S.fleet[1], 'pgear') && Array.isArray(vget(S.fleet[1], 'pgear').nets)}))()""")
        print('reload:', json.dumps(r))
        print(ok(r['sets'] == ['sz'] and r['nets'] == [['nz', 5, 0.8]] and r['v2']), 'gear in the sea and aboard survives a reload; an old save gets a gear locker on every vessel')

        # 8. the chart shows two buoys a set; 3D draws buoys and the work without page errors
        r = await pg.evaluate("""(()=>{ S.fleet = [S.fleet[0]]; bindVessel(S.fleet[0]); G3.show(false); view.cx = 30; view.cy = 60; view.z = 6; applyView(); renderDyn(); return {buoys:document.querySelectorAll('#gDyn .buoy').length}; })()""")
        await pg.evaluate("crabReady()")
        b3 = await pg.evaluate("""(()=>{ const b = S.boat; b.type = 'sjark'; applyVessel(); S.crew = [hand()]; S.equip.teinehaler = true; S.pgear.pots.big = 10; S.pgear.bait = 10; S.pgear.kits.n = 2;
          atSea(window.CRABSPOT || GROUNDS[3].p); b.heading = Math.PI / 2; b.rig = 'teiner'; const why = startSet('teine', {pot:'big', n:10}, 0); G3.show(true); return {why}; })()""")
        await pg.wait_for_timeout(5000)
        await pg.screenshot(path='gear3d.png')
        print('chart/3d:', json.dumps(r), json.dumps(b3))
        print(ok(r['buoys'] == 2 and b3['why'] is None), 'the chart draws two buoys for the set, and setting pots runs in 3D')

        # 9. calibration (start values): kg per unit and the jig day for comparison
        await pg.evaluate("crabReady()")
        r = await pg.evaluate("""(()=>{ S.stock = initStock(); const R = {}, Hf = HOUR(2028, 1, 10, 6), Hm = HOUR(2028, 2, 5, 6), Hc = HOUR(2028, 8, 10, 6);
          // the eight best haddock spots round Senja's six old grounds (out to twice their radius, where the fishermen's own grounds lie:
          // Ø14 F2, 08.11.2026, the grounds are no circles of extra fish any more): one spot alone swings from 50 to 110 kg a tub with
          // where the fish's patches lie
          const C = []; for (const g of GROUNDS) for (let k = 0; k < 120; k++){ const a = k * 2.4, r0 = g.r * 2 * (k % 11) / 10, q = {x:g.p.x + Math.cos(a) * r0, y:g.p.y + Math.sin(a) * r0}; if (isLand(q)) continue; C.push([density('hyse', q, Hf), q]); }
          C.sort((a, b) => b[0] - a[0]); let kg = 0, hy = 0;
          for (const [, q] of C.slice(0, 8)){ S.stock = initStock(); const L = dry('line', {lk:'hyse', hooks:2800, n:4}, q, Hf, 12); kg += kgOf(L); hy += L.acc.hyse.kg; }
          R.linePerTub = Math.round(kg / 32); R.lineHyse = Math.round(hy / kg * 100); S.stock = initStock();
          // the nets: the mean of the four best cod spots of 30-150 m within the old ground west of Gryllefjord (6.5 km), where a netter
          // would set by the echo sounder (until Ø14 F2 its middle, which the ground's circle of extra fish made the best spot)
          const CN = []; { const g = GROUNDS[2]; for (let k = 0; k < 120; k++){ const a = k * 2.4, r0 = g.r * (k % 11) / 10, q = {x:g.p.x + Math.cos(a) * r0, y:g.p.y + Math.sin(a) * r0}; if (isLand(q) || depthF(q) < 30 || depthF(q) > 150) continue; CN.push([density('torsk', q, Hm), q]); } }
          CN.sort((a, b) => b[0] - a[0]); let nk = 0; for (const [, q] of CN.slice(0, 4)){ S.stock = initStock(); nk += kgOf(dry('garn', {mesh:180, n:30}, q, Hm, 20)); } R.netPerNet = Math.round(nk / 4 / 30); S.stock = initStock();
          const P = dry('teine', {pot:'big', n:100}, window.CRABSPOT, Hc, 24); R.potPerPot = +(kgOf(P) / 100).toFixed(2);
          let jig = 0; for (let h = 0; h < 8; h++) for (const sp of SP) jig += 30 * density(sp, GROUNDS[2].p, Hm + h); R.jigOneHand8h = Math.round(jig);
          return R; })()""")
        print('calibration:', json.dumps(r))
        print(ok(120 <= r['linePerTub'] <= 230 and r['lineHyse'] >= 50), 'haddock line, 12 hours in February on the eight best haddock spots: 120–230 kg a tub (600 hooks), mostly haddock')   # (60–115 until 19.12.2026, issue #870: the line takes twice as much a hook)
        print(ok(55 <= r['netPerNet'] <= 95), 'cod nets of 180 mm, 20 hours in March west of Gryllefjord: 55–95 kg a net (ERS 2024-2026, 15-21 m: median 72 kg of cod a net in March, 05.11.2026)')
        print(ok(2.0 <= r['potPerPot'] <= 12), 'big king crab pots, 24 hours in September in West Finnmark: 2–12 kg a pot (an estimate)')
        # bait (04.10.2026): five kinds with their own species, a set line keeps the tubs' bait, and own saithe as bait counts on the quota
        bt = await pg.evaluate("""(()=>{ const R = {f:[baitF('reke', 'torsk'), baitF('krill', 'uer'), baitF('krill', 'torsk'), baitF('krabbe', 'lange'), baitF('sei', 'kveite'), baitF('makrell', 'sei')]};
          const pg = S.pgear; pg.lines.hyse = {n:3, baited:3, bt:{reke:2, krill:1}}; pg.baitPref = 'reke';
          const L = dry('line', {lk:'hyse', hooks:2100, n:3, baitW:{reke:3}}, GROUNDS[2].p, HOUR(2028, 1, 10, 6), 12), K = dry('line', {lk:'hyse', hooks:2100, n:3, baitW:{krill:3}}, GROUNDS[2].p, HOUR(2028, 1, 10, 6), 12);
          R.cod = [Math.round((L.acc.torsk || {kg:0}).kg), Math.round((K.acc.torsk || {kg:0}).kg)];
          const b = S.boat; b.status = 'port'; b.port = 'husoy'; b.land = null; const lic0 = S.lic, to0 = S.tripOwner, me0 = S.me; S.lic = null; S.tripOwner = true; S.me = S.cur; R.acc = access(); S.hold = [{sp:'sei', cls:1, kg:60, n:20, bled:true, iced:true, hr:0, fresh:95, gut:false, hook:true}]; const q0 = quotaState().sei;
          R.own = baitFromHold('sei', 50); R.ownBait = baitOf(pg).sei; R.quota = Math.round(quotaState().sei - q0); R.left = Math.round(holdTotal()); S.hold = []; S.lic = lic0; S.tripOwner = to0; S.me = me0; return R; })()""")
        print('bait:', json.dumps(bt))
        print(ok(bt['f'] == [1.4, 1.8, 0.6, 1, 1.6, 1.4] and bt['cod'][0] > bt['cod'][1] * 1.8 and bt['own'] == 50 and bt['ownBait'] >= 50 and bt['quota'] == 50 and bt['left'] == 10), 'bait: shrimp takes more cod than krill, and own saithe as bait leaves the hold and counts on the quota', bt)
        # the bait chosen when baiting, and taken off again (Jonas 20.10.2026, tilbakemelding #74): the tubs get the bait named and it is
        # remembered, a strip takes the old bait off in a third of the baiting time and baits again with the new one, the set choices go by bait
        st = await pg.evaluate("""(()=>{ const R = {}, b = S.boat, pg = S.pgear; b.status = 'port'; b.port = 'husoy'; b.pos = {...portById('husoy').p}; b.land = null; S.jobs = []; S.sets = []; pg.shore = []; S.crew = [hand()];
          const L = () => ({cond:1, max:1, bent:0, miss:0, sharp:0}); pg.lines.hyse = Object.assign(L(), {n:4, baited:2, bt:{makrell:2}}); pg.lines.bank = Object.assign(L(), {n:0, baited:0, bt:{}}); pg.bait = {makrell:10, sild:30}; pg.baitPref = 'makrell';
          const done = j => { S.jobs = S.jobs.filter(x => x !== j); finishJob(j); };
          R.egn = egnSelf('hyse', 2, 'sild'); const ej = S.jobs.find(j => j.kind === 'egn'); R.ejBait = ej && ej.bait; R.pref = pg.baitPref; R.sild = pg.bait.sild; done(ej); R.bt1 = {...pg.lines.hyse.bt};
          R.strip = stripSelf('hyse', 'makrell', 2, 'sild'); const sj = S.jobs.find(j => j.kind === 'strip'); R.stripH = sj && sj.h; R.egnH = egnHours('hyse', 2, egnHands().eff); R.during = {n:pg.lines.hyse.n, owned:ownedUnits('line')};
          done(sj); const ej2 = S.jobs.find(j => j.kind === 'egn'); R.chain = ej2 && ej2.bait; done(ej2); R.bt2 = {...pg.lines.hyse.bt}; R.bait2 = {...pg.bait};
          pg.lines.hyse.n++; R.short = (egnSelf('hyse', 1, 'reke') || [''])[0];
          b.rig = 'line'; R.ch = setChoices().filter(c => c.kind === 'line').map(c => c.spec.bait + ':' + c.n); R.chAll = setChoices(true).filter(c => c.off).map(c => c.lbl[0]);
          // a strip with nothing after keeps the tubs bare: the crew's own baiting leaves them
          R.strip2 = stripSelf('hyse', 'sild', 1); done(S.jobs.find(j => j.kind === 'strip')); R.free = egnFreeAuto(pg.lines.hyse); R.auto = egnSelf('hyse', 2); R.autoN = (S.jobs.find(j => j.kind === 'egn') || {}).n; R.bare = pg.lines.hyse.n - pg.lines.hyse.baited;
          // the halibut pilk only with the halibut gear (buyGate)
          const kg = b.kgear; b.kgear = false; R.kvGate = (buyGate('jig', 'kveite') || [''])[0]; R.markGate = buyGate('jig', 'mark'); b.kgear = true; R.kvOk = buyGate('jig', 'kveite'); b.kgear = kg;
          return R; })()""")
        print('bait choice:', json.dumps(st, ensure_ascii=False))
        print(ok(st['egn'] is None and st['ejBait'] == 'sild' and st['pref'] == 'sild' and st['sild'] == 20 and st['bt1'] == {'makrell': 2, 'sild': 2}), 'baiting with a chosen bait: the tubs get it, and it is remembered as the default')
        print(ok(st['strip'] is None and st['stripH'] and abs(st['stripH'] - st['egnH'] / 3) < 0.15 and st['during'] == {'n': 2, 'owned': 4} and st['chain'] == 'sild' and st['bt2'].get('sild') == 4 and not st['bt2'].get('makrell') and st['bait2']['makrell'] == 10),
              'stripping takes a third of the baiting time, the tubs are with the crew meanwhile, the old bait is thrown away, and they are baited again with the new bait')
        print(ok('reke' in st['short'] and st['ch'] == ['sild:4'] and st['chAll'] == ['1 stamp hyseline · ikke egnet']), 'baiting with a bait not aboard says how much there is; the set choices go by the bait on the tubs, the unbaited tub as a row of its own', st['short'], st['ch'], st['chAll'])
        print(ok(st['strip2'] is None and st['free'] == 1 and st['auto'] is None and st['autoN'] == 1 and st['bare'] == 1), 'a strip with nothing after keeps the tub bare: baiting with no bait named (as the crew does by itself) takes only the other unbaited tub', st['free'], st['autoN'], st['bare'])
        print(ok('kveiteutstyr' in st['kvGate'] and st['markGate'] is None and st['kvOk'] is None), 'a halibut pilk set is sold only with the halibut gear aboard (buyGate)', st['kvGate'])
        # net types (08.10.2026): the bottom net for cod, the floating net for saithe, the Greenland halibut net for halibut; bought, joined and set by type
        nt = await pg.evaluate("""(()=>{ const R = {}; S.equip.garnhaler = true; const pg = S.pgear; pg.nets = []; const b = S.boat; b.status = 'port'; b.port = 'finnsnes'; b.pos = {...portById('finnsnes').p}; S.cash = 1e6; b.type = 'sjark'; applyVessel();
          R.buy = [buyGear('net', 156, 5), buyGear('net', 'flyt:156', 5), buyGear('net', 'kveite:360', 5), buyGear('net', 'flyt:200', 1)].map(x => x == null ? 'ok' : 'no');
          R.types = pg.nets.map(l => (l.ty || 'bunn') + ':' + l.mesh); R.join = joinNets(pg.nets[0].id, pg.nets[1].id);
          const Hh = HOUR(2028, 1, 10, 6), P = GROUNDS[2].p, one = (ty, mesh) => dry('garn', {n:10, mesh, ty}, P, Hh, 20), kgs = s => { const o = {}; for (const sp in s.acc) o[sp] = s.acc[sp].kg; return o; };
          R.k = {bunn:kgs(one('bunn', 156)), flyt:kgs(one('flyt', 156)), kv:kgs(one('kveite', 360))}; R.lbl = netNo({mesh:360, ty:'kveite'}); return R; })()""")
        print('nets:', json.dumps(nt))
        fl, bu, kv = nt['k']['flyt'], nt['k']['bunn'], nt['k']['kv']
        print(ok(nt['buy'] == ['ok', 'ok', 'ok', 'no'] and nt['types'] == ['bunn:156', 'flyt:156', 'kveite:360'] and not nt['join'] and nt['lbl'] == 'blåkveitegarn 360 mm'), 'three kinds of net: bought by type, a floating net and a cod net are not joined, 200 mm floating is not sold')
        print(ok((fl.get('sei', 0) / max(1, fl.get('torsk', 1))) > (bu.get('sei', 0) / max(1, bu.get('torsk', 1))) * 2 and (fl.get('hyse', 0) < bu.get('hyse', 1)) and (kv.get('blakveite', 0) + kv.get('kveite', 0)) > (bu.get('blakveite', 0) + bu.get('kveite', 0))), 'the floating net takes much more saithe against cod than the bottom net, the halibut net more Greenland halibut and halibut')
        # 7. the catch comes aboard in slices as the string comes over the rail (tilbakemelding #30), not all at the end of a unit, and the
        #     haul slows as the bleeding tub fills
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; S.sets = []; S.hold = []; S.pgear = newPGear(); S.pgear.kits.n = 4; S.crew = [hand()]; S.me = S.cur; S.tripOwner = true;   // (the owner aboard: without, the boat has no access and most of the line's haddock goes back alive, #341)
          S.equip.garnhaler = true; S.equip.linehaler = true; S.t = Math.round(HOUR(2028, 2, 5, 6) * 60); S.settings.gut = true; S.settings.ice = true; b.ice = 500;
          S.pgear.nets.push({id:'n1', mesh:180, n:6, cond:1}); S.pgear.lines.hyse = {n:2, baited:2};
          const g0 = GROUNDS[2].p; atSea(g0); b.rig = 'garn'; startSet('garn', {nid:'n1'}, 0); hStep(300); b.status = 'idle'; b.pos = {x:g0.x + 1.5, y:g0.y}; if (isLand(b.pos)) b.pos = {x:g0.x - 1.5, y:g0.y};
          b.rig = 'line'; startSet('line', {lk:'hyse', n:2}, 0); hStep(300); b.status = 'idle';
          for (let k = 0; k < 18 * 60; k++) step();
          // (the line's catch is set to at least 120 kg before the haul: the check is on how it comes aboard, not on how much the ground gave
          // that day; with the 44 kg of 12.11.2026 only two of the first tub's six slices held a fish, and the check was red on every branch)
          const walk = (id, min) => { const s = S.sets.find(x => x.id === id), A = {n:0}; let tot = 0; for (const sp in s.acc) tot += s.acc[sp].kg;
            if (min && tot < min){ const f = min / Math.max(1, tot); if (tot > 0) for (const sp in s.acc){ s.acc[sp].kg *= f; s.acc[sp].n = Math.round(s.acc[sp].n * f); } else s.acc.hyse = {kg:min, n:Math.round(min / 1.2)}; }
            for (const sp in s.acc) A.n += s.acc[sp].kg; atSea(s.a); S.hold = []; startHaul(id); const g = b.gop, ups = []; let last = 0, k = 0;
            while (b.gop && k++ < 900){ step(); const t = holdTotal(); if (t > last + 0.01){ ups.push({done:g.done, sub:g.sub, d:+(t - last).toFixed(1)}); last = t; } }
            return {sl:g.sl, n:g.n, ups:ups.length, firstUnit:ups.filter(u => u.done === 0).length, big:Math.max(0, ...ups.map(u => u.d)), kg:Math.round(holdTotal()), had:Math.round(A.n), left:Math.round(Object.values(s.acc).reduce((a, x) => a + Math.max(0, x.kg), 0))}; };
          R.net = walk(S.sets.find(s => s.kind === 'garn').id); R.line = walk(S.sets.find(s => s.kind === 'line').id, 120);
          // the tub: 400 kg round (past the tub) with two aboard stops the fishing, unless it is switched on to gut on the way in
          const round = () => { S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:400, n:100, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}]; b.status = 'fishing'; b.gop = null; b.deckStop = false; b.fishUntil = S.t + 300; b.deckEnd = null; };
          // the bleeding tub: up to half full the haul goes at full pace, then slower, to a fifth of it at a full tub (tilbakemelding #30)
          const fillTo = kg => { S.hold = kg ? [{sp:'torsk', cls:SPECIES.torsk.ref, kg, n:Math.round(kg / 3), bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}] : []; return haulSlow({op:'haul'}); };
          // who stands at the hauler: two on a net (one pulls, one picks the fish out and bleeds when nobody else does), one on a line; the
          // fish coming over the rail are bled by one who does nothing else before anyone guts (Jonas 23.10.2026, folk-om-bord.md «det som
          // alltid gjøres først»; before, from #75 20.10.2026, the next hand gutted), so the third hand on a line guts
          const who = (kind, crew) => { S.crew = []; for (let i = 0; i < crew; i++) S.crew.push(hand()); S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:100, n:30, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}]; b.status = 'fishing'; b.deckStop = false;
            b.gop = {op:'haul', kind, n:2, done:0, prog:0, sub:0, sl:1}; const A = workAssign(), st = A.map(p => p.st).sort().join(), bl = A.filter(p => p.bl).length, ms = gopUnitMin(b.gop, S.t / 60, 0); b.gop = null; return {st, bl, ms}; };
          R.who = {net2:who('garn', 1), net3:who('garn', 2), line2:who('line', 1), line3:who('line', 2)}; S.crew = [hand()];
          R.cap = tubCap(); R.slow = [0, 0.25, 0.5, 0.75, 1].map(f => +fillTo(R.cap * f).toFixed(2)); R.slowSet = haulSlow({op:'set'}); S.hold = [];
          return R; })()""")
        print('slices:', json.dumps(r, ensure_ascii=False))
        print(ok(r['line']['sl'] == 6 and r['line']['firstUnit'] >= 4 and r['line']['ups'] > r['line']['n'] * 2), 'a haddock-line tub of 600 hooks comes aboard in six slices, several of them in the first tub')
        print(ok(r['net']['sl'] == 3 and r['net']['ups'] > r['net']['n'] and r['net']['kg'] > 30), 'a net comes aboard in thirds')
        print(ok(r['line']['left'] <= 1 and r['net']['left'] <= 1), 'everything the strings held has been landed or released when they are up')
        print(ok(r['who']['net2']['st'] == 'haling,haling' and r['who']['net2']['bl'] == 1 and r['who']['net3']['st'] == 'blogg,haling,haling' and r['who']['net3']['bl'] == 1 and r['who']['line2']['st'] == 'blogg,haling' and r['who']['line2']['bl'] == 0 and r['who']['line3']['bl'] == 0 and r['who']['line3']['st'] == 'blogg,haling,sloy'), 'a net takes two at the hauler, one pulling and one picking (who bleeds when nobody else does), and the next hand bleeds; a line takes one at the hauler, the next bleeds, and a third guts (Jonas 20.10.2026 #75, and 23.10.2026: the fish over the rail are bled first)', r['who'])
        print(ok(r['slow'][0] == 1 and r['slow'][1] == 1 and r['slow'][2] == 1 and 0.55 < r['slow'][3] < 0.65 and r['slow'][4] == 0.2 and r['slowSet'] == 1), 'the haul goes at full pace up to half a tub, then slower, to a fifth at a full tub; setting is not slowed', r['slow'])

        # OPP2 of docs/planer/oppgraderinger.md (07.11.2026): the minutes a unit takes in the game per tier, with one hand aboard as above.
        # The hauler's tier takes 10 and 20 % off a tub, a net and a pot hauled; the line setter 20 and 35 % off a tub set, the net chute
        # 25 % off a net set; the gaff's 8 % adds to the hauler's 20 % (28 %, not 1 - 0.8 x 0.92); setting is not touched by the hauler
        r = await pg.evaluate("""(()=>{ const b = S.boat, R = {}, c = hand();   // (one and the same hand in every measure: a new one has other skills)
          const tm = (kind, op, eq) => { S.equip = Object.assign({}, S.equip, {linehaler:true, garnhaler:true, teinehaler:true, linehalerLv:1, garnhalerLv:1, teinehalerLv:1, linesetter:false, linesetterLv:1, garnrenne:false, hott:1}, eq); S.crew = [c]; S.hold = []; b.status = 'fishing'; b.deckStop = false;
            b.gop = {op, kind, n:2, done:0, prog:0, sub:0, sl:1, hooksPer:kind === 'line' ? 600 : 0}; const ms = gopUnitMin(b.gop, S.t / 60, 0); b.gop = null; return +ms.toFixed(7); };
          // (the pots on the used speed sjark: the havsjark has no room for pots since OB16, valg 25 A, so the pot hauler's tiers do not fit her)
          for (const [kind, h] of [['line', 'linehalerLv'], ['garn', 'garnhalerLv'], ['teine', 'teinehalerLv']]){ const t0 = b.type; if (kind === 'teine'){ b.type = 'hurtigsjark'; applyVessel(); }
            R[kind] = [1, 2, 3].map(lv => tm(kind, 'haul', {[h]:lv})); if (b.type !== t0){ b.type = t0; applyVessel(); } }
          R.lineHott = tm('line', 'haul', {linehalerLv:3, hott:3}); R.lset = [tm('line', 'set', {}), tm('line', 'set', {linesetter:true}), tm('line', 'set', {linesetter:true, linesetterLv:2}), tm('line', 'set', {linehalerLv:3})];
          R.gset = [tm('garn', 'set', {}), tm('garn', 'set', {garnrenne:true})]; for (const k of ['linesetter', 'garnrenne', 'linehalerLv', 'garnhalerLv', 'teinehalerLv', 'linesetterLv']) delete S.equip[k]; S.equip.hott = 1; S.crew = [hand()];
          return R; })()""")
        print('minutter per enhet per trinn (OPP2):', json.dumps(r))
        q = lambda a, b0: abs(a / b0 - 1) if b0 else 9   # (three decimals gave up to 1.1e-3 of rounding on the short ones: red by the hand's skill)
        print(ok(all(q(r[k][1], r[k][0] * 0.9) < 1e-5 and q(r[k][2], r[k][0] * 0.8) < 1e-5 for k in ('line', 'garn', 'teine'))), 'the hauler at tiers 2 and 3 takes 10 and 20 % off a tub, a net and a pot hauled', {k: r[k] for k in ('line', 'garn', 'teine')})
        print(ok(q(r['lineHott'], r['line'][0] * 0.72) < 1e-5), 'line hauler 3 and gaff 3: 28 % off a tub (the shares add up)', r['lineHott'])
        print(ok(q(r['lset'][1], r['lset'][0] * 0.8) < 1e-5 and q(r['lset'][2], r['lset'][0] * 0.65) < 1e-5 and r['lset'][3] == r['lset'][0]), 'the line setter takes 20 and 35 % off a tub set; the hauler\'s tier nothing', r['lset'])
        print(ok(q(r['gset'][1], r['gset'][0] * 0.75) < 1e-5), 'the net chute takes 25 % off a net set', r['gset'])

        print('errors:', errs[:5]); await br.close()
asyncio.run(main())
