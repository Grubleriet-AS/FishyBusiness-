# Kjølvann og glattvann uten rute (10.12.2026)

Se på en ekte telefon eller et nettbrett, i litt vind (5–10 m/s), med kameraet lavt og på tvers av vinden.

- **Jukse og drive av feltet:** når båten har drevet 400 m av og noen står ved roret, kjører hun opp igjen i 5 knop. Hun skal nå sette vanlig kjølvann (V-en og den hvite stripa bak), og det skal ebbe ut på et par sekunder når hun stopper og begynner å drive igjen, ikke forsvinne på ett bilde.
- **Setting av garn eller line:** kjølvann bak henne langs lenka. **Trekking:** for sakte for V-en, men en smal stripe med blankere vann og små virvler fra propellen bak henne.
- **Når hun driver:** på lo side (der hun kom fra) skal det ligge en stripe med blankere, glattere vann, like bred som båten er lang når hun ligger flatt for vinden, og noen små virvler med skum langs den kanten av båten. Ingen V.
- **Det som er usikkert:** glattvannsstripa er bare sett i programvare-tegningen (SwiftShader), der den knapt synes. Er den for svak på en ekte skjerm, er tallet `0.85` i `skS` i `src/js/view3d/01-shaders.js` (hvor mye krusningen glattes); er den for sterk eller ser ut som en stripe malt på sjøen, er det samme tall ned. Virvlene er `0.6 * uWkEd` i skumkartet og `eddy` i `slowWater` (`core/05f-kjolvann.js`).
