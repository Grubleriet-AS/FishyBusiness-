// The wake's foam lasts as long as the boat makes it last (view3d/14-sea.js wakeFoamTau, 07.12.2026): the trail behind her is her
// speed times a lifetime that grows with her draft and with planing, the same in metres whatever the game's clock. Before, 14 s for
// every boat at the 6x clock drew hundreds of metres of white behind the trebat at 5 knots.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'view3d', '14-sea.js');

export default function (t){
  const src = readFileSync(SRC, 'utf8'), m = src.match(/const wakeFoamTau = ([^\n]*?);\n/);
  t.ok(!!m, 'wakeFoamTau står i 14-sea.js');
  if (!m) return;
  const tau = new Function('return ' + m[1])(), VESSELS = t.K.get('VESSELS');
  // the trail's length to where the foam is gone (amount 0.06): ground speed (rate x speed) times 2.81 tau
  const trail = (type, kn, pf = 0, rate = 6) => rate * kn * 0.5144 * 2.81 * tau(VESSELS[type].draft, pf, rate);
  const tb = trail('trebat', 5.3), sj = trail('sjark', 8);
  t.ok(tb > 40 && tb < 70, `trebåten ved 5,3 knop: ${tb.toFixed(0)} m kjølvann (40-70 m, rundt åtte båtlengder)`);
  t.ok(sj > 2 * tb, `sjarken ved 8 knop: ${sj.toFixed(0)} m, mer enn dobbelt trebåtens`);
  t.ok(Math.abs(trail('trebat', 5.3, 0, 3) - tb) < 0.5, 'samme lengde i meter uansett spillets klokke (rate 3 og 6; under taket på 12 s)');
  t.ok(trail('trebat', 5.3, 1) > 1.9 * tb, 'et skrog i plan kaster mer luft: kjølvannet varer om lag dobbelt så lenge');
  t.ok(2.81 * tau(20, 1, 6) <= 12.01, 'aldri lenger enn 12 s på skjermen, uansett dypgang og planing');
  // a roll of the birth window (foamStep) moves t0 by 128/255 of it once the frame's time passes 0.95 of it: what is older goes
  const w = src.match(/win:\[(\d+), \d+\]/), keep = w ? (0.95 - 128 / 255) * +w[1] : 0;
  t.ok(keep >= 12, `en rulling av fødselsvinduet (${w && w[1]} s) beholder ${keep.toFixed(1)} s, minst de 12 s det eldste skummet lever`);
  t.ok(2.81 * tau(1.6, 0, 1) > 2.81 * tau(1.6, 0, 6) * 1.9, 'en båt som ligger stille, beholder skummet fra slaget lenger enn sporet under fart (klokka 1 mot 6)');
}
