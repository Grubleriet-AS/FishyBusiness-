// ===== THE GAME'S TWO NAMES AND ADDRESSES (steg 233, docs/planer/the-cold-blue.md) =====
// Det Store Blå on detstorebla.no, The Cold Blue on thecoldbluegame.com: one game, one world, one clock (Jonas 11.12.2026, «utenlandske
// og norske spillere skal dele samme verden»). The name follows the language (gameName); the address only picks the language a new game
// starts in (gameLangOf, newState in core/05-vessels.js), and the player's own choice in Innstillinger stands after that. ?site=com or
// ?site=no tries the other address anywhere, the test edition's included. (Not «site»: siteFits and the rest are the yards' berths.)
const GAME_SITES = {no:{name:'Det Store Blå', host:'detstorebla.no'}, en:{name:'The Cold Blue', host:'thecoldbluegame.com'}};
function gameLangOf(host, search){
  const q = /[?&]site=(com|no)(?:&|$)/.exec(search || '');
  if (q) return q[1] === 'com' ? 'en' : 'no';
  return /(^|\.)thecoldbluegame\.com$/i.test(host || '') ? 'en' : 'no';
}
// the language a new game starts in here (no address, as in the unit tests: Norwegian, as before)
const gameLang = () => typeof location === 'undefined' || !location ? 'no' : gameLangOf(location.hostname, location.search);
const gameName = lang => GAME_SITES[lang === 'en' ? 'en' : 'no'].name;
const gameHome = lang => 'https://' + GAME_SITES[lang === 'en' ? 'en' : 'no'].host;
// where a link to the game (a team, a referral) points: the game's address the player is on (the test edition's too), else the language's
function gameUrlOf(proto, host, lang){
  return proto === 'https:' && /(^|\.)(detstorebla\.no|thecoldbluegame\.com)$/i.test(host || '') ? 'https://' + host.toLowerCase() : gameHome(lang);
}
// The handbook's pages on the web (OV4, steg 243, docs/planer/handbok-oppslagsverk.md): every page of src/handbok/ is also a page of its
// own, built by tools/handbok/nett.mjs, at <host>/<dir>/<id> in each language (and the front page at <host>/<dir>/). This is the one
// switch for where they lie: the build writes them there and makes the canonical and hreflang addresses of it, and «Del lenke» in the
// handbook (ui/07d-oppslag.js) shares it. Jonas 14.12.2026: the English pages on thecoldbluegame.com from the first day, since the
// domain was up (before: detstorebla.no/en/handbook until it was). Turned back by en:{host:'detstorebla.no', dir:'en/handbook'}; a
// move after Google has the pages wants a permanent redirect (301) from the old address in tools/server/Caddyfile.
const HB_WEB = {no:{host:GAME_SITES.no.host, dir:'handbok'}, en:{host:GAME_SITES.en.host, dir:'handbook'}};
// a page's web address in a language ('' or no id: the front page); host in place of the language's own (the test edition's, which
// has one host for both)
function hbWebUrl(id, lang, host){ const w = HB_WEB[lang === 'en' ? 'en' : 'no']; return 'https://' + (host || w.host) + '/' + w.dir + '/' + (id ? String(id) : ''); }
// The age a player can give consent alone (GDPR art. 8, for the usage statistics: ui/10f-cloud.js cloudAsk) by the country they say
// they live in (steg 235, 15.12.2026; Jonas: «Bostedsland, landets grense», and no lawyer: the answers are read in the sources, in
// docs/planer/the-cold-blue.md «Svarene på A–F»). Art. 8 sets 16 and lets each EEA state go down to 13. The ages are the states' own
// laws; where the sources disagree (Malta) the higher counts. Not in the list (a country outside the EEA, 'XX'): Norway's 13, the law of
// the controller (personopplysningsloven § 5; GDPR art. 3 nr. 1); no country given: 16, the strictest. Under the age a yes counts as a no.
const CONSENT_AGE = {NO:13, SE:13, DK:13, FI:13, IS:13, EE:13, LV:13, BE:13, PT:13, AT:14, BG:14, CY:14, IT:14, LT:14, ES:14, CZ:15,
  FR:15, GR:15, SI:15, DE:16, NL:16, IE:16, LU:16, HU:16, HR:16, PL:16, RO:16, SK:16, MT:16, LI:16, XX:13};
const consentAge = cc => cc && CONSENT_AGE[cc] || 16;
// whether a player born in `by` who lives in `cc` may consent alone in `year` (the year of birth must be given: without it, no)
const consentOk = (by, cc, year) => Number.isInteger(by) && by > 1900 && by <= year && by <= year - consentAge(cc);
