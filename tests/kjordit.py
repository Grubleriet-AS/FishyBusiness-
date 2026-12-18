"""«Kjør dit» while the freight is going aboard (issue #777: the first tap was refused with a short toast and stored nothing, so the
player came back twenty minutes later to a boat still at the quay). The real button in Oppdrag, the world's clock on (#world), the
real time moved on the device (a skew on Date.now, kept across the reloads) and on the page's server alike (the Date of the HEAD the
game sets the world's clock by, ui/10f-cloud.js worldSync):
  1. a save opened after a day away, a freight mission taken at its pick-up quay, «Kjør dit» pressed with two game minutes of loading
     left: she stays at the quay, the departure is stored (in the save too) for when the freight is aboard, and the status says so
  2. the game opened again 20 real minutes later: she has cast off once, and only once
  3. the control: one tap after the loading is done casts off at once, with no departure waiting
  4. the mission given up while the freight goes aboard (issue #829): the departure the tap booked and the loading job go; a departure
     the player planned on its own, and the crew's other work, stay
  5. no page errors
KYST_LITE=1 python3 tests/kjordit.py. Prints OK or FEIL."""
import asyncio, json, time
from email.utils import formatdate
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'
bad = []


def check(ok, what, extra=''):
    if not ok: bad.append(what)
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


SKEW = "(() => { const o = +(localStorage.getItem('__skew') || 0), dn = Date.now.bind(Date); Date.now = () => dn() + o; })()"
AWAY = "(min => { localStorage.setItem('__skew', +(localStorage.getItem('__skew') || 0) + min * 60000); S.intro = true; S.boatName = S.boatName || 'Prøve'; save(); window.removeEventListener('pagehide', save); })(%d)"
CAUGHT = """(() => new Promise(res => { const t0 = performance.now();
  const f = () => { if ((CATCH_LEFT === 0 && worldT() - S.t <= 2) || performance.now() - t0 > 300000) setTimeout(() => res(worldT() - S.t), 1000); else setTimeout(f, 100); }; f(); }))()"""
# a freight mission from the quay she lies at, taken (the loading job is queued by turLoad), with `left` game minutes of loading to go
TAKE = """(left => { const T = turState(); S.adm = Object.assign(S.adm || {}, {noEnergy:true}); S.hold = []; S.plan = null; S.draft = []; S.jobs = []; S.boat.fuel = BOAT.fuelCap;
  S.boat.status = 'port'; S.boat.port = S.home || PORTS[0].id; S.boat.pos = {...portById(S.boat.port).p};
  let m = null; for (const c of ['kort', 'mid', 'lang']){ m = turFrakt(turHere(), c, new Set()); if (m) break; } if (!m) return null;
  if (S.boat.port !== 'botnhamn' && portById('botnhamn')) m.to = 'botnhamn';   // (a quay the build without the whole coast has the way to)
  m.id = ++T.seq; m.until = S.t + 1440; T.board.push(m); const err = turTake(m.id), j = (S.jobs || []).find(x => x.kind === 'last');
  if (j) j.until = S.t + left;   // (a moved end is followed by the work left, core/13-work.js jobMinute)
  return {id:m.id, err, stage:m.stage, job:!!j, to:m.to}; })(%d)"""
STATE = """(() => { const sv = JSON.parse(localStorage.getItem('kystfiske_v2') || 'null'), ne = nextEvent();
  // (the plan is the vessel's: in the save it lies with her in the fleet, ui/02-format-state.js save)
  return {st:S.boat.status, port:S.boat.port, dep:S.plan ? S.plan.depAt || null : null, plan:!!S.plan, jobs:jobsLive().length, done:jobsDone(), status:statusText(),
    next:ne ? ne.txt : null, cast:S.log.filter(l => l.no.includes('Kastet loss')).length, trips:S.stats.trips, saved:((sv ? (sv.fleet || []).map(v => v && v.plan).concat([sv.plan]) : []).find(p => p && p.depAt) || {}).depAt || null, t:S.t}; })()"""
TAP = """(id => { DOCK.open('oppdrag'); const tab = document.querySelector('#drawerBody [data-pa=sub][data-s=turer]'); if (tab) tab.click();
  const b = document.querySelector('#drawerBody [data-pa=turgo][data-id="' + id + '"]'); if (!b) return false; b.click(); return true; })(%d)"""
# the mission's card in Oppdrag › Turer, as text
CARD = """(id => { DOCK.open('oppdrag'); const tab = document.querySelector('#drawerBody [data-pa=sub][data-s=turer]'); if (tab) tab.click();
  const b = document.querySelector('#drawerBody [data-pa=turgo][data-id="' + id + '"]'), c = b && b.closest('.tur'); return c ? c.innerText : null; })(%d)"""
away = [0]   # real minutes the test has moved the time on


async def clock(route):
    await route.fulfill(status=200, headers={'Date': formatdate(time.time() + away[0] * 60, usegmt=True)})


