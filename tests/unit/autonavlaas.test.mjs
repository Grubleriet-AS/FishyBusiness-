// Autonav 2.0 is shut to the players until it is done (Jonas 22.12.2026: «vi må passe på at det ikke slippes ut til spillerne før
// autonav 2.0 er helt ferdig og trygt»; docs/planer/autonav-2-0.md, valg 13). The working branch goes to the players at night, the new
// Autonav's code with it, so the lock is in the code: #autonav2 opens it in the test edition and on a developer's own machine only.
// This test is changed only with Jonas' yes, in the step that lets the players in (146).
import {readFileSync, readdirSync} from 'node:fs';

const SRC = new URL('../../src/js/', import.meta.url);
const files = d => readdirSync(d, {withFileTypes:true}).flatMap(e => e.isDirectory() ? files(new URL(e.name + '/', d)) : e.name.endsWith('.js') ? [new URL(e.name, d)] : []);

export default function (t){
  // a page as the browser has it: its host, its address, and the channel build.mjs writes in the test edition's head (none in the players')
  const on = (hostname, hash, ch) => {
    const noop = () => {}, el = () => ({style:{}, classList:{add:noop, remove:noop, toggle:noop, contains:() => false}, setAttribute:noop, addEventListener:noop, appendChild:noop, getContext:() => null, dataset:{}});
    const document = {querySelector:q => ch != null && /meta\[name="?dsb-channel"?\]/.test(q) ? {content:ch} : null, querySelectorAll:() => [], getElementById:() => null, createElement:el, addEventListener:noop, removeEventListener:noop, body:el(), documentElement:el(), head:el(), hidden:false};
    return t.fresh({location:{hash, hostname, search:'', href:'https://' + hostname + '/' + hash}, document}).planOn();
  };
  for (const h of ['detstorebla.no', 'www.detstorebla.no', 'thecoldbluegame.com', 'www.thecoldbluegame.com', 'et-annet-sted.example'])
    t.eq(on(h, '#autonav2'), false, h + ' med #autonav2 i adressen: den nye Autonav er stengt');
  t.eq(on('detstorebla.no', '#no3d,autonav2&ro0'), false, 'også når prøvevalget står sammen med andre');
  t.eq(on('detstorebla.no', '#autonav2', ''), false, 'og når utgaven står tom');
  t.eq(on('test.detstorebla.no', '#autonav2'), false, 'spillernes bygg er stengt også når det prøves på testadressen (/auto/)');
  t.eq(on('localhost.detstorebla.no', '#autonav2'), false, 'en adresse som bare ligner på en egen maskin, er stengt');
  t.eq(on('test.detstorebla.no', '#autonav2', 'test'), true, 'testutgaven med #autonav2: åpen');
  t.eq(on('test.detstorebla.no', '', 'test'), false, 'testutgaven uten prøvevalget: som hos spillerne');
  t.eq([on('127.0.0.1', '#autonav2'), on('localhost', '#autonav2'), on('127.0.0.1', '')], [true, true, false], 'på en utviklers egen maskin: bare med prøvevalget');
  t.eq(t.fresh().planOn(), false, 'uten adresse i det hele tatt: stengt');
  // one door only: nothing else in the game reads the word in the address or turns it on
  const src = files(SRC).map(f => [f.pathname.split('/src/js/')[1], readFileSync(f, 'utf8').replace(/\/\/[^\n]*/g, '')]);
  t.eq(src.filter(([, s]) => /autonav2/.test(s)).map(q => q[0]), ['core/17c-plan.js'], 'prøvevalget leses bare ett sted');
  t.eq(src.flatMap(([f, s]) => [...s.matchAll(/PLAN\.on\s*=[^=]/g)].map(() => f)), ['core/17c-plan.js', 'core/17c-plan.js'], 'og bare der slås det på');
}
