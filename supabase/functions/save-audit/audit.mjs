// The books of a save, read on the server (steg 176, 30.11.2026; Jonas: «det er jævlig viktig at vi fanger opp folk som prøver å endre
// spillet i konsollen, selv med små beløp»). Plain JavaScript without imports, so the Edge Function (Deno) and the unit test (Node) run
// the same lines.
//
// Every krone that moves in the game goes through bookAll (core/03-simulation.js): the cash, a posting in S.ledger with the balance
// after it (the last 250), and the year's sum per category in S.stats.y. So two things hold in a save nobody has written in:
//   the chain   each posting's balance is the one before plus its own kroner, and the cash is the last balance
//   the drift   the cash less everything ever booked is what the game started with, and never changes
// Twelve accounts read 27.11.2026 had no break and a drift of exactly 2 000 kr (eleven; the twelfth is from before the books). The
// account that wrote 777 777 777 kr into its save 30.11.2026 had three breaks, the first of 3 722 kr, and a drift 777 658 416 kr higher.
// A break in the chain is a proof whatever its size; the drift is held by the server against the one it read last (a new game or a
// save from before the books has another, and only a rise is a breach).
export const AUDIT_TOL = 2, AUDIT_MAX = 9e14, AUDIT_BYTES = 12e6;   // kroner: the balance is rounded, the cash of an old save may carry øre
// (the categories of the money between the current account and the savings and the tax account: ACCT in core/03-simulation.js)
export const BANK_ACCT = ['spare', 'skattekonto'];

export function auditSave(o){
  const L = Array.isArray(o && o.ledger) ? o.ledger : [], Y = o && o.stats && o.stats.y && typeof o.stats.y === 'object' ? o.stats.y : {}, num = v => typeof v === 'number' && isFinite(v);
  const cash = num(o && o.cash) ? o.cash : null, breaks = [];
  if (cash == null) return {ok:false, why:'no cash', cash:null, drift:null, breaks, n:L.length};
  if (Math.abs(cash) > AUDIT_MAX) return {ok:false, why:'range', breaks:[], n:L.length};   // (a number no account in the database can hold)
  for (let i = 1; i < L.length; i++){ const a = L[i - 1], b = L[i]; if (!a || !b || !num(a.bal) || !num(b.bal) || !num(b.kr)) continue;
    const jump = b.bal - a.bal - b.kr; if (Math.abs(jump) > AUDIT_TOL) breaks.push({i, t:num(b.t) ? Math.round(b.t) : null, jump:Math.round(Math.max(-AUDIT_MAX, Math.min(AUDIT_MAX, jump))), bal:Math.round(b.bal)}); }
  // (the cash after the last posting: written in and saved before anything was booked)
  const last = L[L.length - 1]; if (last && num(last.bal)){ const jump = cash - last.bal; if (Math.abs(jump) > AUDIT_TOL) breaks.push({i:L.length, t:null, jump:Math.round(Math.max(-AUDIT_MAX, Math.min(AUDIT_MAX, jump))), bal:Math.round(cash), tail:true}); }   // (no time: the same break is the same while it is the last)
  let booked = 0, bankBooked = 0; for (const y in Y){ const R = Y[y]; if (!R || typeof R !== 'object') continue; for (const k in R) if (k[0] !== '_' && num(R[k])){ booked += R[k]; if (BANK_ACCT.includes(k)) bankBooked += R[k]; } }   // (_tax, _dep: sums that move no money)
  if (!isFinite(booked) || Math.abs(booked) > AUDIT_MAX) return {ok:false, why:'range', breaks:[], n:L.length};
  // the savings and the tax account (15.12.2026): every krone into or out of them is booked in their own category with the sign of the
  // current account (bankMove, taxPay and the savings' interest in core/03-simulation.js), so what they hold plus everything booked
  // to them is 0 for a game that began with the books, and never changes. The cash's chain above never sees them: 4.5 million written
  // into the savings 11.12.2026 left the cash and its chain as they were
  // (a bank no account can hold does not leave the cash unread: the drift is held at AUDIT_MAX, which is a mark like any other)
  const B = o.bank && typeof o.bank === 'object' ? o.bank : {}, bv = k => num(B[k]) ? B[k] : 0, cl = v => isFinite(v) ? Math.max(-AUDIT_MAX, Math.min(AUDIT_MAX, v)) : 0;
  const bank = cl(bv('spare') + bv('skatt')), bdrift = cl(bank + cl(bankBooked));
  return {ok:true, books:!!(o.stats && o.stats.y && typeof o.stats.y === 'object'), cash:Math.round(cash), drift:Math.round(cash - booked), bank:Math.round(bank), bdrift:Math.round(bdrift),
    breaks, up:breaks.filter(b => b.jump > 0).reduce((a, b) => a + b.jump, 0), n:L.length, t:num(o.t) ? Math.round(o.t) : null};
}

// the save as it is stored: «KYST2:» and the gzipped JSON in base64 (ui/02-format-state.js); anything else cannot be read
export async function auditCode(code){
  if (typeof code !== 'string' || !code.startsWith('KYST2:')) return {ok:false, why:'format'};
  try {
    const bin = atob(code.slice(6).replace(/-/g, '+').replace(/_/g, '/')), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    // (unpacked in pieces and stopped at AUDIT_BYTES: a real save is about a megabyte, and a packed bomb must not take the memory)
    const rd = new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip')).getReader(), parts = []; let size = 0;
    for (;;){ const {done, value} = await rd.read(); if (done) break; size += value.length; if (size > AUDIT_BYTES){ try { await rd.cancel(); } catch (e){} return {ok:false, why:'size'}; } parts.push(value); }
    const all = new Uint8Array(size); let at = 0; for (const c of parts){ all.set(c, at); at += c.length; }
    const txt = new TextDecoder().decode(all);
    return auditSave(JSON.parse(txt));
  } catch (e){ return {ok:false, why:'unreadable'}; }
}

// one round: the waiting saves are read until none wait, or until reading them has taken ROUND_AUDIT_MS, or the round ROUND_WALL_MS.
// The reading is CPU (unpacking and parsing), which the runtime stops at about two seconds a call; a round bounded by 40 s of the wall
// clock alone was stopped so in 109 of 156 rounds a day (#511). What is left waits for the next round (audit_next picks it again).
// io: now() in ms, next(n) the next saves, audit(data) the answer for one, done(row, answer) what the database made of it
export const ROUND_AUDIT_MS = 1000, ROUND_WALL_MS = 30000, ROUND_BATCH = 6;
export async function auditRound(io){
  const t0 = io.now(); let spent = 0, read = 0, whole = 0, marked = 0, back = 0, unread = 0, more = false;
  rounds: for (;;){
    const rows = await io.next(ROUND_BATCH);
    if (!rows || !rows.length) break;
    for (const r of rows){
      if (spent >= ROUND_AUDIT_MS || io.now() - t0 >= ROUND_WALL_MS){ more = true; break rounds; }
      const a = io.now(), res = await io.audit(r.data); spent += io.now() - a;
      const out = await io.done(r, res);
      read++; if (!res.ok || (out && out.read === false)) unread++; else if (out && out.whole) whole++; else if (out && out.ok){ marked++; if (out.restore === 'ok') back++; }
    }
    if (rows.length < ROUND_BATCH) break;
  }
  return {read, whole, marked, back, unread, more};
}
