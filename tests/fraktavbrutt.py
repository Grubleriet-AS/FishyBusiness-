"""The freight mission given up while it goes aboard (issue #829, after #790's «Kjør dit» during the loading).
  1. «Kjør dit» booked the departure, then the mission given up: the departure it booked is cancelled and she stays at the quay; the
     mission's loading job goes, the crew's other work stays
  2. the same after the game is opened again between the tap and the giving up: the mission's marks on the departure and the loading
     job are in the save, so it still holds
  3. a departure the player planned on its own (no mark, as in a save from before): it stays; the loading job goes, the other work stays
  4. no page errors
KYST_LITE=1 python3 tests/fraktavbrutt.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'
bad = []


def check(ok, what, extra=''):
    if not ok: bad.append(what)
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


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


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        for case in ('tap', 'reload', 'own'):
            ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, URL); await pg.wait_for_timeout(1000)
            m = await pg.evaluate(TAKE % 30)
            if case == 'own':   # a departure the player planned before, not booked by the mission
                await pg.evaluate("S.plan = {wps:[{...portById('botnhamn').p, port:'botnhamn'}], idx:0, speed:6, full:false, returning:false, depAt:S.t + 120}; null")
            else:
                await pg.evaluate(TAP % m['id'])
                try: await pg.wait_for_function("!!(S.plan && S.plan.depAt)", timeout=15000)
                except Exception: pass
            if case == 'reload':   # the game opened again between the tap and the giving up
                await pg.evaluate("S.intro = true; S.boatName = S.boatName || 'Prøve'; save(); window.removeEventListener('pagehide', save); null")
                await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=300000)
                await pg.evaluate("document.getElementById('modal').hidden = true")
                marks = await pg.evaluate("[S.plan && S.plan.depTur, (S.jobs || []).filter(j => j.kind === 'last').map(j => j.tur)]")
                check(marks[0] == m['id'] and marks[1] == [m['id']], 'opened again: the departure and the loading job still carry the mission', [m['id'], marks])
            # (the crew's other work comes after the tap: with it in the queue first the tap is refused as before, jobsFreight)
            await pg.evaluate("queueJob({kind:CREW_JOBS[0], crew:true, h:3, no:'Annet arbeid', en:'Other work'}); null")
            d0 = await pg.evaluate(STATE); j0 = await pg.evaluate("S.jobs.map(j => j.kind)")
            await pg.evaluate("(id => { window.confirm = () => true; turDrop(id); })(%d)" % m['id'])
            d1 = await pg.evaluate(STATE); j1 = await pg.evaluate("S.jobs.map(j => j.kind)")
            await pg.evaluate("(() => { for (let i = 0; i < 90; i++) step(); })()")
            d2 = await pg.evaluate(STATE)
            if case == 'own':
                check(d0['dep'] and d1['dep'] == d0['dep'] and 'last' not in j1 and len(j1) == len(j0) - 1,
                      'given up: a departure the player planned stays, the loading job goes, the other work stays', [d0['dep'], d1['dep'], j0, j1])
            else:
                check(d0['dep'] is not None and d1['dep'] is None and d2['st'] == 'port' and d2['cast'] == d0['cast'],
                      case + ': given up during the loading, the departure the tap booked is cancelled and she stays at the quay', {'dep': [d0['dep'], d1['dep']], 'st': d2['st'], 'cast': d2['cast'] - d0['cast']})
                check('last' in j0 and 'last' not in j1 and len(j1) == len(j0) - 1,
                      case + ': given up during the loading, the loading job goes, the other work stays', [j0, j1])
            await ctx.close()
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
