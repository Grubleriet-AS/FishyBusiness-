// The keyed hash of an e-mail address for the list of closed accounts (steg 180 U2, 01.12.2026; docs/planer/utestenging.md,
// supabase/migrations/20261201210000_utestenging_epost.sql). The same file in the Edge Functions (save-audit, account-delete) and in
// the unit test (tests/unit/epost.test.mjs).
//
// A hash made to know the same address again is personal data (GDPR recital 26), and a plain SHA-256 of an address is found again with
// a list of addresses: so HMAC-SHA-256 with a secret key (BAN_HMAC_KEY, set by Jonas, never in the repository), hex. The address is
// normalised first so the same mailbox gives the same hash: lower case, no spaces, the «+tag» left out, and for Gmail the dots too
// (they all reach the same mailbox). Nothing else is kept: the address itself never leaves the function.

export function epostNorm(e){
  const s = String(e == null ? '' : e).trim().toLowerCase();
  const at = s.lastIndexOf('@'); if (at < 1 || at === s.length - 1) return '';
  let local = s.slice(0, at), dom = s.slice(at + 1);
  if (dom === 'googlemail.com') dom = 'gmail.com';
  const plus = local.indexOf('+'); if (plus >= 0) local = local.slice(0, plus);
  if (dom === 'gmail.com') local = local.replace(/\./g, '');
  return local ? local + '@' + dom : '';
}

// hex of HMAC-SHA-256(key, normalised address); null with no key or no address
export async function epostHmac(key, e){
  const n = epostNorm(e); if (!key || !n) return null;
  const enc = new TextEncoder(), k = await crypto.subtle.importKey('raw', enc.encode(String(key)), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(n)));
  return Array.from(sig, b => b.toString(16).padStart(2, '0')).join('');
}

// the address of a WorkOS user (the player's id is the WorkOS id, «user_…»); null for a guest, a user that is gone, or no key
export async function workosEpost(apiKey, id){
  if (!apiKey || !/^user_[A-Za-z0-9]+$/.test(String(id || ''))) return null;
  const r = await fetch('https://api.workos.com/user_management/users/' + id, {headers: {Authorization: 'Bearer ' + apiKey}});
  if (r.status === 404) return null;
  if (!r.ok) throw new Error('workos ' + r.status);
  const u = await r.json(); return u && typeof u.email === 'string' ? u.email : null;
}