async def leave(pg, minutes):
    away[0] += minutes
    await pg.evaluate(AWAY % minutes)
    await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=300000)
    return await pg.evaluate(CAUGHT)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(SKEW); await ctx.route('**/*clock=*', clock)
        await boot(pg, URL); await pg.wait_for_timeout(1000)
        # 1. a day away, then the mission and the tap with two game minutes of loading left
        await pg.evaluate("S.boat.status = 'port'; S.boat.port = S.home || PORTS[0].id; S.boat.pos = {...portById(S.boat.port).p}; S.plan = null; null")
        t0 = await pg.evaluate("S.t")
        behind = await leave(pg, 24 * 60); day = await pg.evaluate("S.t") - t0
        await pg.evaluate("document.getElementById('modal').hidden = true")
        await pg.wait_for_function("simAreaReady()", timeout=120000)   # (the map round her is in before the mission and the tap)
        m = await pg.evaluate(TAKE % 2)
        check(m and not m['err'] and m['job'] and m['stage'] == 'go' and behind <= 2 and day > 8000, 'a day away is played, and the freight taken at its quay is going aboard', [m, behind, day])
        s0 = await pg.evaluate(STATE)
        card0 = await pg.evaluate(CARD % m['id'])
        tapped = await pg.evaluate(TAP % m['id'])
        try: await pg.wait_for_function("!!(S.plan && S.plan.depAt) || S.boat.status !== 'port'", timeout=15000)
        except Exception: pass
        s1 = await pg.evaluate(STATE)
        check(tapped and s0['jobs'] == 1 and s1['st'] == 'port' and s1['cast'] == s0['cast'], '«Kjør dit» during the loading: she stays at the quay', [s0, s1])
        check(s1['dep'] is not None and s0['done'] is not None and s1['dep'] > s0['done'] and s1['saved'] == s1['dep'],
              'the departure is stored for when the freight is aboard, in the save too', {'dep': s1['dep'], 'loaded': s0['done'], 'saved': s1['saved']})
        check('Avgang' in s1['status'], 'the status says the departure and its time, not only the loading', [s1['status'], s1['next']])
        card1 = await pg.evaluate(CARD % m['id'])
        check(card0 and 'lasting pågår' in card0 and 'Avgang kl.' not in card0 and card1 and 'Avgang kl.' in card1,
              'the card says the freight is being loaded, and the departure with its time once it is set', [card0 and card0[-120:], card1 and card1[-120:]])
        # 2. opened again 20 real minutes later
        await leave(pg, 20)
        s2 = await pg.evaluate(STATE)
        check(s2['t'] - s1['t'] > 100 and s2['cast'] - s0['cast'] == 1 and s2['trips'] - s0['trips'] == 1 and not (s2['st'] == 'port' and s2['port'] == s0['port']),
              'opened again 20 real minutes later: she has cast off once', {'cast': s2['cast'] - s0['cast'], 'trips': s2['trips'] - s0['trips'], 'st': s2['st'], 'min': s2['t'] - s1['t']})
        await ctx.close()
        # 3. the control: the loading done, one tap casts off
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL); await pg.wait_for_timeout(1000)
        m = await pg.evaluate(TAKE % 0)
        try: await pg.wait_for_function("!jobsLive().length", timeout=60000)
        except Exception: pass
        c0 = await pg.evaluate(STATE)
        tapped = await pg.evaluate(TAP % m['id'])
        try: await pg.wait_for_function("S.boat.status !== 'port'", timeout=60000)
        except Exception: pass
        c1 = await pg.evaluate(STATE)
        check(tapped and c0['jobs'] == 0 and c1['st'] != 'port' and c1['cast'] - c0['cast'] == 1 and c1['dep'] is None, 'the loading done: one tap casts off at once', [c0['jobs'], c1['st'], c1['cast'] - c0['cast'], c1['dep']])
        # 4. the mission given up while the freight goes aboard, after the tap booked the departure (issue #829): the departure it booked and
        # its loading job go; a departure planned on its own and the crew's other work stay
        for own in (False, True):
            ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, URL); await pg.wait_for_timeout(1000)
            m = await pg.evaluate(TAKE % 30)
            if own:   # a departure the player planned before, not booked by the mission
                await pg.evaluate("S.plan = {wps:[{...portById('botnhamn').p, port:'botnhamn'}], idx:0, speed:6, full:false, returning:false, depAt:S.t + 120}; null")
            else:
                await pg.evaluate(TAP % m['id'])
                try: await pg.wait_for_function("!!(S.plan && S.plan.depAt)", timeout=15000)
                except Exception: pass
            # (the crew's other work comes after the tap: with it in the queue first the tap is refused as before, jobsFreight)
            await pg.evaluate("queueJob({kind:CREW_JOBS[0], crew:true, h:3, no:'Annet arbeid', en:'Other work'}); null")
            d0 = await pg.evaluate(STATE); j0 = await pg.evaluate("S.jobs.map(j => j.kind)")
            await pg.evaluate("(id => { window.confirm = () => true; turDrop(id); })(%d)" % m['id'])
            d1 = await pg.evaluate(STATE); j1 = await pg.evaluate("S.jobs.map(j => j.kind)")
            await pg.evaluate("(() => { for (let i = 0; i < 90; i++) step(); })()")
            d2 = await pg.evaluate(STATE)
            if own:
                check(d0['dep'] and d1['dep'] == d0['dep'] and 'last' not in j1 and len(j1) == len(j0) - 1,
                      'given up: a departure the player planned stays, the loading job goes, the other work stays', [d0['dep'], d1['dep'], j0, j1])
            else:
                check(d0['dep'] is not None and d1['dep'] is None and d2['st'] == 'port' and d2['cast'] == d0['cast'],
                      'given up during the loading: the departure the tap booked is cancelled, she stays at the quay', {'dep': [d0['dep'], d1['dep']], 'st': d2['st'], 'cast': d2['cast'] - d0['cast']})
                check('last' in j0 and 'last' not in j1 and len(j1) == len(j0) - 1,
                      'given up during the loading: the loading job goes, the other work stays', [j0, j1])
            await ctx.close()
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
