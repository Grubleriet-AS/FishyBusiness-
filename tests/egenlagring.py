"""This device's own save lands while it takes the game back (ui/10f-cloud.js cloudReceive; klynge:ec3115b7, 01.01.2027). A page that
slept with the save to the account still on its way wakes, hears that another, silent device has the game, and takes it back by itself.
The claim lets the save through on the server, after the account's game was read or before the head is checked: the game read is then one
revision behind this page's own. That was read as an invalid answer: «Fikk ikke hentet spillet … Sjekk nettet», and SAVE_FETCH_FAILED in
the error list. Now the account is asked once more, and no card about the network comes up. An answer behind without a save of our own on
its way still stops the switch. Prints OK or FEIL."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import boot

# (the stand-in account of synctest.py, which runs its checks when it is imported: everything in it but that last line)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'synctest.py'), encoding='utf-8').read()
SYNC = {'__name__': 'synctest_stand_in'}
exec(compile(src[:src.rindex('asyncio.run(main())')], 'synctest.py', 'exec'), SYNC)
DB, TAB, bad, check, claim, device, put4 = (SYNC[k] for k in ('DB', 'TAB', 'bad', 'check', 'claim', 'device', 'put4'))

STATE = """()=>({retry:!!document.querySelector('#cgTransferRetry'), text:(document.getElementById('cloudGate') || {}).innerText || '',
  pick:!!document.querySelector('#cgHere'), held:TAB.held, rv:TAB.rv, cash:S.cash, stored:JSON.parse(saveRaw()).cash,
  fetch:Object.keys(CLOUD.errSeen || {}).filter(k => k.startsWith('SAVE_FETCH_FAILED:'))})"""
DONE = "!TAB.held || !!document.querySelector('#cgTransferRetry,#cgHere')"


async def own_save(br, mode):
    """mode: the save is answered before save_get is («get»), after save_head is («head»), or there is none and the answer is old («old»)"""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); }")
        await pg.wait_for_function("!CLOUD.saving")
        on_way, read, landed, answered = asyncio.Event(), asyncio.Event(), asyncio.Event(), asyncio.Event()
        async def put(route):
            b = json.loads(route.request.post_data); on_way.set()
            await read.wait(); r = put4(b); landed.set()       # (the server takes it after the claim and the read)
            if mode == 'head': await answered.wait(); await asyncio.sleep(0.5)
            await route.fulfill(status=200, content_type='application/json', body=json.dumps(r))
        async def get(route):
            row = {k: v for k, v in DB['row'].items() if not k.startswith('active_')}
            if mode == 'old': row['rev'] -= 1
            else:
                read.set(); await landed.wait()
                if mode == 'get': await pg.wait_for_function("TAB.rv === 2")
            await route.fulfill(status=200, content_type='application/json', body=json.dumps(row))
        async def head(route):
            await route.fallback(); answered.set()
        await pg.route('**/rpc/save_get', get, times=1)
        if mode != 'old':
            await pg.route('**/rpc/save_put4', put, times=1)
            await pg.route('**/rpc/save_head', head)
            await pg.evaluate("()=>{ S.cash=4200; save(); cloudSaveSoon(); }")
            await asyncio.wait_for(on_way.wait(), 30)
        # another device took the game while this one slept, and has been silent since
        claim({'device': 'phone', 'device_name': 'iPhone'}); DB['row']['active_at'] -= 120
        await pg.evaluate("()=>{ cloudBeat(true); }")
        await pg.wait_for_function("CLOUD.transferring")
        await pg.wait_for_function(DONE, timeout=90000)
        r = await pg.evaluate(STATE)
        if mode == 'old':
            check(r['retry'] and r['held'] and len(r['fetch']) == 1 and DB['row']['rev'] == 1 and not errs,
                  'an answer behind this page with no save of our own on its way still stops the switch', r)
        else:
            check(not r['retry'] and not r['fetch'] and not r['pick'] and not r['held'] and r['cash'] == r['stored'] == 4200 and r['rv'] == 2
                  and DB['row']['rev'] == 2 and DB['row']['summary']['cash'] == 4200 and not DB['hist'] and not DB['side'] and not errs,
                  'our own save lands during the take: the game goes on, no card (%s)' % mode, [r, DB['row']['rev'], DB['calls'][-12:], errs])
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for mode in ('get', 'head', 'old'):
            try: await own_save(br, mode)
            except Exception as e: check(False, 'the run went through (%s)' % mode, str(e)[:300])
        await br.close()
    print('errors:', bad)

asyncio.run(main())
