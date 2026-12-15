// The «?» in every menu (steg 244, ui/07e-hjelpknapp.js; tools/handbok/sider.mjs «flater»): a handbook page names the menus whose «?»
// opens it, by the id of a phone app or a drawer page. A menu that is not one, or that two pages claim, stops the build, so a «?»
// is never grey because of a typing error, and never torn between two pages.
// Seen red before the change: les() refused the field «flater» («et felt som ikke hører til en side»), and menyer() did not exist.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { mkdtempSync, mkdirSync, writeFileSync, copyFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import * as sider from '../../tools/handbok/sider.mjs';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
const side = (id, x) => JSON.stringify(Object.assign({id, emne:'spillet', type:'fakta', tittel:['Tittel', 'Title'], ord:[['ord'], ['word']], blokker:[['Tekst.', 'Text.']]}, x));

export default function (t){
  const { les, lesAlle, menyer } = sider;
  t.ok(typeof menyer === 'function', 'lasteren har menyer');
  if (typeof menyer !== 'function') return;
  // the menus are the game's own lists
  const m = menyer(SRC);
  t.ok(m && m.size >= 40, 'menyene er lest fra APPS og DRAWER', m && m.size);
  for (const k of ['vaer', 'kvote', 'regler', 'guide', 'lever', 'is', 'beholdning', 'redskap', 'fartoy']) t.ok(m && m.has(k), 'menyen ' + k + ' er kjent');
  // (OV8, steg 249) and the surfaces without a head, from FLATER in ui/07e-hjelpknapp.js. Seen red before: «stripa» stopped the build
  for (const k of ['stripa', 'kartplotter', 'dekksdagbok', 'naust', 'pub']) t.ok(m && m.has(k), 'flaten ' + k + ' er kjent');
  // the field itself
  t.eq(les('a.json', side('a', {flater:['vaer', 'is']})).s.flater, ['vaer', 'is'], 'flater tas med som det står');
  t.eq(les('a.json', side('a')).s.flater, undefined, 'en side uten flater har ingen');
  for (const [v, hva] of [[[], 'tom liste'], ['vaer', 'tekst og ikke liste'], [['vaer', 'vaer'], 'samme meny to ganger'], [['Vær'], 'ikke en id'], [[3], 'ikke tekst'], [Array(9).fill(0).map((x, i) => 'm' + i), 'for mange']])
    t.ok(!!les('a.json', side('a', {flater:v})).feil, 'flater stoppes: ' + hva);
  // the real pages: every menu they name is one, and no menu has two pages
  const ekte = lesAlle(SRC), alle = ekte.flatMap(s => s.flater || []);
  t.ok(alle.length >= 1, 'minst én side peker på en meny', alle);
  t.ok(alle.every(f => m.has(f)) && new Set(alle).size === alle.length, 'hver meny i sidene finnes, og hver har én side', alle);
  // a folder of pages beside a copy of the menu lists: what stops the build
  const d = mkdtempSync(join(tmpdir(), 'hjq-'));
  try {
    mkdirSync(join(d, 'handbok')); mkdirSync(join(d, 'js', 'ui', 'phone'), {recursive:true});
    for (const f of ['00-shell.js', '11-rederi.js']) copyFileSync(join(SRC, 'js', 'ui', 'phone', f), join(d, 'js', 'ui', 'phone', f));
    copyFileSync(join(SRC, 'js', 'ui', '07e-hjelpknapp.js'), join(d, 'js', 'ui', '07e-hjelpknapp.js'));
    const prov = filer => { for (const [n, x] of Object.entries(filer)) writeFileSync(join(d, 'handbok', n + '.json'), x); try { lesAlle(d); return ''; } catch (e){ return e.message; } finally { for (const n of Object.keys(filer)) rmSync(join(d, 'handbok', n + '.json')); } };
    t.eq(prov({a:side('a', {flater:['vaer']}), b:side('b', {flater:['lever']})}), '', 'to sider med hver sin meny går');
    t.eq(prov({a:side('a', {flater:['vaerr']})}), 'handbok: a.json: flater har «vaerr», som ikke er en app, en side i skuffen eller en flate i FLATER', 'en feilstavet meny stopper bygget');
    t.eq(prov({a:side('a', {flater:['stripa']}), b:side('b', {flater:['pub']})}), '', 'to sider med hver sin flate uten overskrift går');
    t.ok(/«stripaa», som ikke er/.test(prov({a:side('a', {flater:['stripaa']})})), 'en feilstavet flate stopper bygget');
    t.ok(/«vaer» hører alt til a\.json/.test(prov({a:side('a', {flater:['vaer']}), b:side('b', {flater:['vaer']})})), 'en meny med to sider stopper bygget');
  } finally { rmSync(d, {recursive:true, force:true}); }
}
