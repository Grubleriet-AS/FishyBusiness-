"""The leaderboard a long way down (issue #1084; ui/10h-world.js worldTop and worldTopMore, ui/phone/09-vaer-post-salg-redning.js). The
server is stubbed in the page with 2000 skippers whose names carry the answer's version. «Vis flere» stops at WTOP_MAX rows (500) with a
line that says so; when the first page comes again, the rows further down come again with it, so none keeps the place it had before;
and an answer that changed nothing draws nothing again. Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


STUB = """(() => { window.__V = 1; window.__pages = [];
  const all = () => Array.from({length:2000}, (_, i) => ({rank:i + 1, hid:'h' + String((i * 7919 + __V * 13) % 2000).padStart(9, '0'), user:'Skipper ' + (i + 1) + ' v' + __V, boat:'Båt ' + (i + 1), kg:100000 - i * 10, kr:0, f:null, me:false, port:'finnsnes', company:''}));
  window._real = cloudRpc;
  window.cloudRpc = async (fn, a) => { if (fn !== 'top_list') return null; window.__pages.push(a.off == null ? 'first' : a.off + '+' + a.n);
    if (a.off != null && window.__slow) await new Promise(r => setTimeout(r, window.__slow));
    if (a.off != null && window.__fail != null && a.off >= window.__fail){ window.__fails = (window.__fails || 0) + 1; throw new Error('top_list 503'); }
    const r = all(); return {kind:a.kind || 'kg', grp:a.grp || 'open', rows:a.off == null ? r.slice(0, 20) : r.slice(a.off, a.off + Math.min(a.n, 100)), off:a.off || 0, mine:{rank:1500, kg:50}, n:2000}; };
  CLOUD.on = true; CLOUD.user = {id:'me', email:'me@x.no'}; CLOUD.guest = false; for (const k in WTOP) delete WTOP[k]; WTOP_NEW.off = 0;
  window.NREND = 0; const r0 = PHONE.render; PHONE.render = () => { NREND++; return r0(); }; })()"""
ROWS = "() => [...document.querySelectorAll('#phone table.pf-top tr.pf-tap')].map(t => ({rank:+t.querySelector('td').textContent, txt:t.textContent}))"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(STUB)
        await pg.evaluate("() => { PHONE.show(true); PHONE.open('salg'); }"); await pg.wait_for_timeout(500); await pg.evaluate("() => PHONE.render()"); await pg.wait_for_timeout(200)
        # «Vis flere» until it stops: at most 500 rows, and a line that says the list shows the first 500
        for _ in range(30):
            more = await pg.evaluate("() => { const m = document.querySelector('#phone .pf-more'); if (m && WTOP_CUR) worldTopMore(WTOP_CUR); return !!m; }")
            if not more: break
            await pg.wait_for_timeout(150); await pg.evaluate("() => PHONE.render()"); await pg.wait_for_timeout(100)
        rows = await pg.evaluate(ROWS)
        end = await pg.evaluate("() => { const e = document.querySelector('#phone .pf-end'); return {end:e ? e.innerText : null, more:!!document.querySelector('#phone .pf-more')}; }")
        check(len(rows) == 500 and end['more'] is False and end['end'] and '500' in end['end'], 'lista stopper på 500 rader med en linje om det', {'rows': len(rows), **end})
        # the first page again (a new answer, version 2): every row shown is of the new answer, and the places run 1, 2, 3 …
        await pg.evaluate("() => { window.__V = 2; window.__pages = []; WTOP_CUR.at = 0; PHONE.render(); }"); await pg.wait_for_timeout(1500)
        rows2 = await pg.evaluate(ROWS)
        stale = [r['rank'] for r in rows2 if ' v2' not in r['txt']]
        pages = await pg.evaluate("() => window.__pages.slice()")
        check(len(rows2) == 500 and not stale and all(r['rank'] == i + 1 for i, r in enumerate(rows2)), 'etter en ny henting har ingen rad en gammel plassering', {'rows': len(rows2), 'gamle': len(stale), 'forste_gamle': stale[:3], 'sider': pages})
        # the same answer again: nothing drawn again
        nr = await pg.evaluate("""(async () => { NREND = 0; const q = WTOP_CUR.q; WTOP_CUR.at = 0; worldTop(q.w, q.grp, q.kind); await new Promise(r => setTimeout(r, 1200)); return NREND; })()""")
        check(nr == 0, 'samme svar igjen tegner ingenting på nytt', nr)
        # a page that fails while the rows further down come again (the check of PR #1090): one call fails and no more are sent (each
        # failure doubles the wait before top_list is asked again), and the rows past it go rather than stand with their old places
        f = await pg.evaluate("""(async () => { window.__V = 3; window.__pages = []; window.__fail = 120; window.__fails = 0; WTOP_CUR.at = 0; PHONE.render();
          await new Promise(r => setTimeout(r, 1500)); return {fails:window.__fails, pages:window.__pages.slice()}; })()""")
        rows3 = await pg.evaluate(ROWS)
        stale3 = [r['rank'] for r in rows3 if ' v3' not in r['txt']]
        check(f['fails'] == 1 and len(rows3) == 120 and not stale3, 'en side som feiler: ett kall feiler, ingen flere sendes, og radene etter den går bort', {'rows': len(rows3), 'gamle': len(stale3), **f})
        # the list cut short by that failure can grow again (Codex on PR #1090: the end flag set by the last page under the cap stood,
        # so «Vis flere» was gone and the list stayed at 120 rows of 2000)
        mo = await pg.evaluate("() => ({ok:worldTopMoreOk(WTOP_CUR), end:!!WTOP_CUR.end, more:!!document.querySelector('#phone .pf-more')})")
        check(mo == {'ok': True, 'end': False, 'more': True}, 'lista som ble kortere av feilen, kan hentes videre med «Vis flere»', mo)
        # «Vis flere» while the first page comes again: asked once it is back, so no row it brings is lost under the new answer
        g = await pg.evaluate("""(async () => { const z = ms => new Promise(r => setTimeout(r, ms)); window.IntersectionObserver = undefined; window.__fail = null;
          window.__V = 4; for (const k in WTOP) delete WTOP[k]; PHONE.render(); await z(500); for (let i = 0; i < 2; i++){ worldTopMore(WTOP_CUR); await z(300); }
          const n0 = WTOP_CUR.data.rows.length; window.__V = 5; window.__slow = 400; WTOP_CUR.at = 0; PHONE.render(); worldTopMore(WTOP_CUR);
          await z(2500); window.__slow = 0; const rows = WTOP_CUR.data.rows; return {n0, n:rows.length, gamle:rows.filter(r => !/ v5$/.test(r.user)).length}; })()""")
        check(g == {'n0': 220, 'n': 320, 'gamle': 0}, '«Vis flere» mens første side hentes på nytt: ingen rader mistes, og alle er fra det nye svaret', g)
        await pg.evaluate("() => { window.cloudRpc = window._real; CLOUD.on = false; CLOUD.user = null; }")
        check(errs == [], 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
