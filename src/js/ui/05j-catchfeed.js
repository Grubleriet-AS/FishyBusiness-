// ---------- «Kystlys» U4: the catch as it comes over the rail (docs/planer/ui-redesign.md, 04.11.2026) ----------
// Spilltest 2 and the UI review: the catch, the heart of the game, showed only as «Dekk: 6 kg» in the status line and as the hold's
// figure rising. Each fish that comes aboard (core/05-vessels.js addCatch calls catchFeed) gives a small instrument card at the right,
// over the sea: the species, the weight and what it is worth at the nearest plant today; the same species within a moment shares a card
// (the jig brings several a minute). Over the cards a line with what this spot gives: kg so far and kg an hour, the figure that says why
// one trip differs from the next. Nothing shows while the game plays the time away (catchUp: many fish in one interval are a summary
// at most), while the page is hidden, or under the phone, the book, a dialog or the pub.
const CFEED = (() => {
  let el = null, buf = [], cards = [], last = 0;
  const L = (no, en) => S.lang === 'no' ? no : en;
  const SPC = {torsk:'#d9a35b', hyse:'#7aa6c9', sei:'#7c8f99', lyr:'#9bbf6a', lange:'#c48bb5', brosme:'#8f7a5e', uer:'#e2584f', kveite:'#e7d3a1', blakveite:'#6d86c9', snabeluer:'#d9705a', krabbe:'#e0793d', kongekrabbe:'#c4452f', steinbit:'#a39a8a'};
  function mk(){ el = document.createElement('div'); el.id = 'catchFeed'; el.setAttribute('aria-live', 'polite'); document.getElementById('app').appendChild(el); }
  function shown(){
    if (document.hidden || typeof SIMREADY === 'undefined' || !SIMREADY) return false;
    if (typeof PHONE !== 'undefined' && PHONE.isOpen()) return false;
    if (typeof BOOK !== 'undefined' && BOOK.isOpen()) return false;
    const m = document.getElementById('modal'); if (m && !m.hidden) return false;
    return document.body.classList.contains('v3d') && !document.body.classList.contains('in-pub') && !document.body.classList.contains('in-naust');
  }
  function worth(sp, kg){ try { const q = plantsNear(S.boat.pos, 1)[0]; return q ? Math.round(price(q.pt, sp, S.t / 60) * kg) : null; } catch (e){ return null; } }
  // who: the name of another boat in the company that took it (core/05-vessels.js addCatch); null for the boat you follow
  const esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  function add(sp, kg, who){ buf.push({sp, kg, who:who == null ? null : who, t:performance.now()}); }
  // a new record (core/09b-records.js recCatch): marked on the species' card, which stays a little longer (spilltest 3, U4)
  function rec(sp, kg){ tick(); const now = performance.now(); let c = cards.find(z => z.sp === sp && !z.who && now - z.t < 4200); if (!c){ c = {sp, n:0, kg:0, t:now}; cards.push(c); } c.rec = kg; c.t = now + 2500; }
  // a haill switched on while fishing starts the rate over (tilbakemelding #1606): the rate was the kilos an hour since the boat came to
  // the place, so a haill switched on after hours there moved it only a little, and 100 % or 200 % showed as no change. hk: the haill
  // aboard as last seen (type and minute; undefined till the first tick, so a game opened with a haill on keeps the place's count);
  // hb: where the rate starts over, for that spell on the place only. Watched by the feed's own clock alone, also while the phone it is switched on
  // in is open: a record draws the feed too (rec), from the core, where S.fsess can be another boat's (onVessel)
  let hk, hb = null;
  function luckSeen(){ if (typeof SIMREADY === 'undefined' || !SIMREADY || !S) return; const fs = S.fsess, k = S.haill ? S.haill.type + '@' + S.haill.t0 : '';
    if (hk !== undefined && k && k !== hk && fs) hb = {fs, t:S.t, kg:fs.kg}; hk = k; }
  function rate(){
    const fs = S.fsess, b = S.boat; if (!fs || b.status !== 'fishing') return '';
    const z = hb && hb.fs === fs ? hb : {t:fs.t0, kg:0}, h = (S.t - z.t) / 60; if (h < 0.08) return '';
    // only the rate (Jonas 06.11.2026, Tony's test: «Fjern HER, vis kun kg/t»): the kg so far are in the hold gauge and the strip
    return '<div class="cf-rate"><b>' + fmt((fs.kg - z.kg) / h, 0) + L(' kg/t', ' kg/h') + '</b></div>';
  }
  function tick(){
    if (!el) mk();
    const now = performance.now();
    if (buf.length){
      // a burst (the time played away, a fast clock) is a summary card, never a stream
      // by species (spilltest 3, F5: a pot haul said «115 fisk», a net haul named no species): the three largest, the rest in one card
      if (buf.length > 24){ buf = buf.filter(x => !x.who); const by = {}; for (const x of buf){ const z = by[x.sp] = by[x.sp] || {sp:x.sp, n:0, kg:0, t:now}; z.n++; z.kg += x.kg; }
        const all = Object.values(by).sort((a, c) => c.kg - a.kg), top = all.slice(0, all.length > 4 ? 3 : 4), rest = all.slice(top.length);
        cards = cards.filter(c => c.sp === null || !by[c.sp]); for (const z of top) cards.push(z);
        if (rest.length) cards.push({sp:null, n:rest.reduce((a, z) => a + z.n, 0), kg:rest.reduce((a, z) => a + z.kg, 0), m:rest.length, t:now}); }
      else for (const x of buf){ const c = cards.find(c => c.sp === x.sp && (c.who || null) === x.who && now - c.t < 1800); if (c){ c.n++; c.kg += x.kg; c.t = now; } else cards.push({sp:x.sp, n:1, kg:x.kg, t:now, who:x.who}); }
      buf = [];
    }
    cards = cards.filter(c => now - c.t < 4200).slice(-4);
    const on = shown(), h = !on ? '' : rate() + cards.map(c => {
      if (!c.sp) return '<div class="cf-c"><i style="background:#8fd3ff"></i><b>' + c.n + ' ' + L('av ' + c.m + ' andre arter', 'of ' + c.m + ' other species') + '</b><span>' + fmt(c.kg, 1) + ' kg</span></div>';
      const v = c.who ? null : worth(c.sp, c.kg), nm = (c.who ? esc(c.who) + ': ' : '') + spName(c.sp);   // (another boat's card: her name, and no price from where you are)
      return '<div class="cf-c' + (now - c.t < 400 ? ' new' : '') + '"><i style="background:' + (SPC[c.sp] || '#8fd3ff') + '"></i><b>' + (c.n > 1 ? c.n + ' × ' : '') + nm + '</b><span>' + (c.n ? fmt(c.kg, 1) + ' kg' + (v ? ' · ' + L('ca. ', 'c. ') + kr(v) : '') : '') + '</span>' + (c.rec ? '<em class="cf-rec">' + L('Ny rekord · ', 'New record · ') + fmt(c.rec, 1) + ' kg</em>' : '') + '</div>';
    }).join('');
    const key = h && h + innerWidth + 'x' + innerHeight + document.body.className;   // (a turn of the phone or a panel shut fits the list again)
    if (key !== last){ last = key; el.innerHTML = h; el.hidden = !h; if (h) fit(); }
  }
  // the list keeps to its corner (tilbakemelding #1557): on a phone the four cards and the rate stood up to the middle of the picture, over
  // the boat in portrait, and in landscape up over the camera, film and shop buttons and off the top; the oldest cards give way first, and
  // the newest card always stays. In portrait the boat stands in the middle, so the list stays in the lowest 40 %. The kg an hour never
  // goes (tilbakemelding #1604: on a shorter phone the line went with every fish): with no room for its own line it is a line in the
  // newest card, and never under the compass band or the buttons at the top
  function fit(){
    const r0 = el.getBoundingClientRect(); if (!r0.height) return;
    let hard = 0, n;
    for (const id of ['compass3d', 'camBtn', 'kinoBtn', 'kbBtn']){ const q = document.getElementById(id)?.getBoundingClientRect(); if (q && q.height && q.left < r0.right && q.right > r0.left) hard = Math.max(hard, q.bottom + 8); }
    const top = Math.max(hard, innerHeight > innerWidth ? innerHeight * 0.6 : 0), Y = () => el.getBoundingClientRect().top;
    while (Y() < top && (n = el.querySelectorAll('.cf-c')).length > 1) n[0].remove();
    const rt = el.querySelector('.cf-rate'); if (!rt || Y() >= top) return;
    rt.remove(); const c = el.querySelector('.cf-c'); if (!c) return;
    const em = document.createElement('em'); em.className = 'cf-rin'; em.textContent = rt.textContent; c.appendChild(em); if (Y() < hard) em.remove();
  }
  setInterval(() => { luckSeen(); tick(); }, 400);
  return {add, rec, get cards(){ return cards.slice(); }};
})();
function catchFeed(sp, kg, who){ CFEED.add(sp, kg, who); }
function catchRec(sp, kg){ CFEED.rec(sp, kg); }
