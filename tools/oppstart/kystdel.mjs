// VK2 (steg 341, docs/planer/verden.md): the coast's pack out of the page. src/js/core/01-world.js lists what the game knows about the
// coast (COAST_PACK) and what every coast shares (FRAME_PACK), and a one-file build and the tools that run the core outside the page
// have them there. In every other build this takes the values out: each pack becomes a data element of its own (as the boat models:
// build.mjs writes it to data/<id>-<hash>.bin, ui/11-boot.js coastGet fetches it), the lists keep their names with undefined for the
// values, and COAST_AWAY says so. The lines stay where they were, so the source map holds.
import vm from 'node:vm';

const FRA = 'const FRAME_PACK = {', KYST = 'const COAST_PACK = {', TIL = '\nconst COAST_KEYS =', BORTE = '/*@kystborte*/false', RAMME = 'kyst-ramme';
const stopp = t => { throw new Error('kystpakka (tools/oppstart/kystdel.mjs): ' + t); };
const en = (html, s) => { const i = html.indexOf(s); if (i < 0 || html.indexOf(s, i + 1) >= 0) stopp('«' + s.trim() + '» står ikke nøyaktig én gang i siden'); return i; };

export function del(html){
  const a = en(html, FRA), b = en(html, TIL), k = en(html, KYST); en(html, BORTE);
  if (!(a < k && k < b)) stopp('pakkene står ikke i rekkefølgen FRAME_PACK, COAST_PACK, COAST_KEYS');
  const text = html.slice(a, b), [frame, coast] = vm.runInNewContext(text + '\n;[FRAME_PACK, COAST_PACK]');
  if (!/^[a-z][a-z0-9-]*$/.test(coast.id || '') || 'kyst-' + coast.id === RAMME) stopp('kysten har ikke et navn som kan stå i et filnavn: ' + coast.id);
  // each name starts a line, in the list's order, and its value is the rest of it and the lines up to the next name (or the end, «};»):
  // emptied, not taken out. The coast's id stays, so the page knows which file is its own
  const tom = (t, keys) => { const K = keys.slice(); let inne = false;
    const ut = t.split('\n').map(l => { if (l === '};'){ inne = false; return l; } if (K.length && l.startsWith('  ' + K[0] + ':')){ inne = true; return '  ' + K.shift() + ':undefined,'; } return inne ? '' : l; }).join('\n');
    if (K.length || inne) stopp('hvert navn skal begynne sin egen linje: ' + (K.join(', ') || 'slutten mangler')); return ut; };
  const left = tom(html.slice(a, k), Object.keys(frame)) + tom(html.slice(k, b), Object.keys(coast).filter(n => n !== 'id'));
  if (left.length > 4000) stopp('noe av pakka ble igjen i siden (' + left.length + ' tegn)');
  const packs = [{id:'kyst-' + coast.id, json:JSON.stringify(coast)}, {id:RAMME, json:JSON.stringify(frame)}];
  let out = (html.slice(0, a) + left + html.slice(b)).replace(BORTE, '/*@kystborte*/true');
  const at = out.indexOf('<script id="'); if (at < 0) stopp('siden har ingen dataelementer');
  out = out.slice(0, at) + packs.map(p => `<script id="${p.id}" type="application/octet-stream" data-coast>${Buffer.from(p.json).toString('base64')}</script>`).join('') + out.slice(at);
  return {html:out, packs};
}
// the packs asked for while the page itself is still coming, so the start does not wait for one after the other. page: with the elements
// emptied (data-src); the links go first in the head
export function forut(page){
  const src = [...page.matchAll(/<script id="kyst-[^"]+" type="application\/octet-stream" data-coast data-src="([^"]+)"/g)].map(m => m[1]);
  if (src.length !== 2) stopp('siden har ' + src.length + ' pakker, ikke 2');
  const at = page.indexOf('<title>'); if (at < 0) stopp('siden har ingen <title>');
  return page.slice(0, at) + src.map(s => `<link rel="preload" href="${s}" as="fetch" type="application/octet-stream" crossorigin>`).join('') + page.slice(at);
}
