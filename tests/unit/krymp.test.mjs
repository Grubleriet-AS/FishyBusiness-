// tools/oppstart/krymp.mjs (O2a, docs/planer/oppstart.md): the page's scripts without their comments. Every line stays, and
// every column before a comment; what looks like a comment inside a string, a template string or a regular expression stays.
import { krymp } from '../../tools/oppstart/krymp.mjs';

export default function (t){
  const k = s => krymp(s);
  t.eq(k('let a = 1; // en kommentar\nlet b = 2;'), 'let a = 1;\nlet b = 2;', 'en linjekommentar går, linja står');
  t.eq(k('  // hel linje\n  f();'), '\n  f();', 'en hel kommentarlinje blir tom, innrykket på neste står');
  t.eq(k('a(/* x */ 1);'), 'a(  1);', 'en blokkommentar inne i linja blir ett mellomrom, mellomrommet etter står');
  t.eq(k('a();\n/* to\nlinjer */\nb();'), 'a();\n\n\nb();', 'en blokkommentar over flere linjer beholder linjeskiftene');
  t.eq(k("s = 'http://x // ikke';"), "s = 'http://x // ikke';", '// i en streng står');
  t.eq(k('s = "a /* b */ c";'), 's = "a /* b */ c";', '/* */ i en streng står');
  t.eq(k('s = `x // ${a /* k */} y\n// z`;'), 's = `x // ${a } y\n// z`;', 'i en mal står teksten; en kommentar i ${} går');
  t.eq(k('s = `a${`b${c}`}d`; // k'), 's = `a${`b${c}`}d`;', 'maler inne i maler');
  t.eq(k('r = /\\/\\/ ikke/g.test(s); // k'), 'r = /\\/\\/ ikke/g.test(s);', 'et regulært uttrykk med // står');
  t.eq(k("return /'/.test(s); // k"), "return /'/.test(s);", 'etter return er / et regulært uttrykk: apostrofen i det starter ingen streng');
  t.eq(k("x = a ? /[/*]/ : 0; // k"), "x = a ? /[/*]/ : 0;", 'etter ? er / et regulært uttrykk: /* i det starter ingen kommentar');
  t.eq(k('x = a / b / c; // k'), 'x = a / b / c;', 'deling etter et navn');
  t.eq(k('x = (a) / 2 /* k */;'), 'x = (a) / 2 ;', 'deling etter en parentes');
  t.eq(k('r = [/[/]x/, 1];'), 'r = [/[/]x/, 1];', 'en / i en tegnklasse avslutter ikke uttrykket');
  t.eq(k('f();   \ng();\t'), 'f();\ng();', 'mellomrom på slutten av linja går');
  t.eq(k("s = 'æ\\' // ø'; // k"), "s = 'æ\\' // ø';", 'en escapet apostrof avslutter ikke strengen');
  let threw = false; try { k('a = `aldri slutt'); } catch (e){ threw = true; }
  t.eq(threw, true, 'en mal som ikke slutter, stopper bygget');
}
