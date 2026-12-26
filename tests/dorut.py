"""Out through the door again (deckcrew.js, the agents' walk): one of the crew who has been inside (the cook, the icer on a deck with
no packing place) and is then given work on deck comes out and stands at it. Seen 25.12.2026 on the sjark: Tommy was in the hold
icing, then had the second gutting place (and the jig) on the other side of the house; the way there goes through it (hopVia), and
its errand at the door he already stood in never ran out (sub.done set only on arriving by walking), so he stayed in the doorway,
mode 'in', for good, while the Mannskap page said he was on deck. Without 3D: the agents are stepped by hand (CREW3D.tick), on every
non-ocean-going boat type with a deck map and a door. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:900])
    if not c: bad.append(msg)

# the boat t lying on a ground with you gutting and one hand whose station goes through seq ([station, seconds]): where he is after each
RUN = """(([type, seq]) => { const b = S.boat, g = GROUNDS[0].p; S.tut = 0; S.t = Math.round((Date.UTC(2026, 11, 25, 13, 30) - EPOCH) / 6e4);
  b.type = type; applyVessel(); S.equip = {jukse:2}; S.jobs = []; b.gop = null; S.plan = null; S.settings.gut = true; S.settings.ice = true;
  b.ice = 300; b.deckStop = false; S.me = S.cur; S.rest = null; S.meal = null;
  S.crew = [Object.assign(genCrew(), {bi:false, off:false, fatigue:30, morale:70, traits:[], job:null})]; S.crew.forEach(c => { delete c.mate; delete c.post; delete c.ord; delete c.bunk; }); S.crew[0].sk = true;
  if (typeof crewChanged === 'function') crewChanged();
  b.port = null; b.pos = {x:g.x, y:g.y}; b.v = 0; b.status = 'fishing'; b.fishUntil = S.t + 600; b.rig = 'juksa'; b.gear = null;
  S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:150, n:50, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}];
  const wa0 = window.workAssign; let cst = null; window.workAssign = as => wa0(as).map(p => Object.assign({}, p, {st:p.c ? cst : 'sloy', idle:null, role:null, spot:null}));
  try {
    CREW3D.reset(); if (!CREW3D.on() || !CREW3D._st.PT.door) return null; const log = [];
    for (const [st, secs] of seq){ cst = st; let out = null;
      for (let i = 0; i < secs * 20; i++){ if (i % 20 === 0) CREW3D._st.ctxT = -1e9; CREW3D.tick(0.05); const a = CREW3D.agents().find(q => !q.me);
        if (out == null && a && a.mode !== 'in') out = +(i * 0.05).toFixed(2); }
      const a = CREW3D.agents().find(q => !q.me);
      log.push({st, mode:a.mode, task:a.task, goalIn:!!(a.goal && a.goal.inside), there:a.cell === (a.goal && a.goal.k), out, sub:a.sub ? {k:a.sub.k, thru:a.sub.thru} : null}); }
    return log; } finally { window.workAssign = wa0; } })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        types = await pg.evaluate("Object.keys(VESSELS).filter(t => VESSELS[t].cls !== 'hav')")
        seen = {}
        for t in types:
            # inside as the cook, then the gutting (a place across the house on some decks), then the jig; and the jig after the cook
            # (30 s each: on the 21 m boat the walk from the door to the jig forward is long, and the way through the house holds 1-3 s)
            for seq in ([['kokk', 20], ['sloy', 30], ['fiske', 30]], [['kokk', 20], ['fiske', 30]]):
                r = await pg.evaluate(RUN, [t, seq])
                if r is None:
                    check(t not in seen, f'{t}: deck map and door still available for the second sequence')
                    print(f'SKIP {t}: no deck map or door')
                    break
                seen[t] = seen.get(t, 0) + 1
                inside = r[0]
                deck = r[1:]
                # Gutting can legitimately be below the weather deck. Jigging must be outside: never
                # let an unexpected inside goal silently skip the very check this test is for.
                ok = inside['mode'] == 'in' and inside['goalIn'] and all(
                    q['there'] and (
                        q['mode'] == 'at' and not q['goalIn'] or
                        q['st'] == 'sloy' and q['mode'] == 'in' and q['goalIn']
                    ) for q in deck
                )
                check(ok, f"{t}: in as the cook, then {' then '.join(q['st'] for q in deck)}: out of the door and at the place within 30 s each", r)
        required = {'sjark', 'breisjark', 'kyst15'}
        check(required <= seen.keys() and len(seen) >= 4 and all(n == 2 for n in seen.values()),
              'both sequences on each tried boat, including every known affected boat', seen)
        check(not errs, 'no page errors', errs[:3])
        await br.close()
    print('FEIL:' if bad else 'Alt OK', len(bad))

asyncio.run(main())
