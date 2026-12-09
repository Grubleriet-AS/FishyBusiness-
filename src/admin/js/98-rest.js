function nmWire(){
  if ($('#nmR')) $('#nmR').onclick = () => { NM = null; render(); };
  document.querySelectorAll('[data-nmdel]').forEach(b => b.onclick = async () => {
    const row = b.closest('.nmrow'), why = row.querySelector('[data-nmre]').value.trim();
    if (!why){ row.querySelector('[data-nmre]').focus(); return; }
    b.disabled = true; try { if (!DEMO) await rpc('admin_name_remove', {who:b.dataset.nmdel, reason:why}); else { const r = NM.find(x => x.who === b.dataset.nmdel); r.removed = new Date().toISOString(); r.reason = why; } NM = DEMO ? NM : null; render(); }
    catch (e){ b.disabled = false; alert(e.message); } });
}
function agWire(){ if ($('#agR')) $('#agR').onclick = () => { AG = null; render(); }; }
function agDemo(){
  return [{id:2, ts:new Date(Date.now() - 2 * 36e5).toISOString(), n:3, report:'## Det viktigste\nTo spillere melder at båten går på land ved Gibostad med Autonav (#3, #5).\n\n## Topp 5\n- **#3** Autonav på land ved Gibostad · vekt 6,5 · se på leia i 03c-route.js\n- **#4** Ønske: dorg etter sei · vekt 1', prs:[{url:PRS, title:'Autonav: hold avstand til land ved Gibostad'}]},
    {id:1, ts:new Date(Date.now() - 8 * 36e5).toISOString(), n:1, report:'## Det viktigste\nÉn ny: et ønske om flere båtfarger (#2).', prs:[]}];
}
function fbDemo(){
  const now = Date.now(), m = {version:'p34', platform:'android', browser:'chrome', pwa:true, w:412, h:915, dpr:2.6, view:'3d', lvl:1, fps:38, quality:'auto', boat:'trebat', st:'fishing', port:null, t:4380, pos:[69.512, 17.693]};
  return {rows:[{id:3, ts:new Date(now - 36e5).toISOString(), player:'user_01HDEMO0003', topic:'bug', rating:4, body:'Båten la seg på land ved Gibostad da jeg brukte Autonav.', img:true, kb:212, nimg:3, vids:[{path:'user_01HDEMO0003/3-1-demo.mp4', mime:'video/mp4', mb:18.4, secs:41, done:true}], meta:m, status:'new', reply:null,
      ai:{score:6.5, status:'seen', note:'Autonav legger leia for nær land ved Gibostad (som #5). Sannsynlig årsak: avstanden til land i leia.', reply:'Takk! Vi ser på Autonav ved Gibostad.', at:new Date(now - 7e6).toISOString()}},
    {id:2, ts:new Date(now - 864e5).toISOString(), player:'user_01HDEMO0002', topic:'idea', rating:5, body:'Kunne det vært mulig å fiske sei med dorg?', img:false, kb:0, meta:{...m, st:'port', port:'botnhamn'}, status:'planned', reply:'God idé, den kommer!'}],
    topics:{bug:7, idea:4, perf:3, ui:2}, status:{new:9, seen:4, planned:2, fixed:1}, rating:4.1, mb:3.2, vmb:18.4, orphans:0};
}
// made-up numbers in the same shape as admin_dashboard(), to see the layout before there are players
function demo(){
  const R = (a, b) => a + Math.random() * (b - a), now = Date.now(), d = [];
  for (let i = DAYS - 1; i >= 0; i--){ const day = new Date(now - i * 864e5).toISOString().slice(0, 10), s = Math.round(R(20, 90)); d.push({day, hours:+(s * R(0.3, 0.9)).toFixed(1), sessions:s, players:Math.round(s * 0.6), browsers:{chrome:Math.round(s * 0.6), samsung:Math.round(s * 0.25), safari:Math.round(s * 0.15)}}); }
  const hm = []; for (let w = 1; w <= 7; w++) for (let h = 0; h < 24; h++) hm.push({dow:w, hour:h, sessions:0, hours:+(Math.max(0, Math.sin((h - 6) / 24 * Math.PI * 2 - 1) + (w > 5 ? 0.6 : 0)) * R(2, 6)).toFixed(1)});
  return {generated:new Date().toISOString(), days:DAYS, overview:{players:412, consented:301, active_window:188, dau:57, wau:143, mau:188, active_now:9, play_total_h:2310.4, sessions:1840, sessions_ended:1795, avg_min:31.2, median_min:22.5, return_ratio:0.46, streak_avg:3.8, pwa_share:0.38},
    daily:d, heatmap:hm, months:{'2026-08':310, '2026-09':980, '2026-10':1020},
    churn:Array.from({length:12}, (_, i) => ({player:'user_01H' + (1000 + i), index:Math.round(R(5, 95)), days_since:+R(0, 20).toFixed(1), min_7d:Math.round(R(0, 400)), min_prev_7d:Math.round(R(0, 400))})),
    rage:{share:0.031, after:{aground:41, sale:9}, where:[{x:821, y:381, n:7}, {x:842, y:376, n:4}]},
    features:{'redskap':420, 'kart':390, 'regler':160, 'pa:sell':350, 'pa:depart':330, 'pa:grbuy':120}, gear:{garn:210, line:180, teine:60}, boats:{skiff:200, snekke:90, trebat:60, sjark:40, breisjark:12},
    groundings:{count:63, by_boat:{skiff:30, snekke:18, sjark:15}, where:[{x:'821.4', y:'381.2', v:'9.0'}]}, trips:{count:880, avg_trip_min:410, avg_kr:6900, ports:{husoy:300, senjahopen:240, botnhamn:120}, fields:{'05-08':200, '05-12':140}},
    economy:{gini_cash:0.62, gini_fleet:0.55, cash_p50:84000, cash_p90:1450000},
    money:{revenue_nok:18450, payers:61, arpu:98.1, conversion:0.032, repurchase:0.28, ttfp_days:4.5, refund_rate:0.01, abandon_rate:0.22, boosters:{}, log:[{at:new Date().toISOString(), player:'user_01H1004', product:'skin-rodt-skrog', nok:49, status:'paid', id:'cs_test_a1'}]},
    tech:{errors:[{msg:'TypeError: Cannot read properties of null', n:12, last:new Date().toISOString(), versions:['p15']}], fps:[{platform:'android', quality:'auto', fps:41.2, low:18, drops:3.1, n:220}, {platform:'windows', quality:'high', fps:58.9, low:44, drops:0.2, n:140}], browsers:{chrome:1100, samsung:450, safari:250, firefox:40}, platforms:{android:1200, windows:380, ios:220, mac:40}},
    geo:{countries:{NO:380, SE:14, DE:9}, timezones:{'Europe/Oslo':388, 'Europe/Stockholm':14}, homes:{husoy:160, senjahopen:120, finnsnes:80, mN69:42, mF201:21, mM317:18, mSF98:9, mR40:6}}};
}
