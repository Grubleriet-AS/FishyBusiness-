// The load test of the VHF talk relay (steg 208, VHF2; docs/planer/vhf-tale.md V2, tools/server/vhf/server.mjs). Run by hand, never
// from run.py:
//
//   node tests/lasttest_vhf.mjs                          # the relay on this machine, 2 000 listeners, 50 overs at once, 60 s
//   node tests/lasttest_vhf.mjs --n 4000 --senders 100   # more
//
// --senders places (default 50) lie on a grid over the coast's frame, farther apart than the range (30 nm), so that each may hold
// channel 16 in her own area and all of them talk at once. Round each place --n / --senders listeners (default 40 each, 2 000 in
// all) within 25 nm, so some hear her clear and some with crackle; a share of them (--noopus, default 0.1) cannot play Opus, so
// every sender is asked for ADPCM too and sends both, the heaviest case. Every client reports its position once a second, as the
// game will. The senders talk without a break: overs of 25 s with half a second between, a frame every 60 ms (Opus 96 bytes, ADPCM
// 249, as VHFA makes them). The frame carries the time it was sent, so each listener measures the delay without a clock on the relay,
// and the frames' numbers show what was lost on the way.
// It measures, for --secs seconds after a ramp: the relay's CPU (one core = 100 %) and memory, frames and bytes out a second (the
// traffic the server sends), the delay from sending to hearing, the frames lost, and the relay's own counts (/stats: slow, capt,
// busy). The clients run in worker threads (--workers, default 3), so they are not what holds the relay back; the relay is one
// Node process, as on the server. The result goes to tests/out/lasttest/vhf-<time>.json and a summary to the terminal.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { spawn, execSync } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import net from 'node:net';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.dirname(HERE), VDIR = path.join(ROOT, 'tools', 'server', 'vhf');
const NM = 1.852, FR_MS = 60, OVER_S = 25;

