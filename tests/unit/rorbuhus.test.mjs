// The rorbuer's four houses (steg 328, core/07d-rorbu.js rorbuLooks): every one is in use along the coast, a player who goes from one rorbu to
// the next does not find the same house again, and what stands there is a model the page has with that colour in it. A look moves nothing: the
// berth and the boats that may lie there are the same.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K, {RORBUER, rorbuNear, VESSELS} = K, n = {}, like = [], farge = [], ukjent = [], F = ['rorbu', 'rorbu-d', 'rorbu-g', 'rorbu-h'];
  for (const R of RORBUER){ const [h, c] = R.v.split(':'); n[h] = (n[h] || 0) + 1; if (!F.includes(h) || !(+c >= 0 && +c < 4)) ukjent.push(R.id + ' ' + R.v);
    const q = rorbuNear(R.cand, 25).find(e => e.R !== R); if (q){ const [h2, c2] = q.R.v.split(':'); if (h2 === h) like.push(R.name + ' og ' + q.R.name); if (h2 === h && c2 === c) farge.push(R.name + ' og ' + q.R.name); } }
  t.ok(RORBUER.length > 500 && !ukjent.length, 'alle ' + RORBUER.length + ' rorbuene har et av de fire husene og en av de fire fargene ' + ukjent.slice(0, 3).join(', '));
  t.ok(F.every(h => n[h] > RORBUER.length * 0.12), 'alle fire er i bruk langs kysten (' + F.map(h => h + ' ' + n[h]).join(', ') + ')');
  t.ok(like.length <= RORBUER.length * 0.06, 'den nærmeste rorbua er nesten alltid et annet hus (' + like.length + ' unntak: ' + like.slice(0, 3).join(', ') + ')');
  t.ok(farge.length === 0, 'og aldri samme hus i samme farge ' + farge.slice(0, 3).join(', '));
  const by = k => { const L = RORBUER.filter(R => R.kind === k); return L.filter(R => /-g:/.test(R.v)).length / L.length; };
  t.ok(by(1) > by(0) * 1.5, 'den gamle med torvtak står oftest på de øde strendene (' + (by(1) * 100).toFixed(0) + ' % der, ' + (by(0) * 100).toFixed(0) + ' % ved fiskeværene)');
  const html = readFileSync(new URL('../../src/index.html', import.meta.url), 'utf8'); t.ok(F.every(h => html.includes('id="glb-' + h + '" type="application/octet-stream" data-ask>@include(data/harbour-' + h + '.b64)')), 'de fire nære modellene står i malen og hentes først når en er nær');
  // the models' own anchors, as the 3D view reads them: the colours, the bollards and the parts that must clear the ground
  const b = Buffer.from(readFileSync(new URL('../../src/data/bygg.b64', import.meta.url), 'utf8'), 'base64'), J = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()), A = (J.asset.extras || J.extras || (J.scenes && J.scenes[0].extras) || {}); const find = (o, k) => { if (!o || typeof o !== 'object') return null; if (o[k] && o[k].farger) return o[k]; for (const q of Object.values(o)){ const r = find(q, k); if (r) return r; } return null; };
  t.ok(F.every(h => { const M = find(J, h); return M && M.farger.length === 4 && M.bollards.length === 2 && M.foot.length >= 3 && M.foot.every(q => (q.length === 5 || q[5] > q[4]) && q[1] > q[0] && q[3] > q[2]) && M.foot.some(q => q.length === 6) && M.face.x0 === -7 && M.face.x1 === 7; }), 'hvert hus har fire farger, to pullerter, den samme kaia og målene som løfter det over bakken, med huset inn i en skråning bak');
  t.ok(['kyst15', 'sjark', 'skiff'].every(k => VESSELS[k].len <= K.SITE_MAXLEN) && VESSELS.kyst21.len > K.SITE_MAXLEN, 'båter opp til 15 m, ingen større');
}
