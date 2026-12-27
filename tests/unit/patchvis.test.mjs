// The patch notes' app (ui/phone/07-patch.js patch(), issue #1081): it draws the newest notes and a «Vis flere» button, not every note
// at once (about 590 cards and 1700 lines in one innerHTML, and two findIndex a card for the «Ny» mark). The list is read as the build
// makes it (the note files in), and the app's own patch() is run on it with the phone's few names stubbed.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { settInn } from '../../tools/ci/patchfil.mjs';

export default function (t){
  const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
  const raw = settInn(readFileSync(join(SRC, 'js', 'ui', 'phone', '07-patch.js'), 'utf8'), SRC);
  const code = raw.slice(raw.indexOf('const PATCH = ['));
  const ctx = vm.createContext({S:{settings:{}}, L:(no, en) => no});
  vm.runInContext(code, ctx);
  const run = s => vm.runInContext(s, ctx), cards = h => (h.match(/class="ph-card patchc"/g) || []).length, news = h => (h.match(/class="pnew"/g) || []).length;
  const total = run('PATCH.length'), more = h => h.includes('data-pa="patchmore"');
  t.ok(total > 60, 'lista har mange notater (' + total + '), så taket kan prøves');

  // a player who has seen the fourth newest note: the three above it are «Ny»
  run('S.settings.patchLast = PATCH[3][0]');
  const h1 = run('patch()');
  t.eq([cards(h1), news(h1), more(h1)], [20, 3, true], 'appen tegner de 20 nyeste, de tre over det spilleren har sett er «Ny», og «Vis flere» står under');
  t.ok(h1.indexOf(run('PATCH[0][2]')) >= 0 && h1.indexOf(run('PATCH[19][2]')) >= 0 && h1.indexOf('<h4>' + run('PATCH[20][2]')) < 0, 'det er de 20 øverste i lista');

  // «Vis flere» gives 50 more, until the whole list is shown, and then the button is gone
  run('patchN += 50');
  t.eq(cards(run('patch()')), 70, '«Vis flere» gir 50 til');
  run('patchN = 1e6');
  const hAll = run('patch()');
  t.eq([cards(hAll), more(hAll), news(hAll)], [total, false, 3], 'når alt vises, er knappen borte, og «Ny» er det samme');

  // «Ny» as before: nothing for a player who has seen nothing (a new player) or whose seen note is not in the list any more
  run('patchN = 20; S.settings.patchLast = undefined');
  t.eq(news(run('patch()')), 0, 'ingen «Ny» for den som ikke har sett noe');
  run('S.settings.patchLast = "finnes-ikke"');
  t.eq(news(run('patch()')), 0, 'ingen «Ny» når notatet spilleren så sist, ikke står i lista');
  // a seen note further down than the cap: every card shown is «Ny»
  run('S.settings.patchLast = PATCH[40][0]');
  t.eq(news(run('patch()')), 20, 'har spilleren vært borte lenge, er alle de 20 som vises «Ny»');
}
