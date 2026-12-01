// ===== THE OPENING'S ANONYMOUS COUNT (01.12.2026; Jonas chose «Anonym telling» after the first trailers on TikTok) =====
// Of 1 400 new players from the first trailer (17.11–01.12.2026) some 44 % went in the first minute, before the first trip began, and
// that minute is blind: the consent to the usage statistics is asked after the letter and the boat's name (ui/10f-cloud.js cloudAsk),
// so nothing about the steps before it is sent for anyone. This counts them without knowing who: each step a new visitor reaches adds
// 1 on the server to «this day, this step, this kind of browser, this link» (tm_step, supabase/migrations/20261201230000_steg.sql),
// and nothing else is sent or kept: no id, no device, no address, nothing written on the device. Each step at most once per page.
// - the link: the address's ?fra= (one per video or ad, trailer/TIKTOK-GUIDE.md), lower case, [a-z0-9-], at most 24 characters;
// - the browser: only which app the page opened in, read from the user agent (TikTok's own, Instagram's, Facebook's, or a plain one).
// The first step, «page», is sent here at the top of the page, before the fonts, the pictures and the game come down, and only for a
// visit by a link (?fra=) or inside one of those apps: a plain visit is mostly a player coming back. The steps after it are sent by
// the game where they happen (DSB_STEP, ui/10f-cloud.js, ui/08b-letter.js, ui/08c-start.js, ui/07b-first-trip.js), only on a new game.
// Only on the game's own hosts, as the cloud (ui/10f-cloud.js cloudCfg, cloudOn): the test edition counts in the test project. Not for
// a robot that runs the page (a search engine drawing it, a link checker). A page loaded again counts again («page», and the letter's steps
// if it was up); anyone can call tm_step, so the numbers can be blown up on purpose: they show where people go, not exact heads.
(function(){
  var raw = window.DSB_CLOUD || /*@include(data/cloud.json)*/null, h = location.hostname, c = null;
  if (raw){ var t = raw.test || {}; c = (t.hosts || []).indexOf(h) >= 0 ? {url:t.supabaseUrl || raw.supabaseUrl, key:t.supabaseAnon || raw.supabaseAnon}
    : (raw.hosts || []).indexOf(h) >= 0 ? {url:raw.supabaseUrl, key:raw.supabaseAnon} : null; }
  if (c && (!c.url || !c.key || /nocloud/.test(location.hash || '') || /\b(bot|crawler|spider)\b|bot\/|crawl|slurp|lighthouse|bingpreview/i.test(navigator.userAgent || ''))) c = null;
  var m = /[?&]fra=([^&#]*)/.exec(location.search || ''), src = '';
  try { src = m ? decodeURIComponent(m[1]).toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 24) : ''; } catch (e){ src = ''; }
  var ua = navigator.userAgent || '', via = /musical_ly|BytedanceWebview|TikTok/i.test(ua) ? 'tiktok' : /Instagram/.test(ua) ? 'insta' : /FBAN|FBAV|FB_IAB/.test(ua) ? 'fb' : 'web';
  var sent = {};
  window.DSB_STEP = function(k){
    if (!c || !k || sent[k]) return; sent[k] = 1;
    // a publishable key (sb_publishable_…) goes only as apikey; the old anon key (a JWT) also as the bearer, as cloudRpc does
    var hd = {'Content-Type':'application/json', apikey:c.key}; if (/^eyJ/.test(c.key)) hd.Authorization = 'Bearer ' + c.key;
    try { fetch(c.url.replace(/\/$/, '') + '/rest/v1/rpc/tm_step', {method:'POST', headers:hd, body:JSON.stringify({k:k, w:via, s:src})}).catch(function(){}); } catch (e){}
  };
  if (src || via !== 'web') window.DSB_STEP('page');
})();