function args(){
  const a = process.argv.slice(2), o = {n:2000, senders:50, secs:60, ramp:10, workers:3, noopus:0.1, seed:208};
  for (let i = 0; i < a.length; i++){ const k = a[i].replace(/^--/, ''); if (k in o) o[k] = +a[++i]; }
  return o;
}
function rng(seed){ let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const ticket = (key, id) => {
  const pay = 'V1.' + id + '.1.0.' + (Math.floor(Date.now() / 1000) + 240) + '.' + crypto.randomBytes(8).toString('hex');
  return pay + '.' + crypto.createHmac('sha256', key).update(pay).digest('hex');
};
const freePort = () => new Promise(res => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const pct = (h, q) => { let tot = 0; for (const v of h) tot += v; if (!tot) return null; let k = 0; const want = tot * q; for (let i = 0; i < h.length; i++){ k += h[i]; if (k >= want) return i; } return h.length - 1; };

// the places: a grid over the frame (x 300-1000 km, y 50-1400 km), 150 km and more apart, so no two senders share an area
function people(o){
  const r = rng(o.seed), P = [], cols = Math.ceil(Math.sqrt(o.senders / 2)), rows = Math.ceil(o.senders / cols), per = Math.floor(o.n / o.senders);
  let k = 0;
  for (let s = 0; s < o.senders; s++){
    const px = 300 + (s % cols) * (700 / Math.max(1, cols - 1)), py = 50 + Math.floor(s / cols) * (1350 / Math.max(1, rows - 1));
    P.push({i:k, id:(k++).toString(16).padStart(10, '0'), place:s, send:true, opus:true, x:px, y:py});
    for (let j = 0; j < per; j++){
      const a = r() * 2 * Math.PI, d = Math.sqrt(r()) * 25 * NM;
      P.push({i:k, id:(k++).toString(16).padStart(10, '0'), place:s, send:false, opus:r() >= o.noopus, x:px + Math.cos(a) * d, y:py + Math.sin(a) * d});
    }
  }
  return P;
}

async function main(){
  const o = args(), t0 = Date.now();
  if (!fs.existsSync(path.join(VDIR, 'node_modules', 'ws'))) execSync('npm ci --no-audit --no-fund', {cwd:VDIR, stdio:'inherit'});
  const key = crypto.randomBytes(32).toString('hex'), port = await freePort();
  const relay = spawn(process.execPath, [path.join(VDIR, 'server.mjs')], {cwd:VDIR, stdio:['ignore', 'pipe', 'pipe'],
    env:{...process.env, VHF_SECRET:key, VHF_PORT:String(port), VHF_HOST:'127.0.0.1', VHF_ORIGINS:'https://detstorebla.no', VHF_PER_IP:String(o.n + o.senders + 100), VHF_MAX:String(Math.max(6000, o.n + o.senders + 100))}});
  relay.stderr.on('data', d => process.stderr.write('relay: ' + d));
  await new Promise((res, rej) => { relay.stdout.on('data', d => { if (/listening/.test(String(d))) res(); }); relay.on('exit', c => rej(new Error('relay exited ' + c))); });
  const url = 'ws://127.0.0.1:' + port + '/vhf', statsUrl = 'http://127.0.0.1:' + port + '/stats';
  const P = people(o);
  console.log('lasttest_vhf: the relay on this machine (pid ' + relay.pid + '), ' + (P.length - o.senders) + ' listeners, ' + o.senders + ' senders talking at once, ' +
    Math.round(o.noopus * 100) + ' % without Opus, ' + o.secs + ' s after ' + o.ramp + ' s ramp');
  const startAt = Date.now() + 500, measureAt = startAt + o.ramp * 1000, endAt = measureAt + o.secs * 1000;
  const W = [], agg = [], per = Math.ceil(P.length / o.workers);
  // (a place's sender and her listeners go to the same worker, so the lost frames are counted against her own numbers)
  const byW = Array.from({length:o.workers}, () => []);
  for (const p of P) byW[p.place % o.workers].push({...p, t:ticket(key, p.id)});
  for (let w = 0; w < o.workers; w++){
    if (!byW[w].length) continue;
    const wk = new Worker(fileURLToPath(import.meta.url), {workerData:{url, people:byW[w], startAt, measureAt, endAt}});
    wk.on('message', m => { agg[w] = m; }); wk.on('error', e => console.error('worker', e)); W.push(wk);
  }
  const cpu = [], rss = [], stats = []; let last = null;
  const tick = (process.env.CLK_TCK && +process.env.CLK_TCK) || 100;
  const sample = setInterval(async () => {
    const now = Date.now();
    if (fs.existsSync('/proc/' + relay.pid + '/stat')){
      const f = fs.readFileSync('/proc/' + relay.pid + '/stat', 'utf8').split(') ')[1].split(' '), j = (+f[11] + +f[12]) / tick;
      if (last && now >= measureAt && now <= endAt) cpu.push(100 * (j - last.j) / ((now - last.t) / 1000));
      last = {j, t:now};
      const m = /VmRSS:\s+(\d+)/.exec(fs.readFileSync('/proc/' + relay.pid + '/status', 'utf8')); if (m && now >= measureAt) rss.push(+m[1] / 1024);
    }
    if (now >= measureAt - 1000 && now <= endAt + 1000){ try { const s = await (await fetch(statsUrl)).json(); stats.push({t:Date.now(), ...s}); } catch (e){} }
  }, 1000);
  const prog = setInterval(() => {
    const s = sum(agg), el = (Date.now() - measureAt) / 1000;
    if (el < 0) return console.log('  … connected ' + s.open + '/' + P.length + (s.fail ? ', refused ' + s.fail : ''));
    console.log('  ' + Math.round(el) + ' s: ' + s.open + ' open, heard ' + Math.round(s.recv / Math.max(1, el)) + ' frames/s, delay p50 ' + pct(s.hist, 0.5) + ' ms p99 ' + pct(s.hist, 0.99) +
      ' ms, lost ' + s.lost + (cpu.length ? ', relay CPU ' + Math.round(cpu[cpu.length - 1]) + ' %' : ''));
  }, 15000);
  await new Promise(res => setTimeout(res, endAt - Date.now() + 2000));
  clearInterval(sample); clearInterval(prog);
  for (const w of W) w.postMessage('stop');
  await new Promise(res => setTimeout(res, 1500));
  const s = sum(agg), secs = o.secs;
  const st0 = stats.find(x => x.t >= measureAt), st1 = [...stats].reverse().find(x => x.t <= endAt + 500);
  const dt = st0 && st1 ? (st1.t - st0.t) / 1000 : 0, d = k => dt ? (st1[k] - st0[k]) / dt : null;
  const sorted = a => [...a].sort((p, q) => p - q), q = (a, f) => a.length ? +sorted(a)[Math.min(a.length - 1, Math.floor(a.length * f))].toFixed(1) : null;
  const R = {when:new Date(t0).toISOString(), listeners:P.length - o.senders, senders:o.senders, noopus:o.noopus, secs, workers:W.length,
    open:s.open, refused:s.fail, closeCodes:s.codes, overs:s.overs, busy:s.busy,
    heardPerS:+(s.recv / secs).toFixed(1), heardPerListenerPerS:+(s.recv / secs / Math.max(1, P.length - o.senders)).toFixed(2), opusShare:s.recv ? +(s.opus / s.recv).toFixed(3) : 0,
    delayMs:{p50:pct(s.hist, 0.5), p90:pct(s.hist, 0.9), p99:pct(s.hist, 0.99), p999:pct(s.hist, 0.999), max:s.max},
    lost:s.lost, lostShare:s.recv ? +(s.lost / (s.lost + s.recv)).toFixed(5) : 0,
    relayCpuPct:{mean:cpu.length ? +(cpu.reduce((a, b) => a + b, 0) / cpu.length).toFixed(1) : null, p95:q(cpu, 0.95), max:q(cpu, 1)},
    relayRssMb:{max:rss.length ? +Math.max(...rss).toFixed(1) : null, end:rss.length ? +rss[rss.length - 1].toFixed(1) : null},
    relay:st1 ? {framesInPerS:+d('in').toFixed(1), framesOutPerS:+d('out').toFixed(1), bytesOutPerS:Math.round(d('bytes')), mbitOut:+(d('bytes') * 8 / 1e6).toFixed(1),
      slow:st1.slow - st0.slow, capt:st1.capt - st0.capt, busy:st1.busy, drop:st1.drop - st0.drop, conns:st1.conns, air:st1.air, adpcm:st1.adpcm} : null,
    machine:{cpus:os.cpus().length, model:os.cpus()[0].model, node:process.version}};
  // the month's traffic out at this load, for docs/planer/vhf-tale.md «Kostnad og drift» (talk all the time here; scale by the share of the time someone talks)
  if (R.relay) R.relay.tbPerMonthAtThisLoad = +(R.relay.bytesOutPerS * 86400 * 30 / 1e12).toFixed(2);
  const dir = path.join(ROOT, 'tests', 'out', 'lasttest'); fs.mkdirSync(dir, {recursive:true});
  const file = path.join(dir, 'vhf-' + R.when.replace(/[:.]/g, '-') + '-' + o.n + '.json'); fs.writeFileSync(file, JSON.stringify(R, null, 1));
  console.log(JSON.stringify(R, null, 1)); console.log('lasttest_vhf: written ' + path.relative(ROOT, file));
  for (const w of W) w.terminate();
  relay.kill('SIGTERM');
  setTimeout(() => process.exit(0), 800);
}
function sum(agg){
  const s = {open:0, fail:0, codes:{}, recv:0, opus:0, lost:0, max:0, overs:0, busy:0, hist:new Array(5001).fill(0)};
  for (const a of agg){ if (!a) continue;
    for (const k of ['open', 'fail', 'recv', 'opus', 'lost', 'overs', 'busy']) s[k] += a[k] || 0;
    s.max = Math.max(s.max, a.max || 0);
    for (const [c, k] of Object.entries(a.codes || {})) s.codes[c] = (s.codes[c] || 0) + k;
    for (let i = 0; i < a.hist.length; i++) s.hist[i] += a.hist[i]; }
  return s;
}

async function worker(){
  const require = createRequire(path.join(VDIR, 'package.json')), WebSocket = require('ws');
  const {url, people:P, startAt, measureAt, endAt} = workerData;
  const now = () => performance.timeOrigin + performance.now();
  const A = {open:0, fail:0, codes:{}, recv:0, opus:0, lost:0, max:0, overs:0, busy:0, hist:new Array(5001).fill(0)};
  let stop = false;
  parentPort.on('message', m => { if (m === 'stop') stop = true; });
  setInterval(() => parentPort.postMessage(A), 2000);
  const pos = p => { const b = Buffer.alloc(10); b[0] = 0x50; b.writeInt32LE(Math.round(p.x * 1e4), 2); b.writeInt32LE(Math.round(p.y * 1e4), 6); return b; };
  function open(p){
    const ws = new WebSocket(url + '?t=' + p.t + '&o=' + (p.opus ? 1 : 0), {headers:{Origin:'https://detstorebla.no'}, perMessageDeflate:false});
    p.ws = ws; p.last = new Map(); p.dual = false;
    ws.on('open', () => { A.open++; p.up = true; ws.send(pos(p)); ws.send(Buffer.from([0x43, 16])); });
    ws.on('unexpected-response', (req, res) => { A.fail++; A.codes['http' + res.statusCode] = (A.codes['http' + res.statusCode] || 0) + 1; });
    ws.on('error', () => {});
    ws.on('close', code => { if (p.up){ A.open--; A.codes[code] = (A.codes[code] || 0) + 1; } p.up = false; });
    ws.on('message', (d, bin) => {
      if (!bin){ const m = JSON.parse(String(d)); if (m.t === 'adpcm') p.dual = m.on; else if (m.t === 'busy') A.busy++; else if (m.t === 'renew') ws.send(Buffer.concat([Buffer.from('T'), Buffer.from(p.t)])); return; }
      const t = now(); if (t < measureAt || t > endAt) return;
      const f = d.subarray(6), from = d.subarray(0, 5).toString('hex'), seq = f[2] | (f[3] << 8), ov = f[5];
      if (f[4] & 2) return;
      A.recv++; if (f[1] === 1) A.opus++;
      const st = f.readDoubleLE(6), ms = Math.round(t - st); if (ms >= 0){ A.hist[Math.min(5000, ms)]++; if (ms > A.max) A.max = ms; }
      const l = p.last.get(from); if (l && l.ov === ov && seq > l.seq + 1) A.lost += seq - l.seq - 1;
      p.last.set(from, {ov, seq});
    });
  }
  const senders = P.filter(p => p.send);
  await new Promise(res => setTimeout(res, Math.max(0, startAt - Date.now())));
  for (const p of P){ open(p); await new Promise(res => setImmediate(res)); }
  setInterval(() => { for (const p of P) if (p.up) p.ws.send(pos(p)); }, 1000);
  // the overs: 25 s each, half a second between, from when the ramp is half through
  await new Promise(res => setTimeout(res, Math.max(0, (startAt + measureAt) / 2 - Date.now())));
  const frame = (p, codec) => {
    const n = codec === 1 ? 96 : 249, b = Buffer.allocUnsafe(n); crypto.randomFillSync(b);
    b[0] = 0x56; b[1] = codec; b[2] = p.seq & 255; b[3] = (p.seq >> 8) & 255; b[4] = p.seq === 0 ? 1 : 0; b[5] = p.ov; b.writeDoubleLE(now(), 6); return b;
  };
  for (const p of senders){ p.ov = 0; p.seq = 0; p.t0 = Date.now(); }
  setInterval(() => {
    if (stop) return;
    const t = Date.now();
    for (const p of senders){
      if (!p.up) continue;
      if (t - p.t0 >= OVER_S * 1000){
        if (!p.pause){ const e = frame(p, 1); e[4] = 2; p.ws.send(e.subarray(0, 6)); p.pause = t; }
        if (t - p.pause < 500) continue;
        p.pause = 0; p.ov = (p.ov + 1) & 255; p.seq = 0; p.t0 = t; A.overs++;
      }
      p.ws.send(frame(p, 1)); if (p.dual) p.ws.send(frame(p, 2)); p.seq++;
    }
  }, FR_MS);
}

if (isMainThread) main(); else worker();
