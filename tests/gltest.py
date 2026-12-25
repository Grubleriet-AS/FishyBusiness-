"""The software renderer of the 3D tests, chosen in one place (#405, 20.12.2026; tests/_env.py gl_args and KYST_GL).
1. gl_args: without KYST_GL a test's arguments are untouched; with it, a test that asked for a software renderer gets that
   renderer's flags and keeps its other arguments in their order; a test that asked for none (no 3D) gets none.
2. The browser started as a 3D test starts it draws with the renderer asked for: SwiftShader by default, llvmpipe with
   KYST_GL=mesa. With KYST_GL set, _env writes one «gl:» line with the renderer the browser got.
3. An unknown KYST_GL stops the test before it starts a browser.
5. A 3D test that starts the browser without flags of its own (saytest, chunkstart and four more of the 108) gets the renderer
   chosen and checked too (Jonas on PR #889, 21.12.2026: they drew with SwiftShader under KYST_GL=mesa, and no line said so).
4. run.py's rule for a silent test (dbg23o must print nothing): the renderer's line does not count, a FEIL line and anything else do.
Seen red: with GL_FLAGS['mesa'] set to SwiftShader's flags, KYST_GL=mesa gives «FEIL gl: ba om mesa, fikk … SwiftShader» from _env
and a red check 2 here; with the swap in gl_args taken out, check 1 is red.
Prints OK or FEIL per check."""
from _env import GL, GL_FLAGS, GL_SAYS, GL_ASK, gl_args, HERE
import asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright

SWIFT = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']

# what a test does, cut down to the start of the browser and the question of what it draws with (%s: the arguments of launch)
PROBE = """
import asyncio, _env
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(%s)
        pg = await br.new_page(); print('FIKK ' + await pg.evaluate(_env.GL_ASK), flush=True)
        await br.close()
asyncio.run(main())
"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''), flush=True)


async def main():
    both = SWIFT + ['--disable-gpu-compositing', '--enable-precise-memory-info']
    check(gl_args(both, '') == both and gl_args(None, '') == [] and gl_args(['--disable-gpu-compositing'], '') == ['--disable-gpu-compositing'], '1. without KYST_GL the arguments are untouched')
    check(gl_args(both, 'mesa') == ['--disable-gpu-compositing', '--enable-precise-memory-info', '--use-angle=gl-egl', '--ignore-gpu-blocklist'],
          '1. with mesa a 3D test gets Mesa\'s flags and keeps its other arguments in their order', gl_args(both, 'mesa'))
    check(gl_args(['--disable-gpu-compositing', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'], 'mesa') == ['--disable-gpu-compositing', '--use-angle=gl-egl', '--ignore-gpu-blocklist'],
          '1. the older flag (--use-gl=swiftshader) is swapped too')
    check(gl_args(['--disable-gpu-compositing'], 'mesa') == ['--disable-gpu-compositing'] and gl_args(None, 'mesa') == [] and gl_args(['--ignore-gpu-blocklist'], 'mesa') == ['--ignore-gpu-blocklist'],
          '1. a test without 3D that asked for no software renderer gets none')
    check(gl_args(both, 'swiftshader') == ['--disable-gpu-compositing', '--enable-precise-memory-info'] + SWIFT, '1. swiftshader asked for by name gives SwiftShader\'s flags')
    check(not any('swiftshader' in a for a in GL_FLAGS['mesa']) and sorted(GL_SAYS) == sorted(GL_FLAGS), '1. Mesa\'s flags name no SwiftShader, and each renderer has the name the browser says')

    # 5. a 3D test that starts the browser without flags of its own (saytest: only --disable-gpu-compositing; chunkstart: launch()
    # with nothing) is started as such a test in a process of its own, with KYST_GL=mesa: as a 3D test (KYST_LITE=0, and with
    # KYST_LITE unset, a test run by hand) it draws with Mesa and says so; as a test without 3D (KYST_LITE=1) it is left alone
    for kall, navn in (("args=['--disable-gpu-compositing']", 'saytest'), ('', 'chunkstart')):
        for lite, d3 in (('0', True), (None, True), ('1', False)):
            env = dict(os.environ, KYST_GL='mesa'); env.pop('KYST_LITE', None)
            if lite is not None: env['KYST_LITE'] = lite
            r = subprocess.run([sys.executable, '-c', PROBE % kall], cwd=HERE, env=env, capture_output=True, text=True, timeout=120)
            ut = r.stdout + r.stderr; linjer = [l for l in ut.splitlines() if l.startswith(('   gl: ', 'FEIL gl:'))]
            fikk = next((l[5:] for l in ut.splitlines() if l.startswith('FIKK ')), '')
            if d3: check('llvmpipe' in fikk and len(linjer) == 1 and linjer[0].startswith('   gl: ') and 'llvmpipe' in linjer[0],
                         '5. started as %s starts it (KYST_LITE %s), a 3D test draws with Mesa and its log says so' % (navn, lite), ut[-200:])
            else: check(not linjer and 'llvmpipe' not in fikk and fikk != '', '5. started as %s starts it, a test without 3D (KYST_LITE 1) is left alone' % navn, ut[-200:])
    check(gl_args(['--disable-gpu-compositing'], 'mesa', True) == ['--disable-gpu-compositing', '--use-angle=gl-egl', '--ignore-gpu-blocklist'] and gl_args(None, 'mesa', True) == GL_FLAGS['mesa']
          and gl_args(None, '', True) == [] and gl_args(['--ignore-gpu-blocklist'], 'swiftshader', True) == SWIFT, '5. gl_args: a 3D test without flags of its own gets the renderer\'s; without KYST_GL nothing')

    import run as R
    check(R.stille('') and R.stille('   gl: ANGLE (Mesa, llvmpipe (LLVM 22.1.2 256 bits), OpenGL ES 3.2)\n') and not R.stille('FEIL gl: ba om mesa, fikk SwiftShader\n')
          and not R.stille('   gl: ANGLE (Mesa)\nen linje til\n') and not R.stille('x   gl: y\n'), '4. the renderer\'s line is not output of the test\'s own (dbg23o stays silent with it); anything else is')

    want = GL or 'swiftshader'
    async with async_playwright() as p:
        br = await p.chromium.launch(args=SWIFT)
        pg = await br.new_page(); got = await pg.evaluate(GL_ASK)
        check(GL_SAYS[want].lower() in got.lower(), '2. started as a 3D test starts it, the browser draws with ' + want, got)
        await br.close()

    r = subprocess.run([sys.executable, '-c', 'import _env'], cwd=HERE, env=dict(os.environ, KYST_GL='tull'), capture_output=True, text=True)
    check(r.returncode != 0 and 'KYST_GL=tull' in (r.stdout + r.stderr), '3. an unknown KYST_GL stops the test', (r.stdout + r.stderr)[-120:])

asyncio.run(main())
