"""The sea's shaders through Direct3D 11 (ANGLE) on a Windows machine, one program per browser (a lost context or a dead GPU process
takes nothing else with it). Run by .github/workflows/d3d-sjo.yml on windows-latest; the sources come from tools/d3d/shadere.json
(tools/d3d/fang.py, caught from the game). Variants of the full sea's fragment shader take away one part at a time (minus_k) or put one
part back on the far pass's shader (plus_k), so the part Direct3D's compiler cannot take shows itself.
python tools/d3d/kompiler.py [filter] -> tools/d3d/ut/resultat.json, the translated sources in tools/d3d/ut/hlsl/."""
import asyncio, json, os, re, sys, time, threading, http.server, socketserver, functools
HERE = os.path.dirname(os.path.abspath(__file__)); UT = os.path.join(HERE, 'ut'); os.makedirs(os.path.join(UT, 'hlsl'), exist_ok=True)
S = {o['name']: o for o in json.load(open(os.path.join(HERE, 'shadere.json')))}
COND = re.compile(r'\n#(ifdef|ifndef|else|endif|if)([^\n]*)\n')

def far_blocks(fs):
    """The FAR conditionals in order: (start of the #ifdef/#ifndef line, kind)."""
    out, depth, stack = [], 0, []
    for m in COND.finditer(fs):
        k, arg = m.group(1), m.group(2).strip()
        if k in ('ifdef', 'ifndef', 'if'):
            stack.append((k, arg, m.start()))
            if arg == 'FAR': out.append((m.start(), k))
        elif k == 'endif': stack.pop()
    return out

def strip(fs, keep):
    """The fragment shader with the FAR conditionals not in keep forced to the far pass's branch."""
    bl = far_blocks(fs); res = fs
    for i in sorted(range(len(bl)), key=lambda i: -bl[i][0]):
        if i in keep: continue
        pos, k = bl[i]; line = '\n#' + k + ' FAR\n'
        assert res[pos:pos + len(line)] == line, (i, res[pos:pos + 30])
        res = res[:pos] + ('\n#if 0\n' if k == 'ifndef' else '\n#if 1\n') + res[pos + len(line):]
    return res

def variants():
    V = {}; mid = S['seamid_07']; full = S['sealvl0_07']; far = S['sealvl0_08']
    fs = mid['fs']; n = len(far_blocks(fs))
    V['mid_hel'] = {'vs': mid['vs'], 'fs': fs, 'what': 'the middle sea as the game links it (lite VS, full FS)'}
    V['mid_far'] = {'vs': mid['vs'], 'fs': '#version 300 es\n#define FAR\n' + fs.split('\n', 1)[1], 'what': 'lite VS with the far pass FS'}
    V['niva1'] = {'vs': far['vs'], 'fs': far['fs'], 'what': 'the old level 1 (NOSST full VS, FAR FS)'}
    V['full'] = {'vs': full['vs'], 'fs': full['fs'], 'what': 'the full sea, level 0'}
    V['mid_nofft'] = {'vs': mid['vs'], 'fs': '#version 300 es\n#define NOFFT\n' + fs.split('\n', 1)[1], 'what': 'middle sea without the FFT tiles in the FS'}
    # (block 8, the foam map, reads what block 6, the crests' grain up close, declares: they go and come together)
    NEED = {8: {6}}; USED = {6: {8}}
    for k in range(n):
        V['minus_%02d' % k] = {'vs': mid['vs'], 'fs': strip(fs, set(range(n)) - {k} - USED.get(k, set())), 'what': 'middle sea, FAR block %d taken away' % k}
        V['plus_%02d' % k] = {'vs': mid['vs'], 'fs': strip(fs, {k} | NEED.get(k, set())), 'what': 'far pass FS with FAR block %d put back' % k}
    return V

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

async def main():
    from playwright.async_api import async_playwright
    V = variants(); json.dump(V, open(os.path.join(HERE, 'varianter.json'), 'w'))
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    names = [k for k in V if flt in k]
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=HERE)); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    angle = os.environ.get('D3D_ANGLE', 'd3d11'); res = []
    async with async_playwright() as p:
        for nm in names:
            br = await p.chromium.launch(channel=os.environ.get('D3D_CHANNEL', 'chrome'), headless=os.environ.get('D3D_HEADED') != '1',
                args=['--use-angle=' + angle, '--ignore-gpu-blocklist', '--enable-privileged-webgl-extensions', '--enable-gpu'])
            pg = await br.new_page(); logs = []; pg.on('console', lambda m: logs.append(m.text[:300])); t0 = time.time()
            await pg.goto('http://127.0.0.1:%d/kompiler.html?v=%s' % (port, nm))
            R = None
            for _ in range(int(os.environ.get('D3D_WAIT', '150'))):
                try:
                    R = await pg.evaluate('window.__R && window.__R.fin ? window.__R : null')
                    if R: break
                except Exception as e:
                    R = {'err': 'side: ' + str(e)[:200]}; break
                await asyncio.sleep(1)
            if not R:
                try: R = await pg.evaluate('window.__R')
                except Exception as e: R = {'err': str(e)[:200]}
                R = dict(R or {}, timeout=True)
            try:
                H = await pg.evaluate('window.__HLSL || {}')
                for k, s in H.items(): open(os.path.join(UT, 'hlsl', '%s_%s.hlsl' % (nm, k)), 'w', encoding='utf-8').write(s)
            except Exception: pass
            R.update(name=nm, what=V[nm]['what'], secs=round(time.time() - t0, 1), console=logs[-5:], fs_len=len(V[nm]['fs']))
            res.append(R)
            print('%-12s link=%-7s ok=%-5s lost=%-5s secs=%-6s %s %s' % (nm, R.get('link'), R.get('ok_link'), R.get('lost') or bool(R.get('lostEvent')), R['secs'],
                  'TIMEOUT step=' + str(R.get('step')) if R.get('timeout') else '', (R.get('log_link') or R.get('log_fs') or R.get('err') or '')[:160].replace('\n', ' ')), flush=True)
            if nm == names[0]: print('GPU:', R.get('gpu'), 'gl2:', R.get('gl2'), 'debug_shaders:', R.get('dbgShaders'), flush=True)
            json.dump(res, open(os.path.join(UT, 'resultat.json'), 'w'), indent=1)
            try: await br.close()
            except Exception: pass
    srv.shutdown()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--list':
        for k, v in variants().items(): print(k, len(v['fs']), v['what'])
    else: asyncio.run(main())
