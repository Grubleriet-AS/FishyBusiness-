// shop-checkout verify (tilbakemelding #185, 18.11.2026): what a Checkout session read from Stripe lets the server do
// (supabase/functions/_shared/kjop.mjs sessionVerdict). Booked only when paid and nothing taken back; never a session refunded in part or in
// whole, or disputed, so a purchase refunded while the webhook was missing never gives the ware after the money is back; not when the
// charge cannot be read; and a payment that confirms later (unpaid at the end of Checkout) is left to the webhook.
import { sessionVerdict, checkoutEmail, createSession, withdrawalParams, consentOf, keepConsent, CONSENT_V, gameConsent, CONSENT_GAME } from '../../supabase/functions/_shared/kjop.mjs';

export default async function (t){
  const pi = ch => ({id:'pi_1', latest_charge:ch});
  const ok = {refunded:false, amount_refunded:0, disputed:false};
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:pi(ok)}), 'book', 'betalt og ingenting tatt tilbake: bokføres');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:pi(Object.assign({}, ok, {refunded:true, amount_refunded:1900}))}), 'refunded', 'refundert i sin helhet: aldri bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:pi(Object.assign({}, ok, {amount_refunded:500}))}), 'refunded', 'refundert delvis: aldri bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:pi(Object.assign({}, ok, {disputed:true}))}), 'refunded', 'bestridt: aldri bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:'pi_1'}), 'open', 'betalingen ikke utvidet (ingen belastning å lese): ikke bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:pi('ch_1')}), 'open', 'belastningen ikke utvidet: ikke bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'paid', payment_intent:null}), 'open', 'betalt uten betaling å lese: ikke bokført');
  t.eq(sessionVerdict({status:'complete', payment_status:'unpaid', payment_intent:pi(ok)}), 'open', 'betaling som bekreftes senere: webhooken bokfører');
  t.eq(sessionVerdict({status:'open', payment_status:'unpaid'}), 'open', 'ikke betalt ennå');
  t.eq(sessionVerdict({status:'expired', payment_status:'unpaid'}), 'expired', 'utløpt');
  t.eq(sessionVerdict({status:'complete', payment_status:'no_payment_required', payment_intent:null}), 'book', 'gratis (ingen betaling trengs): bokføres');
  t.eq(sessionVerdict(null), 'open', 'ingen økt: ikke bokført');
  // the e-mail the Checkout page is opened with (07.12.2026): the account's own address, so a first payment has one field less; anything
  // that is not a plain address gives none, and the page asks for it as before. Never a reason for a purchase to fail
  t.eq(checkoutEmail('kari@example.no'), 'kari@example.no', 'en vanlig adresse fylles inn');
  t.eq(checkoutEmail('  Kari.Nordmann+spill@Example.NO '), 'Kari.Nordmann+spill@Example.NO', 'mellomrom rundt tas bort, resten som skrevet');
  t.eq(checkoutEmail(''), null, 'tom: ingen');
  t.eq(checkoutEmail(null), null, 'mangler: ingen');
  t.eq(checkoutEmail(undefined), null, 'ikke sendt (et spill fra før): ingen');
  t.eq(checkoutEmail(42), null, 'ikke tekst: ingen');
  t.eq(checkoutEmail({a:1}), null, 'et objekt: ingen');
  t.eq(checkoutEmail('kari'), null, 'uten @: ingen');
  t.eq(checkoutEmail('kari@example'), null, 'uten toppdomene: ingen');
  t.eq(checkoutEmail('kari@@example.no'), null, 'to @: ingen');
  t.eq(checkoutEmail('ka ri@example.no'), null, 'mellomrom inni: ingen');
  t.eq(checkoutEmail('kari@example.no\nBcc: x@y.no'), null, 'linjeskift: ingen');
  t.eq(checkoutEmail('<kari@example.no>'), null, 'vinkler: ingen');
  t.eq(checkoutEmail('a'.repeat(250) + '@example.no'), null, 'for lang: ingen');
  t.eq(checkoutEmail('abc123@privaterelay.appleid.com'), null, 'Apples skjulte adresse: ingen (spilleren kjenner den ikke igjen, og siden låser feltet)');
  t.eq(checkoutEmail('abc123@PrivateRelay.AppleID.com'), null, 'Apples skjulte adresse, store bokstaver: ingen');
  // the page made with the e-mail, and once more without it when Stripe will not take the address (createSession): an address must never
  // cost a purchase, and nothing else is tried twice (Stripe down or busy is answered as before, with one call)
  const bad = () => Object.assign(new Error('Invalid email address'), {type:'StripeInvalidRequestError'});
  const run = async (params, fail) => { const calls = [], said = []; let r = null, err = null;
    try { r = await createSession(async p => { calls.push(Object.assign({}, p)); const e = fail(p, calls.length); if (e) throw e; return {id:'cs_test_1', n:calls.length}; }, params, m => said.push(m)); } catch (e){ err = e; }
    return {r, err, calls, said}; };
  const P = {mode:'payment', customer_email:'kari@example.no'};
  let x = await run(P, () => null);
  t.eq([x.calls.length, x.calls[0].customer_email, x.r && x.r.id, x.err], [1, 'kari@example.no', 'cs_test_1', null], 'Stripe tar adressen: ett kall, med adressen');
  x = await run(P, p => p.customer_email ? bad() : null);
  t.eq([x.calls.length, x.calls[1] && 'customer_email' in x.calls[1], x.calls[1] && x.calls[1].mode, x.r && x.r.id, x.err, x.said.length], [2, false, 'payment', 'cs_test_1', null, 1], 'Stripe avviser adressen: siden lages en gang til uten den, resten likt, og avslaget er logget');
  t.eq(P.customer_email, 'kari@example.no', 'parameterne som ble sendt inn, er ikke endret');
  x = await run(P, () => Object.assign(new Error('down'), {type:'StripeAPIError'}));
  t.eq([x.calls.length, x.err && x.err.message, x.r], [1, 'down', null], 'Stripe nede: ett kall, feilen videre som før');
  x = await run(P, () => Object.assign(new Error('busy'), {type:'StripeRateLimitError'}));
  t.eq([x.calls.length, x.err && x.err.message], [1, 'busy'], 'Stripe opptatt: ikke prøvd to ganger');
  x = await run({mode:'payment'}, () => bad());
  t.eq([x.calls.length, !!x.err], [1, true], 'uten adresse: en avvist forespørsel prøves ikke på nytt');
  x = await run(P, (p, n) => n === 1 ? bad() : Object.assign(new Error('still bad'), {type:'StripeInvalidRequestError'}));
  t.eq([x.calls.length, x.err && x.err.message], [2, 'still bad'], 'avvist også uten adressen: den siste feilen videre, ikke et tredje kall');
  // angrerettloven § 22 n (10.12.2026): the right of withdrawal is lost only when the player has expressly asked for delivery at once AND
  // acknowledged that the right is then lost, and the confirmation says so (§ 18); else there is no duty to pay (§ 26 second paragraph c).
  // The Checkout page gets a box that is not ticked (consent_collection) with both in its words, the button says the order binds (§ 16),
  // and the receipt carries the confirmation (payment_intent_data.description)
  const base = {mode:'payment', payment_intent_data:{metadata:{product:'hopp'}}, custom_text:{submit:{message:'x'}}};
  for (const en of [false, true]){
    const w = withdrawalParams(base, en), lang = en ? 'en' : 'no';
    t.eq(w.consent_collection, {terms_of_service:'required'}, lang + ': avkrysningen kreves, og kjøpet kan ikke fullføres uten den');
    const acc = w.custom_text && w.custom_text.terms_of_service_acceptance && w.custom_text.terms_of_service_acceptance.message || '';
    t.ok(en ? /at once/.test(acc) && /lose|lost/.test(acc) : /med én gang/.test(acc) && /angreretten/.test(acc) && /går tapt/.test(acc), lang + ': avkrysningen har både samtykket og erkjennelsen: ' + acc);
    t.ok(en ? /terms\.html#s7/.test(acc) : /vilkar\.html#s7/.test(acc), lang + ': avkrysningen lenker til vilkårene på språket (steg 235: terms.html på engelsk)');
    t.ok(acc.length > 0 && acc.length <= 1200, lang + ': teksten er innenfor Stripes grense (' + acc.length + ' tegn)');
    t.eq(w.submit_type, 'pay', lang + ': knappen er en betalingsknapp (§ 16)');
    const sub = w.custom_text.submit && w.custom_text.submit.message || '';
    t.ok(en ? /pay/i.test(sub) : /betale/.test(sub), lang + ': teksten ved knappen sier at bestillingen forplikter til å betale: ' + sub);
    const d = w.payment_intent_data && w.payment_intent_data.description || '';
    t.ok(en ? /at once/.test(d) && /withdraw/.test(d) : /med én gang/.test(d) && /angreretten/.test(d) && /22 n/.test(d), lang + ': kvitteringen nevner samtykket (§ 18): ' + d);
    t.eq(w.payment_intent_data.metadata, {product:'hopp'}, lang + ': det som alt sto i payment_intent_data, er med');
    t.eq(w.mode, 'payment', lang + ': resten av parameterne er med');
  }
  t.eq(base.custom_text, {submit:{message:'x'}}, 'parameterne som ble sendt inn, er ikke endret');
  t.eq(consentOf({consent:{terms_of_service:'accepted'}}, '2026-12-10T10:00:00.000Z'), {tos:'accepted', v:CONSENT_V, at:'2026-12-10T10:00:00.000Z'}, 'samtykket fra Stripe lagres med versjon og tid');
  t.eq(consentOf({consent:null}), null, 'uten samtykke: ingenting');
  t.eq(consentOf({}), null, 'en økt fra før (ingen consent): ingenting');
  t.eq(consentOf(null), null, 'ingen økt: ingenting');
  // a Stripe account without a terms URL refuses the box: the purchase is made all the same, without the box and without the receipt line
  // that would say the player consented, and the refusal is said (it goes to the error list): a purchase never fails on it
  const noTos = () => Object.assign(new Error('You cannot collect consent to your terms of service unless a URL is set in the Stripe Dashboard.'), {type:'StripeInvalidRequestError'});
  const W = withdrawalParams({mode:'payment', customer_email:'kari@example.no', payment_intent_data:{metadata:{product:'hopp'}}, custom_text:{submit:{message:'x'}}}, false);
  x = await run(W, p => p.consent_collection ? noTos() : null);
  t.eq([x.calls.length, 'consent_collection' in x.calls[1], 'terms_of_service_acceptance' in x.calls[1].custom_text, 'description' in x.calls[1].payment_intent_data, x.calls[1].payment_intent_data.metadata, x.calls[1].customer_email, x.r && x.r.id, x.said.length],
    [2, false, false, false, {product:'hopp'}, 'kari@example.no', 'cs_test_1', 1], 'Stripe nekter avkrysningen: siden lages uten den og uten kvitteringslinja om samtykket, adressen beholdes, avslaget sies');
  x = await run(W, p => p.consent_collection ? noTos() : p.customer_email ? bad() : null);
  t.eq([x.calls.length, 'consent_collection' in x.calls[2], 'customer_email' in x.calls[2], x.r && x.r.id], [3, false, false, 'cs_test_1'], 'nektet avkrysning og så nektet adresse: tre kall, kjøpet går');
  x = await run(W, () => null);
  t.eq([x.calls.length, x.calls[0].consent_collection], [1, {terms_of_service:'required'}], 'Stripe tar avkrysningen: ett kall, med den');
  // the consent kept on the purchase once, the rest of data as it was (keepConsent: the webhook and verify)
  const fakeDb = rows => { const log = []; return {log, from: () => {
    const q = {sel: false, upd: null, id: null,
      select(){ q.sel = true; return q; }, update(v){ q.upd = v; return q; },
      eq(_k, id){ q.id = id; if (q.upd){ log.push(['update', id, q.upd]); if (rows[id]) rows[id] = Object.assign({}, rows[id], q.upd); return Promise.resolve({error: null}); } return q; },
      maybeSingle(){ return Promise.resolve({data: rows[q.id] || null, error: null}); } }; return q; }}; };
  const S1 = {id:'cs_1', consent:{terms_of_service:'accepted'}};
  let rows = {cs_1:{data:{boat:'b1', min:30}}}, db = fakeDb(rows);
  t.eq(await keepConsent(db, S1, '2026-12-10T10:00:00.000Z'), true, 'samtykket skrives på kjøpet');
  t.eq(rows.cs_1.data, {boat:'b1', min:30, consent:{tos:'accepted', v:CONSENT_V, at:'2026-12-10T10:00:00.000Z'}}, 'resten av data er som før, samtykket lagt til');
  t.eq(await keepConsent(db, S1, '2026-12-10T11:00:00.000Z'), false, 'andre gang (webhooken og verify begge): ikke skrevet på nytt');
  t.eq(rows.cs_1.data.consent.at, '2026-12-10T10:00:00.000Z', 'første tid står');
  t.eq(await keepConsent(fakeDb({}), S1, 'x'), false, 'kjøpet finnes ikke her: ingenting');
  t.eq(await keepConsent(fakeDb({cs_1:{data:{}}}), {id:'cs_1'}, 'x'), false, 'økt uten samtykke: ingenting');
  const said = []; t.eq(await keepConsent({from(){ throw new Error('db nede'); }}, S1, 'x', m => said.push(m)), false, 'databasen nede: ingen feil kastes, bokføringen går');
  t.eq(said, ['db nede'], 'feilen er sagt');
  // Stripe names the parameter it refuses (e.param): known by that, whatever its words
  const noTosParam = () => Object.assign(new Error('Invalid request'), {type:'StripeInvalidRequestError', param:'consent_collection[terms_of_service]'});
  x = await run(W, p => p.consent_collection ? noTosParam() : null);
  t.eq([x.calls.length, 'consent_collection' in x.calls[1], x.r && x.r.id], [2, false, 'cs_test_1'], 'avslaget kjent på parameteren: siden lages uten avkrysningen');
  // the receipt address goes with the e-mail when Stripe will not take the address
  const WR = Object.assign({}, W, {payment_intent_data: Object.assign({}, W.payment_intent_data, {receipt_email:'kari@example.no'})});
  x = await run(WR, p => p.customer_email ? bad() : null);
  t.eq([x.calls.length, 'customer_email' in x.calls[1], 'receipt_email' in x.calls[1].payment_intent_data, x.calls[1].consent_collection, x.calls[1].payment_intent_data.description ? 'ja' : 'nei'],
    [2, false, false, {terms_of_service:'required'}, 'ja'], 'adressen avvist: kvitteringsadressen går også, avkrysningen og kvitteringslinja står');
  // the consent given at the game's buy button (10.12.2026, Jonas: as little friction as can be): the line under the button has the
  // request and the acknowledgement, the tap is the consent, and the page is made without the box; a game from before sends none and
  // gets the box. Only the version the game's line has counts
  t.eq(CONSENT_GAME, 'knapp-2026-12-10', 'versjonen av linja i spillet');
  t.eq(gameConsent('knapp-2026-12-10', '2026-12-10T10:00:00.000Z'), {tos:'knapp', v:'knapp-2026-12-10', at:'2026-12-10T10:00:00.000Z'}, 'samtykket fra knappen');
  t.eq(gameConsent(undefined), null, 'et spill fra før sender ikke noe: ingen');
  t.eq(gameConsent(true), null, 'ikke versjonen: ingen');
  t.eq(gameConsent('knapp-2026-01-01'), null, 'en annen versjon: ingen');
  for (const en of [false, true]){
    const w = withdrawalParams(base, en, false), lang = en ? 'en' : 'no';
    t.eq(['consent_collection' in w, 'terms_of_service_acceptance' in w.custom_text, w.submit_type, !!w.payment_intent_data.description, !!w.custom_text.submit.message],
      [false, false, 'pay', true, true], lang + ': samtykket gitt i spillet: siden uten avkrysning, men med betalingsknappen, teksten ved den og kvitteringslinja');
  }
}
