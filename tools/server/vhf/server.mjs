// The VHF talk relay of Det Store Blå (steg 208, VHF2; docs/planer/vhf-tale.md V2). Jonas 08.12.2026: «Vi kjører på med fullverdig
// PTT voice chat over VHF», and: «Det vi bygger må være intuitivt og rett og slett bare fungerer som det skal og er tiltenkt.»
// The game (ui/10y-vhf-audio.js VHFA, V1; the radio in V3) sends the frames of an over here while the button is held, and the relay
// passes each on at once to those who listen on the same channel: on the public channels 16, 06, 72 and 77 to the boats within 30 nm
// (clear to 20 nm, then breaking up; the relay works out the distance from the position each client reports once a second), and on
// the lag's channel to the members of the same fiskarlag wherever they are on the coast. Its own service beside the position relay
// (tools/server/rt), so the sound's load and a fault here never take the boats' positions down.
//
// Nothing is kept: no sound, no file, no log of who talked or who heard whom. Only counts: in /stats, in the journal, and the hour's
// counts (talk seconds, overs, active channels, connections) to the database for the admin (V4, below).
//
// It runs behind Caddy on the same server (tools/server/Caddyfile: wss://detstorebla.no/vhf and wss://test.detstorebla.no/vhf ->
// 127.0.0.1:8788), started by systemd (tools/server/setup.sh: dsb-vhf.service), uploaded by .github/workflows/deploy.yml and swapped
// in with a health check by dsb-rt-roll (tools/server/rt-roll.sh with the vhf folders). The secrets are in /etc/dsb-vhf.env, never
// in the repo: VHF_SECRET (64 hex characters; two may be given, space between, while it is changed) for the production's database,
// and VHF_TEST_SECRET for the test project (test.detstorebla.no). The two are kept apart: a player from the test edition meets only
// the test edition's players, on their own channels.
//
// The way in (supabase/migrations/20261208090000_vhf_ticket.sql vhf_ticket): the game asks the database for a ticket and opens
// /vhf?t=<ticket>&o=<1 when it decodes and encodes Opus, else 0>. The ticket is «V1.<id>.<send>.<lag>.<expiry>.<nonce>.<hmac>»: the
// player's public id (as pos_world and rt_ticket give it), send 1 when she may talk (not a guest, 13 or older, not silenced or banned,
// a name), the id of her lag (0 in none), the expiry 60 s on, a random nonce, and the HMAC-SHA256 of the rest with the secret. The
// relay checks it without asking the database, takes each ticket once, and lets no one choose another id. One who may not talk is
// let in and hears the others; what she sends goes to no one. Every five minutes the relay asks for a fresh ticket on the open
// connection ({"t":"renew"}; the game sends it as 'T'), so a silence or a new lag takes effect without a break in the sound (a fresh
// ticket that may not talk stops an over at once); a connection that has not sent one within seven minutes is closed (4002) and the
// game comes back with a new one, so a silence holds within five minutes for a game that renews and seven and a half for one that does not.
//
// The messages. Up (from the game), binary:
//   'V' (0x56) a frame of an over, exactly as VHFA makes it: [0] 'V' [1] codec 1 Opus, 2 ADPCM [2-3] the frame's number in the over
//       (u16 LE) [4] flags 1 first, 2 last (may carry no sound) [5] the over's number (u8) [6..] the sound; 6-256 bytes
//   'P' (0x50) the position, once a second: [0] 'P' [1] 0 [2-5] x km×1e4 (i32 LE) [6-9] y km×1e4 (i32 LE); 10 bytes
//   'C' (0x43) the channel: [0] 'C' [1] 0 off (hears nothing on it; a second channel from 'W' is still heard), 16, 6, 72, 77, or 255
//       the lag's channel; 2 bytes
//   'W' (0x57) dual-watch, the second channel she listens on too (steg 211; Jonas 10.12.2026): [0] 'W' [1] 0 off, or a channel as
//       for 'C' that is not the one she has (she always sends on the one 'C' gave); 2 bytes. A new 'C' to the second channel turns it off.
//   'T' (0x54) a fresh ticket: [0] 'T' [1..] the ticket in ASCII
//   'M' (0x4D) a silence, now (steg 210, V4): [0] 'M' [1..] «M1.<id>.<expiry>.<nonce>.<hmac>» in ASCII, made by the database
//       (vhf_report in supabase/migrations/20261208200000_vhf_rapport.sql) when three players have reported the same one within a
//       day, and passed on by the game of the one who reported last. Signed with the same secret as the tickets, 60 s, each once.
//       The player it names may not send from then on that connection (an over going on stops: its listeners get the end, she is
//       told «nosend» and her game asks for a fresh ticket, which says 'muted' with until); without it the silence holds at the next ticket.
// Down, binary: the sound, [0-4] the sender's public id (5 bytes) [5] the distance, 0-255 for 0-1 [6..] the frame as it came; the
// game hands it to VHFA.recv(frame, id, distance / 255). Down, text (JSON, seldom):
//   {"t":"hi","v":1,"send":bool,"lag":bool,"chs":[16,6,72,77],"lagch":255,"max_s":30,"clear_nm":20,"range_nm":30,"dw":true}   on opening
//                                 (dw: this relay knows 'W'; a game hides dual-watch from a relay without it)
//   {"t":"ch","ch":n}             the channel now, after each 'C' (0 when the lag's channel was asked for without a lag)
//   {"t":"dw","ch":n}             the second channel now, after each 'W' (0 when off, or when it was the lag's without a lag), and
//                                 0 when a lag taken away turned it off (a 'C' to it turns it off without a word: the game sends 'W' next)
//   {"t":"ov","id":"<hex>","ch":n} before the first frame of an over to one who listens on two channels: which channel it is on
//   {"t":"busy","ch":n}           the over was not let out: another holds the channel here (the frames of this over go to no one)
//   {"t":"nopos"}                 the over was not let out on a public channel: no position reported yet
//   {"t":"nosend"}                the over was not let out: this ticket may only listen
//   {"t":"cut"}                   the over was stopped at 30 s; the listeners got its end
//   {"t":"adpcm","on":bool}       an Opus sender is asked to send ADPCM too (same over number, both codecs) while someone who
//                                 hears her cannot play Opus, and told when no one needs it any more
//   {"t":"renew"}                 send a fresh ticket ('T')
//
// The rules of the air, as a VHF's:
//   - One at a time: the one who sends holds the channel in her area (on a public channel within 30 nm of her, on the lag's channel
//     the whole lag); another who presses there gets «busy» and is not passed on. A listener between two who are far enough apart to
//     both send hears the first she caught until that over ends (the capture of an FM receiver), never two at once.
//   - Dual-watch: one who listens on two channels hears one over at a time too, the first she caught, except that channel 16 goes
//     first (the priority of a real dual-watch): an over on 16 breaks into one on the other channel (she gets its end at once, and
//     the rest of it if it is still on when 16 ends). While she sends herself, she hears nothing on the other channel.
//   - An over is at most 30 s; the relay ends it there whatever the game does, and the sender may not start another for 3 s, so the
//     others get the channel (0.4 s after she lets go herself). An over whose frames stop is over after 1.5 s. An over that ends
//     without its own end (cut, the sender gone or silent, her right to talk taken away by a fresh ticket) gives its listeners one.
//   - The distance: on a public channel 0-0.4 up to 20 nm, 0.4-1 from 20 to 30 nm (VHFA's hiss, fading and lost frames come from it),
//     and nothing beyond; on the lag's channel the same up to 0.4 and no further, so the lag hears each other all along the coast.
//   - Opus or ADPCM: each listener gets the codec she can play (o=1 on her connection: Opus while the sender sends Opus; else ADPCM),
//     and the end of an over goes to everyone who heard it. The ask for ADPCM may come in the middle of an over (a listener without
//     Opus comes into range); the frames follow at once.
//
// GET /stats (only straight on 127.0.0.1, not through Caddy) gives the counts: connections, the ones who may talk, the overs now and
// in all, frames in and out, bytes out, refused overs (busy, nopos, nosend), cut overs, frames held back from a listener who already
// hears another (capt), overs broken into by one on 16 (prio), or cannot keep up (slow), silences passed on (mute), and the hour's counts per realm.
//
// The hour's counts go to the realm's database (steg 210, V4; vhf_stats_put, for the admin's tab «VHF»): the seconds of talk, the
// overs, the active channels (a public channel in a 60 km square, or a lag's channel) and the most connections, every ten minutes and
// when the hour turns, signed with the realm's secret(s). Counts only: no id, no place, no channel. Without VHF_DB_URL and VHF_DB_KEY
// (VHF_TEST_DB_URL and VHF_TEST_DB_KEY for the test project: the Supabase URL and the game's publishable key, src/data/cloud.json)
// nothing is sent.
import http from 'node:http';
import crypto from 'node:crypto';
import { WebSocketServer } from 'ws';

