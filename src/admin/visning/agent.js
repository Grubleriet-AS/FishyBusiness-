// ---------- the feedback agent's reports (supabase/migrations/20261006120000_feedback_agent.sql, tools/feedback/RUTINE.md) ----------
// Four times a day a Claude Code routine reads the new feedback without who wrote it, notes each (shown under it in Tilbakemeldinger)
// and writes a report here, with the pull requests it opened; Jonas merges or closes them in GitHub.
let AG = null;
async function agLoad(){ await null; try { AG = DEMO ? agDemo() : await rpc('admin_agent_runs', {lim:30}); } catch (e){ AG = {err:e.message}; } if (TAB === 'agent') render(); }
const md = t => esc(t).split('\n').map(l => /^#{1,4} /.test(l) ? '<b>' + l.replace(/^#+ /, '') + '</b>' : l).join('\n').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
const PRS = 'https://github.com/Grubleriet-AS/FishyBusiness-/pulls';
VIEW.agent = () => {
  if (!AG){ agLoad(); return '<p class="note">Henter …</p>'; }
  if (AG.err) return card('Agent', '<p class="warn">' + esc(AG.err) + '</p>', 'Er migreringen supabase/migrations/20261006120000_feedback_agent.sql kjørt?');
  const last = AG[0];
  return '<div class="grid">' + kpi('Siste kjøring', last ? new Date(last.ts).toLocaleString('nb-NO') : '–', last ? nf(last.n, 0) + ' nye tilbakemeldinger' : 'Ingen ennå') +
    kpi('Kjøringer med noe nytt', nf(AG.length, 0), 'de siste 30') + kpi('PR-er åpnet', nf(AG.reduce((a, r) => a + (r.prs || []).length, 0), 0), '<a href="' + PRS + '" target="_blank" rel="noopener">Åpne PR-er i GitHub</a>') + '</div>' +
    '<div class="card"><button id="agR">Oppdater</button> <span class="note">Agenten leser de nye tilbakemeldingene kl. 05.58, 11.58, 17.58 og 23.58, uten å vite hvem som skrev dem. Den svarer aldri spillerne selv: forslagene står under hver tilbakemelding.</span></div>' +
    (AG.length ? AG.map(r => '<div class="card"><h3>' + new Date(r.ts).toLocaleString('nb-NO') + ' · ' + nf(r.n, 0) + ' nye</h3><div class="fbbody">' + md(r.report) + '</div>' +
      ((r.prs || []).length ? '<p>' + r.prs.map(x => /^https:\/\/github\.com\//.test(String(x.url)) ? '<a href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.title || x.url) + '</a>' : esc(x.title || x.url)).join('<br>') + '</p>' : '') + '</div>').join('')
      : '<p class="note">Ingen rapporter ennå.</p>');
};
