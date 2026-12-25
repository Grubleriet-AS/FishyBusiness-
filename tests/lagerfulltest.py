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
      if (n > window.__cap) throw new DOMException('The quota has been exceeded.', window.__capName || 'QuotaExceededError'); }
    return set.call(this, k, v); };
  window.__used = () => { let n = 0; for (let i = 0; i < localStorage.length; i++){ const q = localStorage.key(i); n += q.length + localStorage.getItem(q).length; } return n; };
  window.__cash = () => { try { return JSON.parse(localStorage.getItem(KEY)).cash; } catch (e){ return null; } };
  window.__strip = () => { const b = document.getElementById('syncBanner'); return b ? b.textContent : ''; }; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        puts, reports, mode = [], [], {}

        async def handle(route):
            fn = route.request.url.rsplit('/', 1)[-1]; body = route.request.post_data_json or {}
            if fn == 'save_put4': puts.append(body)
            if fn == 'tm_error': reports.append(body)
            if fn in mode:   # (status, body[, delay ms]); a list is played in order, its last entry staying
                m = mode[fn]
                if isinstance(m, list): m = m.pop(0) if len(m) > 1 else m[0]
                if len(m) > 2: await asyncio.sleep(m[2] / 1000)
                return await route.fulfill(status=m[0], content_type='application/json', body=m[1])
            await route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'rev': 7, 'saved_at': '2026-12-11T12:00:00Z'}) if fn == 'save_put4' else 'null')
        await pg.route('**/rest/v1/rpc/**', handle)
        await boot(pg, GAME); await pg.wait_for_timeout(1000)
        await pg.evaluate(CAP)
        # #215, #436: emulate the failing Blob stream in WebKit. Use an independent
        # gzip reader and writer so a matching change on both sides cannot hide a format change.
        sample = json.dumps({'v': 2, 'boat': {'type': 'trebat'}, 'company': 'Sjøblå ⚓'}, ensure_ascii=False)
        old_code = 'KYST2:' + base64.b64encode(gzip.compress(sample.encode())).decode()
        codes = await pg.evaluate("""async ([sample, oldCode]) => {
          const stream = Blob.prototype.stream;
          Blob.prototype.stream = () => new ReadableStream({start(c){
            c.error(new DOMException('The I/O read operation failed.', 'NotReadableError'));
          }});
          try {
            const current = saveCode(), saved = saveRaw();
            const results = await Promise.allSettled([current, rawCode(sample), codeRead(oldCode)]);
            return {saved, values:results.map(r => r.value), errors:results.map(r => r.reason?.name)};
          } finally { Blob.prototype.stream = stream; }
        }""", [sample, old_code])
        current, side, imported = codes['values']
        for label, code, expected in [('current', current, codes['saved']), ('side', side, sample)]:
            check(bool(code and code.startswith('KYST2:') and gzip.decompress(base64.b64decode(code[6:])).decode() == expected),
                  f'{label} save is readable with a broken Blob stream', codes['errors'])
        check(bool(imported and imported['raw'] == sample), 'an older save opens with a broken Blob stream', codes['errors'])
        rejected = await pg.evaluate("""async code => {
          const before = saveRaw();
          try { await loadCode(code); }
          catch { return saveRaw() === before && !SAVE_OFF; }
          return false;
        }""", old_code[:-8])
        check(rejected, 'a truncated gzip is rejected before replacing the local game')

        # the keys the game clears are the ones the game itself uses for them
        same = await pg.evaluate("typeof SAVE_SPARE !== 'undefined' && JSON.stringify(SAVE_SPARE) === JSON.stringify([KEY_V1, KEY_PREV, TUR_FOTO_KEY])")
        check(same, 'what is cleared is the v1 game, the earlier game and the pictures, by the game\'s own keys, in that order; never the error queue')

        # ---- A. full of what the game can do without: an earlier game as big as this one, and the error queue
        a = await pg.evaluate("""(() => { save(); const raw = localStorage.getItem(KEY);
          localStorage.setItem(KEY_PREV, raw + ' '.repeat(2000)); localStorage.setItem(ERRQ_KEY, JSON.stringify([{msg:'x'.repeat(500), at:Date.now()}]));
          window.__cap = __used() + 50;   // no room for more than there is
          S.cash += 12345; S.log.push({t:S.t, no:'x'.repeat(3000), en:''}); const want = S.cash; save();
          const tq = (toast._q || []).map(x => x[0]).join(' '), te = document.getElementById('toast');
          return {want, got:__cash(), prev:localStorage.getItem(KEY_PREV) != null, errq:localStorage.getItem(ERRQ_KEY) != null, strip:__strip(), toast:tq + ' ' + (te ? te.textContent : ''), mem:typeof SAVEFULL !== 'undefined' && SAVEFULL.raw != null}; })()""")
        check(a['got'] == a['want'], 'A: the storage full of an earlier game: the save lands on the device all the same', a)
        check(not a['prev'] and a['errq'] and a['strip'] == '' and not a['mem'], 'A: the earlier game was cleared for it, the error queue was not (the reports in it are still to be sent), and no strip stands', a)
        check('ryddet' in a['toast'] and 'forrige spillet' in a['toast'], 'A: the player is told once that the earlier game on the device went to make room', a['toast'])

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
        st2 = await pg.evaluate("(() => { const p = CLOUD.putAt; CLOUD.putAt = 0; cloudStatus('ok'); const t = cloudStatusText(); CLOUD.putAt = p; return t; })()")
        check('kl.' not in st2 and 'Klokkeslettet' in st2, 'B: «saved at» comes only from a save that reached the account, not from the account merely answering', st2)
        check('ikke plass' in b['note'] and 'Lagret på kontoen kl.' in b['note'] and 'vent til' not in b['note'] and 'noe sted' not in b['note'] and b['okAt'] == b['okAt2'], 'B: the status line under Settings says it too, with the time of the save that reached the account (not a wait for a text that never comes)', b['note'])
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

        # ---- F. the account asked again in the middle of a session while the game is only on the page (cloudRecheck -> cloudSync): the game
        # that is played is the one judged, not the older one the storage holds; and the mark «the account is ahead of this device»
        mode['save_claim'] = (200, json.dumps({'ok': True, 'rev': 7, 'now': '2026-12-11T12:00:00Z'}))
        mode['save_get'] = (200, json.dumps({'data': 'KYST2:x', 'saved_at': '2026-12-11T12:00:00Z', 'rev': 7}))
        f = await pg.evaluate("""(async () => { RPCB.clear(); const rev = '2026-12-11T12:00:00Z', k = 'dsb_ahead_' + CLOUD.user.id; S.t = Math.max(S.t, 10); save(); const s0 = S.seq;   // (a game that has been played: one at t 0 is «nothing here yet»)
          syncSet(rev, Date.now(), 7, s0 + 2); const o = {key0:localStorage.getItem(k)};
          S.log.push({t:S.t, no:'w'.repeat(3000), en:''}); window.__cap = __used();   // not one character free, as a storage at its ceiling
          save(); save(); save(); save();   // the page is at s0 + 4, the storage at s0, the account had s0 + 2
          CLOUD.lastSave = 0; CLOUD.saving = false; await cloudSaveSoon(false, true);   // the game reaches the account from the page
          o.mark = localStorage.getItem(k); o.mine = SAVEFULL.ahead;
          let take = 0, pick = 0; const t = cloudTake, pk = cloudPick; cloudTake = async () => { take++; }; cloudPick = async () => { pick++; return 'cloud'; };
          try { await cloudSync({saved_at:rev, rev:7, device:deviceId(), data:'KYST2:x', summary:saveSum(S)}); } finally { cloudTake = t; cloudPick = pk; }
          Object.assign(o, {take, pick, mem:SAVEFULL.raw != null, disk:JSON.parse(localStorage.getItem(KEY)).seq - s0, page:S.seq - s0});
          window.__cap = Infinity; S.log.pop(); save(); o.markOff = localStorage.getItem(k); o.mem2 = SAVEFULL.raw != null; return o; })()""")
        check(f['mem'] and f['disk'] == 0 and f['page'] >= 4 and f['take'] == 0 and f['pick'] == 0,
              'F: the account asked again mid-session, on the page that sent the account its game: the game on the page is the one judged, and nothing is swapped or asked', f)
        check(f['key0'] == '0' and f['mark'] == '1' and f['mine'] and f['markOff'] == '0' and not f['mem2'],
              'F: a save that reached the account from the page marks the device as behind, with not one character free in the storage, and the mark goes when the device has the game again', f)
        # a later start from the older game in the storage (played without a network till its count passed the account's) is not taken for
        # «in step»: both have been played, so the player picks, guided, and the other one is kept
        ah = await pg.evaluate("""(async () => { const rev = '2026-12-11T12:00:00Z', k = 'dsb_ahead_' + CLOUD.user.id, o = {}; save(); syncSet(rev, Date.now() - 10 * 60000, 7, S.seq - 5);   // (the game here saved ten minutes after it was last in step: played)
          const t = cloudTake, sd = cloudSide, pk = cloudPick, kc = cloudKeepCloud; let take = 0, side = 0, pick = 0, kept = 0, ans = 'cloud';
          cloudTake = async () => { take++; }; cloudSide = async () => { side++; }; cloudPick = async (h, c, opt) => { pick++; o.how = opt && opt.how; return ans; }; cloudKeepCloud = async () => { kept++; };
          try { localStorage.setItem(k, '1'); if (typeof SAVEFULL !== 'undefined') SAVEFULL.ahead = false;
            await cloudSync({saved_at:rev, rev:7, device:deviceId(), data:'KYST2:x', summary:saveSum(S)}); o.cloud = {take, side, pick};
            take = side = pick = 0; ans = 'here'; CLOUD.forceNext = false; localStorage.setItem(k, '1');
            await cloudSync({saved_at:rev, rev:7, device:deviceId(), data:'KYST2:x', summary:saveSum(S)}); o.here = {take, side, pick, kept, force:CLOUD.forceNext, mark:localStorage.getItem(k)};
          } finally { cloudTake = t; cloudSide = sd; cloudPick = pk; cloudKeepCloud = kc; cloudGateHide(); CLOUD.forceNext = false; syncSet(rev, Date.now(), 7, S.seq); }
          // a start that is forced (a game taken back, a code, «forrige spill»: dsb_force, CLOUD.forceNext) is the player's choice: the mark goes
          localStorage.setItem(k, '1'); CLOUD.forceNext = true; CLOUD.ready = false; CLOUD.unsure = {why:'nett', at:Date.now()}; RPCB.clear();
          await cloudRecheck(); o.forced = {mark:localStorage.getItem(k), ready:CLOUD.ready}; CLOUD.forceNext = false; CLOUD.unsure = null; CLOUD.ready = true; syncBanner(); localStorage.setItem(k, '0');
          return o; })()""")
        mode.pop('save_get')
        mode.pop('save_claim')
        check(ah.get('cloud') == {'take': 1, 'side': 1, 'pick': 1} and ah.get('how') == 'ahead', 'F: a start from the older game on a device marked as behind: the player picks; the account\'s game is taken and the one here kept', ah)
        check(ah.get('here') == {'take': 0, 'side': 0, 'pick': 1, 'kept': 1, 'force': True, 'mark': '0'}, 'F: picking the game here keeps the account\'s on the server, and the mark goes', ah.get('here'))
        check(ah.get('forced') == {'mark': '0', 'ready': True}, 'F: a forced start (a game taken back, a code) clears the mark: the game the player chose is not rolled back at the next start', ah.get('forced'))
        # the payment: with the game only on the page, the page is not left before the game has reached the account
        mode['save_put4'] = (500, '{}')
        sh = await pg.evaluate("""(async () => { const o = {}; if (typeof shopLeaveSave !== 'function') return {none:true};
          S.log.push({t:S.t, no:'v'.repeat(3000), en:''}); window.__cap = __used(); save(); RPCB.clear(); CLOUD.saving = false;
          const t0 = Date.now(); o.fail = await shopLeaveSave(1500); o.ms = Date.now() - t0; o.mem = SAVEFULL.raw != null; return o; })()""")
        mode.pop('save_put4'); n0 = len(puts)
        sh2 = await pg.evaluate("""(async () => { const o = {}; if (typeof shopLeaveSave !== 'function') return {none:true};
          RPCB.clear(); CLOUD.saving = false; o.ok = await shopLeaveSave(5000); o.mem = SAVEFULL.raw != null;
          window.__cap = Infinity; S.log.pop(); save(); o.room = await shopLeaveSave(5000); return o; })()""")
        check(sh.get('fail') is False and sh.get('mem') and sh.get('ms', 0) >= 1400, 'F: the payment with the game only on the page: a save that does not reach the account holds the page back', sh)
        check(sh2.get('ok') is True and len(puts) > n0 and sh2.get('room') is True, 'F: and it goes once the game has reached the account; with room on the device, as before', dict(sh2, puts=len(puts) - n0))
        # the clearing did not help: the player is told what went all the same
        fr = await pg.evaluate("""(() => { SAVEFULL.toldFreed = false; SAVEFULL.freed.length = 0; toastClear(); localStorage.setItem(KEY_PREV, 'x'.repeat(400)); window.__cap = __used() - 2000; S.cash += 1; save();
          const e = document.getElementById('toast'), o = {toast:e ? e.textContent : '', prev:localStorage.getItem(KEY_PREV) != null, mem:SAVEFULL.raw != null}; window.__cap = Infinity; save(); return o; })()""")
        check(fr['mem'] and not fr['prev'] and 'forrige spillet' in fr['toast'] and 'likevel ikke plass' in fr['toast'], 'F: the clearing did not make room: the player is still told that the earlier game went', fr)
        # the error queue: rubbish in it never throws, and a new report is kept on the page when the storage has no room and old ones have run out
        eq = await pg.evaluate("""(() => { const o = {}; ERR.mem = []; localStorage.setItem(ERRQ_KEY, '[null, 7]');
          try { errKeep([{msg:'ny1', meta:{}}]); o.rubbish = errQueue().map(e => e && e.msg); } catch (e){ o.rubbish = 'kastet: ' + e.message; }
          localStorage.setItem(ERRQ_KEY, JSON.stringify([{msg:'gammel', at:Date.now() - 9 * 864e5}])); ERR.mem = []; window.__cap = __used();
          try { errKeep([{msg:'ny2', meta:{}}]); o.aged = errQueue().map(e => e && e.msg).filter(m => m === 'ny2').length; } catch (e){ o.aged = 'kastet: ' + e.message; }
          window.__cap = Infinity; localStorage.removeItem(ERRQ_KEY); ERR.mem = []; return o; })()""")
        check(eq.get('rubbish') == ['ny1'] and eq.get('aged') == 1, 'F: the error queue takes rubbish without throwing, and keeps a new report on the page when it cannot be stored', eq)

        # ---- G. the report of the failed save is not cleared by the next failed save while it waits to be sent (finding 2)
        mode['tm_error'] = (500, '{}')
        g2 = await pg.evaluate("""(async () => { RPCB.clear(); CLOUD.errSeen = {}; CLOUD.errs = 0; SAVEFULL.sized = false; ERR.mem = []; localStorage.removeItem(ERRQ_KEY); window.__cap = __used() + 4000;   // room for the queue, not for the save
          S.log.push({t:S.t, no:'y'.repeat(9000), en:''}); save(); await new Promise(r => setTimeout(r, 700));
          const q1 = errQueue().filter(e => /^Lagringen feilet/.test(e.msg)).length; save(); save();
          const q2 = errQueue().filter(e => /^Lagringen feilet/.test(e.msg)).length;
          // no room for the queue either: the report waits on the page
          localStorage.removeItem(ERRQ_KEY); ERR.mem = []; CLOUD.errSeen = {}; CLOUD.errs = 0; SAVEFULL.sized = false; RPCB.clear(); window.__cap = __used() - 10; save(); await new Promise(r => setTimeout(r, 700));
          const q3 = errQueue().filter(e => /^Lagringen feilet/.test(e.msg)).length;
          S.log.pop(); window.__cap = Infinity; save(); return {q1, q2, q3}; })()""")
        mode.pop('tm_error')
        check(g2['q1'] == 1 and g2['q2'] == 1 and g2['q3'] == 1, 'G: a report that could not be sent waits in the queue over the next failed saves, on the page when the storage has no room for it', g2)

        # ---- H. a guest who makes an account with the storage full: never sent to the registration with the game only on the page (finding 3)
        mode['guest_claim'] = (200, '"kode123"')
        h = await pg.evaluate("""(async () => { const o = {}; CLOUD.guest = true; window.__up = 0; localStorage.setItem(GUEST_KEY, JSON.stringify({at:'tok_guest', rt:'r', exp:Math.round(Date.now() / 1000) + 3600, id:'user_test'})); CLOUD.ak.signUp = () => { window.__up++; }; CLOUD.ak.signIn = () => { window.__up++; };
          const tt = () => { const e = document.getElementById('toast'); return e ? e.textContent : ''; };
          // the game goes up, but the code cannot be kept on the device
          RPCB.clear(); CLOUD.lastSave = 0; CLOUD.saving = false; window.__cap = __used() - 10; S.cash += 1; save();
          await guestRegister(false); o.up1 = window.__up; o.t1 = tt(); return o; })()""")
        mode['save_put4'] = (500, '{}')
        h2 = await pg.evaluate("""(async () => { const o = {}; const tt = () => { const e = document.getElementById('toast'); return e ? e.textContent : ''; };
          // the code could be kept, but the game did not reach the cloud
          RPCB.clear(); CLOUD.saving = false; localStorage.removeItem(GUEST_CODE); window.__cap = Infinity; save(); window.__cap = __used() + 300; S.log.push({t:S.t, no:'z'.repeat(2000), en:''}); save();
          await guestRegister(false); o.up2 = window.__up; o.t2 = tt(); o.mem = SAVEFULL.raw != null; o.code = localStorage.getItem(GUEST_CODE) != null;
          S.log.pop(); window.__cap = Infinity; CLOUD.guest = false; localStorage.removeItem(GUEST_KEY); RPCB.clear(); CLOUD.saving = false; save(); return o; })()""")
        mode.pop('save_put4'); mode.pop('guest_claim')
        check(h['up1'] == 0 and 'ikke plass til å gjøre klar registreringen' in h['t1'], 'H: the registration code cannot be kept on the full device: the guest stays, and is told why (not «check the network»)', h)
        check(h2['mem'] and h2['up2'] == 0 and not h2['code'] and 'kom ikke fram til skyen' in h2['t2'], 'H: the game did not reach the cloud: the guest is not sent to the registration with the game only on the page', h2)

        # ---- I. the last review (11.12.2026)
        i1 = await pg.evaluate("""(async () => { const rev = '2026-12-11T12:00:00Z', k = 'dsb_ahead_' + CLOUD.user.id, o = {}; save();
          const t = cloudTake, sd = cloudSide, pk = cloudPick, kc = cloudKeepCloud; let take = 0, side = 0, pick = 0, own = null;
          cloudTake = async () => { take++; }; cloudSide = async () => { side++; }; cloudPick = async (h, c, opt) => { pick++; own = opt && opt.own; return 'cloud'; }; cloudKeepCloud = async () => {};
          const cs = () => ({saved_at:rev, rev:7, device:deviceId(), data:'KYST2:x', summary:saveSum(S)});
          try { SAVEFULL.ahead = false;
            // the mark set, the game here behind the account by its count but saved after it was last in step (played without a network from the older game)
            localStorage.setItem(k, '1'); syncSet(rev, Date.now() - 10 * 60000, 7, S.seq + 300); await cloudSync(cs()); o.behindPlayed = {take, side, pick, own};
            // the mark set, the game here not saved since it was last in step (untouched): the account's by itself, the one here kept
            take = side = pick = 0; localStorage.setItem(k, '1'); syncSet(rev, Date.now() + 1000, 7, S.seq - 5); await cloudSync(cs()); o.untouched = {take, side, pick};
            // no mark: a count behind the account is the account's, without a word, as before
            take = side = pick = 0; localStorage.setItem(k, '0'); syncSet(rev, Date.now() - 10 * 60000, 7, S.seq + 300); await cloudSync(cs()); o.noMark = {take, side, pick};
          } finally { cloudTake = t; cloudSide = sd; cloudPick = pk; cloudKeepCloud = kc; cloudGateHide(); CLOUD.forceNext = false; localStorage.setItem(k, '0'); syncSet(rev, Date.now(), 7, S.seq); }
          // the choice when the account's game is this device's own: not «the game from <this device>» against «the game on this device»
          const sum = saveSum(S); cloudPick(sum, sum, {dev:deviceName(), own:true, when:rev, hereAt:Date.now(), how:'ahead'}); const g = document.getElementById('cloudGate'); o.txt = g ? g.textContent : '';
          const c = document.getElementById('cgCloud'); if (c) c.click(); CLOUD.picking = false; cloudGateHide(); return o; })()""")
        check(i1['behindPlayed'] == {'take': 1, 'side': 1, 'pick': 1, 'own': True}, 'I: marked as behind and played here since (the count lower than the account\'s): the player picks, and the one here is kept; never thrown away in silence', i1['behindPlayed'])
        check(i1['untouched'] == {'take': 1, 'side': 1, 'pick': 0}, 'I: marked as behind and not played here since: the account\'s game goes on without a question, the one here kept', i1['untouched'])
        check(i1['noMark'] == {'take': 1, 'side': 0, 'pick': 0}, 'I: no mark: a game behind the account by its count is swapped for the account\'s as before', i1['noMark'])
        check('Spillet på kontoen' in i1['txt'] and 'Spillet fra' not in i1['txt'], 'I: the choice names the account\'s game as the account\'s when it came from this same device', i1['txt'][:400])
        # an error that is not the storage being full clears nothing
        i2 = await pg.evaluate("""(() => { SAVEFULL.freed.length = 0; SAVEFULL.toldFreed = 0; localStorage.setItem(KEY_PREV, 'x'.repeat(300)); window.__capName = 'SecurityError'; window.__cap = __used() - 500; S.cash += 1; save();
          const o = {prev:localStorage.getItem(KEY_PREV) != null, mem:SAVEFULL.raw != null, quota:SAVEFULL.quota, strip:__strip()}; window.__capName = null; window.__cap = Infinity; save(); localStorage.removeItem(KEY_PREV); return o; })()""")
        check(i2['prev'] and i2['mem'] and not i2['quota'] and 'får ikke lagret' in i2['strip'], 'I: a save refused for another reason than a full storage clears nothing, and the strip does not speak of room', i2)
        # two failed saves: the player is told once what was cleared, and the event goes once
        i3 = await pg.evaluate("""(() => { let n = 0, ev = 0; const tt = toast, ce = cloudEv, cl = cloudEvLater; toast = function(m){ if (/ryddet plass/.test(m)) n++; return tt.apply(this, arguments); };
          cloudEv = function(k){ if (k === 'save_freed') ev++; }; cloudEvLater = function(k){ if (k === 'save_freed') ev++; };
          try { SAVEFULL.freed.length = 0; SAVEFULL.toldFreed = 0; localStorage.setItem(KEY_PREV, 'x'.repeat(300)); window.__cap = __used() - 2000; S.cash += 1; save(); S.cash += 1; save(); S.cash += 1; save(); }
          finally { toast = tt; cloudEv = ce; cloudEvLater = cl; window.__cap = Infinity; save(); }
          const e = document.getElementById('toast'); return {n, ev, en:(() => { const l = S.lang; S.lang = 'en'; SAVEFULL.toldFreed = 0; saveFreedTell('x', true); S.lang = l; return document.getElementById('toast').textContent; })()}; })()""")
        check(i3['n'] == 1 and i3['ev'] == 1 and 'was deleted' in i3['en'], 'I: three failed saves in a row: one message and one event; one thing gone «was» deleted', i3)
        # the payment, the game only on the page
        mode['save_put4'] = [(200, json.dumps({'ok': True, 'rev': 8, 'saved_at': '2026-12-11T12:00:00Z'}), 700), (500, '{}')]
        i4 = await pg.evaluate("""(async () => { const o = {}; S.log.push({t:S.t, no:'u'.repeat(3000), en:''}); window.__cap = __used(); save(); RPCB.clear(); CLOUD.saving = false; CLOUD.lastSave = 0;
          cloudSaveSoon();   // a save already on its way (answered in 700 ms); what is played after it is not in it
          await new Promise(r => setTimeout(r, 100)); S.cash += 50;
          o.onWay = await shopLeaveSave(2500); o.saving = CLOUD.saving; return o; })()""")
        mode['save_put4'] = (200, json.dumps({'ok': False, 'cloud': {'saved_at': '2026-12-11T12:30:00Z', 'rev': 9, 'device': 'annen', 'device_name': 'PC'}}))
        i5 = await pg.evaluate("""(async () => { const o = {}; RPCB.clear(); CLOUD.saving = false; let conf = 0; const cc = cloudConflict; cloudConflict = () => { conf++; CLOUD.choosing = true; };
          try { const t0 = Date.now(); o.refused = await shopLeaveSave(6000); o.ms = Date.now() - t0; o.conf = conf; } finally { cloudConflict = cc; CLOUD.choosing = false; }
          // no save can be sent at all: said at once, and the payment is never asked for
          RPCB.clear(); CLOUD.saving = false; CLOUD.ready = false; const t1 = Date.now(); o.cannot = await shopLeaveSave(6000); o.ms2 = Date.now() - t1;
          let asked = 0; const f = window.fetch; window.fetch = function(u){ if (String(u).indexOf('/functions/') >= 0){ asked++; return Promise.resolve(new Response('{}', {status:500})); } return f.apply(this, arguments); };
          try { SHOP.busy = false; await shopGo('prove'); } catch (e){ o.threw = String(e); } finally { window.fetch = f; SHOP.busy = false; }
          const e = document.getElementById('toast'); o.asked = asked; o.toast = e ? e.textContent : '';
          CLOUD.ready = true; window.__cap = Infinity; S.log.pop(); save(); return o; })()""")
        mode.pop('save_put4')
        # after two failed saves the game's own saves hold back for a while (RPCB): the payment's save is the player's, and goes at once
        mode['save_put4'] = (500, '{}')
        await pg.evaluate("""(async () => { S.log.push({t:S.t, no:'t'.repeat(3000), en:''}); window.__cap = __used(); save(); RPCB.clear(); CLOUD.ready = true;
          for (let i = 0; i < 2; i++){ CLOUD.saving = false; await cloudSaveSoon(); } })()""")
        mode.pop('save_put4'); n1 = len(puts)
        i7 = await pg.evaluate("""(async () => { CLOUD.saving = false; const t0 = Date.now(), r = await shopLeaveSave(3000), o = {r, ms:Date.now() - t0, held:RPCB.size}; RPCB.clear(); window.__cap = Infinity; S.log.pop(); save(); return o; })()""")
        check(i7['r'] is True and i7['ms'] < 1500 and len(puts) == n1 + 1, 'I: the payment after two failed saves, the server well again: the save is sent at once, once, not held back with the game\'s own', dict(i7, puts=len(puts) - n1))
        check(i4['onWay'] is False, 'I: the payment: an older save that lands while the fresh one fails is not taken for the game having reached the account', i4)
        check(i5['refused'] == 'valg' and i5['conf'] == 1 and i5['ms'] < 3000, 'I: the payment: the account refuses the save (played elsewhere): the choice is shown, at once', {k: i5.get(k) for k in ('refused', 'conf', 'ms')})
        check(i5['cannot'] is False and i5['ms2'] < 500 and i5['asked'] == 0 and 'kom ikke fram til kontoen' in i5['toast'], 'I: the payment: no save can be sent: said at once, and no payment session is asked for', {k: i5.get(k) for k in ('cannot', 'ms2', 'asked', 'toast', 'threw')})
        # a game the player loads (a code) clears the mark, with the real loadCode
        i6 = await pg.evaluate("""(async () => { const k = 'dsb_ahead_' + CLOUD.user.id; save(); localStorage.setItem(k, '1'); const code = await saveCode(); await loadCode(code); const o = {mark:localStorage.getItem(k), off:SAVE_OFF};
          SAVE_OFF = false; save(); const u = CLOUD.user; CLOUD.user = null; aheadSet(true); aheadSet(false); syncSet('2026-12-11T12:00:00Z', 0, 1, 1); o.bare = localStorage.getItem('dsb_ahead_'); localStorage.removeItem('dsb_sync_'); CLOUD.user = u; return o; })()""")
        check(i6['mark'] == '0' and i6['off'] and i6['bare'] is None, 'I: a game loaded from a code clears the mark, and no mark is written without a user', i6)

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
