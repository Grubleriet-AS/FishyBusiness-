#!/usr/bin/env node
// Assembles src/ into one self-contained page, dist/index.html, which is what gets published as the artifact.
// src/index.html is the template. Every @include(path) is replaced by that file (path relative to src/),
// minus its final newline, and included files may include others. In JS, a JSON value is written
// /*@include(path)*/null so the source file still parses on its own; the whole placeholder is replaced. /*@text(path)*/null puts the file
// in as a string literal instead (B2, 01.11.2026: fiske.json is read with JSON.parse the first time the fishing needs it; as an object
// literal its 366 kB cost 51 ms at startup in Chromium, 73 ms with the CPU slowed four times).
import { readFileSync, writeFileSync, mkdirSync, readdirSync, copyFileSync, statSync, existsSync, rmSync, utimesSync } from 'node:fs';
import { dirname, join, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { createHash } from 'node:crypto';
import { settInn as patchfiler } from './tools/ci/patchfil.mjs';
import { lesAlle as handbokSider, pakke as handbokPakke } from './tools/handbok/sider.mjs';
import { bygg as handbokNett } from './tools/handbok/nett.mjs';
import { del as patchDel } from './tools/oppstart/patchdel.mjs';
import { del as kystDel, forut as kystForut } from './tools/oppstart/kystdel.mjs';
import { side, maal, lesKilde, form as del, tabell, TABELLER } from './tools/ci/byggmerke.mjs';   // (the build's own marks, read one way by the build and the unit tests)   // (the patch notes in files of their own, steg 238)
import { brotliCompressSync, gzipSync, constants as ZC } from 'node:zlib';
import { krymp } from './tools/oppstart/krymp.mjs';
import { navnPakke } from './tools/map/navnpakke.mjs';   // (the chart's names in a pack of their own, for the search in the chart plotter, issue #1082)
import { sizes as budSizes, over as budOver } from './tools/oppstart/budsjett.mjs';

const ROOT = dirname(fileURLToPath(import.meta.url));
const SRC = join(ROOT, 'src');
// KYST_DIST: another output folder (to build and test while a test run still reads dist/)
// KYST_PWA=1: the app for the home screen (P1 of the PWA plan, 03.10.2026) in dist-pwa/: the same page with a manifest, a service
// worker (src/pwa/sw.js) and the icons, for GitHub Pages (.github/workflows/pwa.yml). The artifact (dist/) has none of them.
// KYST_VEC: whether the coast's 'vec' packs (buildings, roads, bridges, piers and quays per tile, kart-5 on; 35 MB for the whole coast)
// go with the map: in the app always, in the artifact only with KYST_VEC=1 (it has 256 MB a version, and the map is near that), where
// Senja's embedded buildings and roads stand alone as before
// KYST_ONE=1: the page as one file with the models inside it, as the artifact had it. Otherwise (29.10.2026, Jonas: «Du kan godt lempe
// på regelen om at siden må være 1 fil, om det gjør opplevelsen for meg og brukerne bedre») the models, the pictures and Senja's
// buildings (src/data/*.b64, 36 MB of base64 in <script type="application/octet-stream"> elements) go out of the page as binary files
// in data/, named by their hash like the map packs, fetched by the page at boot (ui/11-boot.js bootData) and cached by the service
// worker. The page falls from 38 MB to 6 MB, a build changes only the files it changed, and a model is downloaded once.
const PWA = process.env.KYST_PWA === '1', VECP = PWA || process.env.KYST_VEC === '1', ONE = process.env.KYST_ONE === '1';
const DIST = process.env.KYST_DIST || join(ROOT, PWA ? 'dist-pwa' : 'dist'), OUT = join(DIST, 'index.html');

// The source map (02.11.2026, the error trap js/errtrap.js): every JS file starts with a mark /*@@src <file>:1@@*/, and after a file
// included inside a JS file the parent's place is marked again (/*@@src <parent>:<line>@@*/). At the end (srcMarks) the marks are
// taken out and become a table of the page's lines: from page line L on, the code is <file> from line N. The table goes last in the
// page (DSB_SRCMAP), so it moves no line, and the cloud (ui/10f-cloud.js srcMapStr) turns «index.html:41234:17» in an error's stack
// into «ui/10f-cloud.js:248:17» before it is sent: the error list then points at the file and line to fix.
const MARK = (f, l) => `/*@@src ${f}:${l}@@*/`;
// (the marks are read in tools/ci/byggmerke.mjs: a target is a file under src/ of a known type, the bare form is the template's only,
// and a mark in any other form stops the build; the patch notes go in last, so nothing in a note's text is read as a mark)
// The page is put together through the wall of byggmerke.mjs (side): no source with a hidden line break, nothing that closes a script
// or a style element, and exactly the elements the template has. SKRIPT_I_MALEN and STIL_I_MALEN are the fixed numbers: a new
// <script> or <style> in src/index.html is added here in the same change, by a session with Jonas (the template is his to change).
const SKRIPT_I_MALEN = 8, STIL_I_MALEN = 2, SKRIPT_AV_BYGGET = ['kildekartet (DSB_SRCMAP)'];
const expand = file => side(SRC, file, {merk:MARK, patch:patchfiler, skript:SKRIPT_I_MALEN, stil:STIL_I_MALEN});
function srcMarks(page){
  const lines = page.split('\n'), files = [], m = [];
  for (let i = 0; i < lines.length; i++){
    if (!lines[i].includes('/*@@src ')) continue;
    let last = null;
    lines[i] = lines[i].replace(/\/\*@@src ([^@]+?):(\d+)@@\*\//g, (_, f, l) => { last = [f, +l]; return ''; });
    let k = files.indexOf(last[0]); if (k < 0){ k = files.length; files.push(last[0]); }
    m.push(i + 1, k, last[1]);   // (the last mark on a line: a file that ends there and its parent going on)
  }
  return {page:lines.join('\n'), map:{f:files.map(f => f.replace(/^js\//, '')), m}};
}

// KYST_DEMO=1 (M9, docs/planer/butikker-og-sponsorer.md 4.6): the demo build for a prospective partner, with the made-up test sponsor
// «Nordlys Utstyr» on from the start (as #sptest), so every format can be shown on the tablet. Never the game's own build; put it in a
// folder of its own (KYST_DIST=dist-demo)
const DEMO = process.env.KYST_DEMO === '1';
// KYST_CHANNEL=test: the test edition on test.detstorebla.no (L1a, 10.11.2026, docs/planer/lansering-plan.md): the page says so in
// <meta name="dsb-channel"> (the label and the test cloud, ui/10p-install.js and ui/10f-cloud.js cloudCfg), asks not to be indexed,
// version.json has "ch":"test", and the admin page gets the test project. Without it the build is as it was.
const CHANNEL = process.env.KYST_CHANNEL === 'test' ? 'test' : '';
const html = expand('index.html').replace('/*@demo*/false', DEMO ? 'true' : 'false');
// the two tables of text are read as data: a line shaped as text that breaks one of them stops the build (byggmerke.mjs tabell)
try { for (const n of TABELLER) tabell(html, n); } catch (e) { console.error(e.message); process.exit(1); }
// the older patch notes out of the page (issue #1081, tools/oppstart/patchdel.mjs): the page keeps the newest whole and the id of the
// rest, which go to patch.json beside it. Before the compile check, so the page that is checked is the one that goes out
let PATCHD = null;
if (!ONE) try { PATCHD = patchDel(html, tabell(html, 'PATCH')); } catch (e) { console.error('build: ' + e.message); process.exit(1); }
// the coast's data out of the page (VK2, steg 341, tools/oppstart/kystdel.mjs): two data elements more, written to data/ with the rest below
let html1 = PATCHD ? PATCHD.html : html;
if (!ONE) try { html1 = kystDel(html1).html; } catch (e) { console.error('build: ' + e.message); process.exit(1); }
// every script must compile as a whole: the core and UI files share one script, so a name declared twice at the top level
// (which node --check on each file cannot see) stops the page. Here it stops the build instead.
for (const m of html1.matchAll(/<script>([\s\S]*?)<\/script>/g)){
  try { new vm.Script(m[1]); }
  catch (e){
    const at = /:(\d+)/.exec(e.stack.split('\n')[0] || '') || [], line = at[1] ? m[1].split('\n')[at[1] - 1] : '';
    console.error('build: a script does not compile: ' + e.message + (line ? '\n  ' + line.trim().slice(0, 160) : '')); process.exit(1);
  }
}
mkdirSync(dirname(OUT), {recursive:true});
let page = html1;
// the data elements out of the page: each <script id="X" type="application/octet-stream" …>base64</script> becomes an empty element
// with data-src="data/X-<hash>.bin" and the bytes go to that file; data/manifest.json lists them for the service worker's pruning
// (a file with its hash in its name has one fixed mtime, HASHT, 02.12.2026, DTM D2: the upload is rsync -a, which compares size and mtime,
// and every build copied the packs and the data files anew, so every roll-out wrote every pack again into neste/ and each edition on the server held its
// own copy instead of a hard link to the last one, tools/server/utgave.py; with the detail map that was 1.8 GB an edition. The same
// name is the same bytes, so the same mtime says nothing false)
const HASHT = new Date('2026-01-01T00:00:00Z'), hashTime = f => utimesSync(f, HASHT, HASHT);
const DATAOUT = join(DIST, 'data'); if (existsSync(DATAOUT)) rmSync(DATAOUT, {recursive:true});
let dataFiles = [], dataBytes = 0;
if (!ONE){
  mkdirSync(DATAOUT, {recursive:true});
  page = page.replace(/<script id="([^"]+)" type="application\/octet-stream"([^>]*)>([^<]*)<\/script>/g, (m, id, attrs, b64) => {
    const bytes = Buffer.from(b64.trim(), 'base64'), file = id + '-' + createHash('sha256').update(bytes).digest('hex').slice(0, 12) + '.bin';
    writeFileSync(join(DATAOUT, file), bytes); hashTime(join(DATAOUT, file)); dataFiles.push({id, file, bytes:bytes.length, ...(/data-ask/.test(attrs) ? {ask:1} : {})}); dataBytes += bytes.length;
    // the app's files also compressed beside them (04.11.2026): Caddy serves an octet-stream as it is (its encode compresses only text,
    // JSON, wasm and the like), so the 66 MB went over the net uncompressed; with «file_server { precompressed br gzip }»
    // (tools/server/Caddyfile) the browser gets X.bin.br (19 MB in all) or X.bin.gz (24 MB) and sees X.bin. About 9 s in a build.
    if (PWA){ writeFileSync(join(DATAOUT, file + '.br'), brotliCompressSync(bytes, {params:{[ZC.BROTLI_PARAM_QUALITY]:9, [ZC.BROTLI_PARAM_SIZE_HINT]:bytes.length}}));
      writeFileSync(join(DATAOUT, file + '.gz'), gzipSync(bytes, {level:9})); hashTime(join(DATAOUT, file + '.br')); hashTime(join(DATAOUT, file + '.gz')); }
    return `<script id="${id}" type="application/octet-stream"${attrs} data-src="data/${file}" data-b="${bytes.length}"></script>`;
  });
  try { page = kystForut(page); } catch (e) { console.error('build: ' + e.message); process.exit(1); }
  // the rooms as photographs (src/data/rom/*, tools/harbour/rom.py): pictures (and the pub's depth) as they are, listed in the page (ui/09a-rom.js) and fetched
  // only by the one who opens the room. KYST_ONE has none of them, and shows the rooms' models
  const ROMD = join(SRC, 'data', 'rom'), rom = {};
  for (const f of existsSync(ROMD) ? readdirSync(ROMD).filter(f => /\.(webp|bin)$/.test(f)).sort() : []){
    const bytes = readFileSync(join(ROMD, f)), k = f.replace(/\.\w+$/, ''), id = 'rom-' + k, file = id + '-' + createHash('sha256').update(bytes).digest('hex').slice(0, 12) + '.bin';   // (.bin as the others: the service worker and the server keep those)
    writeFileSync(join(DATAOUT, file), bytes); hashTime(join(DATAOUT, file)); dataFiles.push({id, file, bytes:bytes.length, ask:1}); dataBytes += bytes.length; rom[k] = file;
  }
  if (!page.includes('/*@rombilder*/null')){ console.error('build: /*@rombilder*/null is gone from ui/09a-rom.js'); process.exit(1); }
  page = page.replace('/*@rombilder*/null', JSON.stringify(rom));
  writeFileSync(join(DATAOUT, 'manifest.json'), JSON.stringify({v:1, files:dataFiles}));
}
// the manifest and the icon in the head of the app; the service worker registered once the page has loaded, and the storage asked to be kept.
// (A failed registration is told by console.warn to the error trap, except when Google's renderer, its crawler, refuses it: its stack has
// «wrsParams.», the page never has; klynge:c00449ac, 20.12.2026, 68 «sw Error: Rejected» a week with no game session; swcrawler.test.mjs)
const PWA_HEAD = '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0b1622"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="icon-192.png" sizes="192x192"><link rel="apple-touch-icon" href="icon-192.png"><meta name="mobile-web-app-capable" content="yes">';
if (PWA){
  const head = PWA_HEAD;
  const reg = '<script>if (\'serviceWorker\' in navigator) addEventListener(\'load\', () => navigator.serviceWorker.register(\'sw.js\').catch(e => { if (!/\\bwrsParams\\./.test(e && e.stack)) console.warn(\'sw\', e); }));' +
    'if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});</script>';
  const h = page.indexOf('</head>'), b = page.lastIndexOf('</body>');
  if (h < 0 || b < 0) { console.error('build: no </head> or </body> for the app'); process.exit(1); }
  page = page.slice(0, h) + head + page.slice(h, b) + reg + page.slice(b);
}
// the map's rasters in packs of 10 km blocks, made by the map pipeline (tools/map/region.py, phase K5 of the coast plan) into
// src/data/map/ and fetched by the page from map/. The whole coast (tools/map/game.py: src/data/map with a release's tiles) is taken
// from tools/map/out/game/ when it is there, or from KYST_MAP
const GAMEMAP = join(ROOT, 'tools', 'map', 'out', 'game');
const MAPSRC = process.env.KYST_MAP || (existsSync(join(GAMEMAP, 'manifest.json')) ? GAMEMAP : join(SRC, 'data', 'map')), MAPOUT = join(DIST, 'map');
if (existsSync(MAPOUT)) rmSync(MAPOUT, {recursive:true});
mkdirSync(MAPOUT, {recursive:true});
let mapBytes = 0; const mapFiles = readdirSync(MAPSRC).filter(f => f.endsWith('.wasm') && (VECP || !f.startsWith('vec-')));
for (const f of mapFiles){ copyFileSync(join(MAPSRC, f), join(MAPOUT, f)); hashTime(join(MAPOUT, f)); mapBytes += statSync(join(MAPSRC, f)).size; }
const mapMan = JSON.parse(readFileSync(join(MAPSRC, 'manifest.json'), 'utf8')); if (!VECP) mapMan.packs = mapMan.packs.filter(p => p.kind !== 'vec');
// the chart's place names in one small pack (kind 'navn'): the search in the chart plotter reads them there instead of fetching every
// chart pack of the coast (ui/03f-search.js; tools/map/navnpakke.mjs)
{ const N = navnPakke(MAPSRC, mapMan); if (N){ writeFileSync(join(MAPOUT, N.entry.file), N.buf); hashTime(join(MAPOUT, N.entry.file)); mapMan.packs.push(N.entry); mapFiles.push(N.entry.file); mapBytes += N.buf.length; } }
writeFileSync(join(MAPOUT, 'manifest.json'), JSON.stringify(mapMan)); mapFiles.push('manifest.json');
// the build's version (29.10.2026): the first 12 hex of the sha256 of the page and the map's manifest, the same the service worker's
// cache name has (@V@ in src/pwa/sw.js), written into the page as <meta name="dsb-version"> so the telemetry (ui/10f-cloud.js cloudMeta)
// and the admin's tables tell the builds apart; until now every build reported 'dev'
if (CHANNEL){
  if (!page.includes('</head>')){ console.error('build: no </head> for the channel'); process.exit(1); }
  page = page.replace('</head>', `<meta name="dsb-channel" content="${CHANNEL}"><meta name="robots" content="noindex">\n</head>`);
}
// The game's Content-Security-Policy (L1e, 11.11.2026, docs/planer/sikkerhet-skyen.md funn 7; Jonas' valg V6 A 10.11.2026): the
// sign-in's refresh token lies in localStorage (WorkOS in dev mode), so a script that got into the page could send it away. With this
// policy only the page's own scripts run (each by its sha256; no 'unsafe-inline', no eval), and the page talks only to itself, the
// channel's Supabase project, WorkOS and the relay, read from src/data/cloud.json as cloudCfg (ui/10f-cloud.js) reads it: no host is
// written twice. It goes into the page as a <meta http-equiv>, so Pages, the app and KYST_ONE get the same one; frame-ancestors
// cannot be set in a meta, tools/server/Caddyfile sends it. What the page does was listed first with a Report-Only policy of
// default-src 'none' (the first trip's start, the phone's apps, the plotter, 3D at Bergen, Bodø and Hammerfest, the guest's cloud):
// - scripts: the inline ones only. The map packs are named .wasm but are data (fflate unpacks them), so no 'wasm-unsafe-eval'.
// - workers: from blob: (core/01c-vec.js, 01d-coast.js, fflate, the watchdog) and the service worker from the page's own origin.
// - styles: inline, in <style> and in style attributes all over the UI, so 'unsafe-inline' stands. A style cannot run a script; what
//   it could have fetched (url()) is held by img-src and font-src.
// - pictures: data: (the letter, the yard's cards, the logos), blob: (the feedback's pictures) and the cloud's own storage (a
//   sponsor's logo must lie there: another site's picture is not fetched).
// - sound: made in the page (WebAudio); media-src is for the feedback's video (blob:).
// The local build (dist/ and dist-vec/, neither the app nor one file: what the tests open, never uploaded) also lets the tests'
// stand-ins through: https://sb.test for the cloud (.test never resolves, RFC 2606) and the stand-in relay on 127.0.0.1 (rttest.py).
const CSP_OF = hashes => {
  const raw = JSON.parse(readFileSync(join(SRC, 'data', 'cloud.json'), 'utf8')), {test, ...base} = raw, c = CHANNEL === 'test' && test ? {...base, ...test} : base;
  const sb = new URL(c.supabaseUrl).origin, wos = 'https://' + (c.workosApiHostname || 'api.workos.com');
  const hostOk = h => /^[a-z0-9.-]+$/.test(h), rt = (c.hosts || []).filter(hostOk).map(h => 'wss://' + h + '/rt');
  if (!/^https:\/\/[a-z0-9.-]+$/.test(sb) || !/^https:\/\/[a-z0-9.-]+$/.test(wos) || rt.length !== (c.hosts || []).length){ console.error('build: cloud.json has a host the CSP cannot take'); process.exit(1); }
  const local = PWA || ONE ? [] : ['https://sb.test', 'ws://127.0.0.1:*', 'ws://localhost:*'];
  return ["default-src 'none'", 'script-src ' + (hashes || ['@hashes@']).join(' '), "style-src 'unsafe-inline'", "worker-src 'self' blob:",
    "connect-src 'self' " + [sb, wos, ...rt, ...local].join(' '), "img-src 'self' data: blob: " + sb, "font-src 'self' data:", "media-src 'self' data: blob:",
    "manifest-src 'self'", "base-uri 'none'", "form-action 'none'"].join('; ');
};
// (the policy without the hashes is part of the version: a build that only changes what the page may reach is a new build)
// the handbook's pages (OV1, 14.12.2026; tools/handbok/sider.mjs): every src/handbok/<id>.json, read through the wall there (a file
// that is not a page stops the build), out as handbok.json beside the page. The game fetches it the first time the handbook is opened
// (ui/07d-oppslag.js), with the version in the address, so the pages are part of the version: a build that only changes a page is a new build.
let HANDBOK; try { HANDBOK = handbokPakke(handbokSider(SRC)); } catch (e) { console.error('build: ' + e.message); process.exit(1); }
writeFileSync(join(DIST, 'handbok.json'), HANDBOK);
// (a fixed name, not hashed and not in data/manifest.json: the page asks for it with its version, ui/phone/07-patch.js patchHent)
if (PATCHD){ writeFileSync(join(DIST, 'patch.json'), PATCHD.rest); console.log(`${basename(DIST)}/patch.json: the older patch notes, ${(PATCHD.rest.length / 1024).toFixed(0)} KB, fetched at «Vis flere»`); }
// and the same pages as web pages (OV4, steg 243; tools/handbok/nett.mjs): one a language at the address core/00b-game-site.js names
// (HB_WEB), a front page a language, sitemap.xml and robots.txt; the test edition's with noindex and no sitemap. A part of the version
// (the kontroll 14.12.2026): the production makes a new edition only for a new version (tools/server/utgave.py), so a change to the web
// pages alone, or a new game year on them, would otherwise never reach the players' address. Not in a one-file build (it has no folders)
let HANDBOK_NETT = '';
if (!ONE){ try { const r = handbokNett({src:SRC, dist:DIST, kanal:CHANNEL}); HANDBOK_NETT = r.hash; console.log(`${basename(DIST)}/: the handbook's web pages, ${r.filer} (the heaviest ${(r.maks / 1000).toFixed(1)} KB; game year ${r.aar})`); }
  catch (e){ console.error('build: ' + e.message); process.exit(1); } }
// (and the shrinker: the page the players get is its output, so a change to it, or turning it off, is a new build)
const KRYMP_V = process.env.KYST_KRYMP === '0' ? 'av' : readFileSync(join(ROOT, 'tools', 'oppstart', 'krymp.mjs'), 'utf8');
// Match the handbook's language links. A shared trip, invitation or sign-in URL is never the canonical address.
const homeNo = 'https://detstorebla.no/', homeEn = 'https://thecoldbluegame.com/';
const canonical = url => `<link rel="canonical" href="${url}">`;
const discover = !ONE && !CHANNEL;
if (discover){
  const languages = [['no', homeNo], ['en', homeEn], ['x-default', homeEn]];
  const links = languages.map(([lang, url]) => `<link rel="alternate" hreflang="${lang}" href="${url}">`).join('');
  page = page.replace('<title>Det Store Blå</title>', canonical(homeNo) + links + '<title>Det Store Blå</title>');
}
// The English preview and the installed app use one description. Include the preview in the version even for a text-only release.
const enTitle = 'The Cold Blue – Online Fishing Simulator';
const enDescription = JSON.parse(readFileSync(join(SRC, 'pwa', 'manifest-en.webmanifest'), 'utf8')).description;
if (typeof enDescription !== 'string' || !enDescription.trim() || /[\r\n]/.test(enDescription)) throw new Error('Expected a one-line English app description');
const enText = enDescription.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const ver = createHash('sha256').update(page).update(JSON.stringify(mapMan)).update(JSON.stringify(dataFiles)).update(CSP_OF()).update(HANDBOK).update(PATCHD ? PATCHD.rest : '').update(HANDBOK_NETT).update(KRYMP_V).update(ONE ? '' : JSON.stringify([enTitle, enText])).digest('hex').slice(0, 12);
page = page.replace('</head>', `<meta name="dsb-version" content="${ver}">\n</head>`);
// and beside the page, for an open game to ask whether a newer build is out (ui/10p-install.js UPDATE; Jonas 06.11.2026)
writeFileSync(join(DIST, 'version.json'), JSON.stringify({v:ver, at:new Date().toISOString(), ...(CHANNEL ? {ch:CHANNEL} : {})}));
{ const sm = srcMarks(page), b = sm.page.lastIndexOf('</body>');
  if (b < 0){ console.error('build: no </body> for the source map'); process.exit(1); }
  page = sm.page.slice(0, b) + '<script>window.DSB_SRCMAP=' + JSON.stringify(sm.map) + ';</script>' + sm.page.slice(b); }
// the scripts without their comments (O2a, docs/planer/oppstart.md; tools/oppstart/krymp.mjs): after the source map, which reads
// the marks that are comments, and before the policy hashes the scripts. Every line stays, and every column but those after a
// comment in the middle of a line, so the map and a player's error still point at the source; each script must still compile. KYST_KRYMP=0 keeps the comments (to read the built page).
if (process.env.KYST_KRYMP !== '0') page = page.replace(/<script>([\s\S]*?)<\/script>/g, (m, c) => {
  let k; try { k = krymp(c); new vm.Script(k); } catch (e){ console.error('build: the scripts without comments: ' + e.message); process.exit(1); }
  return '<script>' + k + '</script>';
});
// the policy into the page, last: the scripts are now what the browser will get (the source marks are out, the source map is in).
// It goes on the line of <meta charset>, before the first script, and moves no line (the source map counts them). The build stops,
// it does not warn, when a script would not run under the policy: one with src= or a type the page does not know, an inline event
// handler (onclick="…" and the like, in the page or in HTML a script writes), or eval and new Function. Write a listener instead.
{ const die = m => { console.error('build (CSP): ' + m); process.exit(1); };
  const hashes = [], seen = new Set(); let antall = 0;
  for (const m of page.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)){
    if (/^ id="[^"]+" type="application\/octet-stream"/.test(m[1])) continue;   // (a data element: never run)
    if (m[1] !== '') die('a <script' + m[1].slice(0, 80) + '> the policy has no place for: only inline <script> without attributes get a hash');
    if (/\r/.test(m[2])) die('a script has a carriage return: the browser would hash it differently');
    antall++;
    const h = "'sha256-" + createHash('sha256').update(m[2], 'utf8').digest('base64') + "'"; if (!seen.has(h)){ seen.add(h); hashes.push(h); }
    const ev = /\beval\s*\(|\bnew Function\b|\bset(?:Timeout|Interval)\s*\(\s*['"`]/.exec(m[2]);
    if (ev) die('«' + m[2].slice(Math.max(0, ev.index - 60), ev.index + 40).replace(/\n/g, ' ') + '»: eval, new Function and a timer with a string do not run under the policy');
    const on = /[\s"']on(?:click|dblclick|load|error|input|change|submit|focus|blur|toggle|scroll|wheel|contextmenu|key[a-z]+|mouse[a-z]+|pointer[a-z]+|touch[a-z]+|drag[a-z]*|drop|animation[a-z]+|transition[a-z]+)\s*=\s*\\?["'][^"'<>]/.exec(m[2]);
    if (on) die('«' + m[2].slice(Math.max(0, on.index - 60), on.index + 60).replace(/\n/g, ' ') + '»: an inline event handler in HTML a script writes does not run under the policy');
  }
  const stat = page.replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/g, ''), onS = /<[a-zA-Z][^<>]*\son[a-z]+\s*=/.exec(stat) || /(?:href|src|action)\s*=\s*["']?\s*javascript:/i.exec(stat);
  if (onS) die('«' + stat.slice(onS.index, onS.index + 120).replace(/\n/g, ' ') + '»: an inline event handler in the page does not run under the policy');
  if (!hashes.length) die('no inline script found');
  // (c of the wall: only the scripts the template declares, and those the build itself adds, get a hash. One more is a script that
  // came in with something laid into the page, and it never gets a place in the policy)
  { const ventet = SKRIPT_I_MALEN + SKRIPT_AV_BYGGET.length + (PWA ? 1 : 0);
    if (antall !== ventet) die(antall + ' skript i siden, ventet ' + ventet + ' (malens ' + SKRIPT_I_MALEN + ', ' + SKRIPT_AV_BYGGET.join(', ') + (PWA ? ', og appens registrering' : '') + ')'); }
  const csp = CSP_OF(hashes), at = '<meta charset="utf-8">';
  if (/["<>]/.test(csp)) die('the policy has a character the meta cannot hold');
  if (page.indexOf(at) < 0 || page.indexOf(at) > page.indexOf('<script') || page.indexOf(at) !== page.lastIndexOf(at)) die('no single <meta charset="utf-8"> before the first script to put the policy by');
  page = page.replace(at, at + '<meta http-equiv="Content-Security-Policy" content="' + csp + '">');
  // and every script once more, as the browser will: each one's hash is in the policy that went in
  const pol = (/<meta http-equiv="Content-Security-Policy" content="([^"]*)">/.exec(page) || [])[1] || '';
  for (const m of page.matchAll(/<script>([\s\S]*?)<\/script>/g)) if (!pol.includes("'sha256-" + createHash('sha256').update(m[1], 'utf8').digest('base64') + "'")) die('an inline script has no hash in the policy');
  console.log(`${basename(DIST)}/index.html: CSP with ${hashes.length} script hashes` + (PWA || ONE ? '' : ' (and the tests\' stand-ins in connect-src: a local build)')); }
writeFileSync(OUT, page);
// and compressed beside it in the app, as the data files are (Caddy's precompressed br gzip): compressed on the fly the page went
// out as zstd at 5.3 MB, with brotli 11 it is about 3.2 (O2a). Never hashTime: the page's ETag is its time and size.
function packed(f, s){ if (!PWA) return null; const b = Buffer.from(s, 'utf8'), br = brotliCompressSync(b, {params:{[ZC.BROTLI_PARAM_QUALITY]:11, [ZC.BROTLI_PARAM_SIZE_HINT]:b.length}});
  writeFileSync(f + '.br', br); writeFileSync(f + '.gz', gzipSync(b, {level:9})); return br.length; }
const pageBr = packed(OUT, page);
// The Cold Blue's door (steg 233, docs/planer/the-cold-blue.md, Jonas 11.12.2026): the same page with an English head and loading
// screen, index-en.html beside index.html, which Caddy serves for / on thecoldbluegame.com (tools/server/Caddyfile). The scripts are the
// same bytes, so the policy's hashes and the version hold; each swap is one line for one line outside the scripts, so the source map's
// line numbers hold too. The build stops when a line it swaps is not in the page exactly once.
if (!ONE){
  const swap = (s, a, b) => { if (s.split(a).length !== 2){ console.error('build (en): «' + a.slice(0, 70) + '» is not in the page once'); process.exit(1); } return s.replace(a, () => b); };
  const svg = f => readFileSync(join(SRC, 'brand', f), 'utf8').replace(/\n$/, '');
  let en = discover ? swap(page, canonical(homeNo), canonical(homeEn)) : page;
  for (const [a, b] of [['<html lang="no">', '<html lang="en">'], ['<title>Det Store Blå</title>\n<meta name="description" content="Det Store Blå: kystfiske langs norskekysten, fra sjarken og opp.">',
      `<title>The Cold Blue</title>\n<meta name="description" content="${enText}">`],
    ['<meta property="og:title" content="Det Store Blå">', `<meta property="og:title" content="${enTitle}">`],
    ['<meta property="og:description" content="Kystfiske langs norskekysten, fra sjarken og opp.">', `<meta property="og:description" content="${enText}">`],
    ['<meta property="og:image" content="https://detstorebla.no/og-image.jpg">', '<meta property="og:image" content="https://thecoldbluegame.com/og-image-en.jpg">'],
    ['<meta property="og:url" content="https://detstorebla.no/">', '<meta property="og:url" content="https://thecoldbluegame.com/">'],
    ['<span class="ld-k">Kystfiske langs norskekysten</span>', '<span class="ld-k">Coastal fishing in Norway</span>'],
    ['<b class="ld-t">' + svg('logo.svg') + '</b>', '<b class="ld-t">' + svg('logo-en.svg') + '</b>'],
    ['<span class="ld-s">Laster kysten …</span>', '<span class="ld-s">Loading the coast…</span>'],
    ...(PWA ? [[PWA_HEAD, PWA_HEAD.replace('manifest.webmanifest', 'manifest-en.webmanifest').replace('favicon.svg', 'favicon-en.svg').replaceAll('icon-192.png', 'icon-en-192.png')]] : [])]) en = swap(en, a, b);
  writeFileSync(join(DIST, 'index-en.html'), en); packed(join(DIST, 'index-en.html'), en);
  console.log(`${basename(DIST)}/index-en.html: The Cold Blue's door (thecoldbluegame.com), the same scripts`);
}
console.log(`${basename(DIST)}/index.html: ${(Buffer.byteLength(page) / 1e6).toFixed(2)} MB, version ${ver}${CHANNEL ? ', channel ' + CHANNEL : ''}`);
console.log(`${basename(DIST)}/map/: ${mapFiles.length - 1} packs, ${(mapBytes / 1e6).toFixed(2)} MB (${MAPSRC === GAMEMAP ? 'the whole coast, tools/map/out/game' : MAPSRC})`);
if (!ONE) console.log(`${basename(DIST)}/data/: ${dataFiles.length} files, ${(dataBytes / 1e6).toFixed(2)} MB (the models, the pictures and Senja's buildings; KYST_ONE=1 keeps them in the page)`);
// the start's size budget (O4, tools/oppstart/budsjett.mjs): over a limit in tools/oppstart/budsjett.json, the build stops. Not for a
// one-file build (everything is in its page); KYST_BUDSJETT=<file> checks against another (the test that sees it stop)
if (!ONE){ const sz = budSizes(dataFiles, Buffer.byteLength(page), pageBr), lim = JSON.parse(readFileSync(process.env.KYST_BUDSJETT || join(ROOT, 'tools', 'oppstart', 'budsjett.json'), 'utf8')), o = budOver(sz, lim);
  console.log('budget: ' + Object.entries(sz).filter(([, v]) => v != null).map(([k, v]) => k + ' ' + (v / 1e6).toFixed(2)).join(', ') + ' MB' + (o.length ? '' : ' (within tools/oppstart/budsjett.json)'));
  if (o.length){ console.error('build: the start is over its budget (tools/oppstart/budsjett.json; raising a limit is a change of its own):\n  ' + o.join('\n  ')); process.exit(1); } }
// the app's own files: the manifest, the icons, and the service worker with the build's version (the page and the map's manifest)
if (PWA){
  const P = join(SRC, 'pwa');
  for (const f of readdirSync(P)){ if (f === 'sw.js') writeFileSync(join(DIST, f), readFileSync(join(P, f), 'utf8').replace('@V@', ver)); else copyFileSync(join(P, f), join(DIST, f)); }
  console.log(`dist-pwa/: the app's files (service worker ${ver})`);
}
// the admin dashboard (docs/lansering.md E): its own page at /admin/, with the cloud's public address and key (src/data/cloud.json)
// put in; the app and a local build both get it (the dashboard asks for the admin's sign-in with a second factor before any number)
{ const A = join(SRC, 'admin');
  if (existsSync(A)){ mkdirSync(join(DIST, 'admin'), {recursive:true});
    // the test edition's admin page talks to the test project (cloud.json's block «test» over the rest, as cloudCfg does in the game)
    const cfg = (() => { const raw = readFileSync(join(SRC, 'data', 'cloud.json'), 'utf8').trim(); if (!CHANNEL) return raw;
      const j = JSON.parse(raw), t = j[CHANNEL] || {}; delete j.test; return JSON.stringify({...j, ...t}); })();
    // the ports' names and parts of the coast for the media card (src/data/port-regions.json, written by tests/unit/regions.test.mjs)
    const reg = existsSync(join(SRC, 'data', 'port-regions.json')) ? readFileSync(join(SRC, 'data', 'port-regions.json'), 'utf8').trim() : 'null';
    // the pictures of the formats for the media card (docs/sponsor/format-*.jpg with their captions in format.json, taken from the demo
    // build by tests/mediekortshot.py; steg 28), as data: addresses, which the admin page's policy lets in
    const SPD = join(ROOT, 'docs', 'sponsor'), mk = existsSync(join(SPD, 'format.json')) ? JSON.parse(readFileSync(join(SPD, 'format.json'), 'utf8')).filter(m => existsSync(join(SPD, m.file)))
      .map(m => ({cap:m.cap, src:'data:image/' + (/\.png$/i.test(m.file) ? 'png' : 'jpeg') + ';base64,' + readFileSync(join(SPD, m.file)).toString('base64')})) : null;
    // the handbook's measuring card in the funnel (OV7, steg 246; src/admin/visning/trakt.js): each page's Norwegian title, and each Ordboka
    // word as the funnel names it (hjelp {s:'ord:<stem>'}, ordNavn in ui/05k-ordbok.js) with the form the pages use most. Put in here, as
    // the admin page's policy fetches nothing but Supabase (not handbok.json), and the game's script is not on that page
    const hbo = (() => { const sider = JSON.parse(HANDBOK).sider, t = {}, ord = {}, tekst = JSON.stringify(sider);
      for (const s of sider) t[s.id] = s.tittel[0];
      const src = readFileSync(join(SRC, 'js', 'ui', '05k-ordbok.js'), 'utf8'), a = src.indexOf('const ORDBOK = ['), b = src.indexOf('\n];', a);
      const nv = src.match(/^const ordNavn = (w => .*);$/m);
      if (a < 0 || b < 0 || !nv) throw new Error('admin: ORDBOK or ordNavn not found in ui/05k-ordbok.js');
      const navn = new Function('return ' + nv[1])(), liste = new Function('return ' + src.slice(a + 15, b + 2))();
      for (const w of liste){ const st = navn(w), f = {}, rx = new RegExp('(?<![\\p{L}\\p{N}])(?:' + w[0] + ')(?![\\p{L}\\p{N}])', 'giu');
        for (const m of tekst.matchAll(rx)) f[m[0]] = (f[m[0]] || 0) + 1;
        ord[st] = Object.keys(f).sort((x, y) => f[y] - f[x] || x.length - y.length || (x < y ? -1 : 1))[0] || st; }
      return JSON.stringify({t, ord}).replace(/</g, '\\u003c'); })();
    // the page is written in parts (09.12.2026): a line «@include(path)» in src/admin/index.html is that file (path relative to src/admin/),
    // put in as it is, without the source marks the game's script gets. The parts must end as one <script>: the CSP below hashes exactly one
    // A part not named in the template would be left out without a word, so the build stops on it
    const parts = new Set();
    let page = readFileSync(join(A, 'index.html'), 'utf8').replace(/^@include\(([^)]+)\)[ \t]*\r?$/gm, (_, p) => { parts.add(p); return del(p, lesKilde(maal(A, p, 'admin/index.html'), 'admin/' + p)).replace(/\n$/, ''); });   // (through the same wall as the game's page: no hidden line break, nothing that closes the element)
    const lost = readdirSync(A, {recursive:true}).map(f => String(f).split('\\').join('/')).filter(f => /\.(js|css)$/.test(f) && !parts.has(f));
    if (lost.length) throw new Error('admin: parts not in src/admin/index.html: ' + lost.join(', '));
    page = page.replace('/*@cloud*/null', cfg).replace('/*@regions*/null', reg).replace('/*@oppslag*/null', () => hbo).replace('/*@mkimg*/null', () => JSON.stringify(mk).replace(/</g, '\\u003c'));   // (a caption cannot end the script)
    // a strict CSP for the admin page (Ø6 funn 15, 05.11.2026): only its own script, by its hash, runs; it talks only to Supabase.
    // Text from the players that slipped past esc() could then not run with the admin's session (funn 1). Images and the TOTP code
    // are data: URLs, the feedback videos are signed URLs from Supabase's storage. frame-ancestors cannot be set in a meta tag; the
    // Caddyfile sends it (tools/server/Caddyfile).
    const js = page.match(/<script>([\s\S]*?)<\/script>/), sb = (() => { try { return new URL(JSON.parse(cfg).supabaseUrl).origin; } catch (e){ return ''; } })();
    if (js && (page.match(/<script/g) || []).length === 1){
      const h = createHash('sha256').update(js[1], 'utf8').digest('base64');
      const csp = "default-src 'none'; script-src 'sha256-" + h + "'; style-src 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src blob:" + (sb ? ' ' + sb : '') +
        "; connect-src" + (sb ? ' ' + sb : " 'none'") + "; base-uri 'none'; form-action 'none'";
      page = page.replace('<meta name="robots" content="noindex, nofollow">', '<meta name="robots" content="noindex, nofollow">\n<meta http-equiv="Content-Security-Policy" content="' + csp + '">');
    } else console.warn('admin: not one inline script, so no CSP');
    writeFileSync(join(DIST, 'admin', 'index.html'), page); } }
// the privacy and terms pages (docs/lansering.md D) next to the game, as the sign-in and the consent link them (personvern.html,
// vilkar.html), each with the shared style put in
// and the logo (src/brand/logo.svg, in the ink's colour) in the header; the English pages (terms, privacy, sources, contact; steg 235)
// have The Cold Blue's (logo-en.svg)
{ const L = join(SRC, 'legal');
  if (existsSync(L)){ const css = '<style>\n' + readFileSync(join(L, 'legal.css'), 'utf8') + '</style>', logo = readFileSync(join(SRC, 'brand', 'logo.svg'), 'utf8').trim(),
    logoEn = readFileSync(join(SRC, 'brand', 'logo-en.svg'), 'utf8').trim();
    for (const f of readdirSync(L).filter(f => f.endsWith('.html'))) writeFileSync(join(DIST, f), readFileSync(join(L, f), 'utf8').replace('<!--@css-->', css).replace('<!--@logo-->', logo).replace('<!--@logo-en-->', logoEn)); } }
