// The handbook's pages as web pages (OV4, steg 243, docs/planer/handbok-oppslagsverk.md; Jonas 14.12.2026, the goal's point 5: «hver
// side er også en vanlig nettside, norsk og engelsk, bygd fra samme innhold, lesbar uten innlogging og synlig for Google»).
// From the same files as the game's handbook (src/handbok/<id>.json, read by sider.mjs), one page a language, at the address the core's
// switch names (HB_WEB and hbWebUrl in core/00b-game-site.js; today detstorebla.no/handbok/<id> and thecoldbluegame.com/handbook/<id>),
// with a front page a language, the canonical address and hreflang both ways (x-default the English), sitemap.xml and robots.txt.
// The numbers are the game's own: the core is run here as the unit tests run it (tests/unit/run.mjs), with an address on the game's
// domain so the world's clock and calendar are on, and a fresh game at the world's minute now (newState, ensureFleet). What follows the
// year (the quotas, the licences) is the game year the world's clock stands in when the pages are built, and says so beside it
// (Jonas 14.12.2026, «Avgjort av økta» point 2). A mark the core does not know stops the build. The pages need no script: the links,
// the tables, «Se også» and the sources are plain HTML.
//
//   build.mjs calls bygg({src, dist, kanal}) for every build but KYST_ONE.
//   node tools/handbok/nett.mjs <out> [--sider <folder>] [--kanal test]   builds them alone (the test that sees a mark left, tests/handboknett.py)
import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { utvid } from '../ci/byggmerke.mjs';
import { lesAlle, tekster, LENKE } from './sider.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
export const MAKS_BYTES = 50000;   // a page's weight at most (the startmelding's «under 50 KB»; tests/handboknett.py measures it)

// ---- the core in Node, as tests/unit/run.mjs runs it: the core files in the template's order as the body of one function, with the
// browser's names as parameters (as little of the browser as the core's top level needs), and the names this needs handed out
const PARAMS = ['Math', 'window', 'self', 'document', 'localStorage', 'sessionStorage', 'navigator', 'location', 'requestAnimationFrame', 'cancelAnimationFrame',
  'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'addEventListener', 'removeEventListener', 'dispatchEvent', 'matchMedia', 'Worker', 'Image', 'Audio',
  'AudioContext', 'webkitAudioContext', 'fetch', 'screen', 'innerWidth', 'innerHeight', 'devicePixelRatio', 'alert', 'confirm', 'open', 'scrollTo', 'getComputedStyle', 'history'];
function nettleser(host){
  const noop = () => {}, el = () => ({style:{}, classList:{add:noop, remove:noop, toggle:noop, contains:() => false}, setAttribute:noop, getAttribute:() => null,
    addEventListener:noop, removeEventListener:noop, appendChild:noop, querySelector:() => null, querySelectorAll:() => [], getContext:() => null, textContent:'', hidden:true, dataset:{}});
  const store = {}, storage = {getItem:k => k in store ? store[k] : null, setItem:(k, v) => { store[k] = String(v); }, removeItem:k => { delete store[k]; }, clear:noop, key:() => null, length:0};
  const document = {getElementById:() => null, querySelector:() => null, querySelectorAll:() => [], createElement:el, createElementNS:el, body:el(), documentElement:el(), head:el(),
    addEventListener:noop, removeEventListener:noop, hidden:false, visibilityState:'visible', fonts:{ready:Promise.resolve()}};
  // (an address on the game's own domain: WCLOCK.on, so the minute is the world's and the calendar the world's, core/01-world.js)
  const location = {hostname:host, host, protocol:'https:', pathname:'/', search:'', hash:'', href:'https://' + host + '/', origin:'https://' + host};
  const w = {document, localStorage:storage, sessionStorage:storage, navigator:{userAgent:'node', language:'nb', onLine:true, storage:{}}, location,
    requestAnimationFrame:() => 0, cancelAnimationFrame:noop, setTimeout:() => 0, clearTimeout:noop, setInterval:() => 0, clearInterval:noop,
    addEventListener:noop, removeEventListener:noop, dispatchEvent:noop, matchMedia:() => ({matches:false, addEventListener:noop}),
    Worker:function (){ this.postMessage = noop; this.terminate = noop; }, Image:function (){}, Audio:function (){}, AudioContext:undefined, webkitAudioContext:undefined,
    fetch:() => Promise.reject(new Error('no network in the build')), screen:{width:1280, height:800}, innerWidth:1280, innerHeight:800, devicePixelRatio:1,
    alert:noop, confirm:() => false, open:noop, scrollTo:noop, getComputedStyle:() => ({getPropertyValue:() => ''}), history:{replaceState:noop, pushState:noop}};
  w.window = w; w.self = w; w.Math = Object.create(Math);
  return w;
}
export function kjerne(src){
  const filer = [...readFileSync(join(src, 'index.html'), 'utf8').matchAll(/@include\((js\/core\/[^)]+)\)/g)].map(m => m[1]);
  if (!filer.length) throw new Error('handbok (nett): no js/core in src/index.html');
  const core = filer.map(f => '// ---- ' + f + '\n' + utvid(src, f)).join('\n');
  const ut = '\nreturn {settS:v => { S = v; }, newState, ensureFleet, worldT, yearH, hbFakta, hbTekst, hbTabell, hbMerker, hbWebUrl, HB_WEB, GAME_SITES, gameName, gameHome, WCLOCK};';
  const w = nettleser('detstorebla.no');
  return new Function(...PARAMS, core + ut)(...PARAMS.map(p => w[p]));
}

