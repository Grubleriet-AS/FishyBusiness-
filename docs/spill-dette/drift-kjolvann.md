# Kjølvann og glattvann uten rute (10.12.2026)

Se på en ekte telefon eller et nettbrett, i litt vind (5–10 m/s), med kameraet lavt og på tvers av vinden.

- **Jukse og drive av feltet:** når båten har drevet 400 m av og noen står ved roret, kjører hun opp igjen i 5 knop. Hun skal nå sette vanlig kjølvann (V-en og den hvite stripa bak), og det skal ebbe ut på et par sekunder når hun stopper og begynner å drive igjen, ikke forsvinne på ett bilde.
- **Setting av garn eller line:** kjølvann bak henne langs lenka. **Trekking:** for sakte for V-en, men en smal stripe med blankere vann og små virvler fra propellen bak henne.
- **Når hun driver:** på lo side (der hun kom fra) skal det ligge en stripe med blankere, glattere vann, like bred som båten er lang når hun ligger flatt for vinden, og noen små virvler med skum langs den kanten av båten. Ingen V.
- **Det som er usikkert:** glattvannsstripa er bare sett i programvare-tegningen (SwiftShader), der den knapt synes. Er den for svak på en ekte skjerm, er tallet `0.85` i `skS` i `src/js/view3d/01-shaders.js` (hvor mye krusningen glattes); er den for sterk eller ser ut som en stripe malt på sjøen, er det samme tall ned. Virvlene er `0.6 * uWkEd` i skumkartet og `eddy` i `slowWater` (`core/05f-kjolvann.js`).

## Vannlinja der hun ligger stille (13.12.2026)

- **Ved kaia:** så vidt en hvit kant langs vannlinja, som varierer langs skroget og skvulper litt, og svake ringer i det stille vannet. Ikke flekker eller et nett.
- **Ute, liggende stille i litt sjø:** en brutt hvit linje langs hele skroget og svake ringer som går ut fra henne når hun duver. Hun skal se ut som hun ligger *i* vannet, ikke oppå.
- **I fart:** linja og ringene skal være borte over 2 m/s (om lag 4 knop) og bli erstattet av det vanlige skummet langs skroget, uten et synlig hopp.
- **Ligger linja på skroget?** Den skal følge vannlinja rundt begge stevnene, ikke stå ut forbi dem (målt på modellen, baugen og hekken tilpasset hver for seg, `wlOf` i `14-sea.js`). Magnus så det på trebåten og andre båter 13.12.2026: «looks great now».
- **Kantene på gata bak henne når hun driver:** skal tones ut og vandre, ikke stå som to streker ut fra baugen og hekken (Magnus 13.12.2026, `tmp/drift slick lines.png`; rettet etter det bildet, ikke sett på skjermen etterpå).
- **Bildetakten på telefonen** når hun ligger stille nær land: ringene og linja regnes for sjøen innen 16 m av henne. Merkes et fall mot før, si fra.
- **Tallene:** for sterk → `0.6*uWkF.w` i `SEA_FS` (`01-shaders.js`); for bred eller smal → `wb=0.05+0.15*uWkF.w`; for svak ved kaia → `0.3` i `WK.F[3]` i `restStep` (`14-sea.js`). Ringene: `0.07 + 0.5 * WK.mv` i `WK.F[2]`.
