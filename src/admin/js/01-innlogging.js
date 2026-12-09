// ---------- sign-in: password, then the second factor (enrolled the first time) ----------
function loginView(msg){
  $('#app').innerHTML = '<div id="login"><div class="card"><div class="brand">' + LOGO + '<div><b>Det Store Blå</b><small>Admin</small></div></div><p class="note">Bare for eieren. Logg inn med e-post, passord og totrinnskode.</p>' +
    (msg ? '<p class="warn">' + esc(msg) + '</p>' : '') +
    '<label>E-post</label><input id="em" type="email" autocomplete="username"><label>Passord</label><input id="pw" type="password" autocomplete="current-password">' +
    '<p><button class="p" id="go">Logg inn</button></p></div></div>';
  $('#go').onclick = async () => { try { const s = await auth('token?grant_type=password', {email:$('#em').value, password:$('#pw').value}); keep(s, 0); SES = s; await mfa(); } catch (e){ loginView(e.message); } };
}
async function mfa(){
  const u = await auth('user', null, SES.access_token), f = (u.factors || []).find(x => x.factor_type === 'totp' && x.status === 'verified');
  let id = f && f.id, qr = '';
  // the issuer is the name the authenticator app shows: without it Supabase takes the project's Site URL, which is localhost:3000 until
  // someone sets it (Magnus 09.12.2026: 1Password saved the code under localhost). The address tells the live and the test site apart
  if (!id){ const en = await auth('factors', {factor_type:'totp', friendly_name:'Det Store Blå admin ' + Date.now(), issuer:location.hostname}, SES.access_token); id = en.id;
    qr = '<p class="note">Første gang: skann koden med en autentiseringsapp (for eksempel Google Authenticator eller 1Password), og skriv inn de seks sifrene.</p><div style="background:#fff;padding:8px;border-radius:8px;width:max-content">' + (en.totp.qr_code.startsWith('data:') ? '<img src="' + en.totp.qr_code + '" width="180" height="180" alt="QR">' : en.totp.qr_code) + '</div><p class="note">Eller skriv inn: <code>' + esc(en.totp.secret) + '</code></p>'; }
  $('#app').innerHTML = '<div id="login"><div class="card"><h1 style="font:600 22px Georgia,serif;margin:0 0 8px">Totrinnskode</h1>' + qr +
    '<label>Kode fra appen</label><input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6"><p><button class="p" id="ok">Bekreft</button></p><p class="warn" id="err"></p></div></div>';
  $('#ok').onclick = async () => { try { const ch = await auth('factors/' + id + '/challenge', {}, SES.access_token);
    const s = await auth('factors/' + id + '/verify', {challenge_id:ch.id, code:$('#code').value.trim()}, SES.access_token); keep(s, Date.now()); load(); } catch (e){ $('#err').textContent = e.message; } };
}

