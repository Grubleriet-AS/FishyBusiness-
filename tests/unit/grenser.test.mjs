// How the limits of the places are made (tools/autonav/grenser.py, steg 289): every boat type is planned herself. A bigger one with a bane was
// taken to say a smaller one has one too; the new sjark (7.27 m high) then answered for the fast one (9.35 m) behind a bridge between the two
// (Codex' review of PR 1052), and ten ocean vessels were let in where they have no way. A vessel lying still in the way that hour is no limit.
// The planner is a stand-in; the types are the game's own.
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const FIL = new URL('../../tools/autonav/grenser.py', import.meta.url);
export default async function (t){
  const V = t.K.get('VESSELS'), JS = k => readFileSync(FIL, 'utf8').match(new RegExp('^' + k + ' = r"""([\\s\\S]*?)"""', 'm'))[1], src = JS('DYBDE');
  // at a place with `deep` m by the quay, for boats up to `maxLen` m; `shut(type)` says whether the planner finds no bane for her
  const run = async (deep, maxLen, shut, unit, dry) => { globalThis.fixBoats = () => [{boat:true}];   // (a vessel lies still in the way at the hour it is measured)
    const laid = [], E = {p:{x:0, y:0}, pt:{name:'X', mottak:true, p:{x:0, y:0}}}, Z = {p:{x:1, y:1}}; let ty = null;
    const BK = {end:async q => q.port ? E : Z, takes:(e, k) => V[k].len > maxLen, cond:c => { ty = c[0]; }, put:() => ({}), vecReady:async () => {},
      route:async () => { if (!laid.includes(ty)) laid.push(ty); if (globalThis.fixBoats().length) return {why:'Fant ingen bane: et fartøy som ligger stille, stenger veien', cause:'båt'}; return shut(ty) || {r:[1]}; }};
    const env = {BK, SJO:{on:true}, VESSELS:V, farbNeed:async () => {}, berthPose:(id, k) => ({x:0, y:0, hd:0, Lb:V[k].len, Bb:V[k].beam, face:{unit:!!unit}, a:0}), UNITS:unit ? {x:unit} : {}, ugeo:() => ({berth:{main:[0]}, E:60}), UNIT_END:2, INNSEILING:{}, BERTHPOSE:new Proxy({}, {ownKeys:() => ['x|' + 'main'], getOwnPropertyDescriptor:() => ({enumerable:true, configurable:true})}),
      sleep:async () => {}, depthNav:q => typeof deep === 'function' ? deep(q) : deep, depthFine:q => ({k:dry && dry(q) ? 0 : 1}), natLL:() => ({lat:60, lon:5}), performance};
    const r = await new Function(...Object.keys(env), 'return ' + src)(...Object.values(env))('x'); return {bat:r.bat, laid, plass:r.plass};
  };
  const all = Object.keys(V), upTo = m => all.filter(k => V[k].len <= m), bru = {why:'Fant ingen bane: brua er for lav for båten', cause:'bru'};
  const h = V.sjarkny, f = V.hurtigsjark; t.ok(h.draft >= f.draft && h.len >= f.len && h.beam >= f.beam && h.air < 8 && f.air > 8, 'den nye sjarken er lengre, bredere og dypere enn hurtigsjarken, men lavere', [h.air, f.air]);
  const A = await run(20, 11, k => V[k].air >= 8 && bru), high = upTo(11).filter(k => V[k].air >= 8);
  t.eq(high.map(k => (A.bat[k] || [])[0]), high.map(() => 'bru'), 'bak ei bru på 8 m: de som er høyere, er stengt ute av brua (' + high.join(', ') + ')');
  t.eq(upTo(11).filter(k => V[k].air < 8 && A.bat[k] !== null), [], 'og de lavere har vei');
  const B = await run(20, 1e3, k => k === 'skiff' && {why:'Fant ingen bane: for trangt for båten', cause:'trangt'});
  t.eq([B.bat.skiff && B.bat.skiff[0], all.filter(k => k !== 'skiff' && B.bat[k] !== null)], ['trangt', []], 'planleggeren sier nei bare for skiffen: hun er stengt ute, også når alle de større har vei og et fartøy ligger i veien den timen');
  t.eq([...B.laid].sort(), [...all].sort(), 'hver båt har sin egen rute');
  const C = await run(2.4, 1e3, () => null); t.eq(all.filter(k => V[k].draft + 0.5 - 0.05 > 2.4).filter(k => (C.bat[k] || [])[0] !== 'kai' || C.laid.includes(k)), [], 'for grunt ved kaia: stengt uten at en rute legges');
  // too shallow at the middle of the unit's face: she is measured at the nearest place along it with water enough, and how far that is, is said (steg 146)
  const G = await run(q => q.y * 1000 > 20 ? 9 : 1, 1e3, () => null, {u:[0, 1]}), k1 = 'kyst21', at = G.plass && G.plass[k1]; t.ok(G.bat[k1] === null && at >= 20 + V[k1].len / 2 - 1 && at <= 22 + V[k1].len / 2 && G.laid.includes(k1), 'for grunt midt på kaia: hun måles der det er vann nok langs den, og avstanden sies', [G.bat[k1], at]);
  // a corner of her over the chart's land by the face is its 5 m cells and let pass, but a place without one is taken first; and where there is no way from the nearest, one of the next 4 m along (Lesund with the boat of 45 m)
  { const dry = q => q.y * 1000 < 22 && q.y * 1000 > 20 && q.x > 0, deep2 = q => dry(q) ? -2.5 : q.y * 1000 > 20 ? 9 : 1, C = await run(deep2, 1e3, () => null, {u:[0, 1]}, dry), c = C.plass[k1]; t.ok(C.bat[k1] === null && c >= at + 1 && c <= at + 2, 'et hjørne over land ved kaia: litt lenger bort langs den', [c, at]);
    let asked = 0; const N = await run(q => q.y * 1000 > 20 ? 9 : 1, 1e3, k => k === k1 && ++asked < 3 ? {why:'for trangt', cause:'trangt'} : null, {u:[0, 1]}); t.ok(N.bat[k1] === null && N.plass[k1] === at + 2, 'ingen vei fra den nærmeste: to meter til', [N.bat[k1], N.plass[k1], at, asked]);
    const M = await run(q => q.y * 1000 > 20 ? 9 : 1, 1e3, k => k === k1 ? {why:'for trangt', cause:'trangt'} : null, {u:[0, 1]}); t.ok((M.bat[k1] || [])[0] === 'trangt' && M.plass[k1] === at, 'og er det ingen derfra heller: stengt, med den nærmeste', [M.bat[k1], M.plass[k1]]); }
  t.ok(all.filter(k => V[k].len / 2 + 20 > 58 - V[k].len / 2 + 1).every(k => (G.bat[k] || [])[0] === 'kai'), 'men ikke utenfor enden av kaia');
  // --ligger: the vessels that lie by a berth day and night. inWay(type, hour): whether her way goes through one of them with none round
  const ligger = async (near, inWay, cause) => { let ty = null; const S = {t:600, boat:{}}, FIX = {boats:null}, E = {p:{x:0, y:0}, pt:{name:'X'}}, hr = () => Math.round(S.t / 60) % 24, INN = {dybde:{x:{skiff:'trangt', sjark:'kai'}}, ligger:{x:{skiff:'trangt'}}};
    const BK = {end:async q => q.port ? E : {p:{x:1, y:1}}, takes:(e, k) => !!INN.dybde.x[k], cond:c => { ty = c[0]; }, put:() => ({}), vecReady:async () => {}, ready:async () => {}}, asked = new Set();
    const env = {BK, PLAN:{}, SJO:{on:true}, INNSEILING:INN, VESSELS:V, S, FIX, BOAT:{vmax:8}, farbNeed:async () => {}, fixBoats:() => { FIX.boats = {all:near(hr()) ? [{x:30, z:0}] : []}; }, planEnd:() => ({x:0, y:0, hd:0}), performance, planMeets:() => inWay(ty, hr()), planBane:async () => { asked.add(ty); return cause ? {why:['', ''], cause} : {bane:{}}; }};
    const r = await new Function(...Object.keys(env), 'return ' + JS('LIGGER'))(...Object.values(env))('x'); return {bat:r.bat, asked, t:S.t}; };
  const big = k => V[k].len > 50, D1 = await ligger(() => true, big); t.eq([Object.keys(D1.bat).sort(), D1.asked.has('sjark'), D1.asked.has('skiff'), D1.t], [all.filter(big).sort(), false, true, 600], 'fartøy som ligger der hele døgnet: bare de som aldri kommer forbi, er stengt ute. En som er stengt av kaia, spørres ikke, og det verktøyet la til sist, måles på nytt');
  t.eq([(await ligger(() => true, (k, h) => h < 20)).bat, (await ligger(h => h < 20, () => true)).bat, (await ligger(() => true, () => false, 'grunt')).bat], [{}, {}, {}], 'går de en gang i døgnet, er stedet åpent (hun venter), og det er det også når det ikke er fartøyene som stenger');
  t.ok(/^(OK .*\n){3}$/.test(execFileSync('python3', [decodeURIComponent(FIL.pathname), '--selftest'], {encoding:'utf8'})), 'og det som er lagt til, kan tas ut igjen uten at det målte røres');
  // --data: the ocean vessels, from the bench's runs. The biggest is planned and gets in, one is planned and does not, one is not planned at all
  const py = `import sys,json,tempfile,os; sys.path.insert(0, sys.argv[1]); import grenser as g
d=tempfile.mkdtemp(); T=os.path.join(d,'t.json'); R=os.path.join(d,'r.jsonl'); json.dump({'steder':{'x':{'id':'x','navn':'X','lat':60,'slag':'mottak','tar':{k:None for k in g.HAV}}}}, open(T,'w'))
L=[{'strek':s+'-x','type':k,**({'ingen_rute':'Fant ingen bane: for trangt for båten (1)'} if k=='bunntral' and s=='ut' else {})} for k in ('pelagisk','bunntral') for s in ('ut','inn')]
open(R,'w').write('\\n'.join(json.dumps(q) for q in L)); print(json.dumps(g.les(T,[R])['x']['bane']))`;
  const bane = JSON.parse(execFileSync('python3', ['-c', py, decodeURIComponent(new URL('.', FIL).pathname)], {encoding:'utf8'}));
  t.eq([bane.pelagisk, bane.bunntral, bane.snokrabbe], [true, false, null], 'havfiskebåtene: den største har vei, en mindre er stengt ute på veien ut, og en som ikke er planlagt, er ukjent og ikke åpen');
}
