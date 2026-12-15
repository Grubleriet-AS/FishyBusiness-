// The Checkout page shop-checkout asks Stripe for (steg 235, 15.12.2026; supabase/functions/_shared/kjop.mjs checkoutParams, checkoutBack).
// With Managed Payments (STRIPE_MANAGED=1, Jonas 15.12.2026: for every purchase) Stripe is the seller, and Stripe refuses a session that
// has custom_text by the pay button or automatic_tax: without this every purchase failed the moment the switch was turned on. The words
// by the pay button then stand under the game's buy button only (ui/10i-shop.js shopFine); the rest of withdrawalParams (10.12.2026) stays. A purchase begun on
// thecoldbluegame.com comes back there, and one in English with no page given goes to .com.
import { checkoutParams, checkoutBack } from '../../supabase/functions/_shared/kjop.mjs';

export default async function (t){
  const q = {id:'haill10', pid:'p1', price_nok:49, name_no:'10 haill', name_en:'10 luck'};
  const base = {q, en:false, hop:false, min:0, boat:'', back:'https://detstorebla.no/'};

  let p = checkoutParams(Object.assign({}, base, {managed:false, tax:false}));
  t.eq([p.mode, p.line_items[0].price_data.currency, p.line_items[0].price_data.unit_amount, p.locale, !!(p.custom_text && p.custom_text.submit), p.consent_collection && p.consent_collection.terms_of_service, 'managed_payments' in p, 'automatic_tax' in p],
    ['payment', 'nok', 4900, 'nb', true, 'required', false, false], 'uten Managed Payments, et spill fra før: kroner, norsk side, teksten ved betalingsknappen og avkrysningen (withdrawalParams), som før');
  t.eq([p.success_url, p.cancel_url], ['https://detstorebla.no/?kjop={CHECKOUT_SESSION_ID}', 'https://detstorebla.no/?kjop=avbrutt'], 'tilbake til siden kjøpet begynte på');

  p = checkoutParams(Object.assign({}, base, {managed:false, tax:true}));
  t.eq([p.automatic_tax && p.automatic_tax.enabled, 'managed_payments' in p], [true, false], 'Stripe Tax uten Managed Payments: MVA regnes av Stripe Tax');

  p = checkoutParams(Object.assign({}, base, {managed:true, tax:true, box:false}));
  t.eq([p.managed_payments && p.managed_payments.enabled, 'custom_text' in p, 'automatic_tax' in p, 'adaptive_pricing' in p, 'payment_method_types' in p, 'invoice_creation' in p, 'payment_method_configuration' in p],
    [true, false, false, false, false, false, false], 'Managed Payments, samtykket fra kjøpsknappen: på, og ingen av innstillingene Stripe avviser da');
  t.eq([p.submit_type, !!(p.payment_intent_data && p.payment_intent_data.description), 'consent_collection' in p], ['pay', true, false],
    'Managed Payments: betalingsknappen og kvitteringslinja for angreretten står, og ingen avkrysning når samtykket kom fra spillet');
  // Stripe 15.12.2026 14:21 UTC, an old game's purchase refused: «You cannot use custom_text with Managed Payments» (any part, not only
  // the words by the pay button), and «Unsupported parameter: payment_intent_data.receipt_email» (Stripe sends the receipt itself)
  p = checkoutParams(Object.assign({}, base, {managed:true, tax:false}));
  t.eq([p.consent_collection && p.consent_collection.terms_of_service, 'custom_text' in p],
    ['required', false], 'Managed Payments, et spill fra før: avkrysningen står (Stripes egen tekst), og ingen egen tekst i det hele tatt');
  p = checkoutParams(Object.assign({}, base, {managed:true, tax:false, box:false, email:'a@b.no'}));
  t.eq([p.customer_email, !!(p.payment_intent_data && 'receipt_email' in p.payment_intent_data)], ['a@b.no', false],
    'Managed Payments: adressen fylt inn, men ingen receipt_email (Stripe sender kvitteringen selv og avviser feltet)');
  p = checkoutParams(Object.assign({}, base, {managed:false, tax:false, box:false, email:'a@b.no'}));
  t.eq([p.customer_email, p.payment_intent_data && p.payment_intent_data.receipt_email], ['a@b.no', 'a@b.no'],
    'uten Managed Payments: kvitteringen sendes alltid til adressen, som før');
  p = checkoutParams(Object.assign({}, base, {managed:false, tax:false, box:false}));
  t.eq(['consent_collection' in p, !!(p.custom_text && p.custom_text.submit), !!(p.custom_text && p.custom_text.terms_of_service_acceptance)], [false, true, false],
    'uten Managed Payments, samtykket fra kjøpsknappen: teksten ved betalingsknappen, ingen avkrysning');
  t.eq([p.line_items[0].price_data.currency, p.line_items[0].price_data.unit_amount, p.line_items[0].price_data.product_data.tax_code, p.line_items[0].price_data.tax_behavior],
    ['nok', 4900, 'txcd_10201001', 'inclusive'], 'Managed Payments: prisen er fortsatt kroner med MVA (Stripe viser den i kundens valuta), og varen har en skattekode Managed Payments tar');

  p = checkoutParams(Object.assign({}, base, {en:true, managed:true, back:checkoutBack('https://thecoldbluegame.com/', true)}));
  t.eq([p.locale, p.line_items[0].price_data.product_data.name, p.success_url], ['en', '10 luck', 'https://thecoldbluegame.com/?kjop={CHECKOUT_SESSION_ID}'], 'kjøp fra thecoldbluegame.com: engelsk side, og tilbake dit');

  p = checkoutParams(Object.assign({}, base, {hop:true, min:42, managed:true}));
  t.eq([p.line_items[0].price_data.product_data.name, typeof p.expires_at, p.expires_at - Math.floor(Date.now() / 1000) <= 31 * 60], ['10 haill (42 min)', 'number', true], 'hopp: minuttene i navnet og siden går ut etter 31 minutter');

  p = checkoutParams(Object.assign({}, base, {en:true, managed:false}));
  t.eq(/thecoldbluegame\.com\/terms\.html#s7/.test(p.custom_text.terms_of_service_acceptance.message), true, 'avkrysningen på engelsk lenker til de engelske vilkårene');
  t.eq(checkoutBack('https://thecoldbluegame.com/', true), 'https://thecoldbluegame.com/', '.com tilbake til .com');
  t.eq(checkoutBack('https://www.thecoldbluegame.com/index-en.html?x=1', false), 'https://www.thecoldbluegame.com/index-en.html', 'www.thecoldbluegame.com med sti: tilbake dit, uten spørringen');
  t.eq(checkoutBack('https://detstorebla.no/', true), 'https://detstorebla.no/', 'engelsk på detstorebla.no: tilbake til detstorebla.no');
  t.eq(checkoutBack('', true), 'https://thecoldbluegame.com/', 'engelsk uten side: til thecoldbluegame.com');
  t.eq(checkoutBack('', false), 'https://detstorebla.no/', 'norsk uten side: til detstorebla.no');
  t.eq(checkoutBack('https://evil.example/', false), 'https://detstorebla.no/', 'en side som ikke er spillets: aldri dit');
  t.eq(checkoutBack('not a url', true), 'https://thecoldbluegame.com/', 'ugyldig adresse: språkets side');
}
