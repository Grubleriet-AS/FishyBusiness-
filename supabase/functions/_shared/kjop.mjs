// What shop-checkout's verify does with a Checkout session read from Stripe (tilbakemelding #185, 18.11.2026), as a pure function so it
// can be tested without Stripe (tests/unit/kjop.test.mjs). Plain JavaScript (an .mjs), so Deno imports it from the function and the
// unit tests import it in Node 20 on CI, which cannot load TypeScript (the .ts it was first written as stopped «Appen på Hetzner").
// The session is read with payment_intent.latest_charge expanded.
//   'book'      paid, and nothing of it taken back: shop_paid may book it
//   'open'      not paid yet (or paid by a way that confirms later: the webhook's async_payment_succeeded books it), or the charge could
//               not be read, so whether it was refunded is not known: nothing is booked, the webhook stays the way
//   'expired'   the session ran out unpaid
//   'refunded'  paid, but refunded in part or in whole, or disputed: never booked here, so a purchase refunded while the webhook was
//               missing does not give the ware after the money is back
/** @param {{status?: string|null, payment_status?: string|null, payment_intent?: unknown}|null} s
 *  @returns {'book'|'open'|'expired'|'refunded'} */
export function sessionVerdict(s){
  if (!s || typeof s !== 'object') return 'open';
  if (s.status === 'expired') return 'expired';
  if (s.payment_status === 'no_payment_required') return 'book';
  if (s.payment_status !== 'paid') return 'open';
  const pi = s.payment_intent && typeof s.payment_intent === 'object' ? s.payment_intent : null;
  const ch = pi && pi.latest_charge && typeof pi.latest_charge === 'object' ? pi.latest_charge : null;
  if (!ch) return 'open';
  if (ch.refunded || (Number(ch.amount_refunded) || 0) > 0 || ch.disputed) return 'refunded';
  return 'book';
}

// The e-mail address the Checkout page is opened with (07.12.2026): the account's own, sent by the game, so a first payment has one field
// less to fill in and Link knows a player with a card saved at Stripe (a first payment was finished by one in three, a later one by nine in
// ten: docs/planer/abonnement.md «Salget»). Stripe locks the field when it is given, so only a plain address is passed on: anything else
// (not text, no @, spaces, a line break, too long) gives null and the page asks for the address as before. Apple's hidden address
// (privaterelay.appleid.com) is left out too: the player does not know it as theirs, and could not change it on the page.
/** @param {unknown} raw  @returns {string|null} */
export function checkoutEmail(raw){
  if (typeof raw !== 'string') return null;
  const s = raw.trim();
  if (!s || s.length > 254) return null;
  if (!/^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$/.test(s)) return null;
  if (/@privaterelay\.appleid\.com$/i.test(s)) return null;
  return s;
}

// The right of withdrawal on the Checkout page (10.12.2026; angrerettloven, https://lovdata.no/dokument/NL/lov/2014-06-20-27). For
// digital content delivered at once it is lost only when (§ 22 n) the player has «uttrykkelig forhåndssamtykket» to delivery at once,
// has «erkjent at angreretten dermed går tapt», and the seller has given the confirmation of § 18, which shall say that such consent was
// given; without that the player has no duty to pay for what was delivered (§ 26 second paragraph c), and the seller carries the burden
// of proof (§ 7). Before, the page said only that paying asks for it (the seller's words, not the player's). Now: a box that is not
// ticked, with both in the player's words (Stripe's consent_collection, which will not let the page be paid without it, wallets
// included), the button a pay button with the words that the order binds (§ 16), and the confirmation on the receipt Stripe e-mails
// (payment_intent_data.description). CONSENT_V names these words; the consent is kept on the purchase with it (consentOf, the webhook).
export const CONSENT_V = '2026-12-10';
// (in English the English terms, steg 235)
const TERMS = 'https://detstorebla.no/vilkar.html#s7', TERMS_EN = 'https://thecoldbluegame.com/terms.html#s7';
// The consent is given at the game's buy button (Jonas 10.12.2026, as little friction as can be: «Det må jo være nok at denne teksten
// står under kjøpsknappen?»): the line under every buy button (ui/10i-shop.js shopFine) has the request for delivery at once and the
// acknowledgement that the right of withdrawal is then lost, the tap on the button is the player's act, and the game sends CONSENT_GAME
// with the purchase. Then the page is made without the box (box false). A game from before sends none, and its page has the box.
/** @param {any} params  @param {boolean} en  @param {boolean} [box] the box on the page (true unless the consent came from the game)
 *  @returns {any} a copy of the Checkout params with the box, the button and the receipt line */
