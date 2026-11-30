"""Reading a Blob made in the page on iOS (klynge:8dead4b1, 30.11.2026): WebKit reads a Blob's stream through its blob loader, and on
iPhones that read can fail with «NotReadableError: The I/O read operation failed.» (most often as the page goes to the background, when
the cloud save is made). The game made the cloud save's code (saveCode), read a save code (codeRead) and inflated the roads, the fine
coast and the buildings through new Blob([...]).stream(), so each such read failed: the save did not go up, or the roads, the coast or
the buildings were left out, and the raw error went to the error list. Here every Blob stream fails as WebKit's does; the save code must
still be made and read back, FINE, ROADS and the 3D view's buildings must come in, and no «I/O read» line may reach console.error.
Seen red on the working branch before the fix. Prints OK or FEIL per check."""
from _env import GAME3D_MIN, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''), flush=True)


# every stream of a Blob fails as WebKit's blob loader does when the read cannot be made; console.error is watched for the message
FAIL = """(() => { window.__io = 0; window.__ioErr = [];
  Blob.prototype.stream = function(){ window.__io++; return new ReadableStream({pull(c){ c.error(new DOMException('The I/O read operation failed.', 'NotReadableError')); }}); };
  const ce = console.error; console.error = function(...a){ try { const s = a.map(x => String(x)).join(' '); if (/I\\/O read/.test(s)) window.__ioErr.push(s.slice(0, 200)); } catch (e){} return ce.apply(console, a); };
})();"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page()
        perr = []
        pg.on('pageerror', lambda e: perr.append(str(e)))
        await pg.add_init_script(FAIL)
        await boot(pg, GAME3D_MIN)
        code = await pg.evaluate("(async () => { try { const c = await saveCode(); if (!c) return {err:'no code'}; const r = await codeRead(c); return {ok:/^KYST2:/.test(c), v:r.o.v, n:r.raw.length}; } catch (e){ return {err:String(e)}; } })()")
        check(bool(code.get('ok')) and code.get('v') == 2, 'the cloud save\'s code is made and read back although Blob streams fail', code)
        try:
            await pg.wait_for_function("FINE !== null && ROADS !== null", timeout=30000)
        except Exception:
            pass
        geo = await pg.evaluate("({fine:FINE ? FINE.length : null, roads:ROADS ? ROADS.length : null})")
        check(bool(geo['fine']) and bool(geo['roads']), 'the fine coast and the roads come in', geo)
        try:
            await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive() && G3._debug && G3._debug.BLD", timeout=240000)
        except Exception:
            pass
        bld = await pg.evaluate("typeof G3 !== 'undefined' && G3._debug && G3._debug.BLD ? G3._debug.BLD.n : null")
        check(bool(bld), 'the 3D view\'s buildings come in', bld)
        n, errs = await pg.evaluate('[window.__io, window.__ioErr]')
        check(not errs, 'no «I/O read» error reaches console.error', {'streams': n, 'errors': errs})
        print('sidefeil', perr)
        await br.close()

asyncio.run(main())
