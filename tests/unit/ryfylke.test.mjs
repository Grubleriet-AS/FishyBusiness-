// The sounds of Ryfylke (step 347, 02.01.2027, docs/systemer/kart-og-terreng.md 4.9f): Sjernarøyane and Fisterøyene were filled in as land
// in the map, and what is made from the map had lost the quays, a sound of the tide and a harbour cabin's shore there. The overview
// (land200, dc200) is read through the game's own decoder, the rest from the data the core carries.
import { readFileSync } from 'node:fs';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
export default function (t){
  const K = t.K, D = new URL('../../src/data/', import.meta.url), les = f => JSON.parse(readFileSync(new URL(f, D), 'utf8'));
  const man = les('map/manifest.json'), buf = readFileSync(new URL('map/' + man.packs.find(p => p.kind === 'core').file, D)), hl = buf.readUInt32LE(4), head = JSON.parse(buf.subarray(8, 8 + hl).toString()), at = 8 + hl;
  const cell = (nm, [x, y]) => { const L = Object.assign({name:nm}, man.layers[nm]), ix = Math.floor(x / L.c), iy = Math.floor(y / L.c), bx = Math.floor(ix / L.n), by = Math.floor(iy / L.n), e = head.blocks.find(b => b[0] === nm && b[1] === bx && b[2] === by);
    return K.mapDecode(L, new Uint8Array(inflateRawSync(buf.subarray(at + e[3], at + e[3] + e[4]))))[(iy - by * L.n) * L.n + (ix - bx * L.n)]; };
  // the sounds are water in the overview, and the islands beside them are still land
  const sund = {'i Sjernarøyane, sør':[228.6, 1447.0], 'i Sjernarøyane, øst':[229.6, 1446.5], 'i Fisterøyene, nord':[235.5, 1452.3], 'i Fisterøyene, midt':[234.3, 1455.0], 'i Fisterøyene, øst':[236.9, 1457.3]};
  for (const k in sund) t.eq(cell('land200', sund[k]), 0, `sundet ${k} er sjø i oversikten`);
  const oyer = {Finnøy:[228.5, 1456.3], Ombo:[237.5, 1443.5], Bjergøy:[231.3, 1445.2]}; for (const k in oyer) t.eq(cell('land200', oyer[k]), 1, `${k} er fortsatt land`);
  t.ok(Object.values(sund).every(p => cell('dc200', p) > 0), 'og avstanden til land regnes derfra');
  // the six quays of the islands have their boats
  const F = les('ferje.json');
  for (const n of ['Helgøy', 'Nord-Hidle', 'Nesheim', 'Sør-Bokn', 'Byre', 'Halsnøy']){ const q = F.q.findIndex(e => e[0] === n && e[1] > 222000 && e[1] < 240000 && e[2] > 1435000 && e[2] < 1462000), s = F.s.filter(e => e.p.some(p => p[0].includes(q))).length;
    t.ok(q >= 0 && s > 0, `${n} har kai og anløp (${s} samband)`); }
  // the tide's sound is the real one, not the one the filled group made
  const S = les('strom.json').s, naer = (x, y) => S.some(e => Math.hypot(e[0] - x, e[1] - y) < 0.5); t.ok(naer(233.376, 1457.224) && !naer(236.552, 1459.244), 'sundet ved Sør-Bokn har strøm, og det oppdiktede er borte');
  // what a save remembers by its place in a list: the cabin is the same number, the lighthouses keep theirs and the three new come last
  const R = les('rorbuer.json'), r = (R.r || R)[492]; t.ok(r[3] === 'Selvåg' && Math.hypot(r[0] - 233.5, r[1] - 1459.5) < 0.05, 'rorbua Selvåg har nummeret sitt og står på Fogn');
  const Y = les('fyr.json'); t.eq(createHash('sha256').update(Y.slice(0, 134).map(f => f[3]).join('|')).digest('hex').slice(0, 16), 'd32b801d955e855f', 'de 134 fyrene fra før har plassene sine');
  t.eq(Y.slice(134).map(f => f[3]).join(), 'Andenes,Ona,Utsira', 'og de tre nye står sist');
}
