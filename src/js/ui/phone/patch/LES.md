# Patchnotater, én fil per oppføring

En endring som merkes i spillet, får et patchnotat. **Et nytt notat skrives som en egen fil her**, ikke som en ny oppføring i `../07-patch.js` (steg 238, 11.12.2026): to endringer med hver sin fil kolliderer aldri når de flettes. Bygget setter filene inn øverst i `PATCH`, nyeste først.

Fila heter `<id>.json` (små bokstaver, tall og bindestrek, for eksempel `rutefane-111226.json`) og er en JSON-liste med de samme fem feltene som en oppføring i `PATCH`:

```json
["rutefane-111226", "11.12.2026 16:05", "Rutefanen", "The route tab", [
  ["Norsk linje.", "English line."]
]]
```

Reglene (bygget og porten stopper alt annet; `tools/ci/patchfil.mjs` og `tools/ci/patchfil.py`):

- id-en er filas navn og står ikke alt i lista i `07-patch.js`;
- datoen er `dd.mm.åååå` og så klokkeslettet notatet ble skrevet (`tt:mm`, norsk tid). **Klokkeslettet må med** (porten for automatiske rettinger stopper et notat uten): dagens siste notat skal stå øverst, så spilleren som har sett det forrige, får merket for det nye, og et notat uten klokkeslett leses som 00:00. Klokkeslettet vises ikke i spillet;
- tittel og hver linje på norsk og engelsk, bare tekst: ingen `<` eller `>`, ingen kontrolltegn, usynlige tegn eller tegn som snur leseretningen, minst én bokstav eller ett tall, og ingen av byggets egne merker (`@include(`, `@text(`, `@patch(`, `@@`);
- høyst 20 linjer, 1200 tegn per linje og 120 per tittel.

En ny linje i et notat som alt har en fil, skrives i den fila. Det som står i `PATCH` i `07-patch.js`, blir stående der.
