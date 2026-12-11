// ===== THE GAME'S TWO NAMES AND ADDRESSES (steg 229, docs/planer/the-cold-blue.md) =====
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
