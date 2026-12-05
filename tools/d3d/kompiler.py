"""The sea's shaders through Direct3D 11 (ANGLE) on a Windows machine, one program per browser (a lost context or a dead GPU process
takes nothing else with it). Run by .github/workflows/d3d-sjo.yml, on the session branch at 43bd984 only on windows-latest; the sources come from tools/d3d/shadere.json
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
    # (rounds 1-4, 04.12.2026, with the sources from before the fix: block 4, the wake's normals, alone failed the link; one call of
    # wakeH in the FS killed the GPU process with a stack overflow (0xC00000FD) in Direct3D's compiler; wakeH with one return linked.
    # The source now has one return: what is left is to show that every sea program links, and every other program the game makes)
    for o in S.values():
        if o['name'] not in ('seamid_07', 'sealvl0_07', 'sealvl0_08'): V['prog_' + o['name']] = {'vs': o['vs'], 'fs': o['fs'], 'what': 'the game program ' + o['name']}
    # (round 5: the fixed source, one return, still dies with three calls: the branches in main after inlining. Variants)
    sys.path.insert(0, HERE); import wake_lean as WL
    W3 = 'wh=wakeH(P,1.0);float wx=wakeH(P+vec2(0.2,0.0),1.0);float wz=wakeH(P+vec2(0.0,0.2),1.0);'
    if fs.count(W3) == 1:
        V['g_1kall'] = {'vs': mid['vs'], 'fs': fs.replace(W3, 'wh=wakeH(P,1.0);float wx=wh;float wz=wh;'), 'what': 'fixed source, one call'}
        V['g_2kall'] = {'vs': mid['vs'], 'fs': fs.replace(W3, 'wh=wakeH(P,1.0);float wx=wakeH(P+vec2(0.2,0.0),1.0);float wz=wh;'), 'what': 'fixed source, two calls'}
        V['g_noouter'] = {'vs': mid['vs'], 'fs': fs.replace('float wakeH(vec2 P,float bow){float h=0.0;if(uWk3.w>=0.5){', 'float wakeH(vec2 P,float bow){float h=0.0;{'), 'what': 'fixed source, three calls, no outer if'}
        i = fs.find('float wakeH(vec2 P,float bow){')
        for nm, sel in (('g_lean', True), ('g_lean_if', False)):
            f2 = fs[:i] + WL.track(sel) + WL.HQ + fs[i:]
            V[nm] = {'vs': mid['vs'], 'fs': f2.replace(W3, WL.CALL), 'what': 'the lean wake: the track once, three heights from it (%s)' % ('selects' if sel else 'ifs')}
        V['g_lean_full'] = {'vs': full['vs'], 'fs': (full['fs'][:full['fs'].find('float wakeH(vec2 P,float bow){')] + WL.track(True) + WL.HQ + full['fs'][full['fs'].find('float wakeH(vec2 P,float bow){'):]).replace(W3, WL.CALL), 'what': 'the full sea with the lean wake'}
    V['mid_far_pass'] = {'vs': S['seamid_08']['vs'], 'fs': S['seamid_08']['fs'], 'what': 'the middle sea far pass'}
    return V

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

async def main():
    from playwright.async_api import async_playwright
    V = variants(); json.dump(V, open(os.path.join(HERE, 'varianter.json'), 'w'))
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    names = [k for k in V if re.search(flt, k)]
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=HERE)); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    angle = os.environ.get('D3D_ANGLE', 'd3d11'); res = []
    async with async_playwright() as p:
        for nm in names:
            clog = os.path.join(UT, 'chrome-%s.log' % nm)
            br = await p.chromium.launch(channel=os.environ.get('D3D_CHANNEL', 'chrome'), headless=os.environ.get('D3D_HEADED') != '1',
                args=['--use-angle=' + angle, '--ignore-gpu-blocklist', '--enable-privileged-webgl-extensions', '--enable-gpu',
                      '--enable-logging', '--v=0', '--log-file=' + clog])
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
            if os.environ.get('D3D_DUMP') and re.search(os.environ['D3D_DUMP'], nm):
                import gzip, base64
                for k in ('fs', 'vs'):
                    f = os.path.join(UT, 'hlsl', '%s_%s.hlsl' % (nm, k))
                    if os.path.exists(f):
                        b = base64.b64encode(gzip.compress(open(f, 'rb').read(), 9)).decode()
                        print('HLSL %s %s %d' % (nm, k, len(b))); [print('H|' + b[i:i + 4000]) for i in range(0, len(b), 4000)]; print('HLSL-END')
            R.update(name=nm, what=V[nm]['what'], secs=round(time.time() - t0, 1), console=logs[-5:], fs_len=len(V[nm]['fs']))
            res.append(R)
            print('%-12s link=%-7s ok=%-5s lost=%-5s secs=%-6s %s %s' % (nm, R.get('link'), R.get('ok_link'), R.get('lost') or bool(R.get('lostEvent')), R['secs'],
                  'TIMEOUT step=' + str(R.get('step')) if R.get('timeout') else '', (R.get('log_link') or R.get('log_fs') or R.get('err') or '')[:160].replace('\n', ' ')), flush=True)
            if R.get('log_link') or R.get('log_fs'): print('   log:', (R.get('log_link') or '')[:600].replace('\n', ' | '), (R.get('log_fs') or '')[:300].replace('\n', ' | '), flush=True)
            if nm == names[0]: print('GPU:', R.get('gpu'), 'gl2:', R.get('gl2'), 'debug_shaders:', R.get('dbgShaders'), flush=True)
            json.dump(res, open(os.path.join(UT, 'resultat.json'), 'w'), indent=1)
            try: await br.close()
            except Exception: pass
            try:
                A = [l.rstrip() for l in open(clog, encoding='utf-8', errors='replace')]; keep = set()
                for i, l in enumerate(A):
                    if 'HLSLCompiler' in l: keep.update(range(i, min(i + 12, len(A))))
                    elif re.search(r'GPU process|exit_code|lost|X[0-9]{4}', l): keep.add(i)
                for i in sorted(keep)[-40:]: print('   chrome:', A[i][:500])
            except Exception as e: print('   chrome log:', e)
    srv.shutdown()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--list':
        for k, v in variants().items(): print(k, len(v['fs']), v['what'])
    else: asyncio.run(main())
