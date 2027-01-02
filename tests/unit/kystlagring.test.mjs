// The save knows which coast a boat is on (steg 345, VK4, core/01f-land.js): Norway is written with nothing, so a save from before the
// coasts is the same sign for sign; a new boat gets the coast that is in; a save from a coast (or a kind) this page has not is told apart
// (saveFremmed, which load() stops the start on, tests/kystlagringtest.py); no two places in the sea share a catch cell, over every coast
// that is to come; a harbour's id says its coast, in signs the server keeps; and a boat paid for at Kystmegleren is never lost.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MIG = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'supabase', 'migrations');
// two places far apart on each coast of Jonas' list (29.12.2026) that lies in the game's one map plane (UTM zone 33)
const KYSTER = {norge:[[58.0, 7.0], [70.4, 31.1]], sverige:[[55.4, 13.4], [65.8, 24.1]], danmark:[[55.1, 14.7], [55.5, 8.2]], finland:[[60.1, 24.9], [65.0, 25.4]], shetland:[[60.15, -1.14], [60.8, -0.8]],
  faroyene:[[61.4, -6.7], [62.3, -6.5]], england:[[50.0, -5.7], [55.7, -2.0]], irland:[[51.5, -9.6], [55.2, -7.0]], skottland:[[55.8, -6.2], [58.6, -3.1]], estland:[[58.2, 22.1], [59.5, 25.9]], litauen:[[55.7, 21.1], [55.3, 21.2]],
  latvia:[[56.5, 21.0], [57.7, 24.3]], polen:[[53.9, 14.3], [54.4, 18.7]], tyskland:[[53.6, 7.0], [54.4, 13.6]], island:[[63.4, -20.3], [66.1, -18.0]], svalbard:[[78.2, 15.6], [76.5, 16.5]], gronland:[[64.2, -51.7], [69.2, -51.1]],
  gronlandost:[[65.6, -37.6], [70.5, -22.0]]};

