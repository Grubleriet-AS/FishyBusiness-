"""The game goes up to the account when something has happened, else every five minutes (K1 of docs/planer/database-last.md, 25.12.2026;
ui/10f-cloud.js cloudTick, cloudMark). Before, all of it went up every half minute: 20 save_put4 in ten minutes with the boat only under way.
The page's clock is Playwright's, so the minutes are run through and not waited for. Checks, a signed-in player:
  1. ten minutes under way: at most three saves, and at least two
  2. money, a landing, gear set, a route, a boat more and a mission taken each go up within the next half minute; the catch aboard alone does not
  3. the page hidden sends at once; out of sight it asks who has the game instead of sending (save_beat), and another device having taken it is told
  4. the server down: a new try every half minute, as before, until one gets through
  5. the device's storage full, and the account's card open on the phone: every half minute, as before
  6. the mark is the same for the game played and the one saved from it, so the next start can compare them
  7. closed four minutes after the last save with nothing happened, and played on another device since: that game goes on, no question.
     A sale here in those minutes: the player is asked
  8. no page errors
Seen red before the change: 1 (20 saves), 2 (the catch alone went up), 3 (four saves and no question asked), 6 and 7 (asked with nothing happened). python3 tests/skytakt.py. Prints OK or FEIL."""
import asyncio, json, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright
from _env import GAME, boot

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_takt', email:'takt@test.no'}), getAccessToken: async () => 'tok_takt',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
URL = GAME if 'no3d' in GAME else GAME + ',no3d'
iso = lambda t=None: datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat()
DB = {'row': None, 'calls': [], 'down': False, 'taken': False}
bad = []


def check(ok, what, d=None):
    print(('OK   ' if ok else 'FEIL ') + what, json.dumps(d, ensure_ascii=False, default=str)[:400] if d is not None else '', flush=True)
    if not ok: bad.append(what)


async def cloud(route):
    fn = route.request.url.rsplit('/', 1)[-1]; st, r = 200, ''
    try: b = json.loads(route.request.post_data or '{}')
    except Exception: b = {}
    DB['calls'].append(fn); row = DB['row']
    head = lambda: dict({k: v for k, v in row.items() if k != 'data'}, now=iso(), active_dev='annen' if DB['taken'] else row['device'],
                        active_name='iPhone' if DB['taken'] else row['device_name'], active_age=1, active_since=iso()) if row else None
    if fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get': r = row
    elif fn == 'save_claim': r = {'ok': True, 'rev': row['rev'], 'now': iso(), 'prev_dev': None, 'prev_age': None} if row else {'ok': False, 'now': iso()}
    elif fn in ('save_head', 'save_beat'): r = head()
    elif fn == 'save_put4':
        if DB['down']: st, r = 503, {}
        elif DB['taken']: r = {'ok': False, 'taken': True, 'cloud': head()}
        else:
            rev = (row or {}).get('rev', 0) + 1
            DB['row'] = {k: b.get(k) for k in ('data', 'saved_at', 'game_t', 'summary', 'device', 'device_name')}; DB['row'].update(rev=rev, updated_at=iso())
            r = {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': iso()}
    await route.fulfill(status=st, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))


