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

// The game's sites a checkout may send the player back to, and which of them is the international one (14.12.2026, Jonas: «lag PR-en
// med Stripe som selger på thecoldbluegame.com»). On the Norwegian site Industrispill AS sells and Stripe Tax adds Norway's VAT; on the
// international site Stripe sells as merchant of record (Managed Payments), so the company never becomes the seller to consumers in
// countries where it is not registered for VAT. Only the exact origins, over https on the standard port.
const SITE_KIND = new Map([
  ['https://detstorebla.no', 'no'], ['https://www.detstorebla.no', 'no'], ['https://average01101010.github.io', 'no'],
  ['https://thecoldbluegame.com', 'intl'], ['https://www.thecoldbluegame.com', 'intl'],
]);
const SITE_MAIN = 'https://detstorebla.no/';

/** The page to come back to (origin and path, no query or fragment) and whether it is the international site. Anything that is not one
 *  of the game's own pages gives the Norwegian main site, as before.
 *  @param {unknown} raw  @param {string|null} [origin] the request's Origin header  @returns {{back: string, intl: boolean}} */
export function checkoutSite(raw, origin){
  const r = siteOf(raw);
  // the Origin header is set by the browser, not by our code: a page opened from the international site is sold there whatever back
  // the client sent (the independent check 14.12.2026), so a changed client can never make the company the seller abroad
  if (!r.intl && typeof origin === 'string' && SITE_KIND.get(origin) === 'intl') return {back: origin + '/', intl: true};
  return r;
}
function siteOf(raw){
  if (typeof raw !== 'string' || !raw) return {back: SITE_MAIN, intl: false};
  let u;
  try { u = new URL(raw); } catch (_e){ return {back: SITE_MAIN, intl: false}; }
  const kind = SITE_KIND.get(u.origin);
  if (!kind) return {back: SITE_MAIN, intl: false};
  return {back: u.origin + u.pathname, intl: kind === 'intl'};
}

/** Who sells a checkout: 'stripe' (Managed Payments: Stripe is the merchant of record and handles the tax in every country), 'tax'
 *  (Industrispill AS sells, Stripe Tax adds the VAT) or 'none' (the company sells, no tax added: before the registration). The
 *  international site is always 'stripe', whatever else is set, so a missing switch can never make the company the seller abroad: if
 *  Managed Payments is not turned on for the account, Stripe refuses the page and nothing is sold there.
 *  @param {boolean} intl  @param {{tax?: boolean, managed?: boolean}} env  @returns {'stripe'|'tax'|'none'} */
export function checkoutSeller(intl, env){
  if (intl || (env && env.managed)) return 'stripe';
  return env && env.tax ? 'tax' : 'none';
}

/** Whether the page Stripe made has the seller it was asked for, read from the session Stripe returned (managed_payments.enabled).
 *  A page that does not is expired before the player sees it: one from the international site that Stripe does not sell would make
 *  the company the seller abroad, and Stripe's docs do not say whether turning Managed Payments on in the Dashboard makes it the
 *  default for every page.
 *  @param {'stripe'|'tax'|'none'} seller  @param {{managed_payments?: {enabled?: boolean}|null}|null} s  @returns {boolean} */
export function sellerHolds(seller, s){
  if (!s || typeof s !== 'object') return false;
  const managed = !!(s.managed_payments && s.managed_payments.enabled === true);
  return seller === 'stripe' ? managed : !managed;
}
