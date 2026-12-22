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
// eventuelt aktivere dette når vi går internasjonalt»): STRIPE_MANAGED=1 makes Stripe the merchant of record (Managed Payments: tax,
// fraud, disputes, refunds and receipts are Stripe's), STRIPE_TAX=1 lets Stripe Tax add the VAT once the company is registered. The
// game's buy button comes straight here. The consent to delivery at once and the acknowledgement that the right of withdrawal is then
// lost are the tap on that button, under the line that says so (ui/10i-shop.js shopFine), sent as `consent` and kept on the purchase;
// the page has the pay button with the words that the order binds, and the receipt line that confirms the consent (angrerettloven
// §§ 16, 18, 22 n; kjop.mjs withdrawalParams and gameConsent, 10.12.2026). A game from before sends no consent: its page has a box that
// must be ticked to pay (it needs the terms URL set in Stripe's Dashboard), and that consent is kept by keepConsent (verify, webhook).
// Jonas 15.12.2026 (steg 235): Managed Payments for every purchase, the price in kroner in the game; Stripe shows it in the buyer's
// currency. Managed Payments takes no words by the pay button (custom_text[submit]), so checkoutParams leaves them out then.
// The purchase is written as open here; the webhook (stripe-webhook) books it when it is paid.
// A product sold once per account (products.data.first, the starter pack; 21.12.2026) has one page at a time: a request while one is
// open gets that page again, never a second one (forstekjop.mjs firstPage, and the index purchases_first_open, 20261221150000_romjul.sql), so
// two devices cannot pay twice. Its answers when there is no page to give: 409 {error: 'bought'} (the page before was paid, and is
// booked now), 409 {error: 'pending'} (a payment for it is under way) and 409 {error: 'first'} (the account has paid for something:
// not a first purchase, said by shop_quote, or by the database when the payment came between the price and the purchase)
// Deployed with verify_jwt off: the database checks the player's token. The secrets, set by Jonas only:
//   STRIPE_SECRET_KEY (sk_test_… in the sandbox, a restricted rk_live_… live); STRIPE_MANAGED and STRIPE_TAX (1 to turn on, off if not set)
// SUPABASE_URL, SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY are given to every Edge Function by Supabase.
import Stripe from 'npm:stripe@23.0.0';
import { createClient } from 'npm:@supabase/supabase-js@2';
import { firstPage } from '../_shared/forstekjop.mjs';   // one page at a time for a product sold once per account (the starter pack, 21.12.2026)
import { serveReported, fnErr } from '../_shared/report.ts';   // a throw or a 5xx goes to the game's error list (02.11.2026)
import { sessionVerdict, checkoutEmail, createSession, keepConsent, gameConsent, checkoutParams, checkoutBack } from '../_shared/kjop.mjs';   // what verify does with Stripe's session (tilbakemelding #185); the e-mail the page opens with; the consent; the page's params and the way back (steg 235)

const SK = Deno.env.get('STRIPE_SECRET_KEY') || '';
const MANAGED = Deno.env.get('STRIPE_MANAGED') === '1', TAX = Deno.env.get('STRIPE_TAX') === '1';
const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info'};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {...CORS, 'Content-Type': 'application/json'}});

