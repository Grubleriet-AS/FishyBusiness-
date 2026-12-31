// VK2 (steg 341, docs/planer/verden.md): the coast's pack out of the page. src/js/core/01-world.js lists what the game knows about the
// coast (COAST_PACK) and what every coast shares (FRAME_PACK), and a one-file build and the tools that run the core outside the page
// have them there. In every other build this takes the values out: each pack becomes a data element of its own (as the boat models:
// build.mjs writes it to data/<id>-<hash>.bin, ui/11-boot.js coastGet fetches it), the lists keep their names with undefined for the
// values, and the line that puts the packs in at the end of the core (18-fakta.js) goes: coastGet does that. The lines stay where they
// were, and build.mjs' marks of the source file (MARK) on theirs, so the error list points at the right line after the pack too.
//
// The values are read as data (JSON.parse) and never run: every name starts a line and has a data file's JSON after it, or a JSON string
// (@text). Anything else there, an expression or a comment that is not a mark, stops the build.

const FRA = 'const FRAME_PACK = {', KYST = 'const COAST_PACK = {', TIL = '\nconst COAST_KEYS =', START = '\ncoastStart(COAST_PACK, FRAME_PACK);', RAMME = 'kyst-ramme', MERKE = /\/\*@@src [^@]+?:\d+@@\*\//g;
const stopp = t => { throw new Error('kystpakka (tools/oppstart/kystdel.mjs): ' + t); };
const en = (html, s) => { const i = html.indexOf(s); if (i < 0 || html.indexOf(s, i + 1) >= 0) stopp('«' + s.trim() + '» står ikke nøyaktig én gang i siden'); return i; };

// one list's names and values, and its text with the values gone: a name's value is the rest of its line and the lines up to the next name
// (or the end, «};»), emptied and not taken out. fra: how the list opens, id: what may stand after that on its first line (the coast's
// id stays in the page, so the page knows which file is its own)
function verdier(t, fra, id){
  const L = t.split('\n'), v = {}, ut = [L[0]], hode = L[0].slice(fra.length), m = id ? id.exec(hode) : hode === '';
  if (!m) stopp('lista skal begynne «' + fra + (id ? "id:'<kysten>',»" : '») alene på linja'));
  if (id) v.id = m[1];
  let navn = '', tekst = [];
  const ferdig = siste => { if (!navn) return;
    const s = tekst.join('\n').trim(); if (!siste && !s.endsWith(',')) stopp('verdien av ' + navn + ' slutter ikke med komma');
    if (Object.hasOwn(v, navn)) stopp(navn + ' står to ganger');
    try { v[navn] = JSON.parse(siste ? s : s.slice(0, -1)); } catch (e){ stopp('verdien av ' + navn + ' er ikke JSON (' + e.message.slice(0, 120) + ')'); }
  };
  let slutt = false;
  for (const hel of L.slice(1)){
    const l = hel.replace(MERKE, ''), mk = (hel.match(MERKE) || []).join('');
    if (slutt){ if (l.trim()) stopp('noe står etter lista'); ut.push(hel); continue; }
    if (l === '};'){ ferdig(true); slutt = true; ut.push(hel); continue; }
    const n = /^  ([A-Za-z]\w*):(.*)$/.exec(l);
    if (n){ ferdig(false); navn = n[1]; tekst = [n[2]]; ut.push('  ' + navn + ':undefined,' + mk); }
    else { if (!navn) stopp('lista skal begynne med et navn'); tekst.push(l); ut.push(mk); }
  }
  if (!slutt || !navn) stopp('slutten av lista mangler');
  return {v, tom:ut.join('\n')};
}

export function del(html){
  const a = en(html, FRA), b = en(html, TIL), k = en(html, KYST), s = en(html, START);
  if (!(a < k && k < b && b < s)) stopp('pakkene står ikke i rekkefølgen FRAME_PACK, COAST_PACK, COAST_KEYS, coastStart');
  const frame = verdier(html.slice(a, k), FRA), coast = verdier(html.slice(k, b), KYST, /^id:'([a-z][a-z0-9-]*)',$/);
  if ('kyst-' + coast.v.id === RAMME) stopp('kysten kan ikke hete det samme som ramma: ' + coast.v.id);
  const left = frame.tom + coast.tom;
  if (left.length > 4000) stopp('noe av pakka ble igjen i siden (' + left.length + ' tegn)');
  const packs = [{id:'kyst-' + coast.v.id, json:JSON.stringify(coast.v)}, {id:RAMME, json:JSON.stringify(frame.v)}];
  let out = (html.slice(0, a) + left + html.slice(b, s) + '\n' + html.slice(s + START.length));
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