const ENV = process.env;
const PORT = +ENV.VHF_PORT || 8788, HOST = ENV.VHF_HOST || '127.0.0.1';
const keys = s => String(s || '').split(/[\s,]+/).filter(k => /^[0-9a-f]{64,}$/.test(k));
const list = s => String(s || '').split(',').map(x => x.trim()).filter(Boolean);
// the two realms: the production's database and the test project's, each with its own secret and its own pages
const db = (u, k) => /^https?:\/\/[^\s]+$/.test(String(u || '')) && k ? {url:String(u).replace(/\/$/, ''), key:String(k)} : null;
const REALMS = [{r:'p', keys:keys(ENV.VHF_SECRET), origins:list(ENV.VHF_ORIGINS || 'https://detstorebla.no,https://www.detstorebla.no,https://thecoldbluegame.com,https://www.thecoldbluegame.com'), db:db(ENV.VHF_DB_URL, ENV.VHF_DB_KEY)},
                {r:'t', keys:keys(ENV.VHF_TEST_SECRET), origins:list(ENV.VHF_TEST_ORIGINS || 'https://test.detstorebla.no'), db:db(ENV.VHF_TEST_DB_URL, ENV.VHF_TEST_DB_KEY)}].filter(x => x.keys.length);
const STATS_MS = +ENV.VHF_STATS_MS || 600000;   // (shorter only in vhftest)
const PROC = crypto.randomBytes(6).toString('hex');   // this process: the database keeps each process's counts for the hour apart
const MAX_CONNS = +ENV.VHF_MAX || 6000, PER_IP = +ENV.VHF_PER_IP || 16;
const NM = 1.852, CLEAR_KM = 20 * NM, RANGE_KM = 30 * NM, CELL = 60;   // km: a square is wider than the range, so the eight round it hold all within reach
const PUBLIC = [16, 6, 72, 77], LAGCH = 255;
const MAX_OVER_MS = 30000, OVER_GRACE_MS = 1000, OVER_FRAMES = 1040, OVER_IDLE_MS = 1500;   // 30 s of 60 ms frames is 500, both codecs together 1000: the time is the limit, the count only stops a flood
const CUT_QUIET_MS = 3000, END_QUIET_MS = 400;   // after her over is cut, and after she lets go, the others get the channel first
const OPUS_WAIT_MS = 250;   // an Opus sender's ADPCM goes to an Opus listener only when no Opus has come for this long
const RCPT_MS = 1000;        // who hears an over is worked out again once a second (the positions come once a second)
const PING_MS = +ENV.VHF_PING_MS || 20000, IDLE_MS = 45000, RENEW_MS = +ENV.VHF_RENEW_MS || 5 * 60e3, AGE_MS = +ENV.VHF_AGE_MS || 7 * 60e3;   // (shorter only in vhftest)
const RATE = 50, BURST = 100;   // messages a second (an over is 17 frames a second, 34 with both codecs, and a position)
const BUFMAX = 64 * 1024;       // a listener whose sound piles up (about 4 s of an over) misses frames; she never holds up the others
if (!REALMS.length){ console.error('vhf: VHF_SECRET is missing or not 64 hex characters (/etc/dsb-vhf.env)'); process.exit(78); }   // 78: systemd does not restart it

