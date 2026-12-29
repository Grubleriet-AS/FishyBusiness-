// The shops' three looks (steg 327, core/06c-steder.js): t the old trading place, u the red sea house, s the hall of today; every one is in use along
// the coast, and a player who sails from one shop to the next one does not find the same building again. The shops still sell gear only and take
// the coastal boats at the same berth: a look moves nothing.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K, {PORTS, UNITS, VESSELS} = K, d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), B = PORTS.filter(p => p.sted === 'butikk'), n = {t:0, u:0, s:0}, like = [], farge = [];
  t.ok(B.length > 50 && B.every(p => { const U = UNITS[p.id]; return U && U.sb === 1 && 'tus'.includes(U.v) && U.c >= 0 && U.c < 4 && K.ugeo(U) === K.UNIT; }), 'alle ' + B.length + ' butikkene har et av de tre utseendene, på den vanlige kaia');
  for (const p of B){ n[UNITS[p.id].v]++; const q = B.filter(x => x !== p).sort((a, b) => d(a.p, p.p) - d(b.p, p.p))[0]; if (d(q.p, p.p) < 60 && UNITS[q.id].v === UNITS[p.id].v) like.push(p.name + ' og ' + q.name); if (UNITS[p.id].c) farge.push(p.id); }
  t.ok(Math.min(n.t, n.u, n.s) > B.length * 0.2, 'alle tre er i bruk langs kysten (' + n.t + ' handelssteder, ' + n.u + ' sjøhus, ' + n.s + ' haller)');
  t.ok(like.length <= B.length * 0.12, 'den nærmeste butikken ser nesten alltid annerledes ut (' + like.length + ' unntak: ' + like.slice(0, 3).join(', ') + ')');
  t.ok(farge.length > B.length * 0.5, 'fargene varierer (' + farge.length + ' av ' + B.length + ' har en annen enn den første)');
  t.ok(B.every(p => !p.fuel && !p.ice && !p.mottak && !Object.keys(VESSELS).some(k => VESSELS[k].cls !== 'hav' && /Småbåtverftet/.test((K.placeWhy(p, k) || [''])[0]))), 'butikkene selger bare utstyr, og tar de samme båtene som før');
  // the models the page and the pipeline know
  const html = readFileSync(new URL('../../src/index.html', import.meta.url), 'utf8'); t.ok(['s', 't', 'u'].every(v => html.includes('id="glb-harbour-' + v + '" type="application/octet-stream" data-ask>@include(data/harbour-unit-' + v + '.b64)')), 'de nære modellene hentes når en butikk er nær, ikke ved oppstart');
  t.ok(B.every(p => UNITA_OK(K, p)), 'hver butikk står i lista 3D-en tegner');
}
const UNITA_OK = (K, p) => K.UNITA.includes(K.UNITS[p.id]);
