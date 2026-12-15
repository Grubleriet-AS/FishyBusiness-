// The legal pages in English (steg 235, 15.12.2026; src/legal/): terms, privacy, sources and contact beside the Norwegian ones, with the
// same publisher's details as kontakt.html (CLAUDE.md: Industrispill AS, one place), no Norwegian letters outside the names that stay
// Norwegian, each page linking to the other language, the anchors the game links to there, and legalHref (ui/01-i18n.js) giving the
// English page for every Norwegian one.
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const page = f => { const p = join(ROOT, 'src', 'legal', f + '.html'); return existsSync(p) ? readFileSync(p, 'utf8') : ''; };
// names that keep their Norwegian letters in English: the game's Norwegian name, laws and bodies named by their own name, a service
const KEEP = ['Det Store Blå', 'Se havnivå', 'Norges Råfisklag', 'bokføringsloven'];

export default async function (t){
  const src = readFileSync(join(ROOT, 'src', 'js', 'ui', '01-i18n.js'), 'utf8');
  const m = src.match(/const LEGAL_EN = (\{[^}]*\});/);
  const map = m ? Function('return ' + m[1])() : {};
  t.eq(Object.keys(map).sort(), ['kilder', 'kontakt', 'personvern', 'vilkar'], 'legalHref kjenner alle fire norske sider');
  const kontakt = page('kontakt');
  for (const [no, en] of Object.entries(map)){
    const n = page(no), e = page(en);
    t.eq([!!n, !!e], [true, true], no + ' og ' + en + ' finnes begge');
    t.eq(/<html lang="en">/.test(e), true, en + ' er merket engelsk');
    t.eq([e.includes('href="' + no + '.html"'), n.includes('href="' + en + '.html"')], [true, true], no + ' og ' + en + ' lenker til hverandre');
    let rest = e.replace(/<svg[\s\S]*?<\/svg>/g, '');
    for (const k of KEEP) rest = rest.split(k).join('');
    const hits = (rest.replace(/<[^>]+>/g, ' ').match(/[^\s]*[æøåÆØÅ][^\s]*/g) || []);
    t.eq(hits, [], en + ': ingen norske bokstaver utenom navnene som beholdes');
    t.eq(/<!--@logo-en-->/.test(e), true, en + ' har The Cold Blues logo');
  }
  // the publisher, as kontakt.html has it
  for (const k of ['938 952 353', 'Sandvikveien 131, 9300 Finnsnes', 'jonas@grubleriet.no', 'Industrispill AS'])
    t.eq([kontakt.includes(k), page('contact').includes(k), page('terms').includes(k), page('privacy').includes(k)], [true, true, true, true], 'utgiveren på alle sidene: ' + k);
  // the anchors the game links to (ui/10f-cloud.js NOTES, ui/10y-vhf.js) and the terms link to
  t.eq([/id="changes-2027"/.test(page('terms')), /id="changes-2027"/.test(page('privacy')), /id="team"/.test(page('privacy')), /id="vhf"/.test(page('privacy')),
    /id="s6"/.test(page('terms')), /id="s10"/.test(page('terms')), /id="cheating"/.test(page('privacy')), /id="s6"/.test(page('vilkar')), /id="barn"/.test(page('personvern')), /id="children"/.test(page('privacy'))], [true, true, true, true, true, true, true, true, true, true], 'ankrene spillet og sidene lenker til, finnes');
  // Managed Payments (Jonas 15.12.2026): both languages name Link as the seller of record and the buyer's currency at the checkout
  t.eq([/Link/.test(page('terms')), /Link/.test(page('vilkar')), /your own currency/.test(page('terms')), /din valuta/.test(page('vilkar'))], [true, true, true, true],
    'vilkårene på begge språk sier at Link selger, og at kassen viser prisen i kundens valuta');
}