const CONNS = new Set(), BYID = new Map(), IPS = new Map(), USED = new Map();
const CH = new Map();        // realm|channel|square -> the connections listening on a public channel there (with a position)
const NOOP = new Map();      // the same, only those who cannot play Opus (so a sender finds them quickly)
const LAGS = new Map();      // realm|lag -> the connections on that lag's channel
const ACTIVE = new Map();    // realm|channel -> the overs on air on a public channel; realm|L|lag -> the over on air on a lag's channel
const ST = {in:0, out:0, bytes:0, overs:0, busy:0, nopos:0, nosend:0, cut:0, capt:0, slow:0, prio:0, drop:0, rej:0, adpcm:0, renew:0, mute:0, pushed:0, push_err:0, t0:Date.now()};
const RC = new Map();        // realm -> connections now
const HOUR = new Map();      // realm -> the hour's counts {h, talk, overs, chans (a Set of keys, never sent), peak}

function kick(c, code, why){ try { c.ws.close(code, why); } catch (e){} setTimeout(() => { try { c.ws.terminate(); } catch (e){} }, 1000).unref(); }
function say(c, o){ if (c.ws.readyState === 1) try { c.ws.send(JSON.stringify(o)); } catch (e){} }
const sq = v => Math.floor(v / CELL);
const chKey = (realm, ch, cx, cy) => realm + '|' + ch + '|' + cx + '|' + cy;
function setAdd(m, k, c){ let s = m.get(k); if (!s) m.set(k, s = new Set()); s.add(c); }
function setDel(m, k, c){ const s = m.get(k); if (s){ s.delete(c); if (!s.size) m.delete(k); } }
function near(m, c, x, y, fn){
  const cx = sq(x), cy = sq(y);
  for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++){ const s = m.get(chKey(c.realm, c.ch, cx + dx, cy + dy)); if (s) for (const r of s) fn(r); }
}
// where a connection is listed: the square of each public channel it listens on (with a position; two with dual-watch), and its
// lag's channel when it listens on that
const hears = (r, ch) => r.ch === ch || r.dw === ch;
function unlist(c){
  for (const k of c.keys){ setDel(CH, k, c); if (!c.opus) setDel(NOOP, k, c); } c.keys = [];
  if (c.lagKey){ setDel(LAGS, c.lagKey, c); c.lagKey = null; }
}
function relist(c){
  const ks = c.pos ? [c.ch, c.dw].filter(ch => PUBLIC.includes(ch)).map(ch => chKey(c.realm, ch, sq(c.x), sq(c.y))) : [];
  const lk = (c.ch === LAGCH || c.dw === LAGCH) && c.lag ? c.realm + '|' + c.lag : null;
  if (ks.join() === c.keys.join() && lk === c.lagKey) return;
  unlist(c);
  for (const k of ks){ setAdd(CH, k, c); if (!c.opus) setAdd(NOOP, k, c); } c.keys = ks;
  if (lk){ c.lagKey = lk; setAdd(LAGS, lk, c); }
}

