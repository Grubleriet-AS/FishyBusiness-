// Norwegian winter time, independently of the device's time zone and the simulated fishing season.
export default function (t){
  const {julKamp, turJulepost, JUL, turDur, newState} = t.K;
  const state = newState(); t.K.set('S', state);
  state.lang = 'en';
  t.eq(turDur(30), '5 h 00 min', 'timer på det engelske kortet');
  t.eq(turDur(30, 'no'), '5 t 00 min', 'norsk logg i engelsk spill');
  state.lang = 'no';
  t.eq(turDur(30, 'en'), '5 h 00 min', 'engelsk logg i norsk spill');
  const from = Date.UTC(2026, 11, 28, 5) / 1000, to = Date.UTC(2027, 0, 3, 19) / 1000;
  const A = {lag:true, open:true, w:51, from, to, now:from, uke:{pts:199}};
  t.ok(julKamp(A, 0) && !julKamp({...A, now:from - 1}, 0), 'laguka åpner kl. 06 norsk tid');
  t.ok(julKamp({...A, now:to - 1}, 0) && !julKamp({...A, now:to - 1}, 1000), '2. og 3. januar, også i åpen fane til kl. 20');
  for (const change of [{w:52}, {lag:false}, {open:false}, {uke:{done:true}}, {from:0}, {to:0}, {now:undefined}])
    t.ok(!julKamp({...A, ...change}, 0), 'ingen kamp med ' + Object.keys(change)[0] + ' utenfor vilkårene');
  const m = {id:7, k:'frakt', cls:'kort', what:['ved','firewood'], kg:30, hTot:36, pay:4000, from:'a', to:'b'};
  const board = [m, {...m, id:8, cls:'lang'}], original = JSON.stringify(board);
  t.ok(!turJulepost(board, JUL.from - 1) && !turJulepost(board, JUL.until), 'ingen julepost utenfor kalenderen');
  const p = turJulepost(board, JUL.from);
  t.ok(p.jul && p.what[0] !== m.what[0] && p.what[1] !== m.what[1], 'julevarer på begge språk');
  const {jul, ...ordinary} = p;
  t.eq(JSON.stringify({...ordinary, what:m.what}), JSON.stringify(board.find(b => b.id === p.id)), 'samme fraktvilkår');
  t.eq(JSON.stringify(board), original, 'visning endrer verken tilbud eller rekkefølge');
  t.eq(turJulepost([m], JUL.until - 1).what[0], 'nyttårspakker', 'kort tur på siste kalenderdag');
  t.ok(turJulepost([{...m, first:true}, board[1]], JUL.from).id === 8, 'hopper over førsteoppdraget');
  t.ok(!turJulepost([], JUL.from) && !turJulepost([{...m, id:-1}], JUL.from), 'tom tavle og ugyldig nummer');
  t.ok(!julKamp(null, 0) && !julKamp(A, -1000), 'ingen uke eller klokke stilt tilbake');
  for (const special of [{k:'best'}, {first:true}, {ask:true}, {chain:{}}, {lop:1}, {cls:'lop'}])
    t.ok(!turJulepost([{...m, ...special}], JUL.from), 'ingen julepost på ' + JSON.stringify(special));
  JUL.off = true;
  t.ok(!turJulepost(board, JUL.from) && !julKamp(A, 0), 'sesongen kan slås av i test');
}
