// The shop's checkout (05.10.2026; supabase/migrations/20261006040000_shop.sql, ui/10i-shop.js).
//
//   GET          -> {ready}: whether the shop is set up (the Stripe key is there), so the game knows to sell
//   POST {product, boat, lang, back, email}
//                -> {url}: a Stripe Checkout page for one product, for the signed-in player whose token comes with the call
//   POST {verify: sid}
//                -> {st, ids}: the player's own purchase: paid at Stripe and not booked here (the webhook late or lost), it is booked now
//                   (shop_paid), so what was bought is delivered; never one refunded or disputed (verify, below; tilbakemelding #185)
//
// The price and the name come from the database (shop_quote, asked with the player's own token, so only a signed-in player gets a
// page), never from the game. The company sells, and Stripe takes the payment (Jonas 05.10.2026: «Nei til managed payments. Vi kan
// eventuelt aktivere dette når vi går internasjonalt»). On the international site (thecoldbluegame.com) Stripe always sells, as merchant of
// record (Managed Payments: tax in more than 80 countries, fraud, disputes, refunds and receipts are Stripe's; Jonas 14.12.2026: «lag
// PR-en med Stripe som selger på thecoldbluegame.com»; checkoutSeller in _shared/kjop.mjs). STRIPE_MANAGED=1 makes Stripe the seller on
// every site, STRIPE_TAX=1 lets Stripe Tax add Norway's VAT where the company sells. The game's buy button comes straight here; the line
// under it, and on the company's pages the line by Stripe's pay button (custom_text), say the delivery is at once and the right of
// withdrawal then ends (ui/10i-shop.js shopFine).
// The purchase is written as open here; the webhook (stripe-webhook) books it when it is paid.
// Deployed with verify_jwt off: the database checks the player's token. The secrets, set by Jonas only:
//   STRIPE_SECRET_KEY (sk_test_… in the sandbox, a restricted rk_live_… live); STRIPE_MANAGED and STRIPE_TAX (1 to turn on, off if not set)
// SUPABASE_URL, SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY are given to every Edge Function by Supabase.
import Stripe from 'npm:stripe@23.0.0';
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';   // a throw or a 5xx goes to the game's error list (02.11.2026)
import { sessionVerdict, checkoutEmail, createSession, checkoutSite, checkoutSeller, sellerHolds } from '../_shared/kjop.mjs';   // what verify does with Stripe's session (tilbakemelding #185); the e-mail the page opens with; the site and who sells (14.12.2026)

const SK = Deno.env.get('STRIPE_SECRET_KEY') || '';
const MANAGED = Deno.env.get('STRIPE_MANAGED') === '1', TAX = Deno.env.get('STRIPE_TAX') === '1';
const TAX_CODE = 'txcd_10201001';   // Video Games, downloaded, not a subscription, with limited rights (also eligible for Managed Payments)
const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info'};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {...CORS, 'Content-Type': 'application/json'}});

