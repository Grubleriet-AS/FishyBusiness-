"""The pages the baking of the fairway net runs in (led.py): the built game with the whole coast, no 3D, and led.js in it. A list of
jobs is worked through a page at a time, a line of JSON a job to a file, and a job the file has is not done again; the page is opened
afresh every few jobs (it would hold the whole coast), and after one that failed."""
import asyncio, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tests'))


def lines(path):
    return [json.loads(l) for l in open(path, encoding='utf-8')] if os.path.exists(path) else []


async def _part(p, js, runs, path, flags, fresh, secs, name, of, errs, setup):
    from _env import GAME, boot
    br = await p.chromium.launch(); pg = None; n = 0; t0 = time.time()

    async def page():
        q = await (await br.new_context(viewport={'width': 1000, 'height': 700})).new_page(); q.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(q, GAME + ('' if 'no3d' in GAME else ',no3d') + flags); await q.evaluate("() => { TAB.held = true; }")
        await q.evaluate(open(os.path.join(HERE, 'led.js'), encoding='utf-8').read() + ';0')
        if setup: await q.evaluate(setup)
        return q
    # (the next few jobs of the shared list: near one another along the coast, and no part waits for another's share)
    while runs:
        for key, arg in runs.pop(0):
            for go in range(3):
                try:
                    if pg is None or (n and n % fresh == 0 and go == 0):
                        if pg: await pg.context.close()
                        pg = await page()
                    r = await asyncio.wait_for(pg.evaluate(js, arg), secs); break
                except Exception as e:
                    r = {'feil': (str(e) or type(e).__name__)[:200]}
                    try: await pg.context.close()
                    except Exception: pass
                    pg = None
            n += 1
            with open(path, 'a', encoding='utf-8') as f: f.write(json.dumps({'k': key, 'r': r}, ensure_ascii=False, separators=(',', ':')) + '\n')
            if n % 200 == 0: print('%s: %d av %d, %.0f min' % (name, n, of, (time.time() - t0) / 60), flush=True)
    await br.close()


# jobs: [(key, argument)], in the order they lie along the coast; js: the function each is given to; at once in `par` browsers
def work(js, jobs, path, par=2, flags=',dybde2', fresh=120, secs=240, setup=None):
    os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec')); path = os.path.abspath(path)
    had = {l['k'] for l in lines(path) if not (isinstance(l['r'], dict) and l['r'].get('feil'))}; jobs = [j for j in jobs if j[0] not in had]; errs = []
    if not jobs: return lines(path)

    async def go():
        from playwright.async_api import async_playwright
        m = max(1, min(60, -(-len(jobs) // (par * 8)))); runs = [jobs[i:i + m] for i in range(0, len(jobs), m)]
        async with async_playwright() as p: await asyncio.gather(*[_part(p, js, runs, path, flags, fresh, secs, 'side %d' % (i + 1), len(jobs), errs, setup) for i in range(min(par, len(runs)))])
    asyncio.run(go())
    if errs: print('sidefeil:', sorted(set(errs))[:5])
    return lines(path)