export default function (t){
  const K = t.K, {newState, ensureFleet, newVesselObj, storeVessel, bindVessel, curVessel, vesselById, vget, VKEYS, COAST_IN, PORTS, RORBUER, saveFremmed, boatKyst, portKyst, kystHavner, gridKeyX, stockIdx, P, mbApply, mktState, portServices, finishSet} = K, gridKeyY = K.get('gridKeyY');
  // the save as save() writes it (ui/02-format-state.js): the bound boat's fields in her own row, and not beside it
  K.set('depthF', () => 30); globalThis.fmt = globalThis.fmt || (v => String(v)); globalThis.toast = () => {}; globalThis.coordStr = () => '69°N'; globalThis.gearLogEntry = s => ({id:s.id});   // (no map in Node, and the words from ui/)
  const lagre = S => { storeVessel(curVessel()); const o = Object.assign({}, S); for (const k of VKEYS) delete o[k]; return JSON.stringify(o); };
  const nytt = () => { const S = newState(); K.set('S', S); ensureFleet(); S.me = S.cur; return S; };
  const yard = PORTS.find(p => portServices(p).verft), teine = () => finishSet({s:{kind:'teine', pot:Object.keys(K.POTS)[0], n:4, bait:'makrell'}, a:{x:500, y:300}, b:{x:500.2, y:300}, n:4, done:4}, 0);

  // 1. Norway: nothing is written, and a boat without a coast is Norway's
  { const S = nytt(); newVesselObj('sjark', yard.id); teine(); const raw = lagre(S);
    const r = JSON.parse(raw); t.ok(![r, ...r.fleet].some(v => 'kyst' in v) && r.fleet.length === 2 && r.sets.length === 1, 'en norsk lagring får ikke noe nytt felt, heller ikke med en ny båt og redskap ute');
    t.eq([S.fleet.map(boatKyst), saveFremmed(JSON.parse(raw))], [['norge', 'norge'], ''], 'båter uten merke er norske, og lagringen kan åpnes'); }

  // 2. another coast in: the first boat, a new one and the gear are hers; each keeps her own through the fleet's rounds
  const inne = (id, f) => { const was = COAST_IN.id; COAST_IN.id = id; try { return f(); } finally { COAST_IN.id = was; } };
  const skotsk = inne('skottland', () => { const S = nytt(), v = newVesselObj('sjark', yard.id); teine(); return {S, v, raw:lagre(S), her:saveFremmed(JSON.parse(lagre(S)))}; });
  t.eq([skotsk.S.fleet.map(boatKyst), skotsk.her], [['skottland', 'skottland'], ''], 'på en annen kyst får den første og den nye båten kysten som er inne, og lagringen åpnes der');
  t.ok(skotsk.S.sets.length === 1 && boatKyst(vesselById(skotsk.S.sets[0].vid)) === 'skottland', 'redskapet hører til båten som satte det', skotsk.S.sets.map(s => s.vid));
  { const S = nytt(), v = inne('skottland', () => newVesselObj('sjark', yard.id)), a = curVessel();
    storeVessel(a); bindVessel(v); const under = S.kyst; storeVessel(v); bindVessel(a);
    t.eq([under, S.kyst, boatKyst(a), boatKyst(v)], ['skottland', undefined, 'norge', 'skottland'], 'to båter på hver sin kyst holder hver sin gjennom flåtens runde'); }

  // 3. what the page cannot open
  const o = JSON.parse(skotsk.raw), norsk = JSON.parse(lagre(nytt()));
  t.eq(saveFremmed(o), 'skottland', 'en skotsk lagring er fremmed på en norsk side');
  t.eq(inne('skottland', () => saveFremmed(norsk)), 'norge', 'og en norsk på en skotsk side');
  t.eq(saveFremmed({...norsk, fleet:[norsk.fleet[0], o.fleet[1]]}), 'skottland', 'én båt på en ukjent kyst er nok, også når den du følger, er norsk');
  t.eq(saveFremmed({v:2, boat:{type:'trebat'}, kyst:'skottland'}), 'skottland', 'en lagring uten flåte leses på båten selv');
  t.eq([saveFremmed({...norsk, v:3}), saveFremmed({v:1, boat:{}}), saveFremmed(null), saveFremmed('x'), saveFremmed({v:2, boat:{type:'trebat'}})], ['v3', '', '', '', ''], 'en lagring av et senere slag er fremmed; gamle, tomme og ødelagte lagringer går som før');

  // 4. the catch cells: one key a place, everywhere (negative sides too), whole numbers JavaScript and the server hold exactly
  { let feil = 0; const seen = new Map();
    for (const [id, ends] of Object.entries(KYSTER)) for (const [la, lo] of ends){ const p = P(la, lo);
      if (Math.abs(p.x) > 5000 || Math.abs(p.y) > 5000) t.ok(false, id + ' ligger innenfor det serveren tar imot av plasser', p);
      for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++){ const q = {x:p.x + i * K.STK.c, y:p.y + j * K.STK.c}, k = stockIdx(q), sted = Math.floor(q.x / K.STK.c) + ',' + Math.floor(q.y / K.STK.c);
        if (!Number.isSafeInteger(k) || k < 0 || gridKeyX(k) + ',' + gridKeyY(k) !== sted || seen.has(k) && seen.get(k) !== sted) feil++; seen.set(k, sted); } }
    t.ok(!feil && seen.size > 1500, 'ingen to steder deler en fangstrute, på noen av kystene som skal med (' + Object.keys(KYSTER).length + ' kyster, ' + seen.size + ' ruter)', {feil}); }

  // 5. a harbour's id says its coast: none of Norway's begins as another coast's (two have a hyphen, the sign of a place north of the map's zero), and a new one's gets through the server's own rule
  const utenfor = [...PORTS, ...RORBUER].filter(p => portKyst(p.id) !== 'norge').map(p => p.id);
  t.eq([utenfor, portKyst('skottland-lerwick'), portKyst(yard.id), portKyst('')], [[], 'skottland', 'norge', 'norge'], 'havna sier kysten sin, og alle de ' + PORTS.length + ' havnene her er norske');
  t.ok((kystHavner(), true), 'de norske havnene går gjennom sjekken i oppstarten');
  t.throws(() => inne('skottland', kystHavner), 'og en ny kyst med havner uten navnet på kysten stopper den');
  { const f = readdirSync(MIG).filter(x => /\.sql$/.test(x)).sort().filter(x => /function (public\.)?land_put\(/.test(readFileSync(join(MIG, x), 'utf8'))).at(-1), sql = readFileSync(join(MIG, f), 'utf8');
    const m = /land_put\.port, ''\), '\[\^([^\]]+)\]', '', 'g'\), (\d+)\)/.exec(sql), id = 'skottland-stornoway', ut = m && id.replace(new RegExp('[^' + m[1] + ']', 'g'), '').slice(0, +m[2]);
    t.eq(ut, id, 'serveren lagrer navnet på havna helt (land_put i ' + f + ')');
    t.ok(/case when land_put\.acc in \('open', 'lukket'\) then land_put\.acc else 'none' end/.test(sql), 'og en landing uten norsk gruppe teller ikke i Norges kvoter der'); }

  // 6. Kystmegleren: a boat paid for that this page cannot place waits on the server, and one from a yard that is gone comes to the nearest
  { const S = nytt(), n = S.fleet.length, rad = (id, d) => ({id, kind:'boat', listing:id, kr:0, data:{vessel:{type:'sjark', name:'Prøven', equip:{}, lic:null}, from:yard.id, port:yard.id, price:500000, name:'Prøven', ...d}});
    const fr = rad(1, {from:'skottland-lerwick', port:'skottland-lerwick'}), ny = rad(2, {vessel:{type:'enbåttypesomkommer', name:'Prøven'}});
    t.eq([mbApply([fr, ny]), S.fleet.length - n, mktState().mb.done], [[], 0, []], 'en betalt båt fra en kyst eller av en type siden ikke har, er ikke merket som levert: hun venter');
    PORTS.push({...yard, id:'skottland-lerwick'}); try { t.eq([inne('skottland', () => mbApply([fr])), S.fleet.length - n, boatKyst(S.fleet.at(-1)), vget(S.fleet.at(-1), 'boat').port], [[1], 1, 'skottland', 'skottland-lerwick'], 'og kommer når siden har kysten'); } finally { PORTS.pop(); }
    t.eq([mbApply([rad(3, {from:'m999999', port:'m999999'})]), S.fleet.length - n], [[3], 2], 'et norsk verft som er borte: hun kommer til det nærmeste');
    const p = vget(S.fleet.at(-1), 'boat').port; t.ok(PORTS.some(q => q.id === p && portServices(q).verft), 'som er et verft', p);
    t.eq([mbApply([fr, rad(3, {}), {id:4, kind:'boat', listing:4, kr:0, data:{name:'Tom'}}]), S.fleet.length - n], [[1, 3, 4], 2], 'en båt som er kommet, kommer ikke igjen, og en rad uten båt blir ikke stående'); }
}
