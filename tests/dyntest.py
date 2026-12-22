"""The manoeuvring model (core/16b-dyn.js, Fysikk 1, Jonas 18.10.2026): every vessel's calibration against what boats do (time to
speed, the turning circle at full rudder between 1.2 and 2.5 lengths, the tactical diameter and advance against IMO's 5 and 4.5
lengths, the way she needs to stop), then the autopilot live on a short route at sea west of Senja (she keeps the line, turns the
corner on her own radius, passes the waypoints, stands exactly on the end, and the minute step does not move her a second time), and
the helm by hand on the same model. KYST_LITE=1 python3 tests/dyntest.py. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json, math
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''))


def seg_dist(P, x, y):
    best = 1e18
    for i in range(1, len(P)):
        ax, ay = P[i - 1]; cx, cy = P[i]; vx, vy = cx - ax, cy - ay; l2 = vx * vx + vy * vy or 1
        u = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / l2)); best = min(best, math.hypot(x - ax - u * vx, y - ay - u * vy))
    return best


ST = "(() => { const b = S.boat, d = b.dyn || {}; return {cm:DYN.env ? DYN.env.cm : 0, pt:performance.now(), st:b.status, x:b.pos.x * 1000, y:b.pos.y * 1000, hd:b.heading, v:b.v, t:S.t, idx:S.plan ? S.plan.idx : null, u:d.u, sv:d.v, r:d.r, dl:d.dl, live:dynLive(), rate:simRate()}; })()"


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + '#notut')
        await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=90000)
        # 1. the calibration of every vessel
        cal = await pg.evaluate("""() => Object.keys(VESSELS).map(k => { const c = dynCal(k), V = c.V, L = V.len, t = c.turn, kn = 1 / KN_MS;
          return {k, L, t90:+c.acc.t90.toFixed(0), ueq:+(c.acc.ueq * kn).toFixed(1), vmax:V.vmax, RL:+(t.R / L).toFixed(2), advL:+(t.adv / L).toFixed(1), tdL:+(t.td / L).toFixed(1),
            T:+t.T.toFixed(1), K:+t.K.toFixed(3), stopL:+(dynStopDist(c, V.vcruise * KN_MS) / L).toFixed(1), Kp:+c.Kp.toFixed(2), Kd:+c.Kd0.toFixed(1), rs:+c.P.rs.toFixed(2)}; })""")
        print('  båt            L     t90  ueq/vmax   R/L  adv/L  td/L    T      K  stopp/L   Kp    Kd   ror')
        for c in cal:
            print(f"  {c['k']:12s} {c['L']:5.1f} {c['t90']:5d}s {c['ueq']:5.1f}/{c['vmax']:<5.1f} {c['RL']:5.2f} {c['advL']:6.1f} {c['tdL']:5.1f} {c['T']:5.1f} {c['K']:6.3f} {c['stopL']:7.1f} {c['Kp']:5.2f} {c['Kd']:5.1f} {c['rs']:5.2f}")
        bad = [c['k'] for c in cal if not (1.0 <= c['RL'] <= 2.7)]
        check(not bad, 'every vessel turns at full rudder on a radius between 1.0 and 2.7 lengths', bad)
        bad = [c['k'] for c in cal if c['tdL'] > 7.5 or c['advL'] > 7]
        check(not bad, 'the tactical diameter is under 7.5 lengths and the advance under 7 (IMO asks 5 and 4.5 of ships over 100 m; the planing boats and the big ones run wide into the turn)', bad)
        bad = [c['k'] for c in cal if c['ueq'] < 0.95 * c['vmax'] or c['ueq'] > 1.05 * c['vmax']]
        check(not bad, 'full throttle settles at the vessel\'s top speed', bad)
        bad = [c['k'] for c in cal if c['t90'] > (120 if c['L'] < 15 else 360)]
        check(not bad, 'she is up to 90 % of top speed within two minutes (six for the big ones)', bad)
        # (12 lengths for the coastal fleet; 15 for the ocean vessels from 30 m, IMO's track reach for a crash stop, MSC.137(76) 5.3.1:
        # with the wave hump, Ø9 F5, a big hull loses its wave resistance as she slows and carries her way longer, as ships do)
        bad = [c['k'] for c in cal if c['stopL'] > (12 if c['L'] < 30 else 15)]
        check(not bad, 'she stops gently from cruising speed within 12 lengths (15 from 30 m)', bad)
        # 2. live: a route with a right-angle corner on open water west of Senja, the old wooden boat
        r = await pg.evaluate("""async () => { S.tut = 0; const b = S.boat, c0 = P(69.30, 16.70); await mapNeed(c0, 9);
          const open = c => { for (let r = 0.3; r <= 1.6; r += 0.3) for (let k = 0; k < 12; k++){ const a = k / 12 * 2 * Math.PI; if (isLand({x:c.x + Math.sin(a) * r, y:c.y - Math.cos(a) * r})) return false; } return !isLand(c); };
          let c = null; for (let r = 0; r <= 8 && !c; r += 0.5) for (let k = 0; k < 16 && !c; k++){ const a = k / 16 * 2 * Math.PI, q = {x:c0.x + Math.sin(a) * r, y:c0.y - Math.cos(a) * r}; if (open(q)) c = q; }
          if (!c) return null;
          b.status = 'idle'; b.port = null; b.pos = {x:c.x, y:c.y}; b.heading = 0; b.v = 0; b.dyn = null; S.plan = null; S.helm = null; S.draft = [];
          S.t = Math.round((Date.UTC(2027, 6, 15, 12) - EPOCH) / 6e4); WX_FORCE = {w:4, d:80};
          const A = {x:c.x, y:c.y - 0.5}, B = {x:c.x + 0.5, y:c.y - 0.5}, C = {x:c.x + 0.5, y:c.y - 0.9};
          S.draft = [A, B, C].map(q => ({x:q.x, y:q.y, port:null, fish:0})); S.draftSpeed = 6;
          doAct({dataset:{act:'start'}, disabled:false}); const g = document.getElementById('ruGo'); if (g) g.click();
          return {st:b.status, type:b.type, line:[[c.x * 1000, c.y * 1000], [A.x * 1000, A.y * 1000], [B.x * 1000, B.y * 1000], [C.x * 1000, C.y * 1000]], cap:speedCap(hsAt(b.pos, S.t / 60))}; }""")
        if not r or r['st'] != 'sailing':
            check(False, 'a route from open water west of Senja is under way', r)
        else:
            P = r['line']; out = []; t0 = None
            for _ in range(900):
                await pg.wait_for_timeout(250)
                s = await pg.evaluate(ST); out.append(s)
                if s['st'] != 'sailing': break
            fin = out[-1]; end = P[-1]
            lives = [s for s in out if s['live']]
            vmax = max(s['v'] for s in out); cap = min(6, r['cap'])
            check(fin['st'] == 'idle' and math.hypot(fin['x'] - end[0], fin['y'] - end[1]) < 0.5, 'she sails the route and stands exactly on the last waypoint', {'st': fin['st'], 'd': round(math.hypot(fin['x'] - end[0], fin['y'] - end[1]), 2), 'samples': len(out), 'gmin': fin['t'] - out[0]['t']})
            check(len(lives) > len(out) * 0.8 and out[0]['rate'] == 6, 'the model has her all the way, on the shared clock', {'live': len(lives), 'n': len(out), 'rate': out[0]['rate']})
            check(vmax > 0.8 * cap and vmax <= cap * 1.05 + 0.2, 'she comes up to the route\'s speed (the sea\'s cap) and not over it', {'vmax': round(vmax, 2), 'cap': round(cap, 2)})
            # the line: off it by at most a few lengths in the corners, under 2 m on the straights
            cornerR = cal[[c['k'] for c in cal].index(r['type'])]['RL'] * cal[[c['k'] for c in cal].index(r['type'])]['L']
            offs = [seg_dist(P, s['x'], s['y']) for s in out]
            far = [o for s, o in zip(out, offs) if all(math.hypot(s['x'] - q[0], s['y'] - q[1]) > 3 * cornerR for q in P[1:3])]
            # (Ø9 F8b: in a stream she steers by her course over the ground, and at the corner's low speed the stream turns that course
            # before her bow has come round, so she runs a little wider out of it (measured 11.3 m against 8.7 and 4.7 against 1.6 in
            # 0.16 m/s, 11.11.2026; why is not found, the backlog «F8b»): 15 m a m/s of stream more in the corners and 20 on the
            # straights just past them; the coastal current here is 0.16 m/s. In still water the limits are the ones they were)
            cm = max((s.get('cm') or 0) for s in out)
            check(max(offs) < 0.6 * cornerR + 2 + 15 * cm and (not far or max(far) < 2.5 + 20 * cm), 'she keeps to the line: within 0.6 radius + 2 m in the corners, 2.5 m on the straights (and a little more in a stream: %.2f m/s here)' % cm, {'off': round(max(offs), 2), 'straight': round(max(far), 2) if far else None, 'R': round(cornerR, 1)})
            ds = [math.hypot(s['x'] - end[0], s['y'] - end[1]) for s in out]; near = [d for d in ds if d < 60]
            rise = max([near[i] - near[i - 1] for i in range(1, len(near))] or [0])
            check(rise < 0.3, 'she never runs past the end and comes back', {'rise': round(rise, 2)})
            drop = max([(out[i - 1]['v'] - out[i]['v']) / max(0.25, (out[i]['pt'] - out[i - 1]['pt']) / 1000) for i in range(1, len(out))] or [0])
            check(drop < 1.5, 'she slacks off gradually into the corner and the stop (at most 1.5 knots a real second, 0.13 m/s2 in game time)', {'worst kn/s': round(drop, 2)})
            # the minute step books but does not move her: the way she went matches her speed over the time
            dist = sum(math.hypot(out[i]['x'] - out[i - 1]['x'], out[i]['y'] - out[i - 1]['y']) for i in range(1, len(out)))
            gmin = fin['t'] - out[0]['t']; vmean = sum(s['v'] for s in out) / len(out) * 1852 / 60
            check(gmin > 0 and 0.75 < dist / max(1, vmean * gmin) < 1.25, 'the distance she went matches her speed over the game minutes (no second move by the minute step)', {'m': round(dist), 'expected': round(vmean * gmin), 'gmin': gmin})
            logl = await pg.evaluate("S.log.slice(-8).map(l => l.no || l.text || JSON.stringify(l)).join(' | ')")
            check('WP1 passert' in logl and 'WP2 passert' in logl, 'the waypoints are passed and logged', logl[-160:])
            nan = [s for s in out if any(isinstance(s[k], float) and math.isnan(s[k]) for k in ('x', 'y', 'hd', 'v'))]
            check(not nan, 'no NaN in the state', len(nan))
        # 2b. a planing hull on the same route at harbour speed, 6 knots (19.10.2026: with the cruising gains and slowing to 2 knots into
        # the corner the new 11 m sjark ran 70 m past it; now the gains go with the speed and she keeps a third of cruising speed in it)
        if r:
            q = await pg.evaluate("""async (c0) => { const b = S.boat, c = {x:c0[0] / 1000, y:c0[1] / 1000}; b.type = 'sjarkny'; applyVessel(); b.status = 'idle'; b.v = 0; b.dyn = null; S.plan = null; S.helm = null; b.pos = {x:c.x, y:c.y}; b.heading = 0;
              const A = {x:c.x, y:c.y - 0.5}, B = {x:c.x + 0.5, y:c.y - 0.5}, C = {x:c.x + 0.5, y:c.y - 0.9}; if ([A, B, C].some(isLand)) return null;
              S.draft = [A, B, C].map(q => ({x:q.x, y:q.y, port:null, fish:0})); S.draftSpeed = 6; doAct({dataset:{act:'start'}, disabled:false}); const g = document.getElementById('ruGo'); if (g) g.click();
              return {st:b.status, line:[[c.x * 1000, c.y * 1000], [A.x * 1000, A.y * 1000], [B.x * 1000, B.y * 1000], [C.x * 1000, C.y * 1000]]}; }""", r['line'][0])
            if q and q['st'] == 'sailing':
                P2 = q['line']; out2 = []
                for _ in range(900):
                    await pg.wait_for_timeout(250); s = await pg.evaluate(ST); out2.append(s)
                    if s['st'] != 'sailing': break
                R2 = cal[[c['k'] for c in cal].index('sjarkny')]['RL'] * cal[[c['k'] for c in cal].index('sjarkny')]['L']
                offs2 = [seg_dist(P2, s['x'], s['y']) for s in out2]
                check(out2[-1]['st'] == 'idle' and max(offs2) < R2 + 4, 'the new 11 m sjark (planing) at 6 knots keeps to the line within a radius and 4 m through the corners, and stands on the end', {'off': round(max(offs2), 1), 'R': round(R2, 1), 'st': out2[-1]['st'], 'end': round(math.hypot(out2[-1]['x'] - P2[-1][0], out2[-1]['y'] - P2[-1][1]), 2)})
            else:
                check(False, 'a route for the planing hull is under way', q)
            await pg.evaluate("(() => { const b = S.boat; b.type = 'trebat'; applyVessel(); b.status = 'idle'; S.plan = null; b.dyn = null; })()")
        # 2c. ground under her own way at speed on a leg the route called safe (a corner cut on her radius, a drift off the line): she
        # is held back and Autonav finds a way round, never aground (tilbakemelding #96, 26.10.2026: before, the model's last check ran
        # her aground in that case). The ground is put under the model's own step once, in open water, so the way round is there.
        if r:
            q = await pg.evaluate("""async (c0) => { const b = S.boat, c = {x:c0[0] / 1000, y:c0[1] / 1000}; b.status = 'idle'; b.v = 0; b.dyn = null; S.plan = null; S.helm = null; b.pos = {x:c.x, y:c.y}; b.heading = 0;
              const A = {x:c.x, y:c.y - 0.5}, B = {x:c.x + 0.5, y:c.y - 0.5}; S.draft = [A, B].map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true})); S.draftSpeed = 6;
              doAct({dataset:{act:'start'}, disabled:false}); const g = document.getElementById('ruGo'); if (g) g.click();
              const n0 = (S.incidents || []).length; window.__gc0 = groundCheck; window.__hit = 1;
              groundCheck = function(a, z){ const v = S.boat; if (window.__hit > 0 && v.status === 'sailing' && v.dyn && Math.abs(v.dyn.u) > 1.5 && a.x === v.pos.x && a.y === v.pos.y && dist(a, z) > 0){ window.__hit--; return {x:z.x, y:z.y}; } return window.__gc0(a, z); };
              for (let i = 0; i < 1200 && S.boat.status === 'sailing'; i++) await new Promise(res => setTimeout(res, 250));
              groundCheck = window.__gc0; const lg = S.log.slice(-12).map(l => l.no || '').join(' | ');
              return {st:b.status, hit:window.__hit === 0, aground:(S.incidents || []).slice(n0).some(e => e.k === 'aground'), round:/Grunt vann forut/.test(lg), on:/fant en vei rundt/.test(lg), end:+(dist(b.pos, B) * 1000).toFixed(1)}; }""", r['line'][0])
            check(q['hit'] and q['st'] == 'idle' and not q['aground'] and q['round'] and q['on'] and q['end'] < 1, '2c. ground under her own way at speed on a safe Autonav leg: held back, a way round is found, she goes on to the end, never aground', q)
            await pg.evaluate("(() => { const b = S.boat; b.status = 'idle'; S.plan = null; b.dyn = null; })()")
        # 3. by hand on the same model: full ahead gathers way, the rudder turns her, neutral loses it
        h = await pg.evaluate("""() => { S.settings.manual = true; const b = S.boat; b.status = 'idle'; S.plan = null; helmTake(); S.helm.thr = 1; S.helm.rud = 0; return {on:helmOn(), v:S.helm.v}; }""")
        await pg.wait_for_timeout(8000)
        s1 = await pg.evaluate(ST)
        # (the turn summed in small steps, as in helmtest: with the hand's own rudder she turns more than half a circle in the three seconds,
        # and the difference of the two headings alone read 230 degrees to starboard as 130 to port, 22.12.2026)
        await pg.evaluate("S.helm.rud = 1")
        turn = await pg.evaluate("""async () => { let h = S.boat.heading, sum = 0; const t0 = performance.now();
          while (performance.now() - t0 < 3000){ await new Promise(r => setTimeout(r, 50)); const h2 = S.boat.heading; sum += Math.atan2(Math.sin(h2 - h), Math.cos(h2 - h)); h = h2; }
          return sum * 180 / Math.PI; }"""); s2 = await pg.evaluate(ST)
        await pg.evaluate("S.helm.rud = 0; S.helm.thr = 0"); await pg.wait_for_timeout(5000); s3 = await pg.evaluate(ST)
        check(h['on'] and s1['v'] > 2 and s1['live'], 'by hand: full ahead gathers way on the model', {'kn': round(s1['v'], 1), 'live': s1['live']})
        check(turn > 15 and abs(s2['sv']) > 0.02, 'the rudder hard over turns her to starboard with a drift angle', {'deg': round(turn, 1), 'sway': round(s2['sv'], 2), 'r': round(s2['r'], 3)})
        check(s3['v'] < s1['v'] - 0.8, 'neutral: she loses way', {'kn': [round(s1['v'], 1), round(s3['v'], 1)]})
        # 4. the wind and the sea (Fysikk 2): the model's own functions on open water W of Senja, a strong wind from the west
        e = await pg.evaluate("""() => { const c0 = P(69.30, 16.70), H = S.t / 60; WX_FORCE = {w:14, d:270}; SEAP_MEMO = {k:'', v:null};
          const out = {}, kn = 1 / KN_MS, g = gridGamma(c0) * Math.PI / 180, from = (270 - gridGamma(c0)) * Math.PI / 180;
          const at = (type, f) => { const cal = dynCal(type), b = {pos:{x:c0.x, y:c0.y}, type}; return f(cal, b); };
          // the speed she can hold, into the sea, across it and before it (the sea from the west: heading west is into it)
          out.cap = at('sjark', (cal, b) => [0, 90, 180].map(rel => { const d = dynZero(); d.psi = from + rel * Math.PI / 180; const E = dynEnv(b, d, cal, H, 1); return +(E.cap * kn).toFixed(2); }));
          out.capK = +(speedCap(hsAt(c0, H)) ).toFixed(2);
          // drifting with nothing on, lying across the wind: how fast, which way, and does she stay across
          const drift = type => at(type, (cal, b) => { const d = dynZero(); d.psi = from + Math.PI / 2; let E = null;
            for (let t = 0; t < 240; t += DYN_H){ if (!E || Math.abs(t % 1) < 1e-6) E = dynEnv(b, d, cal, H, 1); dynInt(cal.P, d, 0, 0, DYN_H, E.capF, E); dynMove(d, DYN_H); }
            const sp = Math.hypot(d.X, d.Y) / 240, to = Math.atan2(d.X, -d.Y); return {pct:+(100 * sp / 14).toFixed(1), off:+(Math.abs(dynAng(to, from + Math.PI)) * 180 / Math.PI).toFixed(0), hd:+(Math.abs(Math.sin(dynAng(from, d.psi)))).toFixed(2)}; });
          out.drift = {trebat:drift('trebat'), sjark:drift('sjark'), bunntral:drift('bunntral')};
          // the screw's walk: half astern from rest, calm, no rudder
          WX_FORCE = {w:0.3, d:270}; SEAP_MEMO = {k:'', v:null};
          out.walk = at('sjark', (cal, b) => { const d = dynZero(); let E = null; for (let t = 0; t < 20; t += DYN_H){ if (!E || Math.abs(t % 1) < 1e-6) E = dynEnv(b, d, cal, H, 1); dynInt(cal.P, d, -0.5, 0, DYN_H, E.capF, E); dynMove(d, DYN_H); } return +(d.psi * 180 / Math.PI).toFixed(1); });
          // the propeller out of the water: the old wooden boat into a gale's sea, the big trawler in the same
          WX_FORCE = {w:20, d:270}; SEAP_MEMO = {k:'', v:null};
          out.prop = ['trebat', 'bunntral'].map(type => at(type, (cal, b) => { const d = dynZero(); d.psi = from; d.u = 2; const E = dynEnv(b, d, cal, H, 1); return {type, out:+(100 * E.Pem).toFixed(1), kT:+E.kT.toFixed(2), hs:+E.hs.toFixed(1)}; }));
          WX_FORCE = null; SEAP_MEMO = {k:'', v:null}; return out; }""")
        cp = e['cap']
        check(cp[0] < cp[1] < cp[2] and abs(cp[0] - e['capK']) < 0.15, 'the sea slows her most into it and least before it (Kwon\'s direction factors); into it the cap is the old one', {'kn into/across/before': cp, 'speedCap': e['capK']})
        dr = e['drift']
        check(all(1.5 <= v['pct'] <= 7 and v['off'] < 25 and v['hd'] > 0.6 for v in dr.values()), 'with no way on she drifts downwind at 1.5-7 % of the wind (a 15 m fishing vessel drifted at 4.0 % in the US Coast Guard\'s field test) and lies across it, within 40 degrees', dr)
        check(e['walk'] > 2, 'half astern the screw walks the stern to port: the bow goes to starboard', {'deg in 20 s': e['walk']})
        pr = {q['type']: q for q in e['prop']}
        check(pr['trebat']['out'] > 3 and pr['trebat']['kT'] < 0.99 and pr['bunntral']['out'] < 0.5, 'in a gale\'s sea the small boat\'s propeller comes out of the water now and then (less thrust); the trawler\'s does not', e['prop'])
        # 5. lying still she drifts (lieDrift): across the wind, at a few per cent of it, jigging run back up over the ground, and held
        # off the land by the engine; then the hull against the quay of Senjahopen by hand (dynContact)
        e = await pg.evaluate("""async () => { const b = S.boat, c0 = P(69.30, 16.70); S.tut = 0; await mapNeed(c0, 9); b.type = 'sjark'; applyVessel(); b.port = null; b.anch = null; S.plan = null; S.helm = null; b.dyn = null;
          const open = c => { for (let r = 0.3; r <= 1.6; r += 0.3) for (let k = 0; k < 12; k++){ const a = k / 12 * 2 * Math.PI; if (isLand({x:c.x + Math.sin(a) * r, y:c.y - Math.cos(a) * r})) return false; } return !isLand(c); };
          let c = null; for (let r = 0; r <= 8 && !c; r += 0.5) for (let k = 0; k < 16 && !c; k++){ const a = k / 16 * 2 * Math.PI, q = {x:c0.x + Math.sin(a) * r, y:c0.y - Math.cos(a) * r}; if (open(q)) c = q; }
          WX_FORCE = {w:12, d:270}; const g = gridGamma(c), out = {};
          b.status = 'idle'; b.pos = {x:c.x, y:c.y}; b.heading = (270 - g) * Math.PI / 180 + 0.6; b.drv = null; b.driftHome = null;   // (her bow 35 degrees off the wind)
          for (let i = 0; i < 20; i++) step();
          const dm = dist(c, b.pos), to = Math.atan2(b.pos.x - c.x, -(b.pos.y - c.y)), down = (90 - g) * Math.PI / 180;
          out.lie = {kn:+(dm * 1000 / 1200 / KN_MS).toFixed(2), pct:+(100 * dm * 1000 / 1200 / 12).toFixed(1), off:+(Math.abs(dynAng(to, down)) * 180 / Math.PI).toFixed(0), across:+Math.abs(Math.sin(dynAng(b.heading, (270 - g) * Math.PI / 180))).toFixed(2)};
          // jigging with a hand aboard: never more than the 400 m and a minute's drift off the ground she started on (a hand at the
          // helm runs her back up); alone at the rail nobody is at the helm, and she drifts on (Jonas 15.11.2026, tests/unit/roret.test.mjs)
          const crew0 = S.crew; S.crew = [Object.assign(genCrew(), {bi:false, off:false, sleepW:false, fatigue:10, morale:62, traits:[]})];
          b.status = 'fishing'; b.fishUntil = S.t + 600; b.driftHome = null; const home = {...b.pos}; let far = 0, ups = 0;
          for (let i = 0; i < 60; i++){ step(); far = Math.max(far, dist(home, b.pos)); if (b.drv && b.drv.up) ups++; }
          out.jig = {far:Math.round(far * 1000), ups, said:S.log.slice(-12).some(l => /Kjører opp igjen/.test(l.no || ''))};
          // alone at the rail jigging by hand yourself («Jukse selv»): nobody at the helm, she drifts on (15.11)
          S.crew = []; b.driftHome = null; window.jigActive = true; const home2 = {...b.pos}; let far2 = 0, ups2 = 0;
          for (let i = 0; i < 60; i++){ step(); far2 = Math.max(far2, dist(home2, b.pos)); if (b.drv && b.drv.up) ups2++; }
          out.jigAlone = {far:Math.round(far2 * 1000), ups:ups2, said:S.log.slice(-12).some(l => /Ingen står ved roret/.test(l.no || ''))}; window.jigActive = false;
          // alone, not jigging by hand (the plan, the reels): you reel in and run her back up yourself (Jonas 17.11.2026, «Begge»)
          // (from the open spot again, with diesel: the drift above took her to the land)
          b.pos = {x:c.x, y:c.y}; b.fuel = BOAT.fuelCap; b.status = 'fishing'; b.fishUntil = S.t + 600; b.driftHome = null; b.drv = null; const home3 = {...b.pos}; let far3 = 0, ups3 = 0;
          for (let i = 0; i < 60; i++){ step(); far3 = Math.max(far3, dist(home3, b.pos)); if (b.drv && b.drv.up) ups3++; }
          out.jigSolo = {far:Math.round(far3 * 1000), ups:ups3, st:b.status, me:meAboard(), said:S.log.slice(-12).some(l => /Sveiver inn juksa/.test(l.no || '')), log:S.log.slice(-4).map(l => l.no)}; S.crew = crew0;
          // toward land: from the open spot east until the land is 0.2 km off, the wind blowing her onto it
          b.status = 'idle'; b.fishUntil = null; let q = {x:c.x, y:c.y}; for (let i = 0; i < 200 && coastDist(q) > 0.2; i++) q = {x:q.x + 0.05, y:q.y};
          b.pos = {...q}; b.drv = null; b.driftHome = null; let land = false, minC = 9;
          for (let i = 0; i < 40; i++){ step(); if (isLand(b.pos)) land = true; minC = Math.min(minC, coastDist(b.pos)); }
          out.land = {start:+coastDist(q).toFixed(3), min:+minC.toFixed(3), land, said:S.log.slice(-15).some(l => /holder henne unna/.test(l.no || ''))};
          WX_FORCE = null;
          // by hand into the quay of Senjahopen at about 6 knots (slow, she goes in real time: steg 292, the same 48 of her seconds)
          const U = UNITS['senjahopen']; await mapNeed(portById('senjahopen').p, 9); b.status = 'idle'; b.drv = null; b.dyn = null;
          b.pos = {x:(U.o[0] + U.n[0] * 40) / 1000, y:(U.o[1] + U.n[1] * 40) / 1000}; b.heading = Math.atan2(-U.n[0], U.n[1]); b.v = 0; S.settings.manual = true; helmTake(); S.helm.thr = 0.35; S.helm.rud = 0;
          const h0 = (b.hits || []).length; let minZ = 99;
          for (let i = 0; i < 240; i++){ helmStep(0.2); const [lx, lz] = unitL(U, b.pos.x * 1000, b.pos.y * 1000); minZ = Math.min(minZ, lz); }
          S.helm.thr = -0.3; for (let i = 0; i < 150; i++) helmStep(0.2); const [lx2, lz2] = unitL(U, b.pos.x * 1000, b.pos.y * 1000);
          out.quay = {hits:(b.hits || []).slice(h0), minZ:+minZ.toFixed(1), half:+(VESSELS.sjark.len / 2).toFixed(1), backed:+lz2.toFixed(1), said:S.log.slice(-5).some(l => /støt mot kaia|Smell i kaia/.test(l.no || ''))};
          helmOff(); b.type = 'trebat'; applyVessel(); return out; }""")
        lie, jig, land, quay = e['lie'], e['jig'], e['land'], e['quay']
        check(1.5 <= lie['pct'] <= 7 and lie['off'] < 30 and lie['across'] > 0.8, 'lying still (the sjark, 12 m/s) she falls off across the wind and drifts downwind at 1.5-7 % of it', lie)
        check(jig['far'] < 400 + 60 and jig['ups'] > 0 and jig['said'], 'jigging with a hand aboard she is run back up over the ground when she has drifted 400 m off it, and it is said', jig)
        ja = e['jigAlone']
        check(ja['ups'] == 0 and ja['far'] > 400 and ja['said'], 'jigging alone by hand yourself nobody is at the helm: she never runs back by herself, drifts on, and it is said', ja)
        js = e['jigSolo']
        check(js['ups'] > 0 and js['far'] < 400 + 60 and js['said'], 'jigging alone, not by hand: you reel in and run her back up yourself when she has drifted 400 m off, and it is said', js)
        check(not land['land'] and land['min'] >= 0.05 and land['said'], 'drifting onto the land the engine holds her off it (60 m), and it is said', land)
        hq = quay['hits']
        check(len(hq) > 0 and hq[0]['kn'] > 3 and quay['minZ'] > quay['half'] - 1.5 and quay['said'], 'by hand into the quay at about 6 knots: the blow is kept with its energy, she does not go into the quay, and it is said', quay)
        check(quay['backed'] > quay['minZ'] + 2, 'astern she backs off the quay again', {'from': quay['minZ'], 'to': quay['backed']})
        # 6. Ø9 F5: the bank along the quay of Senjahopen (the sjark at 6 knots 2 m off the wall, the wheel amidships, three lengths:
        # she sheers off it 3-8 degrees; with the bank effect off, not), and the squat on the helm in a narrow sound (narrower than eight
        # beams) and in open water: at 8 knots she takes the bottom over 1.9 m in the sound and not over 2.3 m, over 1.75 m in open
        # water and not over 1.9 m, and at rest not over 1.75 m (the depth with the tide is set under her for the one step)
        e = await pg.evaluate("""async () => { const b = S.boat, out = {}; S.tut = 0; b.type = 'sjark'; applyVessel(); S.plan = null; S.helm = null; b.anch = null; b.port = null; b.dyn = null;
          WX_FORCE = {w:0.3, d:270}; SEAP_MEMO = {k:'', v:null}; const cal = dynCal('sjark'), Pp = cal.P, H0 = S.t / 60;
          const U = UNITS['senjahopen'], g = ugeo(U); await mapNeed(portById('senjahopen').p, 9);
          const run = cY => { const c0 = DYN_BANK.cY; DYN_BANK.cY = cY; const lx = -g.E + 3, lz = Pp.B / 2 + 2, X = U.o[0] + U.u[0] * lx + U.n[0] * lz, Z = U.o[1] + U.u[1] * lx + U.n[1] * lz;
            const d = dynZero(); d.X = X; d.Y = Z; d.psi = Math.atan2(U.u[0], -U.u[1]); d.u = 6 * KN_MS; const bb = {type:'sjark', pos:{x:X / 1000, y:Z / 1000}}, thr = dynThrEq(Pp, d.u, 1); let E = null, n0 = null;
            for (let t = 0; t < 60; t += DYN_H){ if (!E || Math.abs(t - Math.round(t)) < 1e-6){ bb.pos = {x:d.X / 1000, y:d.Y / 1000}; E = dynEnv(bb, d, cal, H0, 1); if (!n0) n0 = {h:E.h, bY:E.bY, narrow:E.narrow}; }
              dynBank(E, d, Pp); dynInt(Pp, d, thr, 0, DYN_H, E.capF, E); dynMove(d, DYN_H); if ((d.X - X) * U.u[0] + (d.Y - Z) * U.u[1] > 3 * Pp.L) break; }
            DYN_BANK.cY = c0; return {deg:+(Math.asin(Math.sin(d.psi) * U.n[0] - Math.cos(d.psi) * U.n[1]) * 180 / Math.PI).toFixed(1), h:+(n0.h || 0).toFixed(1), bY:Math.round(n0.bY), kn:+(d.u / KN_MS).toFixed(1)}; };
          out.bank = run(DYN_BANK.cY); out.off = run(0);
          // a narrow sound on Senja outside the harbours (groundCheck leaves the harbours' water to their way in), found 09.11.2026 near
          // 863.32, 357.88 km in the frame (the sound south of it is narrower than eight of the sjark's beams); with water ahead for the step
          let sp = null; { const c0 = {x:863.3156, y:357.8806}; await mapNeed(c0, 3);
            for (let i = -3; i <= 3 && !sp; i++) for (let j = -3; j <= 3 && !sp; j++){ const q = {x:c0.x + i * 0.01, y:c0.y + j * 0.01}; let ok = false; try { ok = !isLand(q) && !inHarbour(q) && coastDistM(q, 100) > Pp.B * 1.2 && depthF(q) > 1; } catch (e){} if (!ok) continue;
              for (let k = 0; k < 12 && !sp; k++){ const d = dynZero(); d.X = q.x * 1000; d.Y = q.y * 1000; d.psi = k * Math.PI / 6; const E = {h:5}; dynBank(E, d, Pp, true); if (!E.narrow) continue;
                let clear = true; for (let m = 2; m <= 16; m += 2){ const a = {x:q.x + Math.sin(d.psi) * m / 1000, y:q.y - Math.cos(d.psi) * m / 1000}; if (isLand(a) || inHarbour(a) || coastDistM(a, 100) < Pp.B / 2 + 0.5){ clear = false; break; } }
                if (clear) sp = {q, psi:d.psi}; } } }
          let open = null; { const c0 = P(69.30, 16.70); await mapNeed(c0, 9); for (let r = 0; r <= 8 && !open; r += 0.5) for (let k = 0; k < 16 && !open; k++){ const a = k / 16 * 2 * Math.PI, q = {x:c0.x + Math.sin(a) * r, y:c0.y - Math.cos(a) * r}; if (!isLand(q) && coastDist(q) > 1) open = {q, psi:0}; } }
          const dF = depthF, step = (at, depth, kn) => { S.helm = null; b.dyn = null; b.pos = {x:at.q.x, y:at.q.y}; b.heading = at.psi; b.v = kn; b.status = 'sailing'; b.hits = []; S.settings.manual = true; helmTake();
            S.helm.thr = kn ? dynThrEq(Pp, kn * KN_MS, 1) : 0; S.helm.rud = 0; const n0 = (S.incidents || []).length;
            depthF = p => dist(p, at.q) > 0.0005 ? depth - tideCD(S.t / 60) : dF(p); try { helmStep(0.2); } finally { depthF = dF; }   // (the depth ahead of her only: her way is not slowed by it first)
            const r = {ground:(S.incidents || []).slice(n0).some(x => x.k === 'aground'), narrow:!!(DYN.env && DYN.env.narrow), kn:+((b.v || 0)).toFixed(1)}; helmOff(); b.status = 'idle'; b.v = 0; return r; };
          if (sp){ out.sound = {at:sp.q, d19:step(sp, 1.9, 8), d23:step(sp, 2.3, 8)}; }
          if (open){ out.open = {d175:step(open, 1.75, 8), d19:step(open, 1.9, 8), rest:step(open, 1.75, 0)}; }
          out.sq = {open:+dynSquat(Pp, 8 * KN_MS, false).toFixed(2), sound:+dynSquat(Pp, 8 * KN_MS, true).toFixed(2)};
          WX_FORCE = null; b.type = 'trebat'; applyVessel(); return out; }""")
        bk, of = e['bank'], e['off']
        check(3 <= bk['deg'] <= 8 and abs(of['deg']) < 1, '6. the sjark along the quay of Senjahopen at 6 knots, 2 m off, the wheel amidships: the bank effect sheers her off 3-8 degrees in three lengths (none without it)', e['bank'] | {'uten': of['deg']})
        sd, op = e.get('sound'), e.get('open')
        check(bool(sd) and sd['d19']['ground'] and sd['d19']['narrow'] and not sd['d23']['ground'], '6. squat in a narrow sound: at 8 knots she takes the bottom over 1.9 m and not over 2.3 m', {'sound': sd, 'squat': e['sq']})
        check(bool(op) and op['d175']['ground'] and not op['d19']['ground'] and not op['rest']['ground'], '6. squat in open water: at 8 knots over 1.75 m she takes the bottom, over 1.9 m not; at rest over 1.75 m not', {'open': op, 'squat': e['sq']})
        print('errors:', errs[:5])
        await br.close()

asyncio.run(main())
