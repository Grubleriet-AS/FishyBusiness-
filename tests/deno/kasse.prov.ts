// The real shop-checkout handler run in Deno against a pretend Stripe and a pretend Supabase: no network, no keys, no payments
// (Jonas 21.12.2026: «Bruk lokale tester eller testmodus. Ingen ekte betalinger»). What the function asks of each, and what it answers
// the game, for a product sold once per account (the starter pack: supabase/functions/_shared/forstekjop.mjs) and for any other product.
// The database's own rules are checked against a real PostgreSQL in tests/sqltest.py («Startpakken:»); the pretend database here keeps
// the same two (one open starter pack per account: 23505; none after a paid purchase: «not a first purchase»), and the slot (Stripe
// asked about a purchase once in 3 s: shop_first_slot; W.t is its clock in seconds).
//
//   DENO_NO_PACKAGE_JSON=1 npx -y deno@2 run --no-lock --allow-env --allow-net --allow-read tests/deno/kasse.prov.ts
//
// Prints OK and FEIL lines and their sum. Not in tests/run.py: the tests' machines have no Deno. Run it when shop-checkout is changed.
const SB = 'https://sb.example', out: string[] = [];
const ok = (c: boolean, what: string, got?: unknown) => { out.push((c ? 'OK   ' : 'FEIL ') + what + (got === undefined ? '' : '  ' + JSON.stringify(got))); };
type Ses = {id: string, object: string, url: string | null, status: string, payment_status: string, payment_intent?: unknown};
const W = {ses: new Map<string, Ses>(), rows: [] as {id: string, player_id: string, product_id: string, status: string, paid_at: string | null, at?: number}[], n: 0, t: 0, calls: [] as string[], quoteFirst: false, trigFirst: false, noExpire: false, insLost: false};
const J = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {'Content-Type': 'application/json', 'request-id': 'req_x'}});
const PID = 'user_1';
globalThis.fetch = (async (input: Request | URL | string, init?: RequestInit) => {
  const req = input instanceof Request ? input : new Request(String(input), init), u = new URL(req.url), body = req.method === 'GET' ? '' : await req.text();
  await Promise.resolve();
  if (u.origin === 'https://api.stripe.com'){
    const m = /^\/v1\/checkout\/sessions(?:\/([^/]+))?(\/expire)?$/.exec(u.pathname);
    if (!m) return J({error: {type: 'invalid_request_error', message: 'no such path ' + u.pathname}}, 404);
    if (!m[1] && req.method === 'POST'){ const id = 'cs_test_' + 'a'.repeat(10) + (++W.n), s = {id, object: 'checkout.session', url: 'https://checkout.stripe.example/' + id, status: 'open', payment_status: 'unpaid'}; W.ses.set(id, s); W.calls.push('stripe create'); return J(s); }
    const s = W.ses.get(m[1]!); if (!s) return J({error: {type: 'invalid_request_error', message: 'no such session'}}, 404);
    if (m[2]){ W.calls.push('stripe expire ' + s.id); if (W.noExpire || s.status !== 'open') return J({error: {type: 'invalid_request_error', message: 'not open'}}, 400); s.status = 'expired'; s.url = null; return J(s); }
    W.calls.push('stripe retrieve ' + s.id + (u.search.includes('latest_charge') ? ' +charge' : '')); return J(s);
  }
  if (u.origin === SB){
    const auth = req.headers.get('Authorization') || '';
    if (u.pathname === '/rest/v1/rpc/shop_quote'){ const p = JSON.parse(body).product; W.calls.push('shop_quote ' + p + (auth === 'Bearer user' ? '' : ' (not as the player!)'));
      if (p === 'pakke_start' && (W.quoteFirst || W.rows.some(r => r.player_id === PID && r.paid_at))) return J({code: 'P0001', message: 'not a first purchase', details: null, hint: null}, 400);
      return J(p === 'pakke_start' ? {pid: PID, id: p, name_no: 'Startpakken', name_en: 'The starter pack', price_nok: 49, data: {first: true, items: []}} : {pid: PID, id: p, name_no: 'Turbotrim', name_en: 'Turbo tune', price_nok: 99, data: {give: 'trim'}}); }
    if (u.pathname === '/rest/v1/rpc/shop_first_slot'){ const a = JSON.parse(body); W.calls.push('shop_first_slot ' + a.sid + (auth === 'Bearer service' ? '' : ' (not as the service!)')); const r = W.rows.find(x => x.id === a.sid && x.status === 'open');
      if (!r || (r.at !== undefined && W.t - r.at < 3)) return J(false); r.at = W.t; return J(true); }
    if (u.pathname === '/rest/v1/rpc/shop_ended'){ const a = JSON.parse(body); W.calls.push('shop_ended ' + a.sid + ' ' + a.st); const r = W.rows.find(x => x.id === a.sid); if (r && r.status === 'open') r.status = a.st; return J(null); }
    if (u.pathname === '/rest/v1/rpc/shop_paid'){ const a = JSON.parse(body); W.calls.push('shop_paid ' + a.sid + ' ' + a.pi); const r = W.rows.find(x => x.id === a.sid); const did = !!r && r.status !== 'paid'; if (r && did){ r.status = 'paid'; r.paid_at = 'now'; } return J(did); }
    if (u.pathname === '/rest/v1/purchases' && req.method === 'GET'){ const q = u.searchParams; W.calls.push('purchases open? ' + [q.get('player_id'), q.get('product_id'), q.get('status'), q.get('limit')].join(' '));
      return J(W.rows.filter(r => 'eq.' + r.player_id === q.get('player_id') && 'eq.' + r.product_id === q.get('product_id') && 'eq.' + r.status === q.get('status')).slice(0, 1).map(r => ({id: r.id}))); }
    if (u.pathname === '/rest/v1/purchases' && req.method === 'POST'){ const r = JSON.parse(body); W.calls.push('purchases insert ' + r.id + ' ' + r.product_id + ' ' + r.status + ' ' + JSON.stringify(r.data));
      if (r.product_id === 'pakke_start' && W.rows.some(x => x.player_id === r.player_id && x.product_id === 'pakke_start' && x.status === 'open')) return J({code: '23505', message: 'duplicate key value violates unique constraint "purchases_first_open"', details: null, hint: null}, 409);
      if (r.product_id === 'pakke_start' && (W.trigFirst || W.rows.some(x => x.player_id === r.player_id && x.paid_at))) return J({code: 'P0001', message: 'not a first purchase', details: null, hint: null}, 400);
      W.rows.push({id: r.id, player_id: r.player_id, product_id: r.product_id, status: r.status, paid_at: null});
      if (W.insLost){ W.insLost = false; return J({message: 'upstream timed out'}, 504); }   // (written, and the answer lost)
      return new Response(null, {status: 201}); }
  }
  W.calls.push('?? ' + req.method + ' ' + req.url); return J({message: 'not faked'}, 500);
}) as typeof fetch;
let handler: (req: Request) => Response | Promise<Response> = () => new Response('none');
// deno-lint-ignore no-explicit-any
(Deno as any).serve = (h: (req: Request) => Response | Promise<Response>) => { handler = h; return {finished: Promise.resolve()}; };
for (const [k, v] of [['STRIPE_SECRET_KEY', 'sk_test_x'], ['STRIPE_MANAGED', '1'], ['SUPABASE_URL', SB], ['SUPABASE_ANON_KEY', 'anon'], ['SUPABASE_SERVICE_ROLE_KEY', 'service']]) Deno.env.set(k, v);
await import('../../supabase/functions/shop-checkout/index.ts');
const buy = async (product: string) => { const r = await handler(new Request('https://fn.example/shop-checkout', {method: 'POST', headers: {Authorization: 'Bearer user', 'Content-Type': 'application/json'},
  body: JSON.stringify({product, boat: 'v1', lang: 'no', back: 'https://detstorebla.no/', consent: 'knapp-2026-12-10'})})); return {st: r.status, ...(await r.json())}; };
