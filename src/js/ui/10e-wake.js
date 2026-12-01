// ---- the screen kept on while the game is shown (01.12.2026, a player on Discord: «Aktivere slik at skjermen alltid er på når spillet
// er oppe»). The Screen Wake Lock API (Chrome on Android, Safari on iPhone from iOS 16.4): the browser lets go of the lock by itself when
// the page is hidden, so it is asked for again each time the page is shown, and on the first touch where the browser wants a gesture.
// A setting of this device only (localStorage, not the save: a phone and a tablet may want it differently), on by default; where the
// browser has no wake lock the setting says so and does nothing.
const WAKE = {lock:null, pend:false, key:'kystfiske_wake'};
const wakeOK = () => typeof navigator !== 'undefined' && !!navigator.wakeLock;
function wakeOn(){ try { return localStorage.getItem(WAKE.key) !== '0'; } catch (e){ return true; } }
async function wakeGet(){
  if (!wakeOK() || !wakeOn() || WAKE.lock || WAKE.pend || document.visibilityState !== 'visible') return;
  WAKE.pend = true;   // (one request at a time: the load, a page shown and a touch can each ask before the first answer)
  try {
    const l = await navigator.wakeLock.request('screen');
    // (turned off or hidden while it was asked for: let it go at once)
    if (!wakeOn() || document.visibilityState !== 'visible'){ l.release().catch(() => {}); return; }
    WAKE.lock = l; l.addEventListener('release', () => { if (WAKE.lock === l) WAKE.lock = null; });
  } catch (e){}   // (refused without a gesture, or on low battery: asked again on the next touch)
  finally { WAKE.pend = false; }
}
function wakeDrop(){ const l = WAKE.lock; WAKE.lock = null; if (l) l.release().catch(() => {}); }
function wakeSet(on){ try { localStorage.setItem(WAKE.key, on ? '1' : '0'); } catch (e){} if (on) wakeGet(); else wakeDrop(); }
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') wakeGet(); });
document.addEventListener('pointerdown', () => { if (!WAKE.lock) wakeGet(); }, {passive:true});
wakeGet();
