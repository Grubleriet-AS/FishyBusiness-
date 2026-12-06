// The plan for the notifications (ui/10g-push.js pushPlan, klynge:a9c4e72d): a 504 from the server on push_plan (a time-out at the
// gateway, 456 times in three days) is the server or the network letting the call down, not a fault of the game for the error log. It is
// tried once more a while later, if the plan is still the one to send, and then left for the next change of the screen. A real failure
// (a 400: the call itself is wrong) is still logged.
export const scripts = ['js/ui/10g-push.js'];
const timers = [];
export const stubs = {navigator:{userAgent:'node', language:'nb', onLine:true, storage:{}, serviceWorker:{}}, PushManager:function (){}, Notification:function (){},
  setTimeout:(f, ms) => { timers.push({f, ms}); return timers.length; }};
export default async function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.settings.push = true;
  const G = globalThis, keep = {CLOUD:G.CLOUD, TAB:G.TAB, cloudRpc:G.cloudRpc, err:console.error};
  let calls = 0, errs = 0, answer = 'push_plan 504';
  G.CLOUD = {on:true, user:{id:'u'}}; G.TAB = {held:false, lost:false};
  G.cloudRpc = fn => { calls++; return answer ? Promise.reject(new Error(answer)) : Promise.resolve(0); };
  console.error = () => { errs++; };
  const settle = () => new Promise(r => setImmediate(r));
  try {
    K.pushPlan(false); await settle();
    t.eq(calls, 1, 'planen sendes');
    t.eq(errs, 0, 'en 504 fra push_plan skrives ikke som feil i spillet');
    t.eq(timers.length, 1, 'den prøves én gang til litt senere');
    t.ok(timers[0] && timers[0].ms >= 5000, `ikke straks (${timers[0] && timers[0].ms} ms)`);
    K.pushPlan(false); await settle();
    t.eq(calls, 1, 'samme plan sendes ikke på nytt mens den venter');
    timers[0].f(); await settle();
    t.eq(calls, 2, 'den andre gangen går');
    t.eq(timers.length, 1, 'og så ikke flere ganger');
    t.eq(errs, 0, 'heller ikke den andre 504-en skrives som feil');
    t.eq(K.PUSH.last, '', 'planen er glemt, så neste skifte sender den');

    // the plan changed while the second go waited: the old one is not sent
    timers.length = 0; K.pushPlan(false); await settle();
    K.PUSH.last = 'en nyere plan'; timers[0].f(); await settle();
    t.eq(calls, 3, 'en eldre plan sendes ikke når en nyere er sendt');

    // a real fault is still logged, and not tried again
    timers.length = 0; K.PUSH.last = ''; answer = 'push_plan 400'; K.pushPlan(false); await settle();
    t.eq(errs, 1, 'en 400 skrives som feil');
    t.eq(timers.length, 0, 'og prøves ikke igjen');

    // a plan that goes through
    answer = null; K.PUSH.last = ''; K.pushPlan(false); await settle();
    t.eq(K.PUSH.last, '[]', 'en plan som går gjennom, huskes');
  } finally { Object.assign(G, {CLOUD:keep.CLOUD, TAB:keep.TAB, cloudRpc:keep.cloudRpc}); console.error = keep.err; }
}
