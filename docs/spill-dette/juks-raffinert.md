# Juksefilteret raffinert og «Til avgjørelse» (15.12.2026, PR #720)

- **PR #720 er flettet** (Jonas' ja i økta 15.12.2026), `jonas-har-sett` satt på slipp-PR-en #714. Migreringen er kjørt på testprosjektet og kjøres i produksjonen med nattens slipp.
- **save-audit er ute** (versjon 8, 15.12.2026 14:22 UTC, PR #722; første runde: 51 lagringer lest, 0 feil). Bankkontoene leses fra migreringen kjøres i nattens slipp.
- **detstorebla.no/admin → «Til avgjørelse»:** stripa øverst sier hvor mange saker som venter. Hver sak har det som skjedde, en vurdering og den anbefalte knappen fylt. Stengning gjør du selv.
- **Advarslene:** teller fra 15.01.2027 kl. 00:00 (satt i produksjonen 15.12.2026). Fra da gir et nytt regnskapsbrudd «advarsel 1 av 2» i spillet, og etter den andre et forslag i «Til avgjørelse».