export function withdrawalParams(params, en, box = true){
  const p = Object.assign({}, params);
  if (box) p.consent_collection = {terms_of_service: 'required'};
  p.submit_type = 'pay';
  p.custom_text = Object.assign({}, params.custom_text || {}, {
    submit: {message: en ? 'The order binds you to pay. It is delivered in the game at once.'
                         : 'Bestillingen forplikter deg til å betale. Det leveres i spillet med én gang.'},
  });
  if (box) p.custom_text.terms_of_service_acceptance = {message: en
      ? 'I ask for the purchase to be delivered in the game at once, and I acknowledge that I thereby lose the right of withdrawal ([terms](' + TERMS_EN + ')).'
      : 'Jeg ber om at kjøpet leveres i spillet med én gang, og erkjenner at angreretten dermed går tapt ([vilkårene](' + TERMS + ')).'};
  p.payment_intent_data = Object.assign({}, params.payment_intent_data || {}, {description: en
    ? 'Delivered in the game at once. With the purchase you asked for that and acknowledged that the right of withdrawal is then lost (Norwegian Cancellation Act § 22 n).'
    : 'Levert i spillet med én gang. Ved kjøpet ba du om det og erkjente at angreretten da går tapt (angrerettloven § 22 n).'});
  return p;
}

// The version of the line under the game's buy buttons; the game sends it with a purchase made by a tap there. Only this one counts:
// another (an older line, or anything else) gives null, and the page then has the box
export const CONSENT_GAME = 'knapp-2026-12-10';
/** @param {unknown} raw  @param {string} [at]  @returns {{tos: string, v: string, at: string}|null} */
export function gameConsent(raw, at){
  if (raw !== CONSENT_GAME) return null;
  return {tos: 'knapp', v: CONSENT_GAME, at: at || new Date().toISOString()};
}

// The consent as Stripe gives it on the paid session, to be kept on the purchase (proof, § 7): null when there is none (a session made
// before 10.12.2026, or made without the box because Stripe would not take it: createSession)
/** @param {any} s  @param {string} [at]  @returns {{tos: string, v: string, at: string}|null} */
export function consentOf(s, at){
  if (!s || typeof s !== 'object' || !s.consent || s.consent.terms_of_service !== 'accepted') return null;
  return {tos: 'accepted', v: CONSENT_V, at: at || new Date().toISOString()};
}

// The consent kept on the purchase once (purchases.data.consent), by the webhook and by shop-checkout's verify, whichever books the purchase:
// read the row, and when it has no consent yet, write it with the rest of data as it was. `db` is a Supabase client with the service
// role; `say` gets an error's words. Nothing here ever throws: the booking goes on whatever happens to the proof. Returns whether it wrote.
/** @param {any} db  @param {any} s  @param {string} at  @param {(m: string) => void} [say]  @returns {Promise<boolean>} */
export async function keepConsent(db, s, at, say){
  const c = consentOf(s, at); if (!c) return false;
  try {
    const {data: row, error: e0} = await db.from('purchases').select('data').eq('id', s.id).maybeSingle();
    if (e0){ if (say) say(String(e0.message || e0)); return false; }
    if (!row || (row.data && row.data.consent)) return false;
    const {error} = await db.from('purchases').update({data: Object.assign({}, row.data || {}, {consent: c})}).eq('id', s.id);
    if (error){ if (say) say(String(error.message || error)); return false; }
    return true;
  } catch (e){ if (say) say(String(e && e.message || e)); return false; }
}

// The Checkout session made with the e-mail and the box, and once more without what Stripe will not take: an address (and the receipt
// address with it), or the box when the account has no terms URL set at Stripe (known by the parameter Stripe names, or its words) (then the receipt line that says the player consented goes too, for it would not be true, and
// `say` is told, so it reaches the error list). A purchase must never fail on either. Only a request Stripe calls invalid is tried again:
// Stripe down or busy is answered as before, with one call (two would double the wait behind «Åpner betalingen …»). `create` is
// stripe.checkout.sessions.create; `say` gets each refusal's words. The params given are not changed.
/** @template T  @param {(p: any) => Promise<T>} create  @param {any} params  @param {(m: string) => void} [say]  @returns {Promise<T>} */
export async function createSession(create, params, say){
  let p = params;
  for (;;){
    try { return await create(p); }
    catch (e){
      if (!e || e.type !== 'StripeInvalidRequestError') throw e;
      const msg = String(e.message || e);
      if (p.consent_collection && (/consent_collection|terms_of_service/.test(String(e.param || '')) || /terms.?of.?service|consent/i.test(msg))){
        if (say) say('consent: ' + msg);
        p = Object.assign({}, p); delete p.consent_collection;
        if (p.custom_text){ p.custom_text = Object.assign({}, p.custom_text); delete p.custom_text.terms_of_service_acceptance; }
        if (p.payment_intent_data){ p.payment_intent_data = Object.assign({}, p.payment_intent_data); delete p.payment_intent_data.description; }
        continue;
      }
      if (!p.customer_email) throw e;
      if (say) say(msg);
      p = Object.assign({}, p); delete p.customer_email;
      if (p.payment_intent_data && p.payment_intent_data.receipt_email){ p.payment_intent_data = Object.assign({}, p.payment_intent_data); delete p.payment_intent_data.receipt_email; }
    }
  }
}

