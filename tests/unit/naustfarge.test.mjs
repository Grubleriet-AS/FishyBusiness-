// The naust's walls by the part of the country (steg 321, core/07c-naust.js naustFarge): grey in the north, tarred on the west coast, an old red
// further south, and the model has the three colours (tools/harbour/naust.py anchors.farger) on boards of a paint zone of their own.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K, {PORTS} = K, at = (lat, lon) => { const p = K.P(lat, lon); return K.naustFarge({o:[p.x * 1000, p.y * 1000]}); };
  t.ok(at(69.58, 17.56) === 0 && at(70.66, 23.68) === 0 && at(67.93, 13.09) === 0, 'grått i nord: Vangshamn, Hammerfest og Reine');
  t.ok(at(60.39, 5.32) === 1 && at(62.47, 6.15) === 1 && at(59.15, 5.25) === 1, 'tjærebredd på Vestlandet: Bergen, Ålesund og Skudeneshavn');
  t.ok(at(58.03, 7.46) === 2 && at(63.68, 8.67) === 2 && at(58.46, 8.77) === 2, 'rødt på Sørlandet og i Trøndelag: Mandal, Hitra og Arendal');
  const n = [0, 0, 0]; for (const p of PORTS) if (p.mottak) n[at(...(q => [q.lat, q.lon])(K.natLL(p.p)))]++; t.ok(n.every(q => q > 10), 'alle tre er i bruk langs kysten (' + n.join(', ') + ' mottak)');
  const b = Buffer.from(readFileSync(new URL('../../src/data/bygg.b64', import.meta.url), 'utf8'), 'base64'), J = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
  const find = o => { if (!o || typeof o !== 'object') return null; if (o.naust && o.naust.farger) return o.naust; for (const q of Object.values(o)){ const r = find(q); if (r) return r; } return null; }, M = find(J);
  t.ok(M && M.farger.length === 3 && M.farger[0].every(q => q === null) && M.farger[1][1].length === 3 && M.farger[2][1][0] > 2 * M.farger[2][1][1], 'modellen har de tre fargene, og den i nord er treet som det er');
}