// ---- what the web page says around the page's own text
const T = {
  hb:['Håndboka', 'The handbook'], forside:['Håndboka', 'The handbook'], annet:['English', 'Norsk'],
  intro:['Svar på det spillerne lurer på i @spill@: kvoter og hjemmel, redskap, båter og resten. Det samme står i Håndboka på telefonen i spillet, med søk.',
    'Find out where to fish, how to land your catch and which boat to buy next. You can also search this handbook on your phone in @spill@.'],
  vanlige:['Vanlige spørsmål', 'Common questions'], emner:['Emner', 'Subjects'], se:['Se også', 'See also'], kilder:['Kilder: ', 'Sources: '],
  aapne:['Åpne i spillet', 'Open in the game'], aar:['spillåret ', 'game year '],
  spill:['@spill@ er et kystfiskespill langs hele norskekysten, i nettleseren på mobil, nettbrett og PC. Er du ny, starter du med brevet fra far. Har du allerede kommet i gang, åpnes denne siden i Håndboka.',
    'Play @spill@ free in your browser. New skippers start with a letter from their father. If you’ve already started playing, the button opens this page in the game.'],
  spill0:['@spill@ er et kystfiskespill langs hele norskekysten, i nettleseren på mobil, nettbrett og PC.', 'Take your first boat out on Norway’s coast in @spill@. Play free in your browser on a phone, tablet or computer.'],
  tilspill:['Til spillet', 'To the game'], personvern:['Personvern', 'Privacy'], vilkar:['Vilkår', 'Terms'], kontakt:['Kontakt', 'Contact']
};
const SPRAAK = ['no', 'en'];
const esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
// the subjects' names and the order of «Vanlige spørsmål», read from the game's own handbook (ui/07d-oppslag.js EMNE and VANLIGE), so
// the web's front page is the app's
function appensLister(src){
  const f = readFileSync(join(src, 'js', 'ui', '07d-oppslag.js'), 'utf8');
  const e = /const EMNE = (\{[\s\S]*?\]\});/.exec(f), v = /const VANLIGE = (\[[\s\S]*?\]);/.exec(f);
  if (!e || !v) throw new Error('handbok (nett): EMNE or VANLIGE not found in ui/07d-oppslag.js');
  // (literals of strings in the game's own source, read as data: object and array literals only, nothing called)
  const lit = s => { if (/[()`=]|\bfunction\b/.test(s)) throw new Error('handbok (nett): EMNE or VANLIGE is not a plain literal'); return Function('"use strict"; return (' + s + ');')(); };
  return {EMNE:lit(e[1]), VANLIGE:lit(v[1])};
}

// Builds the web pages into dist. src: the source folder; kanal: 'test' for the test edition (every page noindex, one host for both
// languages, no sitemap); siderDir: another folder of pages (a test's copy). Returns {sider, filer, maks} (the heaviest page in bytes).
export function bygg({src, dist, kanal = '', siderDir = null}){
  const K = kjerne(src), sider = lesAlle(src, siderDir), {EMNE, VANLIGE} = appensLister(src);
  const S0 = K.newState(); K.settS(S0); K.ensureFleet();
  if (!K.WCLOCK.on || !isFinite(S0.t) || S0.t <= 0) throw new Error('handbok (nett): the world clock is not on in the build');
  const aar = K.yearH(S0.t / 60), AARM = 365 * 24 * 60;
  // what follows the year: the value differs a game year on or two (the quota keys, the licences, what the yard's value reads by the time)
  const foelger = f => { const t0 = S0.t, v = [0, 1, 2].map(i => { S0.t = t0 + i * AARM; try { return JSON.stringify(f()); } finally { S0.t = t0; } }); return v[0] !== v[1] || v[1] !== v[2]; };
  const aarMerke = {}, aarTab = {};
  const ids = new Set(sider.map(s => s.id)), feil = [];
  // every mark of every page is known, or the build stops (the unit test says the same before a page gets here)
  for (const s of sider) for (const l of [0, 1]) for (const x of tekster(s, l)) for (const k of K.hbMerker(x)){
    if (K.hbFakta(k) === undefined) feil.push(s.id + ': [[' + k + ']] er ikke et tall spillet kjenner');
    else if (!(k in aarMerke)) aarMerke[k] = k !== 'kvote.aar' && foelger(() => K.hbFakta(k));
  }
  for (const s of sider) for (const b of s.blokker) if (b.tabell){ if (!K.hbTabell(b.tabell, 'no')) feil.push(s.id + ': tabellen ' + b.tabell + ' finnes ikke'); else if (!(b.tabell in aarTab)) aarTab[b.tabell] = foelger(() => K.hbTabell(b.tabell, 'no')); }
  if (feil.length) throw new Error('handbok (nett): ' + [...new Set(feil)].join('; '));

  const test = kanal === 'test', vert = test ? 'test.' + K.GAME_SITES.no.host : '';
  const url = (id, l) => K.hbWebUrl(id, SPRAAK[l], vert);
  const mal = readFileSync(join(src, 'handbok', 'side.html'), 'utf8'), css = readFileSync(join(src, 'handbok', 'side.css'), 'utf8');
  const logo = [readFileSync(join(src, 'brand', 'logo.svg'), 'utf8').trim(), readFileSync(join(src, 'brand', 'logo-en.svg'), 'utf8').trim()];
  const L = (p, l) => p[l].replace('@spill@', K.gameName(SPRAAK[l]));
  const tittel = (s, l) => K.hbTekst(s.tittel[l], SPRAAK[l]);
  const side = id => sider.find(s => s.id === id);
  // a text of a page as HTML: the marks filled in, **bold**, [[side]] a link to the page in the same language (beside it on the web),
  // and the game year after a text with a number that follows it (unless the text names the year itself)
  function tekst(x, l){
    let h = esc(K.hbTekst(x, SPRAAK[l])).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(LENKE, (m, id) => ids.has(id) ? '<a href="' + esc(id) + '">' + esc(tittel(side(id), l)) + '</a>' : '');
    if (K.hbMerker(x).some(k => aarMerke[k]) && !K.hbMerker(x).includes('kvote.aar')) h += ' <span class="aar">(' + esc(T.aar[l] + aar) + ')</span>';
    return h;
  }
  const ren = (x, l) => K.hbTekst(x, SPRAAK[l]).replace(/\*\*/g, '').replace(LENKE, (m, id) => ids.has(id) ? tittel(side(id), l) : '');
  let aarIOverskrift = false;   // (the heading the table stands under names the year already: «Kvoten for 2027»)
  function tabell(key, l){
    const t = K.hbTabell(key, SPRAAK[l]);
    return (aarTab[key] && !aarIOverskrift ? '<p class="aar">' + esc(T.aar[l].replace(/^./, c => c.toUpperCase()) + aar) + '</p>' : '') + '<div class="tw"><table><thead><tr>' + t.hode.map(c => '<th scope="col">' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' +
      t.rader.map(r => '<tr>' + r.map((c, i) => i ? '<td>' + esc(c) + '</td>' : '<th scope="row">' + esc(c) + '</th>').join('') + '</tr>').join('') + '</tbody></table></div>';
  }
  function blokk(b, l, svar){
    if (Array.isArray(b)) return '<p' + (svar ? ' class="svar"' : '') + '>' + tekst(b[l], l) + '</p>';
    if (b.h){ aarIOverskrift = K.hbMerker(b.h[l]).includes('kvote.aar'); return '<h2>' + tekst(b.h[l], l) + '</h2>'; }
    if (b.li) return '<ul>' + b.li.map(p => '<li>' + tekst(p[l], l) + '</li>').join('') + '</ul>';
    return tabell(b.tabell, l);
  }
  // one page's text by its type, as the game shows it (ui/07d-oppslag.js html): sideomside the table first, veivalg each way in a box
  // of its own, sporsmaal the answer set apart
  function hoved(s, l){
    aarIOverskrift = false;
    const h = ['<p class="emne"><a href="./#' + esc(s.emne) + '">' + esc((EMNE[s.emne] || ['', ''])[l]) + '</a></p>', '<h1>' + tekst(s.tittel[l], l) + '</h1>'];
    let B = s.blokker;
    if (s.type === 'sideomside') B = B.filter(b => b.tabell).concat(B.filter(b => !b.tabell));
    if (s.type === 'veivalg'){
      let i = 0; while (i < B.length && !B[i].h) h.push(blokk(B[i++], l));
      while (i < B.length){ const v = [blokk(B[i++], l)]; while (i < B.length && !B[i].h) v.push(blokk(B[i++], l)); h.push('<section class="vei">' + v.join('') + '</section>'); }
    } else { let svar = s.type === 'sporsmaal'; for (const b of B){ h.push(blokk(b, l, svar && Array.isArray(b))); if (Array.isArray(b)) svar = false; } }
    if (s.kilde) h.push('<p class="kilder">' + esc(T.kilder[l]) + s.kilde.map(p => tekst(p[l], l)).join(' · ') + '</p>');
    const se = (s.se || []).filter(i => ids.has(i));
    if (se.length) h.push('<h2>' + esc(T.se[l]) + '</h2><ul class="se">' + se.map(i => '<li><a href="' + esc(i) + '">' + esc(tittel(side(i), l)) + '</a></li>').join('') + '</ul>');
    h.push(spill(s.id, l));
    return h.join('\n');
  }
  // «Åpne i spillet»: the game on the page's own address, which opens the handbook on this page (?hb=, ui/11-boot.js); nofollow, so a
  // search engine does not take the game's page with 62 addresses (the kontroll 14.12.2026)
  const spill = (id, l) => '<div class="spill"><p>' + esc(L(id ? T.spill : T.spill0, l)) + '</p><a class="knapp" rel="nofollow" href="/?hb=' + esc(id || '') + '">' + esc(T.aapne[l]) + '</a></div>';
  const tittelSortert = (A, l) => A.slice().sort((a, b) => tittel(a, l).localeCompare(tittel(b, l), SPRAAK[l]));
  function forside(l){
    const r = id => { const i = VANLIGE.indexOf(id); return i < 0 ? VANLIGE.length : i; };
    const V = sider.filter(s => s.type === 'sporsmaal' || s.type === 'veivalg').sort((a, b) => r(a.id) - r(b.id) || tittel(a, l).localeCompare(tittel(b, l), SPRAAK[l]));
    const rad = s => '<li><a href="' + esc(s.id) + '">' + esc(tittel(s, l)) + '</a></li>';
    const h = ['<h1>' + esc(T.forside[l]) + '</h1>', '<p>' + esc(L(T.intro, l)) + '</p>', '<h2>' + esc(T.vanlige[l]) + '</h2><ul class="liste">' + V.map(rad).join('') + '</ul>', '<h2>' + esc(T.emner[l]) + '</h2>'];
    for (const k of Object.keys(EMNE)){ const A = sider.filter(s => s.emne === k); if (A.length) h.push('<h3 id="' + esc(k) + '">' + esc(EMNE[k][l]) + '</h3><ul class="liste">' + tittelSortert(A, l).map(rad).join('') + '</ul>'); }
    h.push(spill('', l));
    return h.join('\n');
  }
  const footer = l => [['', T.tilspill], [l ? 'privacy' : 'personvern', T.personvern], [l ? 'terms' : 'vilkar', T.vilkar], [l ? 'contact' : 'kontakt', T.kontakt]]
    .map(([path, label]) => '<a href="/' + path + '">' + esc(label[l]) + '</a>').join('·');
  const kort = s => s.length <= 155 ? s : s.slice(0, 154).replace(/\s+\S*$/, '') + ' …';
  // the whole page: canonical to itself, the other language both ways, x-default the English
  function hel(id, l, tit, desc, main){
    const alt = [0, 1].map(m => '<link rel="alternate" hreflang="' + SPRAAK[m] + '" href="' + esc(url(id, m)) + '">').join('\n') + '\n<link rel="alternate" hreflang="x-default" href="' + esc(url(id, 1)) + '">';
    const v = {lang:SPRAAK[l], title:esc(tit), desc:esc(kort(desc)), robots:test ? '<meta name="robots" content="noindex">\n' : '', canonical:esc(url(id, l)), alternates:alt, game:esc(K.gameName(SPRAAK[l])),
      ogtitle:esc(tit), ogimage:esc(K.gameHome(SPRAAK[l]) + (l ? '/og-image-en.jpg' : '/og-image.jpg')), favicon:l ? 'favicon-en.svg' : 'favicon.svg', css, home:'/', logo:logo[l],
      hbname:esc(T.hb[l]), other:esc(url(id, 1 - l)), otherlang:SPRAAK[1 - l], othername:esc(T.annet[l]), main, footer:footer(l)};
    const ut = mal.replace(/@@([a-z]+)@@/g, (m, k) => { if (!(k in v)) throw new Error('handbok (nett): side.html has @@' + k + '@@, which the build does not fill'); return v[k]; });
    if (/\[\[|\]\]|@@/.test(ut.replace(/<svg[\s\S]*?<\/svg>/g, ''))) throw new Error('handbok (nett): a mark is left on ' + (id || 'the front page') + ' (' + SPRAAK[l] + ')');
    return ut;
  }
  // out: the two folders made anew (a page taken out is gone from the web too)
  const filer = [], hash = createHash('sha256');
  let maks = 0;
  for (const l of [0, 1]){
    const dir = K.HB_WEB[SPRAAK[l]].dir;
    if (!/^[a-z]+(\/[a-z]+)?$/.test(dir) || ['data', 'map', 'admin'].includes(dir.split('/')[0])) throw new Error('handbok (nett): the folder «' + dir + '» is not one for the pages');
    const D = join(dist, ...dir.split('/'));
    if (existsSync(D)) rmSync(D, {recursive:true});
    mkdirSync(D, {recursive:true});
    const skriv = (navn, html) => { writeFileSync(join(D, navn), html); hash.update(dir + '/' + navn + '\n' + html); const n = Buffer.byteLength(html); if (n > maks) maks = n; filer.push(dir + '/' + navn); if (n > MAKS_BYTES) throw new Error('handbok (nett): ' + dir + '/' + navn + ' is ' + n + ' bytes, over ' + MAKS_BYTES); };
    skriv('index.html', hel('', l, T.forside[l] + ' · ' + K.gameName(SPRAAK[l]), L(T.intro, l), forside(l)));
    for (const s of sider){ const f = s.blokker.find(b => Array.isArray(b));
      skriv(s.id + '.html', hel(s.id, l, tittel(s, l) + ' · ' + T.hb[l] + ' · ' + K.gameName(SPRAAK[l]), f ? ren(f[l], l) : tittel(s, l), hoved(s, l))); }
  }
  // the sitemap and robots.txt: every page with its pair, and the game's two doors; the test edition has neither in its robots.txt
  // (and the whole of it is closed: it is never indexed, as its page's noindex and the server's X-Robots-Tag say)
  if (test){ writeFileSync(join(dist, 'robots.txt'), 'User-agent: *\nDisallow: /\n'); if (existsSync(join(dist, 'sitemap.xml'))) rmSync(join(dist, 'sitemap.xml')); }
  else {
    const par = id => [0, 1].map(m => '<xhtml:link rel="alternate" hreflang="' + SPRAAK[m] + '" href="' + esc(url(id, m)) + '"/>').join('') + '<xhtml:link rel="alternate" hreflang="x-default" href="' + esc(url(id, 1)) + '"/>';
    const urls = ['', ...sider.map(s => s.id)].flatMap(id => [0, 1].map(l => '<url><loc>' + esc(url(id, l)) + '</loc>' + par(id) + '</url>'));
    const doors = [...new Set(SPRAAK.map(x => K.gameHome(x) + '/'))].map(u => '<url><loc>' + esc(u) + '</loc></url>');
    writeFileSync(join(dist, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + [...doors, ...urls].join('\n') + '\n</urlset>\n');
    // (one robots.txt for both domains, which serve the same folder: each names the sitemap on both, so every address in it is one a
    // robots.txt of its own host points to)
    const hosts = [...new Set(SPRAAK.map(x => K.HB_WEB[x].host))];
    writeFileSync(join(dist, 'robots.txt'), 'User-agent: *\nDisallow: /admin/\n\n' + hosts.map(h => 'Sitemap: https://' + h + '/sitemap.xml').join('\n') + '\n');
  }
  return {sider:sider.length, filer:filer.length, maks, aar, hash:hash.digest('hex')};
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)){
  const a = process.argv.slice(2), opt = k => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : null; };
  const ut = a[0] && !a[0].startsWith('--') ? resolve(a[0]) : null;
  if (!ut){ console.error('bruk: node tools/handbok/nett.mjs <ut-mappe> [--sider <mappe>] [--kanal test]'); process.exit(2); }
  try { const r = bygg({src:join(ROOT, 'src'), dist:ut, kanal:opt('--kanal') || '', siderDir:opt('--sider') ? resolve(opt('--sider')) : null});
    console.log('handbok (nett): ' + r.filer + ' sider, den tyngste ' + r.maks + ' byte, spillåret ' + r.aar + ', avtrykk ' + r.hash.slice(0, 12)); }
  catch (e){ console.error(e.message); process.exit(1); }
}
