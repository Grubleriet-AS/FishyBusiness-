---
name: okt
description: Dirigenten for en økt Jonas starter med en endring i spillet: går gjennom stegene i «Slik går en økt» i fast rekkefølge (les, avklar, bygg, lever, slutt) med en synlig markør per steg, og kaller skillene som eier hvert steg. Brukes når Jonas ber om en endring («lag», «legg inn», «rett», «endre», «fiks», «kjør på», et steg fra køen). Ikke for spørsmål uten bygging (/forklar), ikke for «snakk uten å bygge», og ikke i rutinene, som følger sin egen RUTINE.md.
---

# /okt

Reglene for en økt står i `CLAUDE.md` («Slik går en økt») og i skillene hvert steg peker til. Denne skillen gjentar dem ikke: den holder rekkefølgen og viser Jonas hvor økta er. Jonas leser ikke koden, så markørene er det han har for å se at ingenting ble hoppet over.

## Signalet

Første linje i svaret der `/okt` tar over, er nøyaktig:

```
🧭 /okt v1 → 1/5 Les
```

Versjonen (`v1`) står bare her. Den økes ved hver endring i denne fila, så en økt som går etter hukommelsen i stedet for å lese skillen, viser feil versjon.

Hvert steg får sin markør på egen linje når økta går inn i det:

```
▸ 1/5 Les   ▸ 2/5 Avklar   ▸ 3/5 Bygg   ▸ 4/5 Lever   ▸ 5/5 Slutt
```

Et steg som ikke trengs, får markøren og én linje om hvorfor, for eksempel `▸ 2/5 Avklar: hoppet over, oppgaven er klar`. Et steg hoppes aldri over stille.

## Stegene

1. **Les.** Det øktstarten ikke har vist: `docs/INDEKS.md`, systemdokumentet i `docs/systemer/`, og det i backloggen og køen som gjelder oppgaven. Er det et steg fra køen, merkes det `pågår` før arbeidet begynner. Gjenta oppgaven med én setning i spillets ord.
2. **Avklar.** Kan ønsket forstås på to måter: `/avklar`. En større funksjon med valg: `/planlegg`, og vent på klarsignal. «Ferdig når»-punktene (tre til fem) vises i første melding, fra startmeldingen eller skrevet fra planen.
3. **Bygg.** Etter reglene i `CLAUDE.md` («Tester», «Koden»). Endrer steget det som ses, tas før-bildet i begge formater før noe endres; det kan ikke tas etterpå. Dukker det opp en feil: `/feilsok`.
4. **Lever.** `/lever`, som har lukkerunden og `/kontroll` i seg.
5. **Slutt.** `/okt-slutt`.

Stegene er faste. En økt legger ikke til steg og slår ikke sammen steg underveis; trengs en endring, endres denne fila og versjonen økes.
