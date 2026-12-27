// The patch notes split (issue #1081, part B): the page keeps the newest notes whole and only the id of every older one; the older
// notes go to patch.json beside the page, fetched the first time the player asks for them (ui/phone/07-patch.js patchHent). The list
// keeps its length and every id, so the badge (patchNew), «Ny» and the newest id stay exact without the file.
// Pure: no reading or writing of files. build.mjs calls it after the tables are read (tools/ci/byggmerke.mjs tabell).
import { tabell } from '../ci/byggmerke.mjs';

export const I_SIDEN = 20;
const MERKE = 'const PATCH = ';
// (as JSON in a script: no </script> can close it, and U+2028/U+2029 are line ends in older engines)
const esc = s => s.replace(/[<>\u2028\u2029]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
const lik = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const leser = (t, v) => { try { return lik(tabell(t, 'PATCH'), v); } catch (e) { return false; } };
const linjer = s => s.split('\n').length - 1;

// The page with PATCH split, and the rest as the text of patch.json; null when there is nothing to split. v is the value tabell read.
export function del(html, v){
  if (!Array.isArray(v) || v.length <= I_SIDEN) return null;
  const a0 = html.indexOf(MERKE); if (a0 < 0) throw new Error('patchdel: «' + MERKE.trim() + '» står ikke i siden');
  const a = a0 + MERKE.length;
  // the end of the statement: the first «;» at a line end whose prefix reads back as v
  let k = -1;
  for (let i = html.indexOf(';\n', a); i >= 0; i = html.indexOf(';\n', i + 1)) if (leser(html.slice(0, i + 1), v)){ k = i; break; }
  if (k < 0) throw new Error('patchdel: fant ikke slutten på PATCH');
  // a statement that ends before the end of its line would drop the code after it on that line
  for (let i = html.lastIndexOf('\n', k) + 1; i < k; i++) if (html[i] === ';' && leser(html.slice(0, i + 1), v)) throw new Error('patchdel: PATCH må slutte linja si');
  const span = html.slice(a, k + 1);
  if (span.includes('/*@@src ')) throw new Error('patchdel: et kildemerke inne i PATCH');
  const side = [...v.slice(0, I_SIDEN), ...v.slice(I_SIDEN).map(e => [e[0]])];
  // (the same number of lines, so the source map and every line after the table stay where they were)
  const js = esc(JSON.stringify(side)), rep = js + ';' + '\n'.repeat(linjer(span));
  const out = html.slice(0, a) + rep + html.slice(k + 1);
  // (read back as JSON, which is what was written: tabell's shape wants five fields in every entry, and a stub has one)
  let tilbake = null; try { tilbake = JSON.parse(out.slice(a, a + js.length)); } catch (e) {}
  if (!lik(tilbake, side)) throw new Error('patchdel: den delte tabellen leses ikke tilbake');
  if (linjer(out) !== linjer(html)) throw new Error('patchdel: antall linjer endret seg');
  if (/[<>\u2028\u2029]/.test(rep)) throw new Error('patchdel: et tegn som ikke skal stå rått i et skript');
  return {html: out, rest: esc(JSON.stringify({v: 1, e: v.slice(I_SIDEN)}))};
}
