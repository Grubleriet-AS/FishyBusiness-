# Steg 275 · Lesebredde i Håndboka

Sak #690 meldte null tegn på stående nettbrett. Den gamle telefonflate-prøven fikk også null i liggende format og på det lille nettbrettet. Den forsøkte å folde ut et kapittel på forsiden. Der viser spillet nå lenker til artikler.

Prøven åpner spørsmålet om å levere fisk fra forsiden og venter på det synlige svaret. Målingen gjelder bare avsnitt og listepunkter i den artikkelen. Som før beregner prøven omtrentlig antall tegn på den lengste linja fra bredden av de viste tekstlinjene. Kravet er fortsatt 30 til 80 tegn.

Kjør `python3 tests/run.py smoke telefonflate`. Med Chromium i skymiljøet gikk prøven fra 114 OK og tre FEIL til 117 OK. Den målte rundt 77 tegn i alle tre størrelser, 800 × 1280, 1280 × 800 og 1024 × 768. En negativ prøve på den innlastede siden erstattet teksten med en linje uten linjebryting. Da målte den 169 tegn. Tom artikkel ga null. Begge faller utenfor grensene.

Dette er en prøve av ett oppslag og lesebredden. Telefonens oppsett, rotering og berøringsflater må fortsatt prøves i begge retninger. Like tall i denne artikkelen sier ikke at alt annet får plass.
