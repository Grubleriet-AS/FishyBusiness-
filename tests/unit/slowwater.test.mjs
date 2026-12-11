// The hull's way through the water when no route sails her, and the slow water she leaves (core/05f-kjolvann.js hullWay and
// slowWater, Magnus 10.12.2026): drifting and jigging, the run back up to the ground (no wake before), setting and hauling gear.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, V = K.get('VESSELS');
  const hullWay = K.get('hullWay'), slowWater = K.get('slowWater'), wakeProfile = K.get('wakeProfile');
  const kn = w => w.v / 0.5144, sj = V.sjark;
  S.t = 600; b.status = 'fishing'; b.gop = null;
  // the run back up over the ground at five knots (lieDrift, b.drv.up): the engine drives her, fast enough for the ordinary wake
  b.drv = {x:0, y:-5 * 1852 / 60 / 1000, t:S.t, st:'fishing', up:true};
  let w = hullWay(b);
  t.ok(w && w.eng && Math.abs(kn(w) - 5) < 0.01, `tilbake opp over feltet: ${w && kn(w).toFixed(2)} knop for motor`);
  t.ok(wakeProfile(sj, kn(w), {}, {lvl:2}).A > 0.05, 'og det gir vanlig kjølvann');
  t.ok(slowWater(sj, w, 1).str === 0, 'ingen glattvannsgate i fem knop: kjølvannet har tatt over');
  // drifting: the leeway alone, not the current (which carries the water with her)
  b.drv = {x:0.05, y:0.03, t:S.t, st:'fishing', w:{x:0.3 * 60 / 1000, y:0}};
  w = hullWay(b);
  t.ok(w && !w.eng && Math.abs(w.v - 0.3) < 1e-9 && w.dx === 1, `driver: ${w && w.v.toFixed(2)} m/s gjennom vannet, bare vinddriften`);
  const beam = slowWater(sj, w, 0), ahead = slowWater(sj, {v:0.3, dx:1, dy:0, eng:true}, 1);
  t.ok(beam.str > 0.5 && beam.eddy > 0, `glattvann og virvler bak henne når hun driver: ${beam.str.toFixed(2)}`);
  t.ok(Math.abs(beam.hw - sj.len / 2) < 1e-9 && Math.abs(ahead.hw - sj.beam / 2) < 1e-9, 'gata er så bred som hun er på tvers av veien: lengden flatt for vinden, bredden rett fram');
  t.ok(beam.len >= 1.5 * sj.len && beam.len <= 6 * sj.len, `gata når ${beam.len.toFixed(0)} m, 1,5 til 6 lengder`);
  // an old minute's drift with no leeway stored, or a stale status: nothing
  b.drv = {x:0.05, y:0.03, t:S.t, st:'fishing'}; t.ok(hullWay(b) === null, 'drift uten vinddriften lagret: ingenting');
  b.drv = {x:0.05, y:0.03, t:S.t, st:'sailing', w:{x:0.01, y:0}}; t.ok(hullWay(b) === null, 'driften fra en annen tilstand: ingenting');
  // (an old minute's: lieDrift is skipped while she lies hove to, 05-vessels.js, and its last b.drv stays behind; the kontroll
  // 10.12.2026 found a run back up drawn as a 5 knot wake for as long as she lay hove to)
  b.drv = {x:0, y:-0.15, t:S.t - 30, st:'fishing', up:true}; t.ok(hullWay(b) === null, 'en gammel tur opp igjen (hun ligger bi): ingenting');
  b.drv = {x:0.05, y:0.03, t:S.t - 30, st:'fishing', w:{x:0.01, y:0}}; t.ok(hullWay(b) === null, 'en gammel drift: ingenting');
  // setting and hauling (b.gop.mv, core/10-gear.js): the screw drives her along the string, and that minute's move wins over a drift
  b.drv = {x:0.05, y:0.03, t:S.t, st:'fishing', w:{x:0.01, y:0}};
  b.gop = {mv:{x:0.035, y:0, t:S.t}}; w = hullWay(b);
  t.ok(w && w.eng && Math.abs(kn(w) - 0.035 * 1000 / 60 / 0.5144) < 1e-9, `setting: ${w && kn(w).toFixed(1)} knop langs lenka, ikke driften`);
  b.gop = {mv:{x:0.007, y:0, t:S.t}}; w = hullWay(b);
  t.ok(w && slowWater(sj, w, 1).str > 0.3, `trekking i ${kn(w).toFixed(2)} knop: for sakte for kjølvannsbølger, men gata bak henne er der (${slowWater(sj, w, 1).str.toFixed(2)})`);
  b.gop = {mv:{x:0.007, y:0, t:S.t - 1}}; b.drv = null; t.ok(hullWay(b) === null, 'forrige minutts trekk: ingenting');
  t.ok(slowWater(sj, null, 1).str === 0, 'stille: ingenting');
}
