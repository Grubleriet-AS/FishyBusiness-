"""The whole page slowed, its workers too: the bench's stand-in for a tablet (steg 142, 29.12.2026).

The browser's own slowing (CDP Emulation.setCPUThrottlingRate) reaches the page's main thread only: the same sum took 0.7 s in a
worker with it at four and without it, and 2.6 s on the main thread. Autonav 2.0 searches and builds its fields in workers, so its
wait measured that way was too short. Here the renderer's process is stopped and let go again, `rate` - 1 parts of every `rate`,
which slows each of its threads alike. Linux and macOS; only for a browser the caller started itself.

    s = Strup(await br.new_browser_cdp_session()); await s.on(4); ...; await s.off()
"""
import asyncio, os, signal, threading, time

class Strup:
    def __init__(self, cdp, step=0.004): self.cdp, self.step, self.go, self.th = cdp, step, None, None
    async def on(self, rate=4):
        await self.off(); pids = [p['id'] for p in (await self.cdp.send('SystemInfo.getProcessInfo'))['processInfo'] if p['type'] == 'renderer']
        if not pids: raise RuntimeError('no renderer to slow')
        self.go = go = threading.Event()
        def run():
            def sig(s):
                for p in pids:
                    try: os.kill(p, s)
                    except ProcessLookupError: pass
            try:
                while not go.is_set(): sig(signal.SIGSTOP); time.sleep(self.step * (rate - 1)); sig(signal.SIGCONT); time.sleep(self.step)
            finally: sig(signal.SIGCONT)
        self.th = threading.Thread(target=run, daemon=True); self.th.start()
    async def off(self):
        if self.th: self.go.set(); await asyncio.to_thread(self.th.join); self.th = None
