"""The green amount from a landing note (ui/02-format-state.js cashFx) rises where the player sees the cash: the status box's till
(#hud .hc on the strip, #hud .hd b in the whole box), inside the screen. Before tilbakemelding #1542 it was placed under the old header's
#cash, which is never shown (styles.css header{display:none}), so its box was 0 x 0 at the corner: the amount stood half outside the
screen at the top left and rose out of it, and the payout was not seen. Both formats (800x1280 and 1280x800)."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
JS = """(async () => {
  const R = {}; CASHFX.force = true; S.tut = 0; S.crew = []; S.quota = null; SND.cash = () => {}; SND.coin = () => {};
  const g = 0; S.t = Math.round((Date.UTC(2028, 2, 10, 7) - EPOCH) / 6e4); S.hold = []; S.facc = {}; S.fnext = {}; S.settings.gut = false;
  S.boat.status = 'fishing'; S.boat.pos = {...GROUNDS[g].p}; S.boat.fishUntil = S.t + 480; S.boat.gear = true; S.equip.jukse = 0; S.boat.ice = 150;
  for (let i = 0; i < 480 && S.boat.status === 'fishing'; i++){ S.t++; fish(S.t / 60, 5, 0.5); deckMinute(); } S.fsess = {x:GROUNDS[g].p.x, y:GROUNDS[g].p.y};
  S.t += 120; S.boat.status = 'port'; S.boat.port = 'husoy'; S.boat.pos = {...portById('husoy').p};
  renderHud(); await new Promise(r => setTimeout(r, 300));
  const till = [...document.querySelectorAll('#hud .hc, #hud .hd > b')].find(e => e.getClientRects().length && e.getBoundingClientRect().width > 0);
  R.till = till ? (r => ({l:Math.round(r.left), t:Math.round(r.top), w:Math.round(r.width), b:Math.round(r.bottom)}))(till.getBoundingClientRect()) : null;
  const c0 = S.cash; sell(); R.gain = Math.round(S.cash - c0);
  const f = document.querySelector('.cashfx');
  // the float's own place, without the rising animation (its transform moves it while it plays)
  if (f){ f.style.animation = 'none'; const r = f.getBoundingClientRect(); R.float = {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), txt:f.textContent}; }
  R.vw = innerWidth; R.vh = innerHeight;
  return R; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        errs = []
        for name, vp in (('staaende', {'width': 800, 'height': 1280}), ('liggende', {'width': 1280, 'height': 800})):
            pg = await b.new_page(viewport=vp)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            r = await pg.evaluate(JS)
            print(name, json.dumps(r, ensure_ascii=False))
            F, T = r.get('float'), r.get('till')
            inside = bool(F) and F['l'] >= 0 and F['t'] >= 0 and F['r'] <= r['vw'] and F['b'] <= r['vh']
            near = bool(F and T) and abs((F['l'] + F['r']) / 2 - (T['l'] + T['w'] / 2)) < 40 and T['b'] - 4 <= F['t'] <= T['b'] + 30
            print(ok(r['gain'] > 100 and F is not None), name, 'a sale gives the green amount', (r['gain'], F and F['txt']))
            print(ok(inside), name, 'the amount stands inside the screen', F)
            print(ok(near), name, 'the amount rises from the till the player sees in the status box', (F, T))
            await pg.close()
        print('errors:', errs[:3]); await b.close()
asyncio.run(main())
