// The starter pack is sold once per account (Jonas 21.12.2026, after Codex paid two pages opened at once on one account in a local
// PostgreSQL: 98 kr and the content twice): what a request for its page gets (supabase/functions/_shared/forstekjop.mjs firstPage).
import { firstPage } from '../../supabase/functions/_shared/forstekjop.mjs';

export default async function (t){
  // One starter pack per account (Jonas 21.12.2026; firstPage, and the index purchases_first_open that tests/sqltest.py checks in a
  // real PostgreSQL): two devices that ask for a page get one page, which Stripe lets be paid once. A Stripe and a database that keep
  // what the real ones keep: a session is open, complete or expired, paid only while open; the account has one open purchase at a
  // time (the insert says 'taken'); a purchase is booked as paid once. Every call gives way first, so two requests run in between each
  // other as two devices do
  const world = () => {
    const W = {ses:new Map(), rows:[], n:0, charges:0, packs:0, down:false, noExpire:false, dbDown:false, insErr:false, said:[]};   // (insErr: what the insert answers instead of writing)
    const tick = () => Promise.resolve();
    W.pay = sid => { const s = W.ses.get(sid); if (!s || s.status !== 'open') return false; Object.assign(s, {status:'complete', payment_status:'paid', url:null, payment_intent:{id:'pi_' + sid, latest_charge:{refunded:false, amount_refunded:0, disputed:false}}}); W.charges++; return true; };
    W.book = sid => { const r = W.rows.find(x => x.id === sid); if (!r || !['open', 'failed', 'expired'].includes(r.status)) return false; r.status = 'paid'; W.packs++; return true; };   // (shop_paid)
    W.end = (sid, st) => { const r = W.rows.find(x => x.id === sid); if (r && r.status === 'open') r.status = st; };   // (shop_ended)
    W.live = () => [...W.ses.values()].filter(s => s.status === 'open').map(s => s.id);
    W.o = () => ({
      open: async () => { await tick(); if (W.dbDown) throw new Error('db'); const r = W.rows.find(x => x.status === 'open'); return r ? r.id : null; },
      retrieve: async sid => { await tick(); if (W.down) throw new Error('stripe is down'); return Object.assign({}, W.ses.get(sid)); },
      create: async () => { await tick(); const id = 'cs_test_' + (++W.n), s = {id, status:'open', payment_status:'unpaid', url:'https://pay.example/' + id}; W.ses.set(id, s); return Object.assign({}, s); },
      insert: async s => { await tick(); if (W.insErr) return W.insErr; if (W.rows.some(x => x.status === 'open')) return 'taken'; W.rows.push({id:s.id, status:'open'}); return 'ok'; },
      expire: async sid => { await tick(); if (W.noExpire) throw new Error('stripe would not'); const s = W.ses.get(sid); if (s.status !== 'open') throw new Error('not open'); s.status = 'expired'; s.url = null; },
      ended: async sid => { await tick(); W.end(sid, 'expired'); },
      paid: async s => { await tick(); W.book(s.id); },
      say: m => W.said.push(m),
    });
    return W;
  };
  { // two devices at once: one page for both, one purchase, and the page made for nothing run out; paid once, whoever pays
    const W = world(), [a, b] = await Promise.all([firstPage(W.o()), firstPage(W.o())]);
    t.eq([a.url === b.url && !!a.url, a.sid === b.sid, W.rows.length, W.n, W.live().length], [true, true, 1, 2, 1], 'to enheter samtidig: begge får det samme betalingsvinduet, ett kjøp er skrevet, og vinduet som ble laget til overs er utløpt hos Stripe');
    t.eq([W.pay(a.sid), W.pay(b.sid), [...W.ses.keys()].map(W.pay).some(Boolean), W.charges], [true, false, false, 1], 'to enheter samtidig: vinduet kan betales én gang, og ingen av vinduene kan betales etterpå: én belastning');
    const c = await firstPage(W.o());   // (the webhook not come: a third request books it and gets no page)
    t.eq([c.stop, c.url, W.packs, W.n, W.book(a.sid), W.book(a.sid), W.packs], ['paid', undefined, 1, 2, false, false, 1], 'betalt, bekreftelsen forsinket: neste forespørsel bokfører kjøpet og får ikke noe nytt vindu; bekreftelsen som kommer etterpå, og en gang til, endrer ingenting: én pakke');
  }
  { // three at once, and the page made for nothing cannot be run out at Stripe: it is still handed out to nobody
    const W = world(); W.noExpire = true;
    const r = await Promise.all([firstPage(W.o()), firstPage(W.o()), firstPage(W.o())]), urls = [...new Set(r.map(x => x.url))];
    t.eq([urls.length, urls[0] === 'https://pay.example/' + W.rows[0].id, W.rows.length, r.filter(x => x.made).length, W.said.filter(m => /^expire/.test(m)).length], [1, true, 1, 1, 2],
      'tre samtidig, og Stripe vil ikke utløpe de to til overs: alle får likevel det ene vinduet kjøpet er skrevet for, og de to andre deles aldri ut');
  }
  { // left (cancelled) and asked for again: the same page, nothing new made; run out at Stripe before the webhook: a new page
    const W = world(), a = await firstPage(W.o()), b = await firstPage(W.o());
    t.eq([a.made, b.made, b.url === a.url, W.n, W.rows.length], [true, false, true, 1, 1], 'avbrutt og prøvd igjen: det samme vinduet, ikke et nytt');
    W.ses.get(a.sid).status = 'expired'; W.ses.get(a.sid).url = null;
    const c = await firstPage(W.o());
    t.eq([c.made, c.url !== a.url && !!c.url, W.rows.map(x => x.status), W.live()], [true, true, ['expired', 'open'], [c.sid]], 'utløpt hos Stripe (webhooken ikke kommet): det gamle kjøpet bokføres som utløpt, og et nytt vindu lages, det eneste som er åpent');
    W.end(c.sid, 'failed'); W.ses.get(c.sid).status = 'complete';   // (a payment that failed, told by the webhook)
    const d = await firstPage(W.o());
    t.eq([d.made, W.live(), W.pay(d.sid), W.book(d.sid), W.charges, W.packs], [true, [d.sid], true, true, 1, 1], 'etter en betaling som feilet: et nytt vindu, betalt og levert én gang');
  }
  { // paid by a way that confirms later, a charge that cannot be read, Stripe down, the database down: no page, and none made
    for (const [why, set, want] of [
      ['betaling som bekreftes senere', W => Object.assign(W.ses.get('cs_test_1'), {status:'complete', payment_status:'unpaid', url:null}), 'wait'],
      ['betalt, men belastningen kan ikke leses', W => Object.assign(W.ses.get('cs_test_1'), {status:'complete', payment_status:'paid', url:null, payment_intent:'pi_1'}), 'wait'],
      ['betalt og refundert', W => Object.assign(W.ses.get('cs_test_1'), {status:'complete', payment_status:'paid', url:null, payment_intent:{id:'pi_1', latest_charge:{refunded:true, amount_refunded:4900}}}), 'wait'],
      ['Stripe svarer ikke', W => { W.down = true; }, 'unavailable'],
      ['databasen svarer ikke', W => { W.dbDown = true; }, 'unavailable']]){
      const W = world(); await firstPage(W.o()); set(W);
      const r = await firstPage(W.o());
      t.eq([r.stop, r.url, W.n, W.packs, W.rows.filter(x => x.status === 'open').length], [want, undefined, 1, 0, 1], why + ': ikke noe vindu, og ikke noe nytt laget ved siden av det som står');
    }
    const W = world(); W.insErr = 'error';
    const r = await firstPage(W.o());
    t.eq([r.stop, r.url, W.live(), W.rows.length], ['unavailable', undefined, [], 0], 'kjøpet kan ikke skrives: vinduet deles ikke ut, og utløpes hos Stripe');
    // (the account paid between the price and the purchase: the database refuses the purchase, purchases_first_only)
    const V = world(); V.insErr = 'first';
    const v = await firstPage(V.o());
    t.eq([v.stop, v.url, V.live(), V.rows.length, V.n], ['first', undefined, [], 0, 1], 'kontoen har betalt i mellomtiden (databasen nekter kjøpet): vinduet deles ikke ut og utløpes hos Stripe, og det prøves ikke på nytt');
  }
}
