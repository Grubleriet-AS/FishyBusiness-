// Towing another player's boat with a fleet (ui/10o-ptow.js, tilbakemelding #404): S.ptowH is the company's, but the tow is made fast
// by one boat. Before the fix every boat of the fleet towed: the speed cap and the extra fuel (ptowTowing) held for each boat the
// fleet loop bound, and any of them mooring anywhere finished the tow. Now the boat that made the line fast tows, and only she.
export const scripts = ['js/ui/10o-ptow.js'];
export default async function (t){
  const K = t.K, S = K.newState(); K.set('S', S); K.ensureFleet();
  const calls = [];
  globalThis.cloudRpc = (fn, a) => { calls.push(fn); return Promise.resolve(fn === 'tow_done' ? {ok:true, pay:false} : 'ok'); };
  for (const n of ['msg', 'save', 'toast', 'refreshAll', 'book', 'achAdd']) if (!(n in globalThis)) globalThis[n] = () => {};
  if (!('peerStates' in globalThis)) globalThis.peerStates = () => [];
  if (!('peerName' in globalThis)) globalThis.peerName = s => String(s);
  if (!('kr' in globalThis)) globalThis.kr = v => v + ' kr';
  const pid = S.boat.port || K.PORTS[0].id, v1 = K.curVessel(), v2 = K.newVesselObj(S.boat.type, pid);
  t.ok(S.fleet.length === 2 && v1.id !== v2.id, 'rederiet har to båter');

  // the tow taken and made fast from the first boat
  S.ptowH = {id:7, st:'come', x:S.boat.pos.x, y:S.boat.pos.y, user:'u', boat:'b'};
  K.PTOW.hook(); await new Promise(r => setTimeout(r, 0));
  t.eq(S.ptowH && S.ptowH.st, 'tow', 'slepet er festet');
  t.ok(K.ptowTowing(), 'båten som festet slepet, sleper');
  // the second boat (the fleet loop binds her for her minute, or the player looks at her)
  K.withVessel(v2, () => t.ok(!K.ptowTowing(), 'den andre båten i rederiet sleper ikke (fart og diesel som vanlig)'));
  // the second boat moors in a harbour far off: the tow goes on
  calls.length = 0;
  K.withVessel(v2, () => K.PTOW.docked(pid)); await new Promise(r => setTimeout(r, 0));
  t.ok(!calls.includes('tow_done') && S.ptowH && S.ptowH.st === 'tow', 'den andre båten som fortøyer, avslutter ikke slepet');
  // the boat with the tow moors: done
  K.PTOW.docked(pid); await new Promise(r => setTimeout(r, 0));
  t.ok(calls.includes('tow_done') && !S.ptowH, 'båten med slepet som fortøyer, avslutter det');
}
