// shop-checkout verify (tilbakemelding #185, 18.11.2026): what a Checkout session read from Stripe lets the server do
// (supabase/functions/_shared/kjop.mjs sessionVerdict). Booked only when paid and nothing taken back; never a session refunded in part or in
// whole, or disputed, so a purchase refunded while the webhook was missing never gives the ware after the money is back; not when the
// charge cannot be read; and a payment that confirms later (unpaid at the end of Checkout) is left to the webhook.
import { sessionVerdict, checkoutEmail, createSession } from '../../supabase/functions/_shared/kjop.mjs';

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
}
