// How the limits of the places are made (tools/autonav/grenser.py, steg 289): every boat type is planned herself. A bigger one with a bane was
// taken to say a smaller one has one too; the new sjark (7.27 m high) then answered for the fast one (9.35 m) behind a bridge between the two
// (Codex' review of PR 1052), and ten ocean vessels were let in where they have no way. A vessel lying still in the way that hour is no limit.
// The planner is a stand-in; the types are the game's own.
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const FIL = new URL('../../tools/autonav/grenser.py', import.meta.url);
export default async function (t){
  const V = t.K.get('VESSELS'), src = readFileSync(FIL, 'utf8').match(/^DYBDE = r"""([\s\S]*?)"""/m)[1];
  // at a place with `deep` m by the quay, for boats up to `maxLen` m; `shut(type)` says whether the planner finds no bane for her
  const run = async (deep, maxLen, shut) => { globalThis.fixBoats = () => [{boat:true}];   // (a vessel lies still in the way at the hour it is measured)
    const laid = [], E = {p:{x:0, y:0}, pt:{name:'X', mottak:true, p:{x:0, y:0}}}, Z = {p:{x:1, y:1}}; let ty = null;
    const BK = {end:async q => q.port ? E : Z, takes:(e, k) => V[k].len > maxLen, cond:c => { ty = c[0]; }, put:() => ({}), vecReady:async () => {},
      route:async () => { if (!laid.includes(ty)) laid.push(ty); if (globalThis.fixBoats().length) return {why:'Fant ingen bane: et fartøy som ligger stille, stenger veien', cause:'båt'}; return shut(ty) || {r:[1]}; }};
    const env = {BK, SJO:{on:true}, VESSELS:V, farbNeed:async () => {}, berthPose:(id, k) => ({x:0, y:0, hd:0, Lb:V[k].len, Bb:V[k].beam}), BERTHPOSE:new Proxy({}, {ownKeys:() => ['x|' + 'main'], getOwnPropertyDescriptor:() => ({enumerable:true, configurable:true})}),
      sleep:async () => {}, depthNav:() => deep, depthFine:() => ({k:1}), natLL:() => ({lat:60, lon:5}), performance};
    const r = await new Function(...Object.keys(env), 'return ' + src)(...Object.values(env))('x'); return {bat:r.bat, laid};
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
  // --data: the ocean vessels, from the bench's runs. The biggest is planned and gets in, one is planned and does not, one is not planned at all
  const py = `import sys,json,tempfile,os; sys.path.insert(0, sys.argv[1]); import grenser as g
d=tempfile.mkdtemp(); T=os.path.join(d,'t.json'); R=os.path.join(d,'r.jsonl'); json.dump({'steder':{'x':{'id':'x','navn':'X','lat':60,'slag':'mottak','tar':{k:None for k in g.HAV}}}}, open(T,'w'))
L=[{'strek':s+'-x','type':k,**({'ingen_rute':'Fant ingen bane: for trangt for båten (1)'} if k=='bunntral' and s=='ut' else {})} for k in ('pelagisk','bunntral') for s in ('ut','inn')]
open(R,'w').write('\\n'.join(json.dumps(q) for q in L)); print(json.dumps(g.les(T,[R])['x']['bane']))`;
  const bane = JSON.parse(execFileSync('python3', ['-c', py, decodeURIComponent(new URL('.', FIL).pathname)], {encoding:'utf8'}));
  t.eq([bane.pelagisk, bane.bunntral, bane.snokrabbe], [true, false, null], 'havfiskebåtene: den største har vei, en mindre er stengt ute på veien ut, og en som ikke er planlagt, er ukjent og ikke åpen');
}
