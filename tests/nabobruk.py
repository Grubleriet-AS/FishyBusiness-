"""Fishing side by side (steg 349, core/10h-nabobruk.js): a friend's gear is drawn in her boat's green on the chart with no name, the
card says it is a friend's, the Venner app tells of her gear near you and opens the chart there, and «Sett ut» near her string starts
parallel to it and says in one line when the drawn string crosses someone else's gear, without stopping the set. Without friends all
is as before. A mock stands in for the database. Prints OK or FEIL per check, and takes the pictures in both formats (tmp/nabobruk-*.png)."""
from _env import GAME, boot
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
OUT = os.path.join(os.path.dirname(__file__), '..', 'tmp')

SETUP = """(async () => { const b0 = S.boat; b0.status = 'idle'; b0.port = null; b0.pos = {...GROUNDS[2].p}; b0.gop = null; b0.rig = 'line'; S.pgear.lines.hyse = {n:4, baited:4}; S.pgear.kits.n = 5;
  const R = {}, g = S.boat.pos, wait = ms => new Promise(r => setTimeout(r, ms));
  window.cloudRpc = async fn => fn === 'friends_get' ? {code:'ABC234', friends:[{id:'f1', user:'Kari', boat:'Havørn', x:g.x + 1, y:g.y, age:10, st:'fishing'}, {id:'f2', user:'', boat:'Uten navn', x:g.x, y:g.y + 3, age:10, st:'sea'}], in:[], out:[]} : fn === 'friend_code' ? 'ABC234' : null;
  CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; GEARP.off = true;
  PEERGEAR.length = 0; PEERGEAR.push({k:'line', a:{x:g.x + 0.4, y:g.y + 1.5}, b:{x:g.x + 0.4, y:g.y - 1.5}, user:'Kari', boat:'Havørn'}, {k:'garn', a:{x:g.x - 0.6, y:g.y}, b:{x:g.x - 0.9, y:g.y + 0.2}, user:'Ola', boat:'Måken'}, {k:'teine', a:{x:g.x, y:g.y + 0.8}, b:{x:g.x + 0.1, y:g.y + 0.9}, user:'', boat:''});
  const none = gearSvg(1); R.before = [(none.match(/gline peer friend/g) || []).length, (none.match(/class="gline peer"/g) || []).length];
  FRIENDS._F.at = 0; FRIENDS._F.off = false; FRIENDS.fetch(true); await wait(200);
  const svg = gearSvg(1); R.friend = [(svg.match(/class="gline peer friend"/g) || []).length, (svg.match(/class="buoy peer friend"/g) || []).length, (svg.match(/class="gline peer"/g) || []).length];
  R.names = /Kari|kari|Ola|Havørn/.test(svg);
  otherGearCard(PEERGEAR[0]); R.card = $('aisCard').textContent; otherGearCard(PEERGEAR[1]); R.card2 = $('aisCard').textContent; otherGearCard(PEERGEAR[2]); R.card3 = $('aisCard').textContent; $('aisCard').hidden = true;
  if (typeof appUnlock === 'function') appUnlock('folk'); PHONE.show(true); PHONE.open('folk'); await wait(100);
  const v = document.getElementById('phView'); R.page = (v.innerText.match(/Bruk i sjøen nær deg[^\\n]*/g) || []); R.btns = v.querySelectorAll('[data-pa=frGear]').length;
  const bb = v.querySelector('[data-pa=frGear]'), b1 = v.querySelector('[data-pa=frShow]'); R.btnH = bb && b1 ? [Math.round(bb.getBoundingClientRect().height), Math.round(b1.getBoundingClientRect().height)] : [0, 1];
  return R; })()"""

SET = """(async () => { const R = {}, g = S.boat.pos, wait = ms => new Promise(r => setTimeout(r, ms));
  document.querySelector('[data-pa=frGear]').click(); await wait(300);
  R.chart = document.body.classList.contains('vplot') && Math.abs(view.cx - (g.x + 0.4)) < 0.01 && !$('aisCard').hidden && /Vennens redskap/.test($('aisCard').textContent); $('aisCard').hidden = true;
  S.boat.status = 'idle'; S.boat.heading = 0.3; const c = {kind:'line', spec:{lk:'hyse'}, n:2, lbl:['line', 'line']};
  setModeStart(c); await wait(100); R.hdg = SETM ? SETM.hdg : null;
  const bar = $('setBar'), w = () => bar.querySelector('.sb-w');
  R.clear = [w().textContent, w().classList.contains('bad')];
  setAim({x:g.x + 2, y:g.y}); await wait(50); R.cross = [w().textContent, w().classList.contains('bad'), w().classList.contains('warn'), bar.querySelector('[data-sb=go]').classList.contains('off')];
  const r1 = w().getBoundingClientRect(), r2 = bar.querySelector('[data-sb=go]').getBoundingClientRect(); R.overlap = !(r1.bottom <= r2.top || r1.top >= r2.bottom || r1.right <= r2.left || r1.left >= r2.right);
  return R; })()"""

