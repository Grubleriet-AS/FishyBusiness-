// The runner itself (#366, 20.12.2026): run.mjs deals the test files to worker processes. This runs it on its own fixtures
// (tests/unit/kjorer/, red on purpose) and checks what no test file can see from the inside: a red check, a throw, a logged error,
// a file that cannot be loaded and a file with no checks are red in both ways of running, a worker that dies fails its file and the
// run, the files after it still run, every file is counted once and in order, and one process and several print the same lines.
import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RUN = join(dirname(fileURLToPath(import.meta.url)), 'run.mjs');
function run(jobs, ...filter){
  const env = {...process.env, KYST_UNIT_DIR:'kjorer', KYST_UNIT_JOBS:String(jobs)};
  delete env.KYST_UNIT_WORKER;   // (this test runs inside a worker itself: the runner it starts is a parent of its own)
  const r = spawnSync(process.execPath, [RUN, ...filter], {env, encoding:'utf8', timeout:120000});
  const lines = r.stdout.split('\n').filter(l => /^(OK|FEIL) /.test(l));
  return {code:r.status, lines, last:r.stdout.trim().split('\n').pop().replace(/på \d+ ms/, 'på # ms').replace(/\(kjernen[^)]*\)/, '()'),
    files:lines.map(l => l.split(' ')[1].replace(':', '')).filter((n, i, a) => n !== a[i - 1])};
}
const ALL = ['a_rod', 'b_kast', 'c_logg', 'd1_dor', 'd2_dor', 'e_gronn', 'f_last', 'g_tom', 'h_gronn', 'i_gronn', 'j_gronn', 'k1_legger', 'k2_arver'];
const ALIVE = ['a_', 'b_', 'c_', 'e_', 'f_', 'g_', 'h_', 'i_', 'j_', 'k1_', 'k2_'];

export default function (t){
  // two workers and two files that end the process one after the other: both workers die, and others must take their place
  const d = run(2);
  t.eq(d.code, 1, 'to arbeidere, to filer som avslutter prosessen: kjøringen er rød');
  t.eq(d.lines.filter(l => /arbeideren døde før fila var ferdig/.test(l)).map(l => l.split(':')[0]), ['FEIL d1_dor', 'FEIL d2_dor'], 'hver fil som tok livet av arbeideren sin, er FEIL');
  t.ok(d.lines.includes('OK e_gronn: grønn etter dem som døde') && d.lines.includes('OK j_gronn: grønn'), 'filene etter dem kjøres av nye arbeidere');
  t.eq(d.files, ALL, 'hver fil står én gang, i filenes rekkefølge');
  t.eq(d.last, '9 OK, 7 FEIL i 13 filer, på # ms (), fra tests/unit/kjorer/', 'sluttlinja teller dem, og sier at det er kjørerens egne prøvefiler');

  // the dead worker alone must turn the run red: everything else here is green
  const o = run(3, 'd1_', 'gronn');
  t.eq([o.code, o.last], [1, '4 OK, 1 FEIL i 5 filer, på # ms (), fra tests/unit/kjorer/'], 'en død arbeider blant bare grønne filer: kode 1');

  const s = run(1, ...ALIVE), p = run(3, ...ALIVE);
  t.eq(s.code, 1, 'én prosess: rød'); t.eq(p.code, 1, 'tre arbeidere: rød');
  t.eq(p.lines, s.lines, 'én prosess og tre arbeidere skriver de samme linjene');
  t.eq(s.last, '9 OK, 5 FEIL i 11 filer, på # ms (), fra tests/unit/kjorer/', 'og samme sluttlinje');
  t.eq(p.last, s.last, 'også med tre arbeidere');
  for (const [re, what] of [[/^FEIL a_rod: rød sjekk = 2 \(fikk 1\)$/, 'en rød sjekk'], [/^FEIL b_kast: Error: kastet i testen/, 'et kast'], [/^FEIL c_logg: console\.error fanget feil \{ a: 1 \}$/, 'en logget feil'],
    [/^FEIL f_last: .*finnes-ikke\.mjs/, 'en fil som ikke lar seg laste'], [/^FEIL g_tom: ingen sjekker utført/, 'en fil uten sjekker']])
    t.ok(p.lines.some(l => re.test(l)) && s.lines.some(l => re.test(l)), what + ' er FEIL i begge');

  // what a file leaves on globalThis goes with it (25.12.2026): snurrevad was red whenever it came to the same worker after egnlagring
  const k = run(1, 'k1_', 'k2_');
  t.eq([k.code, k.last], [0, '2 OK, 0 FEIL i 2 filer, på # ms (), fra tests/unit/kjorer/'], 'en fil arver ingenting av det fila før la på globalThis');

  const g1 = run(1, 'gronn'), g3 = run(3, 'gronn');
  t.eq([g1.code, g1.last], [0, '4 OK, 0 FEIL i 4 filer, på # ms (), fra tests/unit/kjorer/'], 'bare grønne filer, én prosess: kode 0');
  t.eq([g3.code, g3.last], [0, '4 OK, 0 FEIL i 4 filer, på # ms (), fra tests/unit/kjorer/'], 'bare grønne filer, tre arbeidere: kode 0');
}