// the ticket (vhf_ticket in the database), checked with the keys of the realm the page belongs to: null unless it is well formed,
// signed, not run out and not used before
function ticket(t, realm, nowS){
  if (typeof t !== 'string' || t.length > 200) return null;
  const m = /^(V1\.([0-9a-f]{10})\.([01])\.(\d{1,18})\.(\d{10})\.([0-9a-f]{16}))\.([0-9a-f]{64})$/.exec(t); if (!m) return null;
  const sig = Buffer.from(m[7], 'hex');
  if (!realm.keys.some(k => crypto.timingSafeEqual(crypto.createHmac('sha256', k).update(m[1]).digest(), sig))) return null;
  const exp = +m[5]; if (exp < nowS || exp > nowS + 300) return null;
  if (USED.has(m[6])) return null; USED.set(m[6], exp);
  return {id:m[2], send:m[3] === '1', lag:m[4] === '0' ? null : m[4]};
}
// the silence word from the database (vhf_report): the id it names, or null unless it is well formed, signed, not run out and new
function muteWord(t, realm, nowS){
  if (typeof t !== 'string' || t.length > 120) return null;
  const m = /^(M1\.([0-9a-f]{10})\.(\d{10})\.([0-9a-f]{16}))\.([0-9a-f]{64})$/.exec(t); if (!m) return null;
  const sig = Buffer.from(m[5], 'hex');
  if (!realm.keys.some(k => crypto.timingSafeEqual(crypto.createHmac('sha256', k).update(m[1]).digest(), sig))) return null;
  const exp = +m[3]; if (exp < nowS || exp > nowS + 300) return null;
  if (USED.has('m' + m[4])) return null; USED.set('m' + m[4], exp);
  return m[2];
}
// ---- the hour's counts, to the realm's database ----
function hourOf(realm, now){
  const h = Math.floor(now / 3600e3) * 3600; let o = HOUR.get(realm);
  if (!o || o.h !== h){ if (o) push(realm, o); o = {h, talk:0, overs:0, chans:new Set(), peak:RC.get(realm) || 0}; HOUR.set(realm, o); }
  return o;
}
function push(realm, o){
  const R = REALMS.find(x => x.r === realm); if (!R || !R.db) return;
  const body = JSON.stringify({v:1, p:PROC, h:o.h, talk_s:Math.round(o.talk * 10) / 10, overs:o.overs, chans:o.chans.size, peak:o.peak});
  const sig = R.keys.map(k => crypto.createHmac('sha256', k).update(body).digest('hex')).join('.');
  fetch(R.db.url + '/rest/v1/rpc/vhf_stats_put', {method:'POST', headers:{'Content-Type':'application/json', apikey:R.db.key, Authorization:'Bearer ' + R.db.key},
    body:JSON.stringify({body, sig}), signal:AbortSignal.timeout(10000)})
    .then(r => { if (r.ok) ST.pushed++; else ST.push_err++; return r.arrayBuffer(); }).catch(() => { ST.push_err++; });
}
function clientIp(req, sock){
  const ra = sock.remoteAddress || '', xf = String(req.headers['x-forwarded-for'] || '');
  return (/^(127\.|::1$|::ffff:127\.)/.test(ra) && xf ? xf.split(',').pop().trim() : ra) || '?';
}

