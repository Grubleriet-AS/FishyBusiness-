# Juksefilteret raffinert og «Til avgjørelse» (15.12.2026, PR #720)

- **GitHub, PR #720:** se gjennom og flett. Migreringen kjøres på testprosjektet når den når arbeidsgrenen, og i produksjonen med neste slipp (den er «OK» i migsjekk).
- **Etter slippet:** deploy Edge Function `save-audit` og før den som ute (`python3 tools/release/funksjoner.py ute save-audit`, du eller en økt med deg). Før det leser revisjonen ikke bankkontoene; resten virker.
- **detstorebla.no/admin → «Til avgjørelse»:** stripa øverst sier hvor mange saker som venter. Hver sak har det som skjedde, en vurdering og den anbefalte knappen fylt. Stengning gjør du selv.
- **Advarslene:** de teller ikke før `ban_cfg.from_at` er satt (Juks → «Advarsler og stengning»). Vilkårene og personvernerklæringen sier fra 15.01.2027.
