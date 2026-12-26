// ---------- the frame (17.11.2026): the tabs in groups, a short text on top of each saying what it shows, and the help behind each number ----------
const LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lgo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4aa3f0"/><stop offset="1" stop-color="#1b4f8f"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lgo)"/><path d="M5 19c3 0 3-2 5.5-2s2.5 2 5.5 2 3-2 5.5-2 2.5 2 5.5 2" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/><path d="M5 24c3 0 3-2 5.5-2s2.5 2 5.5 2 3-2 5.5-2 2.5 2 5.5 2" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2" stroke-linecap="round"/><path d="M16 6l5 9h-10z" fill="#f2b33d"/></svg>';
const GROUPS = [['Oversikt', ['status', 'avgjor', 'oversikt']], ['Spillerne', ['trakt', 'tid', 'frafall', 'bruk', 'merker', 'kapplop', 'geo']], ['Økonomi', ['okonomi', 'penger']],
  ['Drift', ['teknikk', 'tilbake', 'discord', 'agent', 'juks', 'korr']], ['Innhold', ['lansering', 'navn', 'pubprat', 'vhf', 'logoer', 'avis']], ['Partnere', ['sponsorer', 'mediekort']], ['Annet', ['kommer']]];
const INTRO = {
  status:['Status', 'Hvor spillet er på vei, på ett blikk. Hver graf viser én ting per dag i perioden du har valgt, med den grå linja for perioden før. Pilene sier om tallet har gått opp eller ned siden da.',
    [['Nye spillere', 'Folk som åpnet spillet for første gang den dagen (gjester og kontoer).'], ['Registreringer', 'Kontoer som ble laget den dagen. En gjest som registrerer seg, teller her.'], ['Aktive', 'Ulike spillere som spilte minst én økt den dagen.'], ['Spilletid', 'Timene spillerne faktisk var aktive (ikke tid med appen i bakgrunnen).'], ['Leveringer', 'Turer som endte med fisk solgt på et mottak.'], ['Kommer tilbake', 'Av dem som startet en uke: hvor mange som spilte igjen dagen etter (dag 1) og etter en uke (dag 7). Det beste tegnet på at spillet holder på folk.']]],
  oversikt:['Nøkkeltall', 'De viktigste tallene samlet: hvor mange som spiller, hvor lenge og hvor ofte de kommer tilbake. Trykk på et tall for å se hva det betyr.'],
  trakt:['Trakt', 'Veien en ny spiller går: fra konvolutten til første fisk, første levering og en konto. Der tallene faller mest, mister vi flest. Under: Første tur trinn for trinn og håndbokas tips.',
    [['Trakt', 'Hvor mange som kommer videre fra ett steg til det neste. Prosentene er av dem som startet.'], ['Dag 1 / 7 / 30', 'Andelen som spilte igjen etter en dag, en uke og en måned, av dem som har hatt så lang tid.'], ['Median', 'Midtverdien: halvparten brukte kortere tid, halvparten lengre. Tåler enkeltspillere som blir sittende lenge bedre enn snittet.']]],
  tid:['Spilletid', 'Når og hvor mye det spilles: per dag, per ukedag og time (norsk tid) og per måned. Bra for å velge tidspunkt for nyheter og vedlikehold.'],
  frafall:['Frafall', 'Hvem som er i ferd med å slutte, og hva som får folk til å slutte i sinne.',
    [['Churn-indeks', '0–100 per spiller. Høy = lenge siden sist og mindre spilletid enn uka før. Over 70 er rødt.'], ['Rage quit', 'Økter som sluttet under ett minutt etter en grunnstøting eller en dårlig levering.'], ['Død sone', 'Stedene (km i kartets rutenett) der slike økter sluttet.']]],
  bruk:['Spillbruk', 'Hva spillerne faktisk gjør: hvilke apper og knapper som brukes, redskap, båter, grunnstøtinger og turene til mottakene.'],
  merker:['Merker', 'Hvor langt spillerne har kommet i milepælene (merkene i spillet). Et stup mellom to merker viser hvor det stopper opp.'],
  kapplop:['Kappløp', 'Kappløpet langs kysten: påmeldte, i mål og brutt, snittida per klasse og forsøkene som er merket som mistenkelige.'],
  geo:['Geografi', 'Hvor spillerne er (land og tidssone fra nettverket, IP-adressen lagres ikke) og hvilken hjemhavn de har i spillet.'],
  okonomi:['Økonomi i spillet', 'Kronene i spillet, ikke ekte penger: hvor jevnt pengene er fordelt, oppdrag mot fangst, havet og flåten, og kvotemarkedet.',
    [['Gini', '0 betyr at alle har like mye, 1 at én har alt. Rundt 0,3–0,5 er vanlig i spill med handel.'], ['Median / 90-persentil', 'Midtspilleren og spilleren som har mer enn 90 % av de andre.']]],
  penger:['Penger', 'Ekte penger fra butikken (Stripe): inntekt, hvor mange som betaler og hvor ofte de kjøper igjen.',
    [['ARPU', 'Inntekt delt på antall aktive spillere i perioden.'], ['Konvertering', 'Andelen spillere som har betalt minst én gang.'], ['Forlatt kasse', 'Kjøp som ble startet, men aldri betalt.']]],
  teknikk:['Teknikk', 'Feil, krasj og bildetakt per enhet og versjon. Rødt i bildetakt betyr at spillet hakker på den enheten.'],
  tilbake:['Tilbakemeldinger', 'Det spillerne har sendt inn, med agentens forslag. Sett status og svar her; svaret går til spilleren.'],
  agent:['Agent', 'Rapportene fra tilbakemeldingsagenten: hva den fant viktigst, og PR-ene den åpnet.'],
  discord:['Discord', 'Det assistenten har funnet i kanalene på Discord-serveren: feil, ønsker, balanse og ros, sortert etter hvor viktig det er. Ingen navn og ingen meldingstekst lagres.'],
  avgjor:['Til avgjørelse', 'Det som venter på deg: juksemerker ingen har sett på, treffene til reglene som prøves, og forslag om å stenge en konto. Hver sak har det som skjedde, en vurdering etter faste regler og knappene, med den anbefalte fylt.'],
  juks:['Juks', 'Kontoer der serveren mener tallene ikke kan være ekte. Du avgjør om merket står eller fjernes.'],
  korr:['Korrigering', 'Rett noe i én spillers spill, for eksempel et båtkjøp som skal angres. Spillet gjør det selv neste gang det spør; lagringen røres ikke på serveren.'],
  lansering:['Lansering', 'Founders-merket og profilbildene som venter på godkjenning.'],
  pubprat:['Pubpraten', 'Rapportene fra chatten i puben. Skjul en melding, demp den som skrev, eller legg til et ord i filteret.'],
  vhf:['VHF', 'Rapportene fra VHF-talen med lydklippet den som rapporterte, hørte, og tallene fra talereléet. Demp, steng kontoen, eller opphev en automatisk demping.'],
  navn:['Brukernavn', 'Navnene spillerne har valgt. Fjern et navn som ikke hører hjemme i spillet.'],
  lag:['Fiskarlag', 'Lagene spillerne har stiftet, og hvor mange som er med. Gi et lag et nytt navn når navnet ikke hører hjemme i spillet.'],
  logoer:['Logoer', 'Logoene spillerne har lastet opp til båtene sine.'],
  avis:['Kystposten', 'Sakene i avisa i spillet. Fjern en sak som ikke skal stå.'],
  sponsorer:['Sponsorer', 'Sponsorene, plasseringene deres og rapporten over visningene (etter IAB-standarden).'],
  mediekort:['Mediekort', 'Tallene for mulige samarbeidspartnere, klare til utskrift.'],
  kommer:['Kommer', 'Målinger som venter på funksjoner som ikke er i spillet ennå.']
};
const HELP = {
  'Snitt per betalende':'Kronene i perioden delt på de betalende, mot medianen (den midterste betaleren). Er snittet mange ganger medianen, er det noen få som drar opp inntekten.', 'Fra den største':'Andelen av inntekten i perioden som kom fra den ene spilleren som betalte mest.', 'Fra topp 5':'Andelen av inntekten fra de fem som betalte mest.', 'Fra topp 10 %':'Andelen av inntekten fra den tidelen av de betalende som betalte mest (minst én spiller).', 'Spillere':'Alle som har logget inn eller trykket «Ta over» på brevet: en person som har startet spillet, ikke en robot eller en lenkeforhåndsvisning. Telles fra lagringene, med og uten samtykke. Under: kontoene, og gjestene som har startet uten å registrere seg.', 'Åpnet siden':'En rad for hver gang siden ble åpnet med en ny gjeste-ID: roboter, lenkeforhåndsvisninger og folk som gikk før brevet, og flere per person (nettleser, enhet, privat vindu).', 'Kontoer':'Alle registrerte kontoer, med og uten samtykke: det eneste eksakte tallet på personer. Under: alle gjeste-ID-er og kontoer i databasen (en person kan ha flere gjeste-ID-er, én per nettleser eller enhet), og hvor mange av dem som deler statistikk.', 'Aktive nå':'Spillere med en åpen økt de siste to minuttene, blant dem som deler statistikk.',
  'Daglig / ukentlig / månedlig':'Ulike spillere siste døgn, siste 7 og siste 30 dager (DAU / WAU / MAU), bare de som deler statistikk. Daglig delt på månedlig sier hvor vanedannende spillet er; over 20 % er bra.',
  'Spilletid registrert':'All aktiv spilletid siden starten, summert.', 'Økter (avsluttet)':'Økter i perioden. I parentes: de som ble avsluttet ordentlig (resten ble lukket uten beskjed).',
  'Snitt / median økt':'Hvor lenge en økt varer. Median er midtverdien og påvirkes mindre av de få som spiller i timevis.',
  'Kommer tilbake':'Andelen spillere i perioden som spilte på minst to ulike dager.', 'Snitt innloggingsrekke':'Hvor mange dager på rad spillerne i snitt har åpnet spillet.',
  'Installert som app':'Andelen som har lagt spillet på hjemskjermen (PWA). De kommer oftere tilbake.',
  'Gini for kassa':'Hvor skjevt kronene er fordelt: 0 er helt likt, 1 er alt hos én spiller.', 'Gini for flåten':'Det samme for antall båter.',
  'Median kasse':'Midtspillerens kasse i spillet.', '90-persentil kasse':'Kassa til en spiller som har mer enn 90 % av de andre.',
  'Inntekt i perioden':'Ekte kroner betalt i perioden, etter at Stripe har bekreftet.', 'Betalende':'Ulike spillere som har betalt i perioden.',
  'ARPU':'Snittinntekt per aktiv spiller (Average Revenue Per User).', 'Konvertering':'Andelen spillere som har betalt minst én gang.',
  'Gjenkjøp':'Av dem som har betalt: andelen som har betalt mer enn én gang.', 'Tid til første kjøp':'Dager fra første økt til første kjøp, i snitt.',
  'Refusjoner':'Andelen kjøp som ble betalt tilbake.', 'Forlatt kasse':'Kjøp som ble startet i Stripe, men ikke betalt.',
  'Kjøpt trinn innen dag 7':'Andelen nye spillere som kjøpte et bedre utstyrstrinn i spillet den første uka (med spillets kroner).',
  'Leveringer':'Turer som endte med salg på et mottak.', 'Snitt kast loss → levering':'Spilltid fra båten la fra kai til fangsten ble solgt.',
  'Snitt per levering':'Hva en levering i snitt ga i spillets kroner.', 'Tid til første fisk':'Fra spillet ble åpnet til første fisk var over ripa (median).',
  'Første fisk innen 5 min':'Andelen nye som fikk fisk innen fem minutter. Jo høyere, jo bedre første inntrykk.',
  'Har levert fisk':'Nye spillere som har solgt fangst minst én gang.', 'Har levert tre ganger':'Nye spillere som har levert tre ganger. Da er spillet ofte blitt en vane.',
  'Åpnet spillet':'Nye spillere i ukene som er med (bare de som deler bruksstatistikk).', 'Tilbake etter 1 døgn':'Av dem som har hatt minst ett døgn: andelen som spilte igjen dagen etter eller senere.',
  'Tilbake etter 7 dager':'Av dem som har hatt minst en uke: andelen som spilte igjen etter sju dager. Over 15–20 % er bra for et mobilspill.', 'Tilbake etter 30 dager':'Av dem som har hatt en måned: andelen som fortsatt spiller etter 30 dager.',
  'Aktive siste 30 dager':'Ulike spillere som har spilt minst én gang de siste 30 dagene (MAU).', 'Aktive per dag (snitt)':'Ulike spillere siste døgn (DAU).',
  'Økter per dag':'Økter i snitt per dag i perioden.', 'Snitt økt':'Hvor lenge en økt varer i snitt.', 'Spilletimer per dag':'Aktive timer i snitt per dag i perioden.', 'Turer i perioden':'Leveringer på et mottak i perioden.',
  'Begynte på Første tur':'Nye spillere som startet opplæringsturen de siste åtte ukene.', 'Fullførte':'De som kom gjennom hele Første tur.', 'Median tid, hele turen':'Midtverdien for hvor lang tid Første tur tok, i ekte tid.',
  'Fra «Start her» til naustet':'Ekte tid fra knappen «Start her» til spilleren står i naustet. Kort er bra.',
  'Startet spillet':'Spillere med statistikk som har tatt over båten.', 'Kapittel 1':'Spillere som har fullført første kapittel av merkene.', 'Kapittel 2':'Spillere som har fullført andre kapittel.', 'Kapittel 3':'Spillere som har fullført tredje kapittel.',
  'Påmeldt':'Spillere som meldte seg på kappløpet (bare de som deler statistikk).', 'Kastet loss':'Forsøk som faktisk startet fra Lindesnes.', 'I mål':'Forsøk som krysset mållinja ved Nordkapp.',
  'Brutt':'Forsøk som ble avbrutt: slep, båten solgt eller byttet, nytt forsøk eller avbrutt av spilleren.', 'Underveis':'Forsøk som er i gang nå.',
  'Med trim i en etappe':'Andelen forsøk der båten hadde fartstrim (fra butikken) i minst én etappe.', 'Hoppet til startstreken':'Andelen som brukte et hopp til Lindesnes de seks timene før avgang. Lov, men sier hvor mange som ikke seiler dit selv.',
  'Med merke':'Forsøk som serverens sjekk mener ikke kan være ekte. De står ikke på tavla; se Juks.',
  'Kontoer med merke':'Kontoer der serveren har funnet tall som ikke kan være ekte.', 'Ute av topplistene':'Om kontoer med merke holdes ute av topplistene (bryteren under).',
  'Tilbakemeldinger':'Alle tilbakemeldinger spillerne har sendt.', 'Snittkarakter siste 30 dager':'Snittet av stjernene spillerne ga (1–5) de siste 30 dagene.',
  'Bilder':'Plassen bildene i tilbakemeldingene tar.', 'Video i lagringen':'Plassen videoene tar i Supabase-lagringen, mot grensa på gratisplanen.',
  'Åpne funn':'Funn fra Discord som ikke er satt til Fikset eller Ikke nå.', 'Stopper spillet':'Åpne funn med alvor 4 (feil som stopper spillet) eller 5 (tapt lagring, kjøp eller krasj).', 'Sist lest':'Når assistenten sist leste en kanal på Discord, og hvilke kanaler den har lest.',
  'Siste kjøring':'Når tilbakemeldingsagenten sist gikk gjennom nye tilbakemeldinger.', 'Kjøringer med noe nytt':'Hvor mange av agentens siste 30 kjøringer som fant noe nytt.', 'PR-er åpnet':'Rettinger agenten har foreslått som pull requests.',
  'Founders':'Hvor mange av de 100 founders-plassene som er tatt.', 'Bilder som venter':'Profilbilder som ikke vises for andre før du godkjenner dem.',
  'Brukernavn':'Navn i bruk nå. Under: hvor mange du har tatt bort.', 'Opplastede logoer':'Båtlogoer i bruk nå. Under: hvor mange du har tatt bort.', 'Saker':'Saker i Kystposten nå, og under dem per slag.',
  'Aktive sponsorer':'Sponsorer med avtale som vises i spillet nå.', 'Aktive plasseringer':'Steder i spillet der en sponsor vises nå.',
  'Gjengitte visninger':'Gangene en sponsorplakat ble tegnet nær nok til å kunne ses.', 'Synlige visninger':'Visninger der minst halve plakaten var synlig i minst ett sekund.',
  'Sekunder sett':'Summen av sekundene plakatene var synlige.', 'Snitt synlig tid':'Sekunder en plakat var synlig, i snitt per synlig visning.', 'Klikk ut':'Trykk fra spillet videre til sponsoren.',
  'Synlig andel':'Andelen visninger der minst halve plakaten var synlig i minst ett sekund (IAB).', 'Målt andel':'Andelen visninger der synligheten kunne måles.'
};
const kpi = (label, v, sub) => { const h = HELP[label];
  return '<div class="card kpi"' + (h ? ' data-help tabindex="0" role="button" aria-expanded="false"' : '') + '><b>' + v + '</b><span>' + label + (sub ? '<br>' + sub : '') + '</span>' + (h ? '<i class="q" aria-hidden="true">?</i><div class="help">' + esc(h) + '</div>' : '') + '</div>'; };
