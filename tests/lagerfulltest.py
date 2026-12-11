"""The device's storage full (steg 227, 11.12.2026; the error list: «Lagringen feilet: QuotaExceededError», source save, 17 sessions of
one player on an iPhone, the save 1 481 kB and the storage 2 776 kB). localStorage.setItem gets a ceiling here (the characters the
storage may hold; over it the write throws QuotaExceededError, as the browser does), and the test plays what the player met:
  A. the storage is full of what the game itself has put there and can do without (an earlier game, kystfiske_v2_prev; the error
     queue): the game clears that, the oldest need first, and the save lands on the device; the player is told nothing
  B. it is full all the same (the save alone does not fit): the save to the account takes the game as it is now, from the page, not
     the older one the storage still holds; the player is told in plain words, and the error report has the sizes (kb, store, keys)
  C. no account that takes the game (the account not answering, a guest, the sign-in run out, a build without the cloud): the strip
     says the game is saved nowhere, and what the player can do
  D. there is room again: the save lands on the device and the strip goes
  E. a game from the account or a code that does not fit the device is not loaded: the game here stays, and the player is told
Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, base64, gzip, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''))


CAP = """(() => { const set = Storage.prototype.setItem; window.__cap = Infinity;
  Storage.prototype.setItem = function(k, v){
    if (this === localStorage){ let n = k.length + String(v).length; for (let i = 0; i < localStorage.length; i++){ const q = localStorage.key(i); if (q !== k) n += q.length + localStorage.getItem(q).length; }
      if (n > window.__cap) throw new DOMException('The quota has been exceeded.', 'QuotaExceededError'); }
    return set.call(this, k, v); };
  window.__used = () => { let n = 0; for (let i = 0; i < localStorage.length; i++){ const q = localStorage.key(i); n += q.length + localStorage.getItem(q).length; } return n; };
  window.__cash = () => { try { return JSON.parse(localStorage.getItem(KEY)).cash; } catch (e){ return null; } };
  window.__strip = () => { const b = document.getElementById('syncBanner'); return b ? b.textContent : ''; }; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        puts, reports = [], []

        async def handle(route):
            fn = route.request.url.rsplit('/', 1)[-1]; body = route.request.post_data_json or {}
            if fn == 'save_put4': puts.append(body)
            if fn == 'tm_error': reports.append(body)
            await route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'rev': 7, 'saved_at': '2026-12-11T12:00:00Z'}) if fn == 'save_put4' else 'null')
        await pg.route('**/rest/v1/rpc/**', handle)
        await boot(pg, GAME); await pg.wait_for_timeout(1000)
        await pg.evaluate(CAP)
        # the keys the game clears are the ones the game itself uses for them
        same = await pg.evaluate("typeof SAVE_SPARE !== 'undefined' && JSON.stringify(SAVE_SPARE) === JSON.stringify([ERRQ_KEY, KEY_V1, KEY_PREV, TUR_FOTO_KEY])")
        check(same, 'what is cleared is the error queue, the v1 game, the earlier game and the pictures, by the game\'s own keys, in that order')

        # ---- A. full of what the game can do without: an earlier game as big as this one, and the error queue
        a = await pg.evaluate("""(() => { save(); const raw = localStorage.getItem(KEY);
          localStorage.setItem(KEY_PREV, raw + ' '.repeat(2000)); localStorage.setItem(ERRQ_KEY, JSON.stringify([{msg:'x'.repeat(500), at:Date.now()}]));
          window.__cap = __used() + 50;   // no room for more than there is
          S.cash += 12345; S.log.push({t:S.t, no:'x'.repeat(3000), en:''}); const want = S.cash; save();
          return {want, got:__cash(), prev:localStorage.getItem(KEY_PREV) != null, errq:localStorage.getItem(ERRQ_KEY) != null, strip:__strip(), mem:typeof SAVEFULL !== 'undefined' && SAVEFULL.raw != null}; })()""")
        check(a['got'] == a['want'], 'A: the storage full of an earlier game: the save lands on the device all the same', a)
        check(not a['prev'] and not a['errq'] and a['strip'] == '' and not a['mem'], 'A: the earlier game and the error queue were cleared for it, and the player is told nothing', a)

        # ---- B. the save alone does not fit; a signed-in player with the account answering
        await pg.evaluate("""CLOUD.on = true; CLOUD.ready = true; CLOUD.guest = false; CLOUD.user = {id:'user_test'}; CLOUD.noPut3 = CLOUD.noPut4 = false; CLOUD.forceNext = false; TAB.held = TAB.lost = false; TAB.rv = 5;
          CLOUD.ak = {getAccessToken: async () => 'tok_test'}; CLOUD.errSeen = {}; CLOUD.errs = 0; ERR.ready = true; window.__on = cloudOn; cloudOn = () => true;""")
        b = await pg.evaluate("""(async () => { window.__cap = __used() - 10;   // not even the game as it is
          const old = __cash(); S.cash += 777; const want = S.cash; save();
          RPCB.clear(); CLOUD.lastSave = 0; CLOUD.saving = false; await cloudSaveSoon(false, true);
          const okAt = CLOUD.okAt; await new Promise(r => setTimeout(r, 30)); S.cash += 1; save(); S.cash -= 1;   // (a failing save must not move «saved at»)
          return {old, want, dev:__cash(), strip:__strip(), stat:CLOUD.stat, note:cloudStatusText(), okAt, okAt2:CLOUD.okAt}; })()""")
        sent = None
        if puts:
            try: sent = json.loads(gzip.decompress(base64.b64decode(puts[-1]['data'].split(':', 1)[1]))).get('cash')
            except Exception as e: sent = repr(e)
        check(b['dev'] == b['old'], 'B: the save does not fit: the device keeps the game from before (the ceiling works)', b)
        check(sent == b['want'], 'B: the save to the account has the game as it is now, not the older one in the storage', {'sent': sent, 'want': b['want'], 'old': b['old'], 'puts': len(puts)})
        check('ikke plass' in b['strip'] and 'lagres på kontoen i stedet' in b['strip'] and 'noe sted' not in b['strip'], 'B: the player is told: no room on the device, the game goes to the account', b['strip'])
        check('ikke plass' in b['note'] and 'kontoen' in b['note'] and 'noe sted' not in b['note'] and 'Lagret i skyen' not in b['note'] and b['okAt'] == b['okAt2'], 'B: the status line under Settings says it too', b['note'])
        await pg.wait_for_timeout(600)
        rep = [r for r in reports if str(r.get('msg', '')).startswith('Lagringen feilet')]
        st = {}
        try: st = json.loads(rep[-1]['stack'].split('\n')[0]) if rep else {}
        except Exception: pass
        check(bool(rep) and rep[-1].get('src') == 'save' and st.get('kb') is not None and st.get('store') is not None and isinstance(st.get('keys'), dict) and 'kystfiske_v2' in st['keys'] and 'freed' in st,
              'B: the error report has the size of the save, of the storage and of each key, and what was cleared', (rep[-1] if rep else None))
        # a second failing save is the same state: the strip stays, folded if the player folded it
        b2 = await pg.evaluate("(() => { const s = document.getElementById('sbFold'); if (s) s.click(); S.cash += 1; save(); return {strip:__strip(), want:S.cash}; })()")
        check('Ikke lagret på enheten' in b2['strip'] and 'ikke plass' not in b2['strip'], 'B: the strip folds to a tab and stays folded over the next save', b2)

        # ---- C. no account that takes the game
        c = await pg.evaluate("(() => { CLOUD.ready = false; CLOUD.unsure = {why:'nett', at:Date.now()}; CLOUD.bannerFold = false; S.cash += 1; save(); return __strip(); })()")
        check('ikke plass' in c and 'trygt på enheten' not in c and 'trygt på denne enheten' not in c and 'ikke lagret noe sted' in c.lower(),
              'C: without the account too, the strip says the game is saved nowhere, and never that it is safe on the device', c)
        # a guest's game goes to the cloud but is never fetched back at a guest's start: only an account keeps it; a sign-in that ran out; no cloud at all
        g = await pg.evaluate("""(() => { const o = {}; CLOUD.unsure = null; CLOUD.ready = true; CLOUD.guest = true; syncBanner(); o.guest = __strip(); o.reg = !!document.getElementById('sbReg');
          CLOUD.guest = false; CLOUD.lost = {why:'401', at:Date.now()}; syncBanner(); o.lost = __strip(); o.inn = !!document.getElementById('sbIn');
          const had = document.getElementById('cloudGate'); if (had) had.remove(); cloudLostShow(); const gt = document.getElementById('cloudGate'); o.gate = gt ? gt.textContent : ''; cloudGateHide();
          CLOUD.lost = null; CLOUD.on = false; syncBanner(); o.none = __strip(); o.note = cloudStatusText(); CLOUD.on = true; CLOUD.ready = false; CLOUD.unsure = {why:'nett', at:Date.now()}; syncBanner(); return o; })()""")
        check('ikke lagret noe sted' in g['guest'] and 'Lag en konto' in g['guest'] and g['reg'] and 'i stedet' not in g['guest'], 'C: a guest is told the game is saved nowhere, with the way to an account', g['guest'])
        check('ikke lagret noe sted' in g['lost'] and 'Innloggingen har gått ut' in g['lost'] and 'blir ikke med' in g['lost'] and g['inn'] and 'trygt på denne enheten' not in g['gate'] and 'ikke lagret noe sted' in g['gate'],
              'C: a sign-in that ran out: the strip and the gate say what signing in again costs, and never that the game is safe on the device', {'strip': g['lost'], 'gate': g['gate'][-260:]})
        check('ikke lagret noe sted' in g['none'] and 'logg inn' not in g['none'].lower() and 'kontoen' not in g['none'] and 'kontoen' not in g['note'], 'C: a build with no cloud speaks of no account', {'strip': g['none'], 'note': g['note']})
        en = await pg.evaluate("(() => { const l = S.lang; S.lang = 'en'; syncBanner(); const s = __strip(); S.lang = l; syncBanner(); return s; })()")
        check('no room' in en.lower() and 'not saved anywhere' in en.lower(), 'C: and in English', en)

        # ---- D. room again
        d = await pg.evaluate("(() => { CLOUD.unsure = null; CLOUD.ready = true; syncBanner(); window.__cap = Infinity; S.cash += 5; const want = S.cash; save(); const F = typeof SAVEFULL !== 'undefined' ? SAVEFULL : {}; return {want, got:__cash(), strip:__strip(), mem:F.raw != null, at:F.at || 0}; })()")
        check(d['got'] == d['want'] and d['strip'] == '' and not d['mem'] and not d['at'], 'D: room again: the save lands on the device and the strip goes', d)

        # ---- E. a game from the account (or a code) that does not fit the device: nothing is changed, nothing more is saved, and the player is told
        e = await pg.evaluate("""(async () => { S.cash = 4242; save(); const here = __cash();
          const o = JSON.parse(localStorage.getItem(KEY)); o.cash = 999999; o.log = (o.log || []).concat([{t:0, no:Array.from({length:60000}, () => Math.random().toString(36).slice(2)).join(' '), en:''}]);
          const code = 'KYST2:' + b64of(new Uint8Array(await new Response(new Blob([JSON.stringify(o)]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()));
          localStorage.setItem(KEY_PREV, 'x'.repeat(500)); window.__cap = __used() + 2000;
          const r = await Promise.race([loadCode(code).then(() => 'loaded', x => 'threw ' + (x && x.name)), new Promise(r => setTimeout(() => r('waits'), 1500))]);
          const g = document.getElementById('cloudGate');
          return {r, here, dev:__cash(), off:SAVE_OFF, gate:g ? g.textContent : '', btn:!!document.getElementById('loadFullRetry'), mem:SAVEFULL.raw != null}; })()""")
        check(e['r'] == 'waits' and e['dev'] == e['here'] and e['off'] and not e['mem'] and 'er ikke lastet' in e['gate'], 'E: a game that does not fit the device is not loaded: the game here stays as it was and the page saves nothing more', {k: e[k] for k in ('r', 'here', 'dev', 'off', 'mem')})
        check('ikke plass til spillet' in e['gate'] and 'trygt der' in e['gate'] and e['btn'], 'E: the player is told, with a way to try again', e['gate'][-300:])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
