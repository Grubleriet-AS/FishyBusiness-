// Gamvik: before the departure minute there is a leg, but baneSail has not started it yet.
// Observe the real bench, including its hull samples, over a wait, a move and arrival.
import {readFileSync} from 'node:fs';

export default function(t){
  const src = readFileSync(new URL('../../tools/autonav/benk.js', import.meta.url), 'utf8');
  const pl = {idx:0, b2:{at:-1, i:-1, s:0}}, g = {i0:0}, S = {plan:pl, boat:{}}, window = {};
  const world = {S, window, HIND:{C:1}, tideH:() => 0, dynTick:() => {}, KN_MS:0.51444,
    dynCalOf:() => ({P:{}}), dynSquat:() => 0, baneLeg:() => g, baneOf:() => ({B:{len:20}}),
    baneV:() => 1, baneAt:(B, s) => ({X:s, Z:0, psi:0})};
  new Function(...Object.keys(world), '(' + src + ')()')(...Object.values(world));
  const {BK} = window, c = {m:0, st:{}}, seen = [];
  BK.sweep = (c, p) => seen.push(p.X);
  const step = fn => { const before = BK.banePre(S.plan); fn(); BK.watchBane(c, before); };
  step(() => {});
  t.eq(c.m, 0, 'venter ved kai uten å seile');
  t.eq(seen.length, 0, 'ingen treffprøver foran en båt som venter');
  step(() => { Object.assign(pl.b2, {at:0, i:0, s:8}); });
  t.eq(c.m, 8, 'første åtte meter');
  step(() => {});
  t.eq(c.m, 8, 'stopp på banen');
  step(() => { S.plan = null; });
  t.eq(c.m, 8, 'avbrutt tur teller ikke resten av banen');
  S.plan = pl;
  step(() => { pl.b2.s = 20; S.plan = null; });
  t.eq(c.m, 20, 'siste del telles én gang ved ankomst');
  t.eq(seen.join(','), '2,4,6,8,10,12,14,16,18,20', 'hele skrogsjekken én gang');
}