function introHtml(t){ const x = INTRO[t]; if (!x) return '';
  return '<div class="intro"><p>' + esc(x[1]) + '</p>' + (x[2] ? '<details><summary>Hva ordene betyr</summary><dl class="ord">' + x[2].map(([a, b]) => '<dt>' + esc(a) + '</dt><dd>' + esc(b) + '</dd>').join('') + '</dl></details>' : '') + '</div>'; }
function navHtml(){ const nm = Object.fromEntries(TABS);
  return '<nav aria-label="Faner">' + GROUPS.map(([g, ts], gi) => (gi ? '<span class="sep"></span>' : '') + '<span class="ng">' + g + '</span>' + ts.filter(t => nm[t]).map(k => '<button data-t="' + k + '"' + (k === TAB ? ' class="on" aria-current="page"' : '') + '>' + nm[k] + '</button>').join('')).join('') + '</nav>'; }
function theme(){ let t = null; try { t = localStorage.getItem('dsbAdminTheme'); } catch (e){} if (t) document.documentElement.dataset.theme = t; }
function themeFlip(){ const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : !matchMedia('(prefers-color-scheme: light)').matches;
  const t = dark ? 'light' : 'dark'; document.documentElement.dataset.theme = t; try { localStorage.setItem('dsbAdminTheme', t); } catch (e){} }
theme();
function helpWire(){ document.querySelectorAll('[data-help]').forEach(k => { const f = () => { k.classList.toggle('open'); k.setAttribute('aria-expanded', k.classList.contains('open')); };
  k.onclick = e => { if (!e.target.closest('button, a')) f(); }; k.onkeydown = e => { if (e.target === k && (e.key === 'Enter' || e.key === ' ')){ e.preventDefault(); f(); } }; }); }