serveReported('shop-checkout', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  if (req.method === 'GET') return json({ready: !!SK});
  if (req.method !== 'POST') return json({error: 'method'}, 405);
  if (!SK) return json({error: 'the shop is not set up yet'}, 503);
  const auth = req.headers.get('Authorization') || '';
  if (!/^Bearer \S+$/.test(auth)) return json({error: 'not signed in'}, 401);
  let body: {product?: string, boat?: string, lang?: string, back?: string, email?: unknown, consent?: unknown, min?: number, to?: {x?: number, y?: number, port?: string}, verify?: string} = {};
  try { body = await req.json(); } catch (_e){ return json({error: 'bad request'}, 400); }
  if (body.verify != null) return verify(String(body.verify), auth);
  const product = String(body.product || '').slice(0, 40), boat = String(body.boat || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 40), en = body.lang === 'en';
  // back to the page the player came from, if it is one of the game's (detstorebla.no, thecoldbluegame.com, or the PWA on GitHub Pages)
  const back = checkoutBack(body.back, en);

  const URL_ = Deno.env.get('SUPABASE_URL')!;
  const user = createClient(URL_, Deno.env.get('SUPABASE_ANON_KEY')!, {global: {headers: {Authorization: auth}}, auth: {persistSession: false}});
  // the hop over the rest of a route (HO3, 12.11.2026; supabase/migrations/20261112200000_hopp.sql): the price for the whole real minutes
  // saved, worked out by the server from the ladder; the stop it goes to kept on the purchase (numbers, and a harbour id as the game has
  // it: a quay place is 'hs:' + a hash, a plant can be 'mØF50'; only control characters are dropped, it is kept as JSON and shown nowhere)
  const hop = product === 'hopp', min = Math.round(Number(body.min)), to = body.to || {};
  const stop = hop ? {x: Math.round(Number(to.x) * 1e4) / 1e4, y: Math.round(Number(to.y) * 1e4) / 1e4, port: to.port ? String(to.port).replace(/[\u0000-\u001f\u007f]/g, '').slice(0, 64) : null} : null;
  if (hop && (!Number.isFinite(min) || !Number.isFinite(stop!.x) || !Number.isFinite(stop!.y))) return json({error: 'bad request'}, 400);
  const {data: q, error} = hop ? await user.rpc('shop_quote_hop', {minutes: min}) : await user.rpc('shop_quote', {product});
  if (error && /not a first purchase/.test(error.message)) return json({error: 'first'}, 409);
  if (error || !q){ if (error) console.error('shop_quote', error.message); return json({error: 'unavailable'}, 400); }

  const stripe = new Stripe(SK, {httpClient: Stripe.createFetchHttpClient()});
  // the right of withdrawal (angrerettloven §§ 16, 18, 22 n; withdrawalParams, 10.12.2026): the consent given by the tap on the game's buy
  // button, under the line that says it (gameConsent), and kept on the purchase; from a game from before, the box on the page instead.
  // The params in _shared/kjop.mjs checkoutParams (tests/unit/kasse.test.mjs; steg 235): with Managed Payments no words by the pay
  // button and no automatic_tax, which Stripe refuses there; a hop's page runs out after 31 minutes
  const given = gameConsent(body.consent);
  // the account's e-mail filled in on the page (07.12.2026, checkoutEmail): one field less at a first payment; the receipt sent to it
  // (checkoutParams: by us without Managed Payments, by Stripe with it). A game from before sends none, and the page asks for it
  const params = checkoutParams({q, en, hop, min, boat, back, managed: MANAGED, tax: TAX, box: !given, email: checkoutEmail(body.email)}) as Stripe.Checkout.SessionCreateParams;
  // (a hop's page runs out after 31 minutes, set in checkoutParams: a payment never comes for a boat no longer held, Jonas 12.11.2026:
  // «Når brukeren trykker på hopp-knappen stopper båten momentant som om den var fryst i tiden»)
  // (an address Stripe will not take must never cost a purchase: the page is made once more without it, and asks for it. createSession)
  // (and the box, when the account has no terms URL at Stripe: the purchase goes, and the error list says so, for until it is set the
  // right of withdrawal is not lost: kjop.mjs createSession)
  const refused: string[] = [];
  const make = () => createSession((p: Stripe.Checkout.SessionCreateParams) => stripe.checkout.sessions.create(p), params, (m: string) => { console.error('stripe would not take', m); refused.push(m); }) as Promise<Stripe.Checkout.Session>;
  const admin = createClient(URL_, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const row = (s: Stripe.Checkout.Session) => ({id: s.id, player_id: q.pid, product_id: q.id, amount_nok: q.price_nok, currency: 'nok', status: 'open', data: Object.assign(hop ? {boat, min, to: stop, kr: q.price_nok} : boat ? {boat} : {}, given ? {consent: given} : {})});
  const told = async () => { for (const m of refused) if (m.startsWith('consent: ')) await fnErr('shop-checkout', 'kassen uten avkrysning for angreretten (sett vilkårs-URL i Stripe): ' + m.slice(9)); };

  // a product sold once per account: the page that is open is handed out again, and a new one is made only when none is (firstPage)
  if (!hop && q.data && q.data.first){
    let r: Awaited<ReturnType<typeof firstPage>>;
    try {
      r = await firstPage({
        open: async () => { const {data, error} = await admin.from('purchases').select('id').eq('player_id', q.pid).eq('product_id', q.id).eq('status', 'open').limit(1); if (error) throw new Error(error.message); return data && data[0] ? String(data[0].id) : null; },
        slot: async (sid: string) => { const {data, error} = await admin.rpc('shop_first_slot', {sid}); if (error) throw new Error(error.message); return data === true; },
        retrieve: (sid: string) => stripe.checkout.sessions.retrieve(sid, {expand: ['payment_intent.latest_charge']}),
        create: make,
        // (23505: the account has an open purchase of it already, purchases_first_open; another request of the account came first.
        // «not a first purchase»: the account has paid since shop_quote said yes, purchases_first_only)
        insert: async (s: Stripe.Checkout.Session) => { const {error} = await admin.from('purchases').insert(row(s)); if (!error) return 'ok'; if (error.code === '23505') return 'taken'; if (/not a first purchase/.test(error.message)) return 'first'; console.error('purchases', error.message); return 'error'; },
        expire: (sid: string) => stripe.checkout.sessions.expire(sid),
        ended: async (sid: string) => { const {error} = await admin.rpc('shop_ended', {sid, st: 'expired'}); if (error) throw new Error(error.message); },
        paid: async (s: Stripe.Checkout.Session) => {
          const pi = typeof s.payment_intent === 'string' ? s.payment_intent : s.payment_intent ? s.payment_intent.id : null;
          const {error} = await admin.rpc('shop_paid', {sid: s.id, pi}); if (error) throw new Error(error.message);
          await keepConsent(admin, s, new Date().toISOString(), (m: string) => console.error('consent', m)); },
        say: (m: string) => console.error('first', m),
      });
    } catch (e){ console.error('stripe', (e as Error).message); return json({error: 'unavailable'}, 502); }
    await told();
    if ('url' in r) return json({url: r.url});
    // ('busy': Stripe was asked about the open purchase a moment ago, and is not asked again so soon. The game says «try again»)
    return r.stop === 'paid' ? json({error: 'bought'}, 409) : r.stop === 'wait' ? json({error: 'pending'}, 409) : r.stop === 'first' ? json({error: 'first'}, 409)
      : r.stop === 'busy' ? json({error: 'unavailable'}, 429) : json({error: 'unavailable'}, 503);
  }

  let s: Stripe.Checkout.Session;
  try { s = await make(); }
  // what went wrong stays in the function's log; the player is told only that the payment is not available (no keys or ids shown)
  catch (e){ console.error('stripe', (e as Error).message); return json({error: 'unavailable'}, 502); }
  await told();

  const {error: e2} = await admin.from('purchases').insert(row(s));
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
  // the consent kept on the purchase as proof (angrerettloven § 7, § 22 n; kjop.mjs keepConsent, as the webhook keeps it)
  await keepConsent(admin, s, new Date().toISOString(), (m: string) => console.error('consent', m));
  if (did === true) console.log('verify: booked a paid session the webhook had not', sid);
  return json({st: 'paid', booked: did === true, ids: await ids()});
}