n = lambda fn='save_put4': DB['calls'].count(fn)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB); await pg.route('https://sb.test/**', cloud)
        await pg.clock.install()
        await boot(pg, URL)

        async def run(sec, step=5):   # the page's clock on, a few seconds at a time, the calls let through between
            for _ in range(int(sec / step)):
                await pg.clock.fast_forward(step * 1000); await asyncio.sleep(0.03)   # (every timer that is due once a step: each frame drawn took half the time the minutes do)
            await pg.wait_for_function("!CLOUD.saving", timeout=20000)

        async def settle():   # what is there now has gone up
            await pg.evaluate("async () => { await cloudSaveSoon(false, true); }"); await run(2, 1)

        await pg.clock.pause_at(datetime.now(timezone.utc).timestamp() + 3600)
        await pg.evaluate("() => { S.boatName = 'Taktbåten'; S.tut = 0; S.tutDone = true; clearInterval(window.__none); save(); }")
        await run(60); await settle()

        a = n(); t0 = await pg.evaluate("[Date.now(), S.t, S.seq]"); await run(600); t1 = await pg.evaluate("[Date.now(), S.t, S.seq]")
        check(2 <= n() - a <= 3 and t1[0] - t0[0] >= 590000 and t1[2] - t0[2] > 60, 'ti minutter der ingenting skjer: høyst tre lagringer til kontoen', {'lagringer': n() - a, 'sekunder': (t1[0] - t0[0]) / 1000, 'på_enheten': t1[2] - t0[2]})

        for what, js, want in (('fangst om bord alene', "S.hold.push({sp:'torsk', kg:120, t:S.t})", 0), ('kroner', "S.cash += 4000", 1), ('en landing', "S.landN = (S.landN || 0) + 1", 1),
                               ('redskap satt', "(S.sets = S.sets || []).push({id:'s_takt', vid:S.cur, kind:'garn', lost:true, a:{x:S.boat.pos.x, y:S.boat.pos.y}, b:{x:S.boat.pos.x, y:S.boat.pos.y}, n:1, t:S.t})", 1),
                               ('et oppdrag tatt', "turState().act.push({id:'m_takt', k:'takt', vid:'ingen', stage:'x'})", 1),
                               ('en båt til', "S.fleet.push(JSON.parse(JSON.stringify(Object.assign({}, S.fleet[0], {id:'v_takt', boatName:'Nummer to', boat:Object.assign({}, S.boat)}))))", 1)):
            await settle(); a = n(); await pg.evaluate("() => { " + js + "; }")
            mk = await pg.evaluate("typeof cloudMark === 'function' ? cloudMark() !== CLOUD.mk0 : null"); await run(35)
            got = n() - a
            check(got == want, 'innen et halvt minutt: %s %s' % (what, 'går opp' if want else 'går ikke opp'), {'lagringer': got, 'merket': mk})
            # (put back: none of these is a state the game plays on from)
            await pg.evaluate("() => { S.hold = S.hold.filter(x => x.kg !== 120); S.sets = (S.sets || []).filter(s => s.id !== 's_takt'); turState().act = turState().act.filter(m => m.id !== 'm_takt'); S.fleet = S.fleet.filter(v => v.id !== 'v_takt'); }")

        await settle(); r = await pg.evaluate("typeof cloudMark === 'function' ? (save(), [cloudMark(), cloudMark(JSON.parse(localStorage.getItem(KEY)))]) : null")
        check(r and r[0] and r[0] == r[1], 'merket er det samme for spillet som spilles og det som er lagret fra det', r)

        await pg.evaluate("document.body.insertAdjacentHTML('beforeend', '<p id=\"syncNote\"></p>')"); a = n(); await run(120); k = n() - a
        await pg.evaluate("document.querySelectorAll('#syncNote').forEach(e => e.remove())")
        check(3 <= k <= 5, 'kontokortet er åpent: hvert halve minutt, som før', k)

        await settle(); DB['down'] = True; await pg.evaluate("S.cash += 700"); a = n(); await run(240); k = n() - a; DB['down'] = False; b = n(); await run(150)
        check(k >= 2 and n() - b >= 1 and DB['row']['summary']['cash'] == await pg.evaluate("Math.round(S.cash)"), 'serveren nede: nye forsøk til lagringen kommer fram', {'nede': k, 'etterpå': n() - b})

        await settle(); await pg.evaluate("""() => { const set = Storage.prototype.setItem; window.__set = set;
          Storage.prototype.setItem = function(k, v){ if (k === KEY) throw new DOMException('quota', 'QuotaExceededError'); return set.call(this, k, v); }; save(); }""")
        a = n(); await run(120); k = n() - a; await pg.evaluate("Storage.prototype.setItem = window.__set; save();"); await run(35)
        check(3 <= k <= 5, 'enheten er full: hvert halve minutt, som før', k)

        # out of sight
        await settle(); await pg.evaluate("""() => { Object.defineProperty(document, 'hidden', {get:() => window.__hid || false, configurable:true});
          Object.defineProperty(document, 'visibilityState', {get:() => window.__hid ? 'hidden' : 'visible', configurable:true}); }""")
        await run(10); a = n(); await pg.evaluate("() => { window.__hid = true; document.dispatchEvent(new Event('visibilitychange')); }"); await run(3, 1)
        check(n() - a == 1, 'siden skjules: lagret med en gang', n() - a)
        a = n(); b = n('save_beat'); await run(120)
        check(n() - a == 0 and n('save_beat') - b >= 3, 'ute av syne: siden spør hvem som har spillet i stedet for å sende alt', {'lagringer': n() - a, 'spurt': n('save_beat') - b})
        DB['taken'] = True; await run(65); held = await pg.evaluate("TAB.held === true && !!document.getElementById('cloudGate')"); DB['taken'] = False
        check(held, 'ute av syne: tatt over fra en annen enhet, siden får vite det', held)

        # closed with nothing happened since the last save, and played on another device after
        for sale in (False, True):
            await pg.evaluate("() => { window.__hid = false; SAVE_OFF = true; }")
            await pg.evaluate("""async sale => { const o = JSON.parse(localStorage.getItem(KEY)), at = Date.now() - 3600e3, sy = JSON.parse(localStorage.getItem(syncKey()));
              const mk = typeof cloudMark === 'function' ? cloudMark(o) : 1; if (sale){ o.cash += 9000; o.landN = (o.landN || 0) + 1; }
              o.lastReal = at + 240000; localStorage.setItem(KEY, JSON.stringify(o)); localStorage.setItem(syncKey(), JSON.stringify(Object.assign(sy, {at, mk, rev:new Date(at).toISOString(), rv:sy.rv, sq:o.seq - 40})));
              localStorage.removeItem(passKey()); sessionStorage.clear(); }""", sale)
            saved = await pg.evaluate("Date.now() - 600000"); DB['row'].update(rev=DB['row']['rev'] + 1, device='annen', device_name='iPhone', saved_at=iso(saved / 1000), updated_at=iso(saved / 1000))
            await pg.reload()
            for _ in range(400):
                await pg.clock.run_for(100); await asyncio.sleep(0.05)
                try: st = await pg.evaluate("({asked:!!document.getElementById('cgHere'), up:typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate'), pulled:sessionStorage.getItem('dsb_pulled')})")
                except Exception: continue   # (the page loads again with the account's game)
                if st['asked'] or st['up'] and st['pulled']: break
            check(st['asked'] == sale and (sale or bool(st['pulled'])), 'lukket fire minutter etter siste lagring, spilt videre på en annen enhet: ' + ('et salg her gir et valg' if sale else 'ingenting har skjedd her, og det andre spillet går videre uten spørsmål'), st)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL: %d' % len(bad) if bad else 'alt OK')

asyncio.run(main())
