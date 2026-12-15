// The plan with line in tubs, all of them unbaited, in port (tilbakemelding #1241, 15.12.2026: the plan did nothing with the line in tubs
// on a sjark). The day planDay lays is «Går fra …, Hjem til …, Egnebua egner 8 stamper, Hviler»: no set, no haul. plan2NewDay took a day
// without a trip for an idle one and jumped to its end, so the baiting step was never done, the tubs stayed unbaited, and the next day
// was the same, for ever («Ikke noe å gjøre i dag: lina er ikke egnet»). Seen red against that: the tubs aboard and unbaited after the day.
// Without a map: the sea, the depth and the rules are stubbed (open water everywhere), as plan3jukstillegg.
export default function (t){
  const K = t.K, {newState, PORTS, plan3New, plan3Spots, plan3Derive, plan2NewDay, egnPort} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.gear = true;
  K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1);
  // (the UI's formatters, ui/02-format-state.js: the plan's texts and the baiting shed's log line use them; put back after, as egnagn)
  const was = {fmt:globalThis.fmt, kr:globalThis.kr, hm:globalThis.hm};
  globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ','); globalThis.kr = x => Math.round(+x || 0) + ' kr'; globalThis.hm = h => String(h);
  S.equip.linehaler = true; S.cash = 1e6; const L = S.pgear.lines.hyse; L.n = 8; L.baited = 0; L.bt = {}; S.pgear.bait = {makrell:60};
  const M = PORTS.find(p => p.mottak && egnPort(p)), C = {x:M.p.x + 3, y:M.p.y};
  b.status = 'port'; b.port = M.id; b.pos = {x:M.p.x, y:M.p.y}; b.rig = 'line'; S.me = S.cur; S.crew = [];
  const o = plan3New(C, 'line', {lk:'hyse', bait:'makrell'});
  t.eq(plan3Derive(o, plan3Spots(o)), null, 'planen med åtte uegnede stamper lages');
  for (const q of o.places){ q.at = null; q.move = false; q.sokT = S.t; }
  o.home = M.id; o.M = M.id; o.legs = {}; o.on = true; S.ops = o;
  plan2NewDay(o, S.t / 60);
  const day = o.run.day.steps.map(s => s.k), shore = (S.pgear.shore || []).filter(j => j.kind === 'egn' || j.kind === 'egnself').reduce((a, j) => a + j.n, 0), jobs = (S.jobs || []).filter(j => j.kind === 'egn').reduce((a, j) => a + j.n, 0);
  t.ok(day.includes('egning') && !day.includes('sett'), 'dagen er bare egningen i havn (' + day.join(' ') + ')');
  t.ok(L.n - L.baited < 8 || shore + jobs >= 8, 'stampene blir egnet: levert til egnebua eller i arbeid om bord (uegnet om bord ' + (L.n - L.baited) + ', i egnebua ' + shore + ', i arbeid ' + jobs + ')', o.run.wait);
  if (was.fmt === undefined) delete globalThis.fmt; else globalThis.fmt = was.fmt;
  if (was.kr === undefined) delete globalThis.kr; else globalThis.kr = was.kr;
  if (was.hm === undefined) delete globalThis.hm; else globalThis.hm = was.hm;
}
