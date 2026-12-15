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

// The Checkout session made with the e-mail, and once more without it when Stripe will not take the address: an address must never cost a
// purchase. Only a request Stripe calls invalid is tried again, and only when an address was sent: Stripe down or busy is answered as
// before, with one call (two would double the wait behind «Åpner betalingen …»). `create` is stripe.checkout.sessions.create; `say`
// gets the first refusal's words for the function's log. The params given are not changed.
/** @template T  @param {(p: any) => Promise<T>} create  @param {any} params  @param {(m: string) => void} [say]  @returns {Promise<T>} */
export async function createSession(create, params, say){
  try { return await create(params); }
  catch (e){
    if (!params || !params.customer_email || !e || e.type !== 'StripeInvalidRequestError') throw e;
    if (say) say(String(e.message || e));
    const p = Object.assign({}, params); delete p.customer_email;
    return await create(p);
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
// in kroner with VAT, as the game shows it; with Managed Payments Stripe shows it in the customer's own currency (Adaptive Pricing,
// always on there; Jonas 15.12.2026: «Alle kjøp, kroner i spillet»). Managed Payments (managed: STRIPE_MANAGED=1, Stripe is the seller)
// refuses a session with custom_text by the pay button or automatic_tax (docs.stripe.com/payments/managed-payments/update-checkout,
// «Remove unsupported parameters»), so those are only sent without it; the line about the right of withdrawal then stands under the
// game's buy button (ui/10i-shop.js shopFine). tax: STRIPE_TAX=1, Stripe Tax without Managed Payments.
//   q: shop_quote's answer {id, pid, price_nok, name_no, name_en}; hop/min: the hop over a route and its minutes; back: checkoutBack's
/** @param {{q: any, en: boolean, hop: boolean, min: number, boat: string, back: string, managed: boolean, tax: boolean}} o */
export function checkoutParams(o){
  const {q, en, hop, min, boat, back, managed, tax} = o;
  const p = {
    mode: 'payment',
    line_items: [{quantity: 1, price_data: {currency: 'nok', unit_amount: q.price_nok * 100, tax_behavior: 'inclusive',
      product_data: {name: (en ? q.name_en : q.name_no) + (hop ? ' (' + min + ' min)' : ''), tax_code: TAX_CODE, metadata: {product: q.id}}}}],
    client_reference_id: q.pid,
    metadata: {product: q.id, boat},
    payment_intent_data: {metadata: {product: q.id}},
    locale: en ? 'en' : 'nb',
    success_url: back + '?kjop={CHECKOUT_SESSION_ID}',
    cancel_url: back + '?kjop=avbrutt',
  };
  if (managed) p.managed_payments = {enabled: true};
  else {
    // the right of withdrawal ends when the digital content is delivered at once (angrerettloven § 22 n); said before the player pays
    p.custom_text = {submit: {message: en ? 'It is delivered in the game at once. By paying you ask for that, and the right of withdrawal then ends.'
                                          : 'Det leveres i spillet med én gang. Når du betaler, ber du om det, og angreretten faller da bort.'}};
    if (tax) p.automatic_tax = {enabled: true};
  }
  // a hop's page runs out after 31 minutes (Stripe's shortest is 30 from its own clock; the boat is held for it 35, core/06j-hopp.js HOP.holdReal)
  if (hop) p.expires_at = Math.floor(Date.now() / 1000) + 31 * 60;
  return p;
}
