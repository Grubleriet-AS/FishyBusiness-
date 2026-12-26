// A map pack whose download stands still (tilbakemelding #309; core/01b-mapdata.js mapFetch): the connection is up, but no more bytes
// come, so the fetch neither ends nor fails. Before, the one who waited for the pack waited for good, and everyone after with it
// (mapLoad keeps the one promise): Autonav found no way, and the rescue boat stood at her station with «Venter på redningsskøyta».
// The network is a stand-in: what each try does is said by the case; the timer is the test's own, run by hand.
const net = {tries:[], plan:[], timers:new Map(), id:0};
const chunk = n => new Uint8Array(n).fill(7);
export const stubs = {
  setTimeout:(f, ms) => { const id = ++net.id; if (ms < 5000 && ms !== 1500) Promise.resolve().then(f); else net.timers.set(id, {f, ms}); return id; },   // (the pause between two tries runs at once)
  clearTimeout:id => { net.timers.delete(id); },
  fetch:(url, o) => { const k = net.tries.length, sig = o && o.signal; net.tries.push({url, cache:o && o.cache, sig}); return net.plan[k](sig); }
};
const stop = sig => new Promise((res, rej) => { if (sig) sig.addEventListener('abort', () => rej(new Error('aborted'))); });   // never ends of itself
const answer = (parts, sig, thenStill) => { let i = 0; return Promise.resolve({ok:true, status:200, body:{getReader:() => ({read:() => i < parts.length ? Promise.resolve({done:false, value:parts[i++]}) : thenStill ? stop(sig) : Promise.resolve({done:true})})},
  arrayBuffer:() => thenStill ? stop(sig) : Promise.resolve(Uint8Array.from(parts.flatMap(p => [...p])).buffer)}); };
const settle = async () => { for (let i = 0; i < 60; i++) await null; };

export default async function (t){
  const K = t.K, still = () => [...net.timers.values()].filter(x => x.ms === K.MAPD.still);
  K.set('idbDo', () => Promise.resolve(null));
  const start = plan => { net.tries.length = 0; net.timers.clear(); net.plan = plan; const R = {}; K.get('mapFetch')({kind:'sim', file:'a.wasm', hash:'a', bytes:10}).then(b => { R.b = b; }, e => { R.err = String(e.message); }); return R; };
  const fire = () => { for (const [id, x] of [...net.timers]) if (x.ms === K.MAPD.still){ net.timers.delete(id); x.f(); } };

  // no answer at all, then a good one
  let R = start([stop, sig => answer([chunk(4), chunk(6)], sig)]); await settle();
  t.ok(!R.b && !R.err && net.tries.length === 1, 'ingen svar ennå: pakken ventes på'); fire(); await settle();
  t.eq([net.tries.length, R.b && R.b.length, net.tries[1] && net.tries[1].cache], [2, 10, 'reload'], 'nedlastingen sto stille før svaret: spurt på nytt, og pakken er kommet');
  t.eq(R.b && [...R.b], [...chunk(10)], 'delene er satt sammen til hele pakken'); t.eq(still().length, 0, 'ingen vakt står igjen etterpå');

  // half the pack, then nothing
  R = start([sig => answer([chunk(4)], sig, true), sig => answer([chunk(10)], sig)]); await settle(); fire(); await settle();
  t.eq([net.tries.length, R.b && R.b.length], [2, 10], 'nedlastingen stoppet midt i pakken: spurt på nytt, og pakken er kommet');

  // slow, but coming: every part gives it the whole wait again, so a slow phone is never cut off
  let give = [], n = 0; const slow = () => Promise.resolve({ok:true, status:200, body:{getReader:() => ({read:() => new Promise(res => give.push(res))})}, arrayBuffer:() => new Promise(() => {})});
  R = start([slow]); await settle(); const ids = new Set();
  for (; n < 10; n++){ for (const [id, x] of net.timers) if (x.ms === K.MAPD.still) ids.add(id); (give.shift() || (() => {}))({done:false, value:chunk(1)}); await settle(); }
  (give.shift() || (() => {}))({done:true}); await settle();
  t.eq([net.tries.length, R.b && R.b.length, ids.size], [1, 10, 10], 'treg, men det kommer noe: aldri avbrutt, og ventetida begynner på nytt for hver del');

  // it never comes: an error in the end, so the one who waits (towRoutes: a straight line) goes on
  R = start([stop, stop, stop, stop, stop]); for (let i = 0; i < 5; i++){ await settle(); fire(); } await settle();
  t.ok(R.err && net.tries.length === 5, 'kommer den aldri, er det en feil etter fem forsøk, ikke en evig venting', {err:R.err, n:net.tries.length});
}