// ---- the overs ----
const activeKey = c => c.ch === LAGCH ? c.realm + '|L|' + c.lag : c.realm + '|' + c.ch;
// someone else holds the channel here: on a public channel an over within the range of her, on the lag's channel any over of the lag
function held(c){
  const a = ACTIVE.get(activeKey(c)); if (!a) return false;
  for (const o of a){ if (o.c === c) continue; if (c.ch === LAGCH) return true; if (Math.hypot(o.c.x - c.x, o.c.y - c.y) <= RANGE_KM) return true; }
  return false;
}
// an over that ends without its own end frame (cut at 30 s, the sender gone or silent, her right to talk taken away): the listeners
// who heard it get an end, so their squelch closes at once
function overStop(o){
  if (o.done) return;
  const e = endOf(o);
  for (const r of o.heard) if (CONNS.has(r) && r.cap === o) send(r, o.c.idb, 0, e);
  overEnd(o);
}
// the over she hears ends for her alone (16 breaks in, or she sends herself): its end now, and she is no longer one who heard it
function capOff(r){
  const p = r.cap; r.cap = null; if (!p || p.done || !p.heard.has(r)) return;
  p.heard.delete(r); send(r, p.c.idb, 0, endOf(p));
}
// the end the relay makes for an over: numbered after the last frame, so the game takes it (it drops a number it has had; the kontroll
// of steg 211 found the end of an over broken into by 16 dropped, and the squelch closed only by the game's own timeout)
function endOf(o){ const s = (o.seq + 1) & 0xffff; return Buffer.from([0x56, o.codec || 1, s & 255, s >> 8, 2, o.n]); }
function overEnd(o){
  if (o.done) return; o.done = true;
  hourOf(o.c.realm, Date.now()).talk += (o.last - o.t0 + 60) / 1000;
  const a = ACTIVE.get(o.key); if (a){ a.delete(o); if (!a.size) ACTIVE.delete(o.key); }
  if (o.c.ov === o) o.c.ov = null;
}
// the distance 0-1 as the listener hears it
function distOf(s, r){
  if (!s.pos || !r.pos) return 0;
  const km = Math.hypot(s.x - r.x, s.y - r.y);
  if (s.ch === LAGCH) return Math.min(0.4, 0.4 * km / CLEAR_KM);
  return km <= CLEAR_KM ? 0.4 * km / CLEAR_KM : km <= RANGE_KM ? 0.4 + 0.6 * (km - CLEAR_KM) / (RANGE_KM - CLEAR_KM) : 2;
}
// who hears the over now: [connection, distance byte]
function rcpt(o, now){
  const s = o.c, out = [];
  if (s.ch === LAGCH){ const set = LAGS.get(s.realm + '|' + s.lag); if (set) for (const r of set) if (r !== s && r.id !== s.id) out.push([r, Math.round(distOf(s, r) * 255)]); }
  else near(CH, s, s.x, s.y, r => { if (r !== s && r.id !== s.id){ const d = distOf(s, r); if (d <= 1) out.push([r, Math.round(d * 255)]); } });
  o.rcpt = out; o.rcptAt = now; return out;
}
// an Opus sender sends ADPCM too while one who hears her cannot play Opus
function needAdpcm(c){
  if (!c.send || !c.opus) return false;
  if (c.ch === LAGCH){ const set = LAGS.get(c.realm + '|' + c.lag); if (set) for (const r of set) if (r !== c && !r.opus) return true; return false; }
  if (!PUBLIC.includes(c.ch) || !c.pos) return false;
  let need = false; near(NOOP, c, c.x, c.y, r => { if (!need && r !== c && Math.hypot(r.x - c.x, r.y - c.y) <= RANGE_KM) need = true; });
  return need;
}
function adpcmCheck(c){ const n = needAdpcm(c); if (n !== c.adpcm){ c.adpcm = n; ST.adpcm++; say(c, {t:'adpcm', on:n}); } }

