"""An admin's correction delivered to the game (26.11.2026, supabase/migrations/20261126120000_fixes.sql, ui/10w-fix.js): the game asks
for its open corrections, undoes a vessel purchase in its own state (core undoBuyApply), saves and tells the server only once the save
reached the account; with too much fish aboard it waits and says so once; a row done is never done twice; a page that has passed the
game on asks nothing. The cloud is stood in for: cloudRpc and cloudSaveSoon record what they are asked."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

STUB = """((rows) => { window.__calls = []; window.__rows = rows; CLOUD.on = true; CLOUD.user = {id:'user_x'}; CLOUD.guest = false;
  cloudRpc = async (fn, a) => { __calls.push([fn, JSON.parse(JSON.stringify(a || {}))]); if (fn === 'fix_pending') return __rows; return null; };
  window.__saveOk = true; window.__bump = false; cloudSaveSoon = async () => { __calls.push(['save', {type:S.boat.type}]); S.lastReal = Date.now(); if (__saveOk) CLOUD.lastSave = S.lastReal; if (__bump) S.lastReal += 5; };
  S.boat.type = 'kyst21'; applyVessel(); S.cargo = []; return {type:S.boat.type, port:S.boat.port}; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1100, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e) + ' @ ' + (e.stack or '')[:600]))
        await boot(pg)
        row = {'id': 7, 'kind': 'undo_buy', 'data': {'from': 'plastsjark', 'to': 'kyst21'}, 'note': None}
        r0 = await pg.evaluate(STUB, [row])
        print(ok(r0['type'] == 'kyst21' and r0['port']), 'the game is on a kyst21 in port', r0)
        # more fish aboard than the old hold takes: it waits, says so once, and the row stays open (at sea is the unit test's,
        # angrekjop.test.mjs: a port taken from a boat at the quay here would trouble the frame, not the correction)
        r1 = await pg.evaluate("""(async () => { const c = S.cargo; S.cargo = [{kg:5000}]; const n0 = S.msgs.length;
          await fixClaim(); await fixClaim(); await new Promise(r => setTimeout(r, 50)); S.cargo = c;
          const d = __calls.filter(c => c[0] === 'fix_done'); return {type:S.boat.type, msgs:S.msgs.length - n0, done:d.map(c => c[1].done), why:d.map(c => c[1].res.why)}; })()""")
        print(ok(r1['type'] == 'kyst21' and r1['msgs'] == 1 and r1['done'] == [False, False] and r1['why'] == ['hold', 'hold']), 'with too much fish aboard it waits and says so once', r1)
        # a page that has passed the game on asks nothing
        rh = await pg.evaluate("""(async () => { __calls.length = 0; TAB.held = true; await fixClaim(); TAB.held = false; return {calls:__calls.length, type:S.boat.type}; })()""")
        print(ok(rh['calls'] == 0 and rh['type'] == 'kyst21'), 'a page without the game sends nothing', rh)
        # in port, the save not reaching the account: done in the game, the row left open
        r2 = await pg.evaluate("""(async () => { __calls.length = 0; __saveOk = false; S.cash = -4268; const d0 = debt();
          await fixClaim(); const order = __calls.map(c => c[0]), d = __calls.find(c => c[0] === 'fix_done');
          return {type:S.boat.type, len:BOAT.len, cash:Math.round(S.cash), debt:Math.round(debt()), d0:Math.round(d0), order, done:!!d,
            kept:S.fixDone && S.fixDone[7], log:S.log[S.log.length - 1].no, msg:S.msgs[S.msgs.length - 1].no}; })()""")
        exp = 9000000 - 595000
        print(ok(r2['type'] == 'plastsjark' and abs(r2['len'] - 9.45) < 0.01), 'the plastsjark is back', {k: r2[k] for k in ('type', 'len')})
        print(ok(r2['kept'] and r2['kept']['kr'] == exp and r2['cash'] - r2['debt'] == -4268 - r2['d0'] + exp), 'the refund pays the loans and the rest to the account', {k: r2[k] for k in ('cash', 'debt', 'd0', 'kept')})
        print(ok(r2['order'] == ['fix_pending', 'save'] and not r2['done']), 'the save did not reach the account: the server is not told', r2['order'])
        print(ok('angret' in r2['log'] and 'plastsjark' in r2['msg'].lower()), 'the log and the message say so', r2['msg'])
        # the next round, the save going through while the game's own autosave moves S.lastReal on (Julian 26.11.2026: the save reached
        # the account, but the game compared S.lastReal after the wait and never told the server): nothing done again, saved and told
        r3 = await pg.evaluate("""(async () => { __calls.length = 0; __saveOk = true; __bump = true; const c0 = S.cash; await fixClaim(); __bump = false;
          const d = __calls.find(c => c[0] === 'fix_done'); return {cash:S.cash - c0, order:__calls.map(c => c[0]), done:d && d[1].done, kr:d && d[1].res.kr}; })()""")
        print(ok(r3['cash'] == 0 and r3['order'] == ['fix_pending', 'save', 'fix_done'] and r3['done'] is True and r3['kr'] == exp), 'next round: saved, then told done, nothing twice', r3)
        # a kyst21 bought again later, the server not told yet: still never twice
        r4 = await pg.evaluate("""(async () => { __calls.length = 0; S.boat.type = 'kyst21'; applyVessel(); const c0 = S.cash; await fixClaim();
          const t = S.boat.type; S.boat.type = 'plastsjark'; applyVessel(); return {cash:S.cash - c0, type:t}; })()""")
        print(ok(r4['cash'] == 0 and r4['type'] == 'kyst21'), 'a kyst21 bought again is not taken back by the same row', r4)
        # a row this version cannot read (a field it does not know, or a kind it does not know) is left open and never closed from here
        # (27.11.2026: a page of the version before closed Julian's row 3 as «bad»), and the new kind 'undo' is done as 'undo_buy'
        r5 = await pg.evaluate("""(async () => { __calls.length = 0; S.boat.type = 'kyst21'; applyVessel(); const c0 = S.cash;
          __rows = [{id:21, kind:'undo_buy', data:{from:'plastsjark', to:'kyst21', zzz:1}}, {id:22, kind:'later', data:{}}]; await fixClaim();
          const left = {calls:__calls.map(c => c[0]), type:S.boat.type, cash:S.cash - c0};
          __calls.length = 0; __rows = [{id:23, kind:'undo', data:{from:'plastsjark', to:'kyst21'}}]; await fixClaim();
          const d = __calls.find(c => c[0] === 'fix_done'); return {left, type:S.boat.type, done:d && d[1].done, fid:d && d[1].fid}; })()""")
        print(ok(r5['left']['calls'] == ['fix_pending'] and r5['left']['type'] == 'kyst21' and r5['left']['cash'] == 0 and r5['type'] == 'plastsjark' and r5['done'] is True and r5['fid'] == 23),
              'a row with a field or a kind this version does not know is left open; the kind undo is done', r5)
        # steg 176: the server set the account's save back (a row of the kind 'tilbake'): the game tells the server, lays the note for
        # the start and loads the account's save (cloudTake, stood in for: it would reload the page); with no save to load it does nothing
        r6 = await pg.evaluate("""(async () => { __calls.length = 0; window.__took = null; sessionStorage.removeItem('dsb_note'); SAVE_OFF = false;
          __rows = [{id:31, kind:'tilbake', data:{}, note:null}, {id:32, kind:'undo', data:{from:'plastsjark', to:'kyst21'}}];
          cloudTake = async (cs, kept) => { __took = {data:cs.data, rev:cs.rev, device:cs.device, kept}; };
          const rpc0 = cloudRpc; let get = null; cloudRpc = async (fn, a) => fn === 'save_get' ? (__calls.push([fn, {}]), get) : rpc0(fn, a);
          await fixClaim(); const none = {calls:__calls.map(c => c[0]), took:__took, off:SAVE_OFF};
          __calls.length = 0; get = {data:'KYST2:abc', rev:9, saved_at:'2026-11-30T08:00:00Z', device:'dev1'}; const type0 = S.boat.type; await fixClaim();
          const d = __calls.find(c => c[0] === 'fix_done'), r = {none, calls:__calls.map(c => c[0]), fid:d && d[1].fid, done:d && d[1].done, took:__took, off:SAVE_OFF, note:sessionStorage.getItem('dsb_note'), same:S.boat.type === type0};
          // the save in between: the conflict asks first (cloudConflict), and no choice between two games is offered
          SAVE_OFF = false; sessionStorage.removeItem('dsb_note'); __took = null; TAB.held = true; CLOUD.choosing = false;
          await cloudConflict({device:null, summary:{}}, true); TAB.held = false;
          r.conf = {took:!!__took, choosing:!!CLOUD.choosing, box:!!document.querySelector('.cg-btn')};
          __rows = [{id:32, kind:'undo', data:{from:'plastsjark', to:'kyst21'}}]; r.other = await fixBackNow();
          SAVE_OFF = false; sessionStorage.removeItem('dsb_note'); return r; })()""")
        print(ok(r6['none']['calls'] == ['fix_pending', 'save_get'] and r6['none']['took'] is None and r6['none']['off'] is False
                 and r6['calls'] == ['fix_pending', 'save_get', 'fix_done'] and r6['fid'] == 31 and r6['done'] is True and r6['took'] == {'data': 'KYST2:abc', 'rev': 9, 'device': None, 'kept': False}
                 and r6['off'] is True and 'endret utenfor spillet' in (r6['note'] or '') and r6['same'] and r6['conf'] == {'took': True, 'choosing': False, 'box': False} and r6['other'] is False),
              'the account set back by the server: told done, the note laid, the account\'s save loaded and nothing saved over it; the row after it waits for the next start; a save that meets the changed account loads it too, before any choice between two games', r6)
        # 30.11.2026: the company set back after a save was written in (kind 'nullstill', core resetApply): done once, said, saved, told
        r7 = await pg.evaluate("""(async () => { __calls.length = 0; __saveOk = true; cloudRpc = async (fn, a) => { __calls.push([fn, JSON.parse(JSON.stringify(a || {}))]); if (fn === 'fix_pending') return __rows; return null; };
          S.boat.type = 'kyst21'; applyVessel(); S.cash = 510319045; const n0 = S.msgs.length;
          __rows = [{id:51, kind:'nullstill', data:{type:'sjark', cash:118200, loan:912889}, note:null}]; await fixClaim(); await fixClaim();
          const d = __calls.filter(c => c[0] === 'fix_done'); return {type:S.boat.type, cash:Math.round(S.cash), debt:Math.round(debt()), fleet:S.fleet.length, msgs:S.msgs.filter(m => /endret utenfor spillet/.test(m.no || '')).length, msg:(S.msgs.find(m => /endret utenfor spillet/.test(m.no || '')) || {}).no || '',
            done:d.map(c => c[1].done), order:__calls.map(c => c[0])}; })()""")
        print(ok(r7['type'] == 'sjark' and r7['cash'] == 118200 and r7['debt'] == 912889 and r7['fleet'] == 1 and r7['msgs'] == 1 and 'endret utenfor spillet' in r7['msg'] and r7['done'] == [True, True]
                 and r7['order'][:3] == ['fix_pending', 'save', 'fix_done']),
              'the company set back by the admin: one sjark, the cash and the loan from the books, said once, saved and told; the second round does nothing again', r7)
        # steg 180 (20261201170000_utestenging.sql): the row 'tilbake' carries the warning's number, and the note says it; a closed
        # account (ban_state) is told once with the way to appeal, sends no more saves, and the status says why; opened again, it plays on
        r8 = await pg.evaluate("""(async () => { const r = {n0:strikeNote({}), n1:strikeNote({strike:1, max:2}), n3:strikeNote({strike:3, max:2})};
          __calls.length = 0; window.__took = null; sessionStorage.removeItem('dsb_note'); SAVE_OFF = false;
          cloudTake = async (cs, kept) => { __took = cs; };
          let st = {ok:true, banned:true, at:'2026-12-01T15:00:00Z', strikes:3, max:2};
          cloudRpc = async (fn, a) => { __calls.push([fn, a]); if (fn === 'fix_pending') return __rows; if (fn === 'save_get') return {data:'KYST2:abc', rev:9}; if (fn === 'ban_state') return st; return null; };
          __rows = [{id:41, kind:'tilbake', data:{strike:2, max:2, ban:false}, note:null}]; await fixBack(__rows[0]); r.note = sessionStorage.getItem('dsb_warn'); r.short = sessionStorage.getItem('dsb_note'); sessionStorage.removeItem('dsb_warn'); strikeShow(r.note); r.box = $('modal').textContent; $('modal').hidden = true;
          sessionStorage.removeItem('dsb_note'); SAVE_OFF = false; $('modal').hidden = true; CLOUD.banned = false;
          await banCheck(true); const m = $('modal'); r.ban = {on:CLOUD.banned, shown:!m.hidden, text:m.textContent, fb:!!document.getElementById('banFb'), stat:cloudStatusText()};
          m.hidden = true; await banCheck(true); r.again = !m.hidden;
          st = {ok:true, banned:false, strikes:0, max:2}; await banCheck(true); r.open = CLOUD.banned; cloudStatus('ok');
          r.calls = __calls.filter(c => c[0] === 'ban_state').length; return r; })()""")
        print(ok(r8['n0'] == '' and 'advarsel 1 av 2' in r8['n1'] and 'vurdering' in r8['n3'] and 'advarsel 2 av 2' in (r8['note'] or '') and 'endret utenfor spillet' in (r8['note'] or '') and r8['short'] is None and 'Advarsel' in (r8['box'] or '') and 'advarsel 2 av 2' in (r8['box'] or '')),
              'steg 180: the note of a save set back says the warning, in a box the player closes, and the one past the last warning says a person looks at it', {k: r8.get(k) for k in ('n0', 'n1', 'n3', 'note', 'short', 'box')})
        print(ok(r8['ban']['on'] is True and r8['ban']['shown'] and 'Kontoen er stengt' in r8['ban']['text'] and 'Tilbakemelding' in r8['ban']['text'] and r8['ban']['fb'] and 'stengt' in r8['ban']['stat']
                 and r8['again'] is False and r8['open'] is False and r8['calls'] == 3),
              'steg 180: a closed account is told once, with the way to appeal, and the status says the game is saved on the device only; opened again, it is not', {k: r8.get(k) for k in ('ban', 'again', 'open', 'calls')})
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
