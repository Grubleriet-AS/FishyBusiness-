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
export const AUDIT_TOL = 2;   // kroner: the balance is rounded, the cash of an old save may carry øre

export function auditSave(o){
  const L = Array.isArray(o && o.ledger) ? o.ledger : [], Y = o && o.stats && o.stats.y && typeof o.stats.y === 'object' ? o.stats.y : {}, num = v => typeof v === 'number' && isFinite(v);
  const cash = num(o && o.cash) ? o.cash : null, breaks = [];
  if (cash == null) return {ok:false, why:'no cash', cash:null, drift:null, breaks, n:L.length};
  for (let i = 1; i < L.length; i++){ const a = L[i - 1], b = L[i]; if (!a || !b || !num(a.bal) || !num(b.bal) || !num(b.kr)) continue;
    const jump = b.bal - a.bal - b.kr; if (Math.abs(jump) > AUDIT_TOL) breaks.push({i, t:num(b.t) ? b.t : null, jump:Math.round(jump), bal:Math.round(b.bal)}); }
  // (the cash after the last posting: written in and saved before anything was booked)
  const last = L[L.length - 1]; if (last && num(last.bal)){ const jump = cash - last.bal; if (Math.abs(jump) > AUDIT_TOL) breaks.push({i:L.length, t:num(o.t) ? o.t : null, jump:Math.round(jump), bal:Math.round(cash), tail:true}); }
  let booked = 0; for (const y in Y){ const R = Y[y]; if (!R || typeof R !== 'object') continue; for (const k in R) if (k[0] !== '_' && num(R[k])) booked += R[k]; }   // (_tax, _dep: sums that move no money)
  return {ok:true, cash:Math.round(cash), drift:Math.round(cash - booked), breaks, up:breaks.filter(b => b.jump > 0).reduce((a, b) => a + b.jump, 0), n:L.length, t:num(o.t) ? Math.round(o.t) : null};
}

// the save as it is stored: «KYST2:» and the gzipped JSON in base64 (ui/02-format-state.js); anything else cannot be read
export async function auditCode(code){
  if (typeof code !== 'string' || !code.startsWith('KYST2:')) return {ok:false, why:'format'};
  try {
    const bin = atob(code.slice(6).replace(/-/g, '+').replace(/_/g, '/')), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const txt = await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    return auditSave(JSON.parse(txt));
  } catch (e){ return {ok:false, why:'unreadable'}; }
}