END = """(() => { const R = {}, g = S.boat.pos; setModeEnd(false, true);
  // the plan's chart: a string of the plan across the friend's line, then one that goes clear
  const real = plan2Ops, o = {v:DRV3, rig:'line', ring:{x:g.x, y:g.y, r:2}, places:[{k:'felt', n:1, st:{x:g.x - 0.5, y:g.y}, at:{x:g.x + 0.2, y:g.y}}], home:null};
  window.plan2Ops = () => o; PLANMAP.open(); R.plan = $('pmBar').textContent; o.places[0].st = {x:g.x - 2, y:g.y}; o.places[0].at = {x:g.x - 1.5, y:g.y}; PLANMAP.render(); R.planClear = $('pmBar').textContent;
  window.plan2Ops = () => null; PLANMAP.close(); window.plan2Ops = real; if (typeof DOCK !== 'undefined' && DOCK.close) DOCK.close();
  PEERGEAR.length = 0; S.boat.heading = 0.3; setModeStart({kind:'line', spec:{lk:'hyse'}, n:2, lbl:['line', 'line']});
  R.alone = SETM ? [SETM.hdg, $('setBar').querySelector('.sb-w').classList.contains('warn')] : null; setModeEnd(false, true); return R; })()"""


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing']); errs = []; r = {}
        for name, vp in (('staaende', {'width': 800, 'height': 1280}), ('liggende', {'width': 1280, 'height': 800})):
            pg = await br.new_page(viewport=vp); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            a = await pg.evaluate(SETUP); await pg.screenshot(path=os.path.join(OUT, 'nabobruk-venner-%s.png' % name))
            b = await pg.evaluate(SET); await pg.screenshot(path=os.path.join(OUT, 'nabobruk-sett-%s.png' % name))
            c = await pg.evaluate(END); r[name] = {**a, **b, **c}; await pg.close()
        print(json.dumps(r, ensure_ascii=False))
        for name, q in r.items():
            print(ok(q['before'] == [0, 3]), name, 'without friends every other player\'s set is grey as before', q['before'])
            print(ok(q['friend'] == [1, 2, 2] and not q['names']), name, 'the friend\'s set is in her green, the others\' and the nameless one grey, and no name is in the chart', q['friend'])
            print(ok('Vennens redskap' in q['card'] and 'Spillerens redskap' in q['card2'] and 'Spillerens redskap' in q['card3']), name, 'the card says whose: a friend\'s, and a player\'s for the stranger and for the set with no name')
            print(ok(len(q['page']) == 1 and q['btns'] == 1 and q['btnH'][0] >= 48 and q['btnH'][1] >= 48), name, 'the Venner app tells of the gear near you on that friend\'s card only, and the two chart buttons are at least 48 px tall', (q['page'], q['btnH']))
            print(ok(q['chart']), name, '«Vis bruket» opens the chart on the gear with its card')
            print(ok(q['hdg'] is not None and abs(q['hdg']) < 1e-6), name, '«Sett ut» near the friend\'s string starts parallel to it, not on the boat\'s heading (0.3)', q['hdg'])
            print(ok(not q['clear'][1] and 'krysser' not in q['clear'][0]), name, 'beside the string there is nothing to say', q['clear'][0])
            print(ok('krysser bruket til Kari' in q['cross'][0] and not q['cross'][1] and q['cross'][2] and not q['cross'][3] and not q['overlap']), name, 'across it the bar says whose gear it crosses, as a warning: «Sett ut» is still open and not covered', q['cross'])
            print(ok('krysser bruket til Kari' in q['plan'] and 'krysser' not in q['planClear'] and 'under 100 m' not in q['planClear']), name, 'the plan\'s chart says when one of its strings crosses someone\'s gear, and nothing when they go clear', q['plan'][-90:])
            print(ok(q['alone'] and abs(q['alone'][0] - 0.3) < 1e-6 and not q['alone'][1]), name, 'with nobody else\'s gear near, the string starts on the boat\'s heading with no warning', q['alone'])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
