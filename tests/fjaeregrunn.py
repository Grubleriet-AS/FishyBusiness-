"""The dry foreshore stops the boat (01.01.2027, tilbakemelding #2205). The 3D view draws the ground some 6 m out from the coast's line, so
an islet of a few metres is seen 15 m wide, but groundCheck (core/01-world.js) stopped her only on the line itself: a pot catamaran
(0.5 m draught) went through what was seen of the islets by Åkrehamn. By every islet found round each place a course 2.5 m outside its
line is taken by hand (dynHelm) at speed and slowly, and one 14 m outside it. Seen red before the fix: 0 of the courses stopped.
Senja is in every build; the others only with the whole coast. LITE. Prints OK or FEIL per check."""
import os
os.environ.setdefault('KYST_LITE', '1')
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

PLACES = {'Senja': (69.5, 17.35), 'Åkrehamn': (59.269, 5.167), 'Bergen': (60.40, 5.0), 'Frøya': (63.75, 8.6), 'Bodø': (67.28, 14.3), 'Båtsfjord': (70.63, 29.75)}
JS = """(async ([la, lo]) => {
  const c = natP(la, lo); if (!mapSimAt(c)) return null;
  for (const x of [-3, 0, 3]) for (const y of [-3, 0, 3]) await mapNeed({x:c.x + x, y:c.y + y}, 2);
  const b = S.boat; b.type = 'teinekat'; applyVessel(); S.settings.manual = true; S.plan = null;
  const wet = (p, m) => !isLand(p) && !inHarbour(p) && coastDistM(p, 20) >= m, step = (p, h, m) => ({x:p.x + Math.sin(h) * m / 1000, y:p.y - Math.cos(h) * m / 1000});
  // (the ground there stands over the water now: the ramp the 3D view draws)
  let dryRun = false; const dry = p => { const g = farbShoreG(p.x * 1000, p.y * 1000); return g !== null && !inHarbour(p) && g + farbZC(p.x * 1000, p.y * 1000) - tideCD(S.t / 60, p) > 0.1; };
  const run = (p, hd, kn) => { b.pos = {...p}; b.heading = hd; b.status = 'sailing'; b.dyn = null; b.fuel = 400; b.anch = null; HELM.par = null; helmIdle(); S.helm = {on:true, thr:kn > 3 ? 0.6 : 0, rud:0, v:kn, yaw:0};
    dryRun = false; let m = 0; for (let i = 0; i < 600 && b.status === 'sailing' && m < 60; i++){ const q = {...b.pos}; if (kn <= 3){ S.helm.v = kn; b.dyn && (b.dyn.u = kn * KN_MS); } helmStep(0.1); if (b.status !== 'sailing') break; if (dry(b.pos)) dryRun = true; m = dist(p, b.pos) * 1000; if (kn <= 3 && i > 5 && dist(q, b.pos) < 1e-7) return 'stopp'; }
    const st = b.status; b.dmg = null; b.damage = 0; b.status = 'idle'; return st; };
  // the courses: along a line past a land point, 30 m before it to 30 m after, its nearest 1.5-3.5 m from the coast's line, wet all the way
  const o = {n:0, fast:0, slow:0, slowAg:0, thru:0, free:0, nFree:0, out:0}; let k = 0; const r = farbRng(3);
  while (k++ < 60000 && (o.n < 8 || o.nFree < 8)){
    const p = {x:c.x - 3 + 6 * r(), y:c.y - 3 + 6 * r()}, h = r() * 6.283, s = step(p, h, -30); if (coastDistM(p, 20) >= 20 || !wet(p, 1.5)) continue;
    let mn = 99, ok = wet(s, 14); for (let i = -30; i <= 30 && ok; i += 0.5){ const q = step(p, h, i); if (!wet(q, 0)) ok = false; else mn = Math.min(mn, coastDistM(q, 20)); } if (!ok || coastSegHit(s, step(p, h, 30)) || rockOnLeg(s, step(p, h, 40), 0.02)) continue;
    if (mn >= 1.5 && mn <= 3.5 && o.n < 8 && depthF(p) > 1){ o.n++; if (run(s, h, 10) === 'aground') o.fast++; if (dryRun) o.thru++; const w = run(s, h, 2); if (w === 'stopp') o.slow++; if (w === 'aground') o.slowAg++; if (dryRun) o.thru++;
      // (from the dry ground the way the coast's line falls away the fastest)
      let q = p, bd = 99; for (let i = -30; i <= 30; i += 0.5){ const z = step(p, h, i), e = coastDistM(z, 20); if (e < bd){ bd = e; q = z; } } let t = q, td = 0; for (let j = 0; j < 72; j++){ const z = step(q, j * Math.PI / 36, 14), e = coastDistM(z, 20); if (e > td && !isLand(z)){ td = e; t = z; } } if (!groundCheck(q, t)) o.out++; }
    else if (mn >= 14 && o.nFree < 8){ o.nFree++; if (run(s, h, 10) === 'sailing') o.free++; } }
  return o; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        for n, at in PLACES.items():
            r = await pg.evaluate(JS, list(at))
            if r is None: print('(' + n + ' not in this build: the whole coast is needed)'); continue
            j = json.dumps(r); ck = lambda c: 'OK  ' if c else 'FEIL'
            # (the wind and the stream can set her clear of an islet on the way: she need not meet it on every course, but never goes through it)
            print(ck(r['n'] >= 3 and r['thru'] == 0), n + ': hun går aldri over fjære som står tørr, i 10 eller 2 knop', j)
            print(ck(r['fast'] >= r['n'] * 0.75), n + ': i 10 knop går hun på grunn på den')
            print(ck(r['slow'] >= 1 and r['slowAg'] == 0), n + ': i 2 knop stopper hun mot den, uten å gå på grunn')
            print(ck(r['out'] == r['n']), n + ': en båt som ligger på fjæra, kommer ut')
            print(ck(r['nFree'] >= 3 and r['free'] == r['nFree']), n + ': 14 m og mer fra land: fri')
        print('sidefeil', errs); await br.close()


asyncio.run(main())
