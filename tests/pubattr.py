"""The pub's colours on a graphics driver that numbers the shader's inputs another way (tilbakemelding #1802, 29.12.2026: the walls, the
floor, the bar and the stools bright green and black, the people and the buttons right). WebGL leaves the numbers of a program's inputs to
the driver when the page does not say them (bindAttribLocation before the link). The pub sent its colours to number 1 and its paint data
(zone, share of the fire's light) to number 2 without saying which was which; a driver that swaps the two draws the paint data as colour.
SwiftShader numbers them in the order they are declared, so the driver is stood in for here: at the link, the inputs the page has not
numbered itself get the numbers after the first in the opposite order. This shows what such a driver does, not that the player's phone is one.
Checks: the pub's picture on both, in portrait and landscape: warm wood (more red than green), as good as no bright green, and the same mean
colour on both drivers. KYST_SHOT=<folder> keeps the pictures. Prints OK or FEIL."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import GAME3D_MIN, boot


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


DRIVER = """(() => { const G = WebGLRenderingContext.prototype, bind = G.bindAttribLocation, link = G.linkProgram, said = new WeakMap(); window.__snudd = 0;
  G.bindAttribLocation = function(p, i, n){ if (!said.has(p)) said.set(p, new Map()); said.get(p).set(n, i); return bind.call(this, p, i, n); };
  G.linkProgram = function(p){ const vs = this.getAttachedShaders(p).find(s => this.getShaderParameter(s, this.SHADER_TYPE) === this.VERTEX_SHADER);
    const own = said.get(p) || new Map(), names = [...this.getShaderSource(vs).matchAll(/attribute\\s+\\w+\\s+(\\w+)/g)].map(m => m[1]);
    const free = names.filter(n => !own.has(n)), nums = names.map((_, i) => i).filter(i => ![...own.values()].includes(i));
    if (free.length > 2 && !own.size){ [free[0], ...free.slice(1).reverse()].forEach((n, k) => bind.call(this, p, nums[k], n)); window.__snudd++; }
    return link.call(this, p); }; })()"""
# the room's picture in the frame it is drawn: the mean colour, and the share of pixels far more green than red and blue
LOOK = """() => new Promise(done => { const cv = document.querySelector('#pub3 canvas'); let k = 0;
  const f = () => { if (++k < 4) return requestAnimationFrame(f); const c = document.createElement('canvas'); c.width = 200; c.height = 200; const g = c.getContext('2d'); g.drawImage(cv, 0, 0, 200, 200);
    const d = g.getImageData(0, 0, 200, 200).data, m = [0, 0, 0]; let gr = 0; for (let i = 0; i < d.length; i += 4){ for (let j = 0; j < 3; j++) m[j] += d[i + j] / 40000; if (d[i + 1] > 60 && d[i + 1] > 1.5 * d[i] && d[i + 1] > 1.5 * d[i + 2]) gr++; }
    done({snitt:m.map(v => Math.round(v)), gronn:+(gr / 400).toFixed(1)}); };
  requestAnimationFrame(f); })"""


async def main():
    out = os.environ.get('KYST_SHOT'); seen = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        for drv in ('vanlig', 'snudd'):
            pg = await (await b.new_context(viewport={'width': 800, 'height': 1280}, has_touch=True)).new_page(); errs = []
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
            if drv == 'snudd': await pg.add_init_script(DRIVER)
            await boot(pg, GAME3D_MIN)
            await pg.wait_for_function("typeof MODELS === 'undefined' || MODELS.done", timeout=120000)
            await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4);
              const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); if (G3.isActive()) G3.show(false); G3.quality('low'); })()""")
            await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})")
            for fmt, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
                await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(2500)
                s = await pg.evaluate(LOOK); seen[drv, fmt] = s; m = s['snitt']
                if out: await pg.screenshot(path=os.path.join(out, f'{drv}-{fmt}.jpg'), type='jpeg', quality=70)
                check(await pg.evaluate("PUB3.isOpen()") and m[0] > m[1] > 5 and s['gronn'] < 2, f'{drv} driver, {fmt}: rommet er varmt treverk, ikke grønt', s)
                if drv == 'snudd': a = seen['vanlig', fmt]['snitt']; check(max(abs(x - y) for x, y in zip(a, m)) <= 6, f'{fmt}: samme farger som på en vanlig driver', [a, m])
            if drv == 'snudd': print('programmer driveren nummererte selv:', await pg.evaluate('window.__snudd'))
            check(errs == [], f'{drv} driver: sidefeil', errs[:5])
            await pg.close()
        await b.close()

asyncio.run(main())