const live = () => [...W.ses.values()].filter(s => s.status === 'open').map(s => s.id);
const pay = (sid: string) => { const s = W.ses.get(sid)!; if (s.status !== 'open') return false; Object.assign(s, {status: 'complete', payment_status: 'paid', url: null, payment_intent: {id: 'pi_' + sid, latest_charge: {id: 'ch_1', refunded: false, amount_refunded: 0, disputed: false}}}); return true; };

// 1) two devices at once
{ const [a, b] = await Promise.all([buy('pakke_start'), buy('pakke_start')]);
  ok(a.st === 200 && b.st === 200 && a.url === b.url && !!a.url, 'to enheter samtidig: begge får 200 og det samme betalingsvinduet', [a, b]);
  ok(W.n === 2 && live().length === 1 && W.rows.length === 1 && W.rows[0].status === 'open' && a.url.endsWith(W.rows[0].id), 'to enheter samtidig: to vinduer laget hos Stripe, det til overs utløpt, ett kjøp skrevet, og det er vinduet som deles ut', {made: W.n, live: live(), rows: W.rows});
  ok(W.calls.filter(c => /^stripe expire/.test(c)).length === 1 && W.calls.some(c => /purchases insert .* pakke_start open .*"boat":"v1".*"consent"/.test(c)), 'kjøpet er skrevet som åpent med båten og samtykket, og vinduet til overs er bedt utløpt', W.calls.filter(c => /expire|insert/.test(c)));
  // 2) left and asked for again
  W.t += 10; const n0 = W.n, c = await buy('pakke_start');
  ok(c.st === 200 && c.url === a.url && W.n === n0, 'avbrutt og prøvd igjen: det samme vinduet, ikke noe nytt hos Stripe', c);
  // 3) run out at Stripe, the webhook not come
  const old = W.rows[0].id; Object.assign(W.ses.get(old)!, {status: 'expired', url: null});
  W.t += 10; const d = await buy('pakke_start');
  ok(d.st === 200 && d.url !== a.url && W.rows.map(r => r.status).join() === 'expired,open' && live().length === 1 && W.calls.includes('shop_ended ' + old + ' expired'), 'utløpt hos Stripe: det gamle kjøpet bokføres som utløpt (shop_ended), og ett nytt vindu lages', {d, rows: W.rows.map(r => r.status)});
  // 4) paid on the other device, the webhook late
  const cur = W.rows[1].id; pay(cur); W.calls.length = 0;
  const e = await buy('pakke_start');
  ok(e.st === 409 && e.error === 'bought' && !e.url && W.calls.includes('shop_paid ' + cur + ' pi_' + cur) && W.calls.some(c => c === 'stripe retrieve ' + cur + ' +charge') && !W.calls.includes('stripe create'), 'betalt på en annen enhet, bekreftelsen forsinket: 409 bought, kjøpet bokføres (shop_paid) etter at belastningen er lest, og ikke noe nytt vindu', {e, calls: W.calls});
  // 5) after it is paid: shop_quote says no
  W.calls.length = 0; const f = await buy('pakke_start');
  ok(f.st === 409 && f.error === 'first' && !W.calls.some(c => /stripe/.test(c)), 'etter betalingen: shop_quote sier nei, spillet får 409 first, og Stripe spørres ikke', {f, calls: W.calls});
  ok(W.rows.filter(r => r.status === 'paid').length === 1 && live().length === 0, 'til slutt: ett betalt kjøp, og ikke noe vindu åpent hos Stripe', {rows: W.rows.map(r => r.status), live: live()});
}
// 6) the account paid between the price and the purchase: the database refuses the row (the trigger)
{ W.ses.clear(); W.rows.length = 0; W.calls.length = 0; W.trigFirst = true;
  const a = await buy('pakke_start'); W.trigFirst = false;
  ok(a.st === 409 && a.error === 'first' && !a.url && live().length === 0 && W.rows.length === 0 && W.calls.filter(c => c === 'stripe create').length === 1, 'betalt mellom prisen og kjøpet (databasen nekter raden): 409 first, vinduet deles ikke ut og utløpes, og det prøves ikke på nytt', {a, calls: W.calls});
}
// 7) a payment that confirms later, and Stripe that will not answer
{ W.ses.clear(); W.rows.length = 0; const a = await buy('pakke_start'), sid = W.rows[0].id; Object.assign(W.ses.get(sid)!, {status: 'complete', payment_status: 'unpaid', url: null}); W.calls.length = 0;
  const b = await buy('pakke_start');
  ok(a.st === 200 && b.st === 409 && b.error === 'pending' && !W.calls.includes('stripe create') && !W.calls.some(c => /^shop_paid/.test(c)), 'en betaling som bekreftes senere: 409 pending, ikke noe nytt vindu og ingenting bokført', {b, calls: W.calls});
}
// 8) another product: as before, a page per request
{ W.ses.clear(); W.rows.length = 0; W.calls.length = 0;
  const [a, b] = await Promise.all([buy('trim_24'), buy('trim_24')]);
  ok(a.st === 200 && b.st === 200 && a.url !== b.url && W.rows.length === 2 && live().length === 2 && !W.calls.some(c => /open\?|expire|retrieve/.test(c)), 'et vanlig produkt: som før, ett vindu per forespørsel, to kjøp skrevet, og ingen av de nye spørsmålene stilt', {calls: W.calls});
}
// 9) a request sent in a loop: Stripe is asked about the open purchase once, and the others are told to try again (429)
{ W.ses.clear(); W.rows.length = 0; W.calls.length = 0; W.t += 10;
  const a = await buy('pakke_start'), r = await Promise.all(Array.from({length: 10}, () => buy('pakke_start')));
  ok(a.st === 200 && r.filter(x => x.st === 200 && x.url === a.url).length === 1 && r.filter(x => x.st === 429 && x.error === 'unavailable' && !x.url).length === 9
    && W.calls.filter(c => /^stripe retrieve/.test(c)).length === 1 && W.calls.filter(c => c === 'stripe create').length === 1 && !W.calls.some(c => /not as the service/.test(c)),
    'ti forespørsler i samme øyeblikk mot et åpent kjøp: Stripe spørres én gang (shop_first_slot, spurt som tjenesten), én får vinduet, ni får 429 og ikke noe vindu, og ingenting nytt lages', {st: r.map(x => x.st), calls: W.calls.filter(c => /stripe/.test(c))});
  W.t += 10; const b = await buy('pakke_start');
  ok(b.st === 200 && b.url === a.url && W.calls.filter(c => /^stripe retrieve/.test(c)).length === 2, 'noen sekunder senere: Stripe spørres igjen, og det samme vinduet deles ut', b);
}
// 10) the purchase written, and the database's answer lost: the page is the account's open one, handed out and not run out
{ W.ses.clear(); W.rows.length = 0; W.calls.length = 0; W.insLost = true;
  const a = await buy('pakke_start');
  ok(a.st === 200 && !!a.url && W.rows.length === 1 && a.url.endsWith(W.rows[0].id) && live().length === 1 && !W.calls.some(c => /^stripe expire/.test(c)) && W.calls.filter(c => /^purchases open\?/.test(c)).length === 2,
    'kjøpet er skrevet, men svaret fra databasen går tapt: funksjonen spør om kjøpet står, deler ut vinduet og utløper det ikke', {a, calls: W.calls});
}
ok(!W.calls.some(c => /^\?\?/.test(c)), 'ingen kall som liksom-serverne ikke kjente');
console.log(out.join('\n')); console.log(out.filter(l => l.startsWith('OK')).length + ' OK, ' + out.filter(l => l.startsWith('FEIL')).length + ' FEIL');
