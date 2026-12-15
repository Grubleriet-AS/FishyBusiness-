// The age a player can consent alone to the usage statistics, by the country they live in (steg 235, 15.12.2026; core/00b-game-site.js
// consentAge, consentOk; GDPR art. 8 and the EEA states' own laws, docs/planer/the-cold-blue.md «Svarene på A–F»). Norway 13
// (personopplysningsloven § 5), Germany 16, France 15, Italy 14; a country outside the EEA: Norway's 13; no country: 16; Malta, where the
// sources disagree: 16; no year of birth: never.
export default function (t){
  const {consentAge, consentOk, CONSENT_AGE} = t.K;
  t.eq([consentAge('NO'), consentAge('DE'), consentAge('FR'), consentAge('IT'), consentAge('SE'), consentAge('MT'), consentAge('XX'), consentAge(''), consentAge(null), consentAge('ZZ')],
    [13, 16, 15, 14, 13, 16, 13, 16, 16, 16], 'aldersgrensen per land: Norge 13, Tyskland 16, Frankrike 15, Italia 14, Sverige 13, Malta 16, utenfor EØS 13, ukjent 16');
  const ages = Object.values(CONSENT_AGE);
  t.eq([ages.every(a => a >= 13 && a <= 16), Object.keys(CONSENT_AGE).length], [true, 31], 'alle grensene er 13–16 (art. 8), og lista har de 30 EØS-landene og «utenfor EØS»');
  const Y = 2026;
  t.eq([consentOk(2013, 'NO', Y), consentOk(2014, 'NO', Y), consentOk(2013, 'DE', Y), consentOk(2010, 'DE', Y), consentOk(2011, 'FR', Y), consentOk(2012, 'FR', Y)],
    [true, false, false, true, true, false], 'fyller 13 i år i Norge: ja; 12: nei; 13 i Tyskland: nei; 16 i Tyskland: ja; 15 i Frankrike: ja; 14: nei');
  t.eq([consentOk(null, 'NO', Y), consentOk(NaN, 'NO', Y), consentOk(1990, '', Y), consentOk(2011, '', Y), consentOk(2030, 'NO', Y), consentOk(1800, 'NO', Y)],
    [false, false, true, false, false, false], 'uten fødselsår aldri; uten land gjelder 16; et år i framtida eller før 1900 gir nei');
}
