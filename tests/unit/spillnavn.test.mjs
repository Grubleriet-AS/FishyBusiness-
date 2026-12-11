// The game's two names and addresses (steg 233, The Cold Blue, docs/planer/the-cold-blue.md; core/00b-game-site.js): the address picks
// the language a new game starts in, the name follows the language, and a link to the game points at the address the player is on.
// Seen red before the change: gameLangOf, gameName, gameHome and gameUrlOf did not exist, and newState always began in Norwegian.
export default function (t){
  const K = t.K;
  t.eq(['thecoldbluegame.com', 'www.thecoldbluegame.com', 'detstorebla.no', 'test.detstorebla.no', 'localhost', '', 'thecoldbluegame.com.evil.no', 'notthecoldbluegame.com'].map(h => K.gameLangOf(h, '')),
    ['en', 'en', 'no', 'no', 'no', 'no', 'no', 'no'], '.com gir engelsk, alt annet norsk (også en adresse som bare ligner)');
  t.eq([K.gameLangOf('test.detstorebla.no', '?site=com'), K.gameLangOf('localhost', '?a=1&site=com&b=2'), K.gameLangOf('thecoldbluegame.com', '?site=no'), K.gameLangOf('detstorebla.no', '?site=comx'), K.gameLangOf('detstorebla.no', '?website=com')],
    ['en', 'en', 'no', 'no', 'no'], '?site=com og ?site=no prøver den andre adressen hvor som helst; bare hele ordet teller');
  t.eq([K.gameName('en'), K.gameName('no'), K.gameName(undefined), K.gameHome('en'), K.gameHome('no')],
    ['The Cold Blue', 'Det Store Blå', 'Det Store Blå', 'https://thecoldbluegame.com', 'https://detstorebla.no'], 'navnet følger språket, og hjemmeadressen likeså');
  t.eq([K.gameUrlOf('https:', 'thecoldbluegame.com', 'no'), K.gameUrlOf('https:', 'test.detstorebla.no', 'en'), K.gameUrlOf('https:', 'average01101010.github.io', 'en'), K.gameUrlOf('http:', 'localhost', 'no'), K.gameUrlOf('http:', 'detstorebla.no', 'en')],
    ['https://thecoldbluegame.com', 'https://test.detstorebla.no', 'https://thecoldbluegame.com', 'https://detstorebla.no', 'https://thecoldbluegame.com'],
    'en lenke peker til spillets adresse spilleren står på (over https), ellers til språkets hjem');
  t.eq(K.newState().lang, 'no', 'uten adresse (her i Node) begynner et nytt spill på norsk, som før');
  const C = t.fresh({location:{hostname:'thecoldbluegame.com', search:'', hash:'', protocol:'https:', href:'https://thecoldbluegame.com/', origin:'https://thecoldbluegame.com', pathname:'/'}});
  t.eq(C.newState().lang, 'en', 'på thecoldbluegame.com begynner et nytt spill på engelsk');
}
