// The patch notes (ui/phone/07-patch.js): every entry is [id, date, no, en, lines] and every line is a pair of strings. A missing comma
// between two lines turns them into an index (`[a, b] [c, d]` is `[a, b][d]`, undefined), and patch() then threw when the app opened
// (the error list 04.11.2026: TypeError reading '0' at 07-patch.js from patch).
// From steg 238 (11.12.2026) a new note is a file of its own (ui/phone/patch/<id>.json) that the build lays in at the top of PATCH
// (tools/ci/patchfil.mjs): the list is read here as the build makes it, the files in, and the badge for «new» is tried with a note
// from a file.
import { readFileSync, mkdirSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import vm from 'node:vm';
import { settInn, lesAlle, les, somJs, DIR } from '../../tools/ci/patchfil.mjs';

export default function (t){
  const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
  const raw = readFileSync(join(SRC, 'js', 'ui', 'phone', '07-patch.js'), 'utf8');
  const liste = tekst => { const a = tekst.indexOf('const PATCH = ['), b = tekst.indexOf('const patchNew', a); return vm.runInNewContext(tekst.slice(a + 'const PATCH = '.length, b).trim().replace(/;$/, '')); };
  t.ok(raw.indexOf('const PATCH = [') >= 0 && raw.includes('.../*@patch(' + DIR + ')*/[],'), 'PATCH står i 07-patch.js, med plassen for notatfilene øverst');
  const PATCH = liste(settInn(raw, SRC)), filer = lesAlle(SRC, raw), bare = liste(raw);
  const bad = [];
  for (const p of PATCH){
    if (!Array.isArray(p) || p.length !== 5 || !Array.isArray(p[4]) || !p[4].length) { bad.push(String(p && p[0])); continue; }
    p[4].forEach((l, i) => { if (!Array.isArray(l) || l.length !== 2 || typeof l[0] !== 'string' || typeof l[1] !== 'string') bad.push(p[0] + ' linje ' + i); });
  }
  t.eq(bad, [], 'hver patchnote har id, dato, tittel på to språk og linjer som er par av tekster');
  const ids = PATCH.map(p => p[0]);
  t.eq(ids.filter((id, i) => ids.indexOf(id) !== i), [], 'ingen id er brukt to ganger');
  // the list as it stood is the same, entry for entry, below the notes from the files
  t.eq(PATCH.length, filer.length + bare.length, 'bygget legger notatfilene til, og tar ingenting bort');
  t.ok(JSON.stringify(PATCH.slice(filer.length)) === JSON.stringify(bare), 'oppføringene som sto i lista, er de samme og i samme rekkefølge');
  t.ok(JSON.stringify(PATCH.slice(0, filer.length)) === JSON.stringify(filer), 'notatfilene står øverst, nyeste først');

  // a made-up tree: two note files above a list, and the game's own patchNew on the result
  const d = mkdtempSync(join(tmpdir(), 'patchtest-'));
  try {
    mkdirSync(join(d, DIR), {recursive:true});
    const fil = e => writeFileSync(join(d, DIR, e[0] + '.json'), JSON.stringify(e));
    const ny = ['rutefane-111226', '11.12.2026', 'Rutefanen', 'The route tab', [['Norsk «linje» & mer.', 'English line.']]], eldre = ['kart-101226', '10.12.2026', 'Kartet', 'The chart', [['a', 'b']]];
    fil(ny); fil(eldre); writeFileSync(join(d, DIR, 'LES.md'), 'ikke et notat');
    const mal = "  const PATCH = [\n    .../*@patch(" + DIR + ")*/[],\n    ['gammel-011226', '01.12.2026', 'A', 'A', [\n       ['a', 'b']]],\n    ['p0', '02.10.2026', 'B', 'B', [\n       ['a', 'b']]]];\n  " +
      raw.slice(raw.indexOf('const patchNew'), raw.indexOf('\n', raw.indexOf('const patchNew'))) + '\n';
    const ut = settInn(mal, d), P = liste(ut);
    t.eq(P.map(p => p[0]), ['rutefane-111226', 'kart-101226', 'gammel-011226', 'p0'], 'notatfilene øverst, nyeste dato først, så lista');
    t.eq(ut.split('\n').length, mal.split('\n').length, 'filene settes inn på én linje (linjenumrene i fila flytter seg ikke)');
    const ny_ = seen => vm.runInNewContext(ut.slice(ut.indexOf('const PATCH')) + '; patchNew()', {S:{settings:{patchSeen:seen}}});
    t.eq([ny_('gammel-011226'), ny_('kart-101226'), ny_('rutefane-111226'), ny_(undefined), ny_('finnes-ikke')], [2, 1, 0, 4, 4],
      'merket for «nytt» teller notatene over det spilleren har sett, også når de kommer fra filer');
    // a file that is not a note stops the build, and so does an id the list already has
    const feiler = e => { fil(e); try { settInn(mal, d); return false; } catch (x) { return true; } finally { rmSync(join(d, DIR, e[0] + '.json')); } };
    t.eq([feiler(['html-111226', '11.12.2026', '<img src=x onerror=alert(1)>', 'x', [['a', 'b']]]), feiler(['gammel-011226', '11.12.2026', 'A', 'A', [['a', 'b']]])], [true, true],
      'en notatfil med HTML, eller med en id lista alt har, stopper bygget');
    t.eq([!!les('a-1.json', '["a-1","11.12.2026","A","A",[["a","b"]],"x"]').feil, !!les('a-1.json', '["a-1","11.12.2026",{"toString":1},"A",[["a","b"]]]').feil, !!les('a-1.json', 'x()').feil], [true, true, true],
      'bare de fem feltene, bare tekst, bare JSON');
    t.ok(!/[<>\u2028\u2029]/.test(somJs([['a-1', '11.12.2026', 'A\u2028', 'A', [['</script>', 'b']]]])), 'det som legges i siden, kan ikke avslutte skriptet det står i');
  } finally { rmSync(d, {recursive:true, force:true}); }
}