function send(r, idb, dByte, d){
  if (r.ws.readyState !== 1) return;
  if (r.ws.bufferedAmount > BUFMAX){ ST.slow++; return; }
  const b = Buffer.allocUnsafe(6 + d.length); idb.copy(b, 0); b[5] = dByte; d.copy(b, 6);
  r.ws.send(b); ST.out++; ST.bytes += b.length;
}
function frameIn(c, d, now){
  if (d.length < 6 || d.length > 256 || (d[1] !== 1 && d[1] !== 2)){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  const codec = d[1], last = (d[4] & 2) !== 0, n = d[5];
  let o = c.ov;
  if (o && (o.n !== n || o.ch !== c.ch)){ overEnd(o); o = null; }   // a new over, or the channel changed: the old one is over
  if (!o){
    if (c.no === n || last) return;   // the rest of an over that was not let out, or the end of one that is gone
    if (!c.ch) return;
    if (now < c.quiet){ c.no = n; ST.busy++; return say(c, {t:'busy', ch:c.ch}); }   // right after her own over: the others get the channel first
    if (!c.send){ c.no = n; ST.nosend++; return say(c, {t:'nosend'}); }
    if (c.ch !== LAGCH && !c.pos){ c.no = n; ST.nopos++; return say(c, {t:'nopos'}); }
    if (held(c)){ c.no = n; ST.busy++; return say(c, {t:'busy', ch:c.ch}); }
    capOff(c);   // an over she heard on her other channel ends for her while she sends
    adpcmCheck(c);
    o = c.ov = {c, n, ch:c.ch, key:activeKey(c), t0:now, last:now, frames:0, lastOpus:0, codec:0, seq:0, heard:new Set(), rcpt:null, rcptAt:0, done:false};
    setAdd(ACTIVE, o.key, o); ST.overs++; c.no = -1;
    const H = hourOf(c.realm, now); H.overs++; H.chans.add(c.ch === LAGCH ? 'L' + c.lag : c.ch + '|' + sq(c.x) + '|' + sq(c.y));
  }
  o.last = now; o.frames++; o.codec = codec; o.seq = d[2] | (d[3] << 8); if (codec === 1) o.lastOpus = now;
  if (now - o.t0 > MAX_OVER_MS + OVER_GRACE_MS || o.frames > OVER_FRAMES){   // 30 s: the listeners get the end, the sender is told
    overStop(o); c.no = n; c.quiet = now + CUT_QUIET_MS; ST.cut++; return say(c, {t:'cut'});
  }
  ST.in++;
  const list = now - o.rcptAt >= RCPT_MS || !o.rcpt ? rcpt(o, now) : o.rcpt;
  for (const [r, dByte] of list){
    if (!CONNS.has(r) || !hears(r, o.ch)) continue;
    if (r.ov && !r.ov.done) continue;   // she sends herself (on her other channel, with dual-watch)
    const p = r.cap, other = p && p !== o && !p.done;
    if (other && (last || !(o.ch === 16 && p.ch !== 16))){ ST.capt++; continue; }   // she hears another over now
    if (last){ if (o.heard.has(r)) send(r, c.idb, dByte, d); continue; }   // the end goes to all who heard it, whatever the codec
    // Opus to one who plays Opus; ADPCM to the rest, and to her too while the sender sends no Opus (an ADPCM-only sender, or an
    // Opus sender whose encoder failed); an Opus sender's first frames wait OPUS_WAIT_MS for her Opus, which the encoder gives a little later
    if (codec === 1 ? !r.opus : (r.opus && (c.opus || o.lastOpus) && now - (o.lastOpus || o.t0) <= OPUS_WAIT_MS)) continue;
    // 16 goes first: the over she heard on her other channel ends for her here (the rest she gets if it is still on when 16 ends)
    if (other){ capOff(r); ST.prio++; }
    if (r.dw && !o.heard.has(r)) say(r, {t:'ov', id:c.id, ch:o.ch});   // two channels: which one this over is on
    r.cap = o; o.heard.add(r); send(r, c.idb, dByte, d);
  }
  if (last){ overEnd(o); c.quiet = now + END_QUIET_MS; }
}

function posIn(c, d){
  if (d.length !== 10){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  const x = d.readInt32LE(2) / 1e4, y = d.readInt32LE(6) / 1e4;
  if (!(Math.abs(x) <= 5000 && Math.abs(y) <= 5000)){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }   // as pos_put: within 5000 km
  c.x = x; c.y = y; c.pos = true; relist(c); adpcmCheck(c);
}
function chIn(c, d){
  if (d.length !== 2){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  let ch = d[1]; if (!(ch === 0 || PUBLIC.includes(ch) || ch === LAGCH)){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  if (ch === LAGCH && !c.lag) ch = 0;
  if (ch !== c.ch){ if (c.ov) overStop(c.ov); c.ch = ch; if (c.dw === ch) c.dw = 0; if (c.cap && !hears(c, c.cap.ch)) capOff(c); c.no = -1; relist(c); adpcmCheck(c); }
  say(c, {t:'ch', ch});
}
// dual-watch: the second channel she listens on (never the one she has; off with 0)
function dwIn(c, d){
  if (d.length !== 2){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  let ch = d[1]; if (!(ch === 0 || PUBLIC.includes(ch) || ch === LAGCH)){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  if ((ch === LAGCH && !c.lag) || ch === c.ch) ch = 0;
  if (ch !== c.dw){ c.dw = ch; if (c.cap && !hears(c, c.cap.ch)) capOff(c); relist(c);
    if (ch && c.cap && !c.cap.done) say(c, {t:'ov', id:c.cap.c.id, ch:c.cap.ch}); }   // (two channels now, in the middle of an over: which one it is on)
  say(c, {t:'dw', ch});
}
function renewIn(c, d){
  const who = ticket(d.subarray(1).toString('latin1'), c.R, Math.floor(Date.now() / 1000));
  if (!who || who.id !== c.id){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  c.send = who.send; c.tAt = Date.now(); c.asked = false; ST.renew++;
  if (!c.send && c.ov){ c.no = c.ov.n; overStop(c.ov); say(c, {t:'nosend'}); }   // silenced or banned now: the over stops here
  if (who.lag !== c.lag){ c.lag = who.lag; if (c.ov && c.ov.ch === LAGCH){ c.no = c.ov.n; overStop(c.ov); } if (c.ch === LAGCH && !c.lag){ c.ch = 0; say(c, {t:'ch', ch:0}); } if (c.dw === LAGCH && !c.lag){ c.dw = 0; say(c, {t:'dw', ch:0}); } if (c.cap && !hears(c, c.cap.ch)) capOff(c); relist(c); }
  adpcmCheck(c);
}
function muteIn(c, d){
  const id = muteWord(d.subarray(1).toString('latin1'), c.R, Math.floor(Date.now() / 1000));
  if (!id){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  ST.mute++;
  const t = BYID.get(c.realm + ':' + id); if (!t) return;
  t.send = false;
  if (t.ov){ t.no = t.ov.n; overStop(t.ov); }
  say(t, {t:'nosend'});
}
function onMsg(c, d, bin){
  if (!bin || !d.length){ if (++c.bad > 20) kick(c, 1008, 'bad'); return; }
  const now = Date.now();
  c.tok = Math.min(BURST, c.tok + (now - c.tokAt) * RATE / 1000); c.tokAt = now;
  if (c.tok < 1){ ST.drop++; if (++c.over > 200) kick(c, 1008, 'rate'); return; }
  c.tok -= 1; c.over = 0;
  switch (d[0]){
    case 0x56: return frameIn(c, d, now);
    case 0x50: return posIn(c, d);
    case 0x43: return chIn(c, d);
    case 0x57: return dwIn(c, d);
    case 0x54: return renewIn(c, d);
    case 0x4d: return muteIn(c, d);
    default: if (++c.bad > 20) kick(c, 1008, 'bad');
  }
}

function open(ws, R, who, ip, opus){
  const k = R.r + ':' + who.id, old = BYID.get(k); if (old) kick(old, 4001, 'replaced');   // one page has the game at a time; the newest wins
  const now = Date.now();
  const c = {ws, R, realm:R.r, id:who.id, idb:Buffer.from(who.id, 'hex'), send:who.send, lag:who.lag, opus, ip, ch:0, dw:0, pos:false, x:0, y:0, keys:[], lagKey:null,
             ov:null, no:-1, quiet:0, cap:null, adpcm:false, tok:BURST, tokAt:now, over:0, bad:0, seen:now, tAt:now, asked:false, alive:true};
  CONNS.add(c); BYID.set(k, c); IPS.set(ip, (IPS.get(ip) || 0) + 1);
  RC.set(R.r, (RC.get(R.r) || 0) + 1); const H = hourOf(R.r, now); if (RC.get(R.r) > H.peak) H.peak = RC.get(R.r);
  ws.on('message', (d, bin) => { c.seen = Date.now(); onMsg(c, d, bin); });
  ws.on('pong', () => { c.alive = true; });
  ws.on('close', () => drop(c));
  ws.on('error', () => {});
  say(c, {t:'hi', v:1, send:c.send, lag:!!c.lag, chs:PUBLIC, lagch:LAGCH, max_s:MAX_OVER_MS / 1000, clear_nm:20, range_nm:30, dw:true});
}
function drop(c){
  if (!CONNS.delete(c)) return;
  RC.set(c.realm, Math.max(0, (RC.get(c.realm) || 1) - 1));
  const n = (IPS.get(c.ip) || 1) - 1; if (n > 0) IPS.set(c.ip, n); else IPS.delete(c.ip);
  const k = c.realm + ':' + c.id; if (BYID.get(k) === c) BYID.delete(k);
  if (c.ov) overStop(c.ov);
  unlist(c);
}

const server = http.createServer((req, res) => {
  if (req.url === '/stats' && !req.headers['x-forwarded-for'] && /^(127\.|::1$|::ffff:127\.)/.test(req.socket.remoteAddress || '')){
    let talk = 0, opus = 0, on = 0, dw = 0; for (const c of CONNS){ if (c.send) talk++; if (c.opus) opus++; if (c.ch) on++; if (c.dw) dw++; }
    let air = 0; for (const a of ACTIVE.values()) air += a.size;
    res.writeHead(200, {'Content-Type':'application/json', 'Cache-Control':'no-store'});
    return res.end(JSON.stringify({conns:CONNS.size, talk, opus, on, dw, air, overs:ST.overs, in:ST.in, out:ST.out, bytes:ST.bytes, busy:ST.busy, nopos:ST.nopos, nosend:ST.nosend,
      cut:ST.cut, capt:ST.capt, prio:ST.prio, slow:ST.slow, drop:ST.drop, rej:ST.rej, adpcm:ST.adpcm, renew:ST.renew, mute:ST.mute, pushed:ST.pushed, push_err:ST.push_err,
      hour:Object.fromEntries([...HOUR].map(([r, o]) => [r, {talk_s:Math.round(o.talk * 10) / 10, overs:o.overs, chans:o.chans.size, peak:o.peak}])),
      realms:REALMS.map(x => x.r).join(''), up_s:Math.round((Date.now() - ST.t0) / 1000)}));
  }
  res.writeHead(404, {'Content-Type':'text/plain'}); res.end('');
});
const wss = new WebSocketServer({noServer:true, maxPayload:512, perMessageDeflate:false, clientTracking:false});
server.on('upgrade', (req, sock, head) => {
  sock.on('error', () => {});
  const deny = (code, msg) => { ST.rej++; sock.end('HTTP/1.1 ' + code + ' ' + msg + '\r\nConnection: close\r\nContent-Length: 0\r\n\r\n'); };
  let u; try { u = new URL(req.url, 'http://vhf'); } catch (e){ return deny(400, 'Bad Request'); }
  if (u.pathname !== '/vhf') return deny(404, 'Not Found');
  const origin = String(req.headers.origin || ''), R = REALMS.find(x => x.origins.includes(origin) || x.origins.includes('*'));
  if (!R) return deny(403, 'Forbidden');
  if (CONNS.size >= MAX_CONNS) return deny(503, 'Service Unavailable');
  const ip = clientIp(req, sock); if ((IPS.get(ip) || 0) >= PER_IP) return deny(429, 'Too Many Requests');
  const who = ticket(u.searchParams.get('t'), R, Math.floor(Date.now() / 1000)); if (!who) return deny(401, 'Unauthorized');
  const opus = u.searchParams.get('o') === '1';
  wss.handleUpgrade(req, sock, head, ws => open(ws, R, who, ip, opus));
});

// an over whose frames stopped (the end frame lost, the page gone) gives the channel back
setInterval(() => { const now = Date.now(); for (const a of ACTIVE.values()) for (const o of a) if (now - o.last > OVER_IDLE_MS) overStop(o); }, 250);
setInterval(() => {
  const now = Date.now();
  for (const c of CONNS){
    if (!c.alive || now - c.seen > IDLE_MS){ c.ws.terminate(); continue; }
    if (now - c.tAt > AGE_MS){ kick(c, 4002, 'renew'); continue; }
    if (now - c.tAt > RENEW_MS && !c.asked){ c.asked = true; say(c, {t:'renew'}); }
    c.alive = false; c.ws.ping();
  }
  const s = now / 1000; for (const [n, e] of USED) if (e < s) USED.delete(n);
}, PING_MS);
// the hour's counts to the databases, every ten minutes (a turned hour goes first, from hourOf)
setInterval(() => { const now = Date.now(); for (const R of REALMS) if (R.db) push(R.r, hourOf(R.r, now)); }, STATS_MS);
// a line in the journal every ten minutes: counts only, never who, where or what
setInterval(() => console.log('vhf: ' + CONNS.size + ' connections, ' + ST.overs + ' overs, ' + ST.in + ' frames in, ' + ST.out + ' out, ' + ST.busy + ' busy, ' + ST.cut + ' cut, ' + ST.slow + ' slow, ' + ST.rej + ' refused'), 600000);
const stop = () => { for (const c of CONNS) c.ws.close(1012, 'restart'); for (const a of ACTIVE.values()) for (const o of a) overEnd(o);
  const now = Date.now(); for (const R of REALMS) if (R.db) push(R.r, hourOf(R.r, now)); server.close(); setTimeout(() => process.exit(0), 800); };
process.on('SIGTERM', stop); process.on('SIGINT', stop);
server.listen(PORT, HOST, () => console.log('vhf: listening on ' + HOST + ':' + PORT + ', realms ' + REALMS.map(x => x.r + ' (' + x.origins.join(' ') + ', ' + x.keys.length + ' key(s))').join(', ')));
