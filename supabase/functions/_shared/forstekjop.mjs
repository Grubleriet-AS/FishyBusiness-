import { sessionVerdict } from './kjop.mjs';

// One page at a time for a product sold once per account (the starter pack, products.data.first; Jonas 21.12.2026, after Codex paid two
// pages opened at once on one account in a local PostgreSQL: 98 kr and the content twice). The database lets an account have one open
// purchase of it (purchases_first_open, 20261221150000_romjul.sql); this decides what a request for a page gets, as a function of its
// own so it runs without Stripe and without the database (tests/unit/forstekjop.test.mjs plays two devices against it). A file of
// its own, so only shop-checkout is changed by it (stripe-webhook imports kjop.mjs, and would have to be deployed anew with it):
//   an open purchase that Stripe was asked about a moment ago (slot says no): no page, and Stripe is not asked: 'busy'. A request
//     sent in a loop thus asks Stripe nothing (the reuse writes no purchase, so shop_quote's 30 an hour does not count it)
//   an open purchase whose page is open at Stripe: that page again (the player left it, or asks from another device). Two devices then
//     hold one page, and Stripe lets a page be paid once («complete» has no url and takes no payment; «expired: No further processing
//     will occur», docs.stripe.com/api/checkout/sessions/object, read 21.12.2026)
//   run out at Stripe (the webhook not come yet): booked as run out, and a new page made
//   paid at Stripe and nothing taken back (the webhook not come yet): booked now (shop_paid), and no page: 'paid'
//   anything else (a payment that confirms later, a charge that cannot be read, refunded): no page while it stands: 'wait'
//   none open: a new page is made and its purchase written. When another request of the account wrote its own first (the database
//     says so: 'taken'), the page just made is run out at Stripe, never handed out, and the other's page is handed out. When the
//     account has paid in the moment between the price and the purchase (the database says that too, purchases_first_only: 'first'),
//     the page just made is run out, and there is no page: 'first'. When the database's answer to the write did not come, the
//     purchase may be written all the same (and another device handed the page already), so it is asked: written, and the page is
//     handed out; not written, and it is run out; not known, and it is left as it is, for nobody has a page whose purchase is
//     not written (the reserve check of 22.12.2026: the page was run out though written, and a device stood with a dead page)
// A new page is thus made only when every page before it is final at Stripe. Stripe or the database not answering gives no page
// ('unavailable'): never a second page on a guess.
//   open():        the id of the account's open purchase of the product, or null
//   slot(sid):     true when Stripe may be asked about the purchase now (shop_first_slot: at most once every 3 s per purchase)
//   retrieve(sid): Stripe's session, with payment_intent.latest_charge expanded
//   create():      a new Checkout session (a throw is the caller's, as for any purchase)
//   insert(s):     'ok' (the purchase written as open), 'taken' (the account has one open already), 'first' (the account has a paid
//                  purchase now: not a first purchase any more), or anything else for an error
//   expire(sid):   the session run out at Stripe;  ended(sid): the purchase booked as run out;  paid(s): the purchase booked as paid
/** @param {{open: () => Promise<string|null>, slot: (sid: string) => Promise<boolean>, retrieve: (sid: string) => Promise<any>, create: () => Promise<any>, insert: (s: any) => Promise<string>, expire: (sid: string) => Promise<unknown>, ended: (sid: string) => Promise<unknown>, paid: (s: any) => Promise<unknown>, say?: (m: string) => void}} o
 *  @returns {Promise<{url: string, sid: string, made: boolean}|{stop: 'paid'|'wait'|'first'|'busy'|'unavailable', sid?: string}>} */
export async function firstPage(o){
  const say = (/** @type {string} */ w, /** @type {any} */ e) => { if (o.say) o.say(w + ': ' + String(e && e.message || e)); };
  for (let round = 0; round < 2; round++){
    let sid;
    try { sid = await o.open(); } catch (e){ say('open', e); return {stop: 'unavailable'}; }
    if (sid){
      try { if (!(await o.slot(sid))) return {stop: 'busy', sid}; } catch (e){ say('slot', e); return {stop: 'unavailable'}; }
      let s;
      try { s = await o.retrieve(sid); } catch (e){ say('stripe', e); return {stop: 'unavailable'}; }
      if (s && s.status === 'open' && s.url) return {url: s.url, sid, made: false};
      if (!s || s.status !== 'expired'){
        if (sessionVerdict(s) !== 'book') return {stop: 'wait', sid};
        try { await o.paid(s); } catch (e){ say('paid', e); return {stop: 'unavailable'}; }
        return {stop: 'paid', sid};
      }
      try { await o.ended(sid); } catch (e){ say('ended', e); return {stop: 'unavailable'}; }
    }
    const s = await o.create();
    let r;
    try { r = await o.insert(s); } catch (e){ say('insert', e); r = 'error'; }
    if (r === 'ok') return {url: s.url, sid: s.id, made: true};
    if (r !== 'taken' && r !== 'first'){   // (no answer, or an error: is the purchase written all the same?)
      let now;
      try { now = await o.open(); } catch (e){ say('open', e); return {stop: 'unavailable'}; }
      if (now === s.id) return {url: s.url, sid: s.id, made: true};
    }
    // (the page just made has no purchase: it is never handed out, and run out at Stripe so it is not there to be paid either)
    try { await o.expire(s.id); } catch (e){ say('expire', e); }
    if (r === 'first') return {stop: 'first'};
    if (r !== 'taken') return {stop: 'unavailable'};
  }
  return {stop: 'unavailable'};
}
