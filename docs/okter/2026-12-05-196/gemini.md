# Gemini, steg 196 (ett kall, 05.12.2026)

Spurt (`gemini.raw`): seks skjermbilder (bordet alene og bordet med en spiller, stående og liggende, oppgjøret, bordet uten 3D) og `src/styles.css`, etter UX-malen (1–5) og fem ja/nei-spørsmål.

Poeng: tekst 4, kontrast 4, trykkflater 5, tommelsone 4, overlapp 2, sollys 3.

Hva økta gjorde:
- **En hånd gjennom ølet** ved bordet med spillerne (sett): rettet. En figur i en annen stol enn sin egen, og en spiller i en bygdemanns stol, sitter nå slik den stolens bygdemann er plassert, med hendene klar av ølet der (`chairAt` i `09b-pub.js`). `pubfolk2` sjekker ølet også ved bordet med spillerne, sett rød før («e1e1e1e1e1 L» 0,7 cm i ølet ved Alfs stol).
- **«Reis deg» uten kant, lite kontrast:** fått en lys kant.
- **Ikke rettet, fra før steget (P3):** lappene over hodene i liggende format (kameraet sitter tett på stolen), bordet uten 3D dekker toppknappene (bare i testene og `#no3d`), de bakte løse kortene under glassene, og den lille tid- og pengelinja øverst i puben. Ingen av dem er laget i dette steget.
- **(a) motspillerens frist:** står på lappen («· 27 s») bare for spillere, ikke for NPC-ene, og alene har bordet ingen frist; Gemini antok det fra CSS-en og så ikke en motspillers tur i bildene.
