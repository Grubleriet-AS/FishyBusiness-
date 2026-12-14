// shop-checkout verify (tilbakemelding #185, 18.11.2026): what a Checkout session read from Stripe lets the server do
// (supabase/functions/_shared/kjop.mjs sessionVerdict). Booked only when paid and nothing taken back; never a session refunded in part or in
// whole, or disputed, so a purchase refunded while the webhook was missing never gives the ware after the money is back; not when the
// charge cannot be read; and a payment that confirms later (unpaid at the end of Checkout) is left to the webhook.
import { sessionVerdict, checkoutEmail, createSession, checkoutSite, checkoutSeller, sellerHolds } from '../../supabase/functions/_shared/kjop.mjs';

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

  // the site the checkout came from, and who sells (14.12.2026, Jonas: «lag PR-en med Stripe som selger på thecoldbluegame.com»): a
  // purchase from the international site is sold by Stripe as merchant of record (Managed Payments), one from the Norwegian site by
  // Industrispill AS with Stripe Tax as before. Nothing else is ever taken as the international site, and the company never sells there
  const site = raw => { const r = checkoutSite(raw); return [r.back, r.intl]; };
  t.eq(site('https://detstorebla.no/'), ['https://detstorebla.no/', false], 'detstorebla.no: tilbake dit, AS-et selger');
  t.eq(site('https://www.detstorebla.no/spill?x=1#a'), ['https://www.detstorebla.no/spill', false], 'www.detstorebla.no: stien beholdes, ikke spørringen');
  t.eq(site('https://average01101010.github.io/FishyBusiness-/'), ['https://average01101010.github.io/FishyBusiness-/', false], 'den gamle PWA-adressen: som før');
  t.eq(site('https://thecoldbluegame.com/'), ['https://thecoldbluegame.com/', true], 'thecoldbluegame.com: tilbake dit, Stripe selger');
  t.eq(site('https://www.thecoldbluegame.com/play'), ['https://www.thecoldbluegame.com/play', true], 'www.thecoldbluegame.com: tilbake dit, Stripe selger');
  t.eq(site('http://thecoldbluegame.com/'), ['https://detstorebla.no/', false], 'uten https: ikke spillets side, hovedsiden');
  t.eq(site('https://thecoldbluegame.com.evil.example/'), ['https://detstorebla.no/', false], 'et domene som bare begynner likt: hovedsiden');
  t.eq(site('https://evil.example/?https://thecoldbluegame.com/'), ['https://detstorebla.no/', false], 'adressen bare i spørringen: hovedsiden');
  t.eq(site('https://thecoldbluegame.com:8443/'), ['https://detstorebla.no/', false], 'en annen port: hovedsiden');
  t.eq(site(''), ['https://detstorebla.no/', false], 'ingen side sendt (et spill fra før): hovedsiden, som før');
  t.eq(site(null), ['https://detstorebla.no/', false], 'mangler: hovedsiden');
  t.eq(site('ikke en adresse'), ['https://detstorebla.no/', false], 'ikke en adresse: hovedsiden');
  t.eq(site({}), ['https://detstorebla.no/', false], 'et objekt: hovedsiden');
  // the Origin header the browser sets itself decides too (the independent check 14.12.2026): a changed client on the international site
  // that sends back=detstorebla.no must not make the company the seller abroad
  const site2 = (raw, o) => { const r = checkoutSite(raw, o); return [r.back, r.intl]; };
  t.eq(site2('https://detstorebla.no/', 'https://thecoldbluegame.com'), ['https://thecoldbluegame.com/', true], 'fra .com med norsk tilbakeadresse: Stripe selger, tilbake til .com');
  t.eq(site2('https://www.thecoldbluegame.com/play', 'https://www.thecoldbluegame.com'), ['https://www.thecoldbluegame.com/play', true], 'fra www.com med egen adresse: som før');
  t.eq(site2('https://thecoldbluegame.com/', 'https://detstorebla.no'), ['https://thecoldbluegame.com/', true], 'internasjonal tilbakeadresse fra den norske siden: Stripe selger likevel');
  t.eq(site2('https://detstorebla.no/', 'https://detstorebla.no'), ['https://detstorebla.no/', false], 'den norske siden: som før');
  t.eq(site2('https://detstorebla.no/', 'https://evil.example'), ['https://detstorebla.no/', false], 'en fremmed Origin: teller ikke');
  t.eq(site2('https://detstorebla.no/', null), ['https://detstorebla.no/', false], 'ingen Origin (ikke en nettleser): bare tilbakeadressen');
  t.eq(site2('', 'https://thecoldbluegame.com'), ['https://thecoldbluegame.com/', true], 'ingen tilbakeadresse fra .com: Stripe selger');
  t.eq(checkoutSeller(true, {tax:true, managed:false}), 'stripe', 'den internasjonale siden: Stripe selger, også med Stripe Tax på');
  t.eq(checkoutSeller(true, {tax:false, managed:false}), 'stripe', 'den internasjonale siden uten Stripe Tax: Stripe selger likevel, aldri AS-et');
  t.eq(checkoutSeller(false, {tax:true, managed:false}), 'tax', 'den norske siden: AS-et selger med Stripe Tax, som før');
  t.eq(checkoutSeller(false, {tax:false, managed:false}), 'none', 'den norske siden uten Stripe Tax: som før');
  t.eq(checkoutSeller(false, {tax:true, managed:true}), 'stripe', 'STRIPE_MANAGED for alt: Stripe selger også på den norske, som før');
  // the page Stripe made is checked before the player is sent to it: a page from the international site that Stripe does not sell is
  // never shown (the company would be the seller abroad), and nor is one from the Norwegian site that Stripe would sell without our
  // terms on the button. Stripe's docs (docs.stripe.com/payments/managed-payments/update-checkout, read 14.12.2026) do not say whether
  // turning Managed Payments on in the Dashboard makes it the default for every page
  t.eq(sellerHolds('stripe', {managed_payments:{enabled:true}}), true, 'Stripe skulle selge, og gjør det: siden vises');
  t.eq(sellerHolds('stripe', {managed_payments:{enabled:false}}), false, 'Stripe skulle selge, men gjør det ikke: siden stenges');
  t.eq(sellerHolds('stripe', {managed_payments:null}), false, 'Stripe skulle selge, ingen opplysning: siden stenges');
  t.eq(sellerHolds('stripe', {}), false, 'Stripe skulle selge, feltet mangler: siden stenges');
  t.eq(sellerHolds('tax', {managed_payments:null}), true, 'AS-et selger, som det skulle: siden vises');
  t.eq(sellerHolds('tax', {}), true, 'AS-et selger, feltet mangler (et svar fra før): siden vises');
  t.eq(sellerHolds('none', {managed_payments:{enabled:false}}), true, 'AS-et selger uten Stripe Tax: siden vises');
  t.eq(sellerHolds('tax', {managed_payments:{enabled:true}}), false, 'AS-et skulle selge, men Stripe gjør det: siden stenges');
  t.eq(sellerHolds('stripe', null), false, 'ingen side: stenges');
}
