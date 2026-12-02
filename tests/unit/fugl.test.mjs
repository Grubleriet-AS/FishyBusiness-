// The seabird feeding flocks (steg 182, core/12s-fugl.js): where the surface fish are, by day only, the same for every player at the
// same time, lasting a part of a slot and moving with the school, and the species by the month and the latitude.
export default function (t){
  const K = t.K; K.set('S', K.newState());
  const p = K.P(60.40, 4.95);                       // off Bergen
  const Hday = (Date.UTC(2027, 6, 15, 11) - K.EPOCH) / 36e5, Hnight = (Date.UTC(2027, 11, 15, 1) - K.EPOCH) / 36e5;
  // a stand-in fish model: mackerel thick in a band east of p, nothing elsewhere
  const den = (sp, q) => sp === 'makrell' && q.x > p.x ? 0.4 : 0;
  const rich = K.fuglFood({x:p.x + 1, y:p.y}, Hday, den), poor = K.fuglFood({x:p.x - 1, y:p.y}, Hday, den);
  t.near(rich, 12, 1e-9, 'overflatefisken: 30 × makrell (kg i timen på heatkartets skala)'); t.eq(poor, 0, 'ingen fisk, ingen mat');

  // over a day the flocks stand only where the fish are
  let inRich = 0, inPoor = 0, n = 0;
  for (let m = 0; m < 6 * 60; m += 10){ const H = Hday - 3 + m / 60; for (const f of K.fuglFlocks(p, H, 8, den)){ n++; if (f.p.x > p.x - 0.8) inRich++; else inPoor++; } }
  t.ok(n > 20, 'det står flokker der makrellen står (' + n + ' flokk-øyeblikk på seks timer)');
  t.ok(inPoor === 0, 'ingen flokk der det ikke er fisk (bortsett fra det de har drevet)', {inRich, inPoor});
  t.eq(K.fuglFlocks(p, Hnight, 8, () => 1).length, 0, 'i mørket står det ingen flokker');

  // the same for everyone: the same call gives the same flocks
  const a = JSON.stringify(K.fuglFlocks(p, Hday, 8, den)), b = JSON.stringify(K.fuglFlocks(p, Hday, 8, den));
  t.eq(a, b, 'samme sted og tid gir samme flokker (den felles verdenen)');

  // a flock lasts a part of its slot, and moves with the school while it lasts
  const f0 = K.fuglFlocks(p, Hday, 8, den)[0] || K.fuglFlocks(p, Hday + 0.3, 8, den)[0];
  t.ok(!!f0, 'en flokk å følge');
  if (f0){
    const H1 = f0.t0 + (f0.t1 - f0.t0) * 0.9, f1 = K.fuglFlocks(p, H1, 8, den).find(q => q.id === f0.id);
    t.ok(f0.t1 - f0.t0 >= K.FUGL.life[0] * K.FUGL.T - 1e-9 && f0.t1 - f0.t0 <= K.FUGL.life[1] * K.FUGL.T + 1e-9, 'varigheten er en del av tidsrommet');
    t.ok(!!f1 && Math.hypot(f1.p.x - f0.p.x, f1.p.y - f0.p.y) > 0.01, 'flokken flytter seg med stimen');
    t.ok(!K.fuglFlocks(p, f0.t1 + 1e-4, 8, den).some(q => q.id === f0.id), 'og er borte når tiden er ute');
    const c = K.fuglCount(f0); t.eq(Object.values(c).reduce((s, x) => s + x, 0), f0.n, 'artene teller opp til flokken');
  }

  // the species: the terns only in summer, the shares add up to 1
  const sum = o => Object.values(o).reduce((s, x) => s + x, 0);
  const jul = K.fuglMix(6, 60.4), jan = K.fuglMix(0, 60.4);
  t.near(sum(jul), 1, 1e-9, 'andelene blir 1'); t.ok(jul.terne > 0 && !jan.terne, 'ternene om sommeren, ikke i januar');
  t.ok(jan.sule > 0 && jan.maake > 0, 'havsule og måker også om vinteren');
}
