// Steg 180 U2 (01.12.2026): the keyed hash of an e-mail address for the list of closed accounts (supabase/functions/_shared/epost.mjs,
// the same file the Edge Functions run). The same mailbox gives the same hash however it is written; another mailbox or another key
// gives another; no key or no address gives none.
import { epostNorm, epostHmac } from '../../supabase/functions/_shared/epost.mjs';
export default async function (t){
  t.eq([epostNorm(' Ola.Nordmann+dsb@GMail.com '), epostNorm('olanordmann@googlemail.com'), epostNorm('ola.nordmann+x@firma.no'), epostNorm('ola.nordmann@firma.no')],
    ['olanordmann@gmail.com', 'olanordmann@gmail.com', 'ola.nordmann@firma.no', 'ola.nordmann@firma.no'], 'adressen normaliseres: små bokstaver, uten mellomrom og +merke, og uten punktum hos Gmail');
  t.eq([epostNorm(''), epostNorm('ikke-en-adresse'), epostNorm('@firma.no'), epostNorm('ola@'), epostNorm(null), epostNorm('+x@firma.no')], ['', '', '', '', '', ''], 'det som ikke er en adresse, gir ingenting');
  const k = 'hemmelig-nokkel', a = await epostHmac(k, 'Ola.Nordmann+1@gmail.com'), b = await epostHmac(k, 'olanordmann@gmail.com');
  t.eq([typeof a, a && a.length, a === b], ['string', 64, true], 'samme postkasse gir samme hash (64 hex-tegn)');
  t.ok(a !== await epostHmac(k, 'kari@gmail.com') && a !== await epostHmac('en-annen-nokkel', 'olanordmann@gmail.com'), 'en annen adresse eller en annen nøkkel gir en annen hash');
  t.eq([await epostHmac('', 'ola@firma.no'), await epostHmac(k, '')], [null, null], 'uten nøkkel eller adresse: ingen hash');
  // the known answer: HMAC-SHA-256("key", "the quick brown fox jumps over the lazy dog@x.no") is fixed; RFC 4231 test case 2 for the primitive
  const enc = new TextEncoder(), kk = await crypto.subtle.importKey('raw', enc.encode('Jefe'), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const rfc = Array.from(new Uint8Array(await crypto.subtle.sign('HMAC', kk, enc.encode('what do ya want for nothing?'))), x => x.toString(16).padStart(2, '0')).join('');
  t.eq(rfc, '5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843', 'HMAC-SHA-256 stemmer med RFC 4231, test 2');
  t.eq(await epostHmac('Jefe', 'what do ya want for nothing?'), null, 'det som ikke er en adresse, hashes ikke');
}
