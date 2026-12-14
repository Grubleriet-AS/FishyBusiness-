// ===== The handbook's pages in the game (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md) =====
// The pages are files of their own (src/handbok/<id>.json, LES.md there), laid out by the build as handbok.json beside the page and
// fetched here the first time the handbook is opened: the page itself carries none of it, so the start is no heavier. A number in a
// page's text is a mark, filled in from the game's own data when the page is shown (core/18-fakta.js hbTekst, hbTabell).
// OV1 shows them as a group of their own at the top of the handbook app (ui/07c-handbook.js HBUI); OV2 builds the app around them.
const OPPSLAG = (() => {
  let sider = null, laster = null, feilet = false;
  const esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const li = () => S.lang === 'en' ? 1 : 0, L = (no, en) => S.lang === 'en' ? en : no;
  const EMNE = {kvote:['Kvoter og hjemmel', 'Quotas and licences'], redskap:['Redskap', 'Gear'], baater:['Båter', 'Boats'], drift:['Driftsplanen', 'The operations plan'], fisk:['Fisken', 'The fish'],
    mannskap:['Mannskap', 'Crew'], steder:['Steder', 'Places'], okonomi:['Økonomi', 'Money'], sikkerhet:['Sikkerhet og vær', 'Safety and weather'], spillet:['Spillet', 'The game']};
  // the pages, fetched once (the build's version in the address, so a new build never reads an old copy); a fetch that fails can
  // be tried again, and each failure is told to the error list
  function hent(){
    if (sider) return Promise.resolve(sider); if (laster) return laster;
    feilet = false;
    const v = (document.querySelector('meta[name=dsb-version]') || {}).content || 'dev';
    laster = fetch('handbok.json?v=' + encodeURIComponent(v)).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(j => { if (!j || !Array.isArray(j.sider)) throw new Error('not the pages'); sider = j.sider; laster = null; return sider; })
      .catch(e => { feilet = true; laster = null; try { if (typeof cloudErr === 'function') cloudErr('handbok: ' + (e && e.message || e), 'oppslag', '', 'slow'); } catch (e2){} return null; });
    return laster;
  }
  const side = id => (sider || []).find(s => s.id === id) || null;
  const tittel = s => hbTekst(s.tittel[li()], S.lang);
  // every word of a page as the search reads it: the title, the other words, the text with its numbers filled in
  function ordene(s){
    const l = li(), t = [s.tittel[l], s.ord[l].join(' ')];
    for (const b of s.blokker){ if (Array.isArray(b)) t.push(b[l]); else if (b.h) t.push(b.h[l]); else if (b.li) for (const p of b.li) t.push(p[l]); }
    return hbTekst(t.join(' '), S.lang).toLowerCase();
  }
  // the pages that match a search (every one when it is empty), in the order of the file
  function finn(q){ const f = String(q || '').trim().toLowerCase(); return (sider || []).filter(s => !f || ordene(s).includes(f)); }
  // one page as HTML: the paragraphs, headings, lists and tables, the pages beside it, the sources
  function html(id){
    const s = side(id); if (!s) return '';
    const l = li(), T = x => esc(hbTekst(x, S.lang)), h = ['<div class="ph-card hb-side" id="hbs-' + esc(s.id) + '"><small class="hb-emne">' + esc((EMNE[s.emne] || ['', ''])[l]) + '</small><h4>' + T(s.tittel[l]) + '</h4>'];
    for (const b of s.blokker){
      if (Array.isArray(b)) h.push('<p>' + T(b[l]) + '</p>');
      else if (b.h) h.push('<h5>' + T(b.h[l]) + '</h5>');
      else if (b.li) h.push('<ul>' + b.li.map(p => '<li>' + T(p[l]) + '</li>').join('') + '</ul>');
      else if (b.tabell){ const t = hbTabell(b.tabell, S.lang); if (t) h.push('<div class="hb-tw"><div class="hb-ts"><table class="hb-tab"><thead><tr>' + t.hode.map(c => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' +
        t.rader.map(r => '<tr>' + r.map((c, i) => (i ? '<td>' : '<th>') + esc(c) + (i ? '</td>' : '</th>')).join('') + '</tr>').join('') + '</tbody></table></div></div>'); }
    }
    if (s.kilde) h.push('<p class="ph-note">' + esc(L('Kilder: ', 'Sources: ')) + s.kilde.map(p => T(p[l])).join(' · ') + '</p>');
    const se = (s.se || []).map(side).filter(x => x);
    if (se.length) h.push('<h5>' + esc(L('Se også', 'See also')) + '</h5>' + se.map(x => '<button class="hb-s" data-pa="hbside" data-id="' + esc(x.id) + '">' + esc(tittel(x)) + '</button>').join(''));
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(tabeller);
    return h.join('') + '</div>';
  }
  // a wide table (Jonas 14.12.2026: «låse båtnavnet mens man scroller sidelengs»): the first column stands still (CSS, sticky) while the
  // rest is drawn sideways. Here, once the page is in the document: a table wider than its box gets a shade at the edge there is more
  // behind (the right from the start, the left once it is drawn, none at an end), so it is seen that it can be drawn
  function tabeller(){
    for (const w of document.querySelectorAll('.hb-tw')){ const s = w.querySelector('.hb-ts'); if (!s || s.dataset.sett) continue; s.dataset.sett = '1';
      const sett = () => { const over = s.scrollWidth > s.clientWidth + 1; w.classList.toggle('mer-h', over && s.scrollLeft + s.clientWidth < s.scrollWidth - 2); w.classList.toggle('mer-v', over && s.scrollLeft > 2); };
      s.addEventListener('scroll', sett, {passive:true}); sett(); }
  }
  // the group at the top of the handbook's list: the pages that match the search, each a row to press
  function liste(q){
    if (!sider) return feilet ? '<p class="ph-note hb-ol">' + esc(L('Oppslagssidene kom ikke fram. ', 'The reference pages did not come. ')) + '<button class="ph-btn sm" data-pa="hbhent">' + esc(L('Prøv igjen', 'Try again')) + '</button></p>'
      : '<p class="ph-note hb-ol">' + esc(L('Henter oppslagssidene …', 'Fetching the reference pages …')) + '</p>';
    const treff = finn(q); if (!treff.length) return '';
    return '<div class="hb-oh"><b>' + esc(L('Oppslag', 'Reference')) + '</b></div>' + treff.map(s => '<button class="hb-s" data-pa="hbside" data-id="' + esc(s.id) + '"><small>' + esc((EMNE[s.emne] || ['', ''])[li()]) + '</small>' + esc(tittel(s)) + '</button>').join('');
  }
  return {hent, side, finn, html, liste, tittel, klar:() => !!sider, feilet:() => feilet};
})();