serveReported('shop-checkout', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  if (req.method === 'GET') return json({ready: !!SK});
  if (req.method !== 'POST') return json({error: 'method'}, 405);
  if (!SK) return json({error: 'the shop is not set up yet'}, 503);
  const auth = req.headers.get('Authorization') || '';
  if (!/^Bearer \S+$/.test(auth)) return json({error: 'not signed in'}, 401);
  let body: {product?: string, boat?: string, lang?: string, back?: string, email?: unknown, min?: number, to?: {x?: number, y?: number, port?: string}, verify?: string} = {};
  try { body = await req.json(); } catch (_e){ return json({error: 'bad request'}, 400); }
  if (body.verify != null) return verify(String(body.verify), auth);
  // back to the page the player came from, if it is one of the game's (detstorebla.no, the old PWA on GitHub Pages, or the international
  // site thecoldbluegame.com), and who sells: on the international site Stripe, as merchant of record (Managed Payments, 14.12.2026), so
  // the company is never the seller to consumers abroad; on the Norwegian site the company, with Stripe Tax, as before (checkoutSeller)
  const site = checkoutSite(body.back, req.headers.get('Origin')), seller = checkoutSeller(site.intl, {tax: TAX, managed: MANAGED}), back = site.back;
  const product = String(body.product || '').slice(0, 40), boat = String(body.boat || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 40);
  const en = body.lang === 'en' || (site.intl && body.lang !== 'no');

  const URL_ = Deno.env.get('SUPABASE_URL')!;
  const user = createClient(URL_, Deno.env.get('SUPABASE_ANON_KEY')!, {global: {headers: {Authorization: auth}}, auth: {persistSession: false}});
  // the hop over the rest of a route (HO3, 12.11.2026; supabase/migrations/20261112200000_hopp.sql): the price for the whole real minutes
  // saved, worked out by the server from the ladder; the stop it goes to kept on the purchase (numbers, and a harbour id as the game has
  // it: a quay place is 'hs:' + a hash, a plant can be 'mØF50'; only control characters are dropped, it is kept as JSON and shown nowhere)
  const hop = product === 'hopp', min = Math.round(Number(body.min)), to = body.to || {};
  const stop = hop ? {x: Math.round(Number(to.x) * 1e4) / 1e4, y: Math.round(Number(to.y) * 1e4) / 1e4, port: to.port ? String(to.port).replace(/[\u0000-\u001f\u007f]/g, '').slice(0, 64) : null} : null;
  if (hop && (!Number.isFinite(min) || !Number.isFinite(stop!.x) || !Number.isFinite(stop!.y))) return json({error: 'bad request'}, 400);
  const {data: q, error} = hop ? await user.rpc('shop_quote_hop', {minutes: min}) : await user.rpc('shop_quote', {product});
  if (error || !q){ if (error) console.error('shop_quote', error.message); return json({error: 'unavailable'}, 400); }

  const stripe = new Stripe(SK, {httpClient: Stripe.createFetchHttpClient()});
  const params: Stripe.Checkout.SessionCreateParams = {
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
  // the right of withdrawal ends when the digital content is delivered at once (angrerettloven § 22 n); said before the player pays, by the
  // pay button. Not on a page Stripe sells: Managed Payments takes no text by the button (custom_text[submit], «Remove unsupported
  // parameters», docs.stripe.com/payments/managed-payments/update-checkout, read 14.12.2026), and Stripe applies the cooling-off rules
  // there itself (…/eligibility). Managed Payments also does the tax, so automatic_tax is left out with it (same page)
  if (seller !== 'stripe') params.custom_text = {submit: {message: en ? 'It is delivered in the game at once. By paying you ask for that, and the right of withdrawal then ends.'
                                                                      : 'Det leveres i spillet med én gang. Når du betaler, ber du om det, og angreretten faller da bort.'}};
  if (seller === 'stripe') params.managed_payments = {enabled: true}; else if (seller === 'tax') params.automatic_tax = {enabled: true};
  // the account's e-mail filled in on the page (07.12.2026, checkoutEmail): one field less at a first payment. The game sends it; a game
  // from before sends none, and the page asks for it as it did
  const email = checkoutEmail(body.email);
  if (email) params.customer_email = email;
  // a hop's page runs out after 31 minutes (Stripe's shortest is 30 from its own clock; the boat is held for it 35, core/06j-hopp.js HOP.holdReal): a payment never
  // comes for a boat no longer held, Jonas 12.11.2026: «Når brukeren trykker på hopp-knappen stopper båten momentant som om den var fryst i tiden»
  if (hop) params.expires_at = Math.floor(Date.now() / 1000) + 31 * 60;
  let s: Stripe.Checkout.Session;
  // (an address Stripe will not take must never cost a purchase: the page is made once more without it, and asks for it. createSession)
  try { s = await createSession((p: Stripe.Checkout.SessionCreateParams) => stripe.checkout.sessions.create(p), params, (m: string) => console.error('stripe would not take the e-mail', m)); }
  // what went wrong stays in the function's log; the player is told only that the payment is not available (no keys or ids shown)
  catch (e){ console.error('stripe', (e as Error).message); return json({error: 'unavailable'}, 502); }
  // the page has the seller it was asked for, or the player never sees it: a page from the international site that Stripe does not sell
  // (Managed Payments not turned on for the account) would make the company the seller abroad (sellerHolds)
  if (!sellerHolds(seller, s)){
    console.error('stripe made the page with another seller than asked', seller, s.id);
    try { await stripe.checkout.sessions.expire(s.id); } catch (e){ console.error('stripe expire', (e as Error).message); }
    return json({error: 'unavailable'}, 502);
  }

  const admin = createClient(URL_, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const {error: e2} = await admin.from('purchases').insert({id: s.id, player_id: q.pid, product_id: q.id, amount_nok: q.price_nok, currency: 'nok', status: 'open', data: Object.assign(hop ? {boat, min, to: stop, kr: q.price_nok} : boat ? {boat} : {}, seller === 'stripe' ? {seller: 'stripe'} : {})});
  if (e2){ console.error('purchases', e2.message); return json({error: 'unavailable'}, 500); }
  return json({url: s.url});
});

// POST {verify: sid} -> {st, ids}: back from Stripe, or the game opened anew, the game asks whether its purchase is paid. Stripe is asked
// directly, and a session paid there is booked here (shop_paid, as the webhook books it; booking it twice changes nothing), so a webhook
// that is late or never comes does not leave a player who has paid without what was bought (tilbakemelding #185, 18.11.2026: paid for
// «Ferdig nå» with Klarna, and the fitting went on). Only the player's own purchase. Stripe is asked at most once every 5 s per purchase,
// only about an open one of the last 24 hours among the player's five newest (shop_verify_slot, 20261118180000_kjop_verify.sql), and a
// session refunded or disputed at Stripe is never booked (sessionVerdict, _shared/kjop.mjs). st: 'paid', 'open', 'expired', 'refunded',
// 'old' (not asked about any more) or the purchase's status here; ids: the purchase's grants when it is paid, so the game knows when
// what was bought is in the game
async function verify(sid: string, auth: string): Promise<Response> {
  if (!/^cs_(live|test)_[A-Za-z0-9]{10,200}$/.test(sid)) return json({error: 'bad request'}, 400);
  const URL_ = Deno.env.get('SUPABASE_URL')!;
  const user = createClient(URL_, Deno.env.get('SUPABASE_ANON_KEY')!, {global: {headers: {Authorization: auth}}, auth: {persistSession: false}});
  const {data: p, error: e0} = await user.rpc('pid');
  if (e0 || !p) return json({error: 'not signed in'}, 401);
  const admin = createClient(URL_, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const ids = async () => { const {data} = await admin.from('grants').select('id').eq('purchase_id', sid).is('revoked_at', null); return (data || []).map((g: {id: number}) => g.id); };
  // (the migration not run: Stripe is not asked, and the webhook stays the only way, as before)
  const {data: slot, error: e1} = await admin.rpc('shop_verify_slot', {sid, p});
  if (e1){ console.error('shop_verify_slot', e1.message); return json({st: 'open'}); }
  if (slot === 'gone') return json({error: 'not found'}, 404);
  if (slot === 'paid') return json({st: 'paid', ids: await ids()});
  if (slot === 'wait') return json({st: 'open'});
  if (slot !== 'ask') return json({st: String(slot)});
  let s: Stripe.Checkout.Session;
  try { s = await new Stripe(SK, {httpClient: Stripe.createFetchHttpClient()}).checkout.sessions.retrieve(sid, {expand: ['payment_intent.latest_charge']}); }
  catch (e){ console.error('stripe', (e as Error).message); return json({error: 'unavailable'}, 502); }
  const v = sessionVerdict(s);
  if (v !== 'book') return json({st: v});
  const pi = typeof s.payment_intent === 'string' ? s.payment_intent : s.payment_intent ? s.payment_intent.id : null;
  // (shop_paid says true only when it booked it now: the webhook may have come in between, and then this booked nothing)
  const {data: did, error: e2} = await admin.rpc('shop_paid', {sid, pi});
  if (e2){ console.error('shop_paid', e2.message); return json({error: 'unavailable'}, 500); }
  if (did === true) console.log('verify: booked a paid session the webhook had not', sid);
  return json({st: 'paid', booked: did === true, ids: await ids()});
}
