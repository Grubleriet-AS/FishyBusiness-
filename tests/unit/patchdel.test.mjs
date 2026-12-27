// The patch notes split (issue #1081, part B; tools/oppstart/patchdel.mjs and ui/phone/07-patch.js patchHent): the page keeps the newest
// notes whole and the id of every older one, the rest goes to patch.json, and the app fetches it when the list reaches the stubs.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { settInn } from '../../tools/ci/patchfil.mjs';
import { tabell } from '../../tools/ci/byggmerke.mjs';
import { del, I_SIDEN } from '../../tools/oppstart/patchdel.mjs';

const MERKE = 'const PATCH = ';
const lik = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const linjer = s => s.split('\n').length - 1;
// the table as the page has it after the split (JSON, which tabell's shape does not take: a stub has one field)
const iSiden = h => { const a = h.indexOf(MERKE) + MERKE.length; return JSON.parse(h.slice(a, h.indexOf(';\n', a))); };
const tikk = async (n = 6) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };

export default async function (t){
  // --- a made-up page: 30 notes, a date with a dash range, a comment line ending in «;» inside the list, texts with «;», «<» and U+2028
  const mk = i => ['n' + i, i === 0 || i === 25 ? '02.–03.10.2026' : '01.01.2026', 'Tittel ' + i + '; <b>', 'Title ' + i, [['a;b <x> ' + i, 'c\u2028d']]];
  const v = Array.from({length:30}, (_, i) => mk(i));
  const fore = 'x\n<script>\n  ', etter = '\nconst etter = 1;\n</script>\n';
  const kilde = MERKE + '[\n' + v.map((e, i) => '    ' + JSON.stringify(e) + ',\n' + (i === 10 ? '    // x;\n' : '')).join('') + '  ];';
  const side = fore + kilde + etter;
  t.ok(lik(tabell(side, 'PATCH'), v), 'den kunstige siden leses av tabell');
  const r = del(side, v);
  const inn = iSiden(r.html);
  t.eq([inn.length, inn.slice(0, I_SIDEN).every(e => e.length === 5), inn.slice(I_SIDEN).every(e => e.length === 1)], [30, true, true], 'siden har de 20 nyeste hele og bare id-en til de 10 eldre');
  t.ok(lik(inn.slice(0, I_SIDEN), v.slice(0, I_SIDEN)) && lik(inn.slice(I_SIDEN).map(e => e[0]), v.slice(I_SIDEN).map(e => e[0])), 'de hele er uendret, og id-ene står i samme rekkefølge');
  t.eq(linjer(r.html), linjer(side), 'like mange linjer som før');
  t.ok(r.html.startsWith(fore + MERKE) && r.html.endsWith(etter), 'teksten utenfor tabellen er uendret');
  const tab = r.html.slice(r.html.indexOf(MERKE), r.html.length - etter.length);
  t.ok(!/[<>\u2028\u2029]/.test(tab), 'ingen rå <, >, U+2028 eller U+2029 i tabellen i skriptet');
  const rest = JSON.parse(r.rest);
  t.ok(rest.v === 1 && lik(rest.e, v.slice(I_SIDEN)), 'patch.json har de 10 eldre, hele, i samme rekkefølge');
  t.eq([inn[0][1], rest.e[5][1]], ['02.–03.10.2026', '02.–03.10.2026'], 'datoen med tankestrek er hel både i siden og i fila');
  t.ok(!/[<>\u2028\u2029]/.test(r.rest), 'heller ikke rå tegn i patch.json');
  t.eq(del(side, v).html + del(side, v).rest, r.html + r.rest, 'to kjøringer gir de samme bytene');

  // --- what it refuses
  t.eq(del(fore + MERKE + '[\n' + v.slice(0, 20).map(e => '    ' + JSON.stringify(e) + ',\n').join('') + '  ];' + etter, v.slice(0, 20)), null, '20 notater eller færre deles ikke');
  t.throws(() => del(side.replace('  ];', '  ]; window.x = 1;'), v), 'en tabell som ikke slutter linja si (koden etter den på linja ville blitt borte)');
  t.throws(() => del(side, v.slice(1)), 'en verdi som ikke er tabellen i siden');
  t.throws(() => del(side.replace('    // x;\n', '    /*@@src js/x.js*/\n'), v), 'et kildemerke inne i tabellen');

  // --- the real list, as the build makes it
  const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
  const raw = settInn(readFileSync(join(SRC, 'js', 'ui', 'phone', '07-patch.js'), 'utf8'), SRC);
  const V = tabell(raw, 'PATCH'), R = del(raw, V);
  t.ok(V.length > 100, 'den ekte lista har mange notater (' + V.length + ')');
  t.ok(lik([...iSiden(R.html).slice(0, I_SIDEN), ...JSON.parse(R.rest).e], V), 'de hele i siden og notatene i patch.json gir hele lista tilbake');
  t.ok(I_SIDEN >= +/let patchN = (\d+)/.exec(raw)[1], 'siden har minst så mange hele som appen viser før «Vis flere»');

  // --- the app on the split list, against the same app on the whole one
  const app = (kode, fetch) => {
    const kall = {fetch:[], render:0, err:[]};
    const ctx = vm.createContext({S:{settings:{}}, L:(no, en) => no, isOpen:true, app:'patch', render:() => { kall.render++; },
      document:{querySelector:() => ({content:'abc'})}, fetch:u => { kall.fetch.push(u); return fetch(u, kall.fetch.length); },
      cloudErr:m => kall.err.push(m), errNoise:m => /Failed to fetch|Load failed/.test(m), setTimeout, Map, JSON, Promise});
    vm.runInContext(kode.slice(kode.indexOf(MERKE)), ctx);
    return {run:s => vm.runInContext(s, ctx), kall};
  };
  const kort = h => (h.match(/class="ph-card patchc"/g) || []).length;
  const svar = (j, status = 200) => Promise.resolve({ok:status === 200, status, json:() => Promise.resolve(j)});
  const hel = app(raw, () => { throw new Error('the whole list fetches nothing'); });
  const okFil = JSON.parse(R.rest), N = V.length;
  let paritet = true;
  for (const i of [3, 19, 20, 40, 300, N - 1, -1, -2]){
    const id = i === -1 ? 'undefined' : i === -2 ? '"finnes-ikke"' : 'PATCH[' + i + '][0]';
    const delt = app(R.html, () => svar(okFil));
    const sett = 'patchN = 20; S.settings.patchSeen = S.settings.patchLast = ' + id;
    hel.run(sett); delt.run(sett);
    if (hel.run('patchNew()') !== delt.run('patchNew()') || hel.run('patch()') !== delt.run('patch()') || delt.kall.fetch.length) paritet = false;
  }
  t.ok(paritet, 'vakt (grønn før og etter): merket, «Ny» og de 20 første er like med delt og hel liste, og ingenting hentes');

  // «Vis flere» reaches the stubs: the 20, the line that it is fetching, no «Vis flere», and one fetch however often it is drawn
  let slipp; const venter = new Promise(r => { slipp = r; });
  const a = app(R.html, () => venter.then(() => svar(okFil)));
  a.run('S.settings.patchLast = PATCH[300][0]; patchN = 70');
  const h70 = a.run('patch()'); a.run('patch(); patch(); patch()');
  t.eq([kort(h70), h70.includes('id="patchHenter"'), h70.includes('patchmore'), a.kall.fetch.length, a.kall.fetch[0]], [20, true, false, 1, 'patch.json?v=abc'], 'ved stubbene: 20 kort, «Henter eldre notater», ingen «Vis flere», og ett kall med versjonen');
  slipp(); await tikk();
  hel.run('S.settings.patchLast = PATCH[300][0]; patchN = 1e6'); a.run('patchN = 1e6');
  t.ok(a.kall.render >= 1, 'appen tegnes på nytt når notatene er kommet');
  t.eq(a.run('patch()'), hel.run('patch()'), 'etter hentingen er hele lista lik den som lå i siden, «Ny» med');

  // the network drops it: «Prøv igjen», nothing told to the error list, no fetch by itself; the tap fetches again
  const b = app(R.html, (u, n) => n === 1 ? Promise.reject(new TypeError('Failed to fetch')) : svar(okFil));
  b.run('patchN = 70'); b.run('patch()'); await tikk();
  const hb = b.run('patch()'); b.run('patch()');
  t.eq([hb.includes('data-pa="patchhent"'), hb.includes('id="patchFeil"'), b.kall.err.length, b.kall.fetch.length], [true, true, 0, 1], 'nettet feiler: «Prøv igjen», ingen feilmelding til lista, og ingen ny henting av seg selv');
  b.run("PHENT.feil = ''"); b.run('patch()'); await tikk();
  b.run('patchN = 1e6');
  t.eq([b.kall.fetch.length, kort(b.run('patch()'))], [2, N], '«Prøv igjen» henter på nytt, og alle notatene står');

  // the server answers wrong: told, and the stubs stay as they were
  const c = app(R.html, () => svar(null, 500)); c.run('patchN = 70; patch()'); await tikk();
  t.eq([c.kall.err[0], c.run('patch()').includes('patchhent')], ['patch: HTTP 500', true], 'HTTP 500 meldes som «patch: HTTP 500», og «Prøv igjen» står');
  const d = app(R.html, () => svar({v:2, e:okFil.e})); d.run('patchN = 70; patch()'); await tikk();
  t.eq([d.run('PATCH.slice(' + I_SIDEN + ').every(p => p.length === 1)'), d.run('patch()').includes('patchhent')], [true, true], 'en fil av en annen versjon fyller ingenting');
  // a file without two of the ids (a rollback): exactly those two are left out, nothing throws
  const e = app(R.html, () => svar({v:1, e:okFil.e.filter((_, i) => i !== 3 && i !== 50)}));
  e.run('patchN = 1e6; patch()'); await tikk();
  const he = e.run('patch()');
  t.eq([kort(he), he.includes('patchHenter'), he.includes('patchhent')], [N - 2, false, false], 'en fil som mangler to notater: nøyaktig de to står ikke, og lista er ferdig');
}