// The game's own pages a purchase may come back to (steg 233: The Cold Blue's address too; the PWA on GitHub Pages from before).
export const CHECKOUT_SITES = ['https://detstorebla.no', 'https://www.detstorebla.no', 'https://thecoldbluegame.com', 'https://www.thecoldbluegame.com', 'https://average01101010.github.io'];
// Video Games, downloaded, not a subscription, with limited rights (eligible for Managed Payments)
export const TAX_CODE = 'txcd_10201001';

// Where Stripe sends the player after the page (steg 235): back to the game page the purchase began on, if it is one of the game's,
// without its query; else the language's own address, so a player in English is never sent to the Norwegian site.
/** @param {unknown} raw  @param {boolean} en  @returns {string} */
export function checkoutBack(raw, en){
  try { const u = new URL(String(raw || '')); if (CHECKOUT_SITES.includes(u.origin)) return u.origin + u.pathname; } catch (_e){ /* the language's site */ }
  return (en ? 'https://thecoldbluegame.com' : CHECKOUT_SITES[0]) + '/';
}

// The Checkout session's params (steg 235, as a pure function so tests/unit/kasse.test.mjs can read them without Stripe). The price is
// in kroner with VAT, as the game shows it; with Managed Payments Stripe shows it in the customer's own currency where it can (Adaptive
// Pricing; Jonas 15.12.2026: «Alle kjøp, kroner i spillet»). The right of withdrawal as withdrawalParams makes it (10.12.2026): the pay
// button, the receipt line, and the box when the consent did not come from the game's buy button (box). Managed Payments (managed:
// STRIPE_MANAGED=1, Stripe is the seller) refuses a session with any custom_text, receipt_email or automatic_tax
// (docs.stripe.com/payments/managed-payments/update-checkout, «Remove unsupported parameters», and Stripe's own answer 15.12.2026), so
// with it no words of ours are on the page (the line under the game's buy button, ui/10i-shop.js shopFine, says what the order is); the
// box (Stripe's words, linking the terms), the pay button and the receipt line stay. tax: STRIPE_TAX=1, Stripe Tax without Managed Payments.
//   q: shop_quote's answer {id, pid, price_nok, name_no, name_en}; hop/min: the hop over a route and its minutes; back: checkoutBack's
/** @param {{q: any, en: boolean, hop: boolean, min: number, boat: string, back: string, managed: boolean, tax: boolean, box?: boolean, email?: string|null}} o */
export function checkoutParams(o){
  const {q, en, hop, min, boat, back, managed, tax} = o;
  const p = withdrawalParams({
    mode: 'payment',
    line_items: [{quantity: 1, price_data: {currency: 'nok', unit_amount: q.price_nok * 100, tax_behavior: 'inclusive',
      product_data: {name: (en ? q.name_en : q.name_no) + (hop ? ' (' + min + ' min)' : ''), tax_code: TAX_CODE, metadata: {product: q.id}}}}],
    client_reference_id: q.pid,
    metadata: {product: q.id, boat},
    payment_intent_data: {metadata: {product: q.id}},
    locale: en ? 'en' : 'nb',
    success_url: back + '?kjop={CHECKOUT_SESSION_ID}',
    cancel_url: back + '?kjop=avbrutt',
  }, en, o.box !== false);
  // the account's e-mail filled in on the page (07.12.2026, checkoutEmail's answer); without Managed Payments the receipt is always sent
  // to it, as it carries the confirmation of § 18 (the description withdrawalParams sets)
  if (o.email){
    p.customer_email = o.email;
    if (!managed) p.payment_intent_data = Object.assign({}, p.payment_intent_data, {receipt_email: o.email});
  }
  // Managed Payments refuses any custom_text («You cannot use custom_text with Managed Payments», Stripe 15.12.2026, not only the words
  // by the pay button its page lists) and receipt_email (Stripe sends the receipt itself): the box keeps Stripe's own words then
  if (managed){
    p.managed_payments = {enabled: true};
    delete p.custom_text;
  } else if (tax) p.automatic_tax = {enabled: true};
  // a hop's page runs out after 31 minutes (Stripe's shortest is 30 from its own clock; the boat is held for it 35, core/06j-hopp.js HOP.holdReal)
  if (hop) p.expires_at = Math.floor(Date.now() / 1000) + 31 * 60;
  return p;
}
