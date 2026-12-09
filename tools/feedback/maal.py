#!/usr/bin/env python3
"""Measure the feedback classifier (AT3, docs/planer/admin-tilbakemeldinger.md) before it is trusted.

Magnus 09.12.2026: the status the classifier proposes is measured against the status a person set (the last 100), and type and severity
against 50 messages Magnus labels himself, for the model and for the rules (klynge.py classify_feedback). Player text stays in the
gitignored tmp/: it is fetched read-only, labelled on a local page and never leaves the machine.

    python3 tools/feedback/maal.py side ROWS.json OUT.html [--n 50]   the labelling page: every other row, blind (no note, no status)
    python3 tools/feedback/maal.py regler ROWS.json OUT.json          the rules' fields for each row (notatskjema.from_rules)
    python3 tools/feedback/maal.py sammenlign ROWS.json --merker L.json --modell M.json --regler R.json
                                                                      the shares: status, type, severity (exact and within one)
    python3 tools/feedback/maal.py --selftest

ROWS.json: rows of feedback, fetched read-only into tmp/ (09.12.2026, with the Supabase CLI; the status a person set, oldest last):
    supabase db query --remote=<ref> --read-only --output-format json "select id, ts, topic, rating, body, meta->>'lang' lang,
      status, ai_status, ai_note, ai_score from public.feedback where status <> 'new' and body !~ '^\\s*\\[Grunnstøting\\]'
      order by ts desc limit 100"        (then the «rows» of the answer)
L.json: {id: {"type", "alvor"}} from the page. R.json: from `regler`. M.json: {id: {"type", "alvor", "status", ...}}, the light model
(the routine's model) given RUTINE.md point 3 and the same rows without notes or status, writing the fields it would note.
Status: «fixed» is left out of the person's statuses, since agent_fixed and the cases' GitHub loop set it by machine.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notatskjema as NS


def sample(rows, n):
    """Every other row, up to n: spread over the period, not only the newest."""
    return rows[::2][:n] if len(rows) >= 2 * n else rows[:n]


def page(rows):
    """A self-contained page: the message, its topic and language, and buttons for type and severity; the labels are kept in the browser
    and downloaded as JSON. The player's text is set with textContent, never as HTML."""
    data = [{'id': r['id'], 'topic': r.get('topic'), 'lang': r.get('lang'), 'body': r.get('body') or ''} for r in rows]
    kinds = json.dumps(list(NS.KINDS), ensure_ascii=False)
    sev = json.dumps(NS.SEV_TEXT, ensure_ascii=False)
    return '''<!DOCTYPE html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Merk tilbakemeldingene (AT3)</title><style>
body{font:16px system-ui,sans-serif;max-width:820px;margin:0 auto;padding:16px;background:#f4f6f9;color:#14202e}
.m{background:#fff;border-radius:10px;padding:14px;margin:0 0 14px;box-shadow:0 1px 3px #0002}.m.done{opacity:.6}
.b{white-space:pre-wrap;margin:6px 0 10px}.meta{color:#5a6878;font-size:13px}.row{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
button{min-height:44px;padding:0 12px;border:1px solid #b8c4d2;border-radius:8px;background:#fff;font:inherit;cursor:pointer}
button.on{background:#1f5fa8;color:#fff;border-color:#1f5fa8}#bar{position:sticky;top:0;background:#f4f6f9;padding:8px 0;z-index:1}
.lab{font-size:13px;color:#5a6878;width:100%}</style></head><body>
<div id="bar"><b>Merk tilbakemeldingene</b> · <span id="n"></span> · <button id="dl">Last ned merkene</button>
<p class="meta">Type og alvor for hver melding, slik du ville vurdert den. Merkene lagres i nettleseren til du laster dem ned.</p></div>
<div id="list"></div><script>
const D = ''' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ''', K = ''' + kinds + ''', S = ''' + sev + ''', key = 'dsbMerk';
const L = JSON.parse(localStorage.getItem(key) || '{}');
function save(){ localStorage.setItem(key, JSON.stringify(L)); count(); }
function count(){ const n = D.filter(r => L[r.id] && L[r.id].type && L[r.id].alvor).length; document.getElementById('n').textContent = n + ' av ' + D.length + ' merket';
  D.forEach(r => document.getElementById('m' + r.id).classList.toggle('done', !!(L[r.id] && L[r.id].type && L[r.id].alvor))); }
const list = document.getElementById('list');
D.forEach(r => {
  const m = document.createElement('div'); m.className = 'm'; m.id = 'm' + r.id;
  const h = document.createElement('div'); h.className = 'meta'; h.textContent = '#' + r.id + ' · emne: ' + r.topic + (r.lang ? ' · ' + r.lang : ''); m.append(h);
  const b = document.createElement('div'); b.className = 'b'; b.textContent = r.body; m.append(b);
  const group = (label, opts, field) => { const g = document.createElement('div'); g.className = 'row';
    const t = document.createElement('div'); t.className = 'lab'; t.textContent = label; g.append(t);
    opts.forEach(([v, txt]) => { const x = document.createElement('button'); x.textContent = txt; x.dataset.v = v;
      const cur = () => (L[r.id] || {})[field]; if (String(cur()) === String(v)) x.classList.add('on');
      x.onclick = () => { L[r.id] = Object.assign(L[r.id] || {}, {[field]: field === 'alvor' ? +v : v}); g.querySelectorAll('button').forEach(y => y.classList.toggle('on', y === x)); save(); };
      g.append(x); }); m.append(g); };
  group('Type', K.map(k => [k, k]), 'type');
  group('Alvor', Object.entries(S).map(([v, t]) => [v, v + ' · ' + t]), 'alvor');
  list.append(m);
});
document.getElementById('dl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(L, null, 1)], {type:'application/json'}));
  a.download = 'merker.json'; a.click(); };
count();
</script></body></html>
'''


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def safe_out(p):
    """True for a path in the gitignored tmp/ or outside the repo."""
    a = os.path.abspath(p)
    return not a.startswith(ROOT + os.sep) or a.startswith(os.path.join(ROOT, 'tmp') + os.sep)


def share(pairs):
    """(matches, total) as a short text."""
    pairs = list(pairs); hit = sum(1 for a, b in pairs if a == b)
    return '%d av %d (%d %%)' % (hit, len(pairs), round(100 * hit / len(pairs))) if pairs else '0 av 0'


def compare(rows, labels, model, rules):
    """The lines of the measurement: status against the person's (for the old notes, the model and the rules), type against the old
    notes' first word, type and severity against the labels."""
    by = {str(r['id']): r for r in rows}
    out = []
    human = [(str(i), r['status']) for i, r in by.items() if r.get('status') in ('seen', 'planned', 'no')]
    out.append('status, de gamle notatene mot personens: ' + share((by[i].get('ai_status'), s) for i, s in human if by[i].get('ai_status')))
    for name, src in (('modellen', model), ('reglene', rules)):
        if not src: continue
        out.append('status, %s mot personens: %s' % (name, share((src[i].get('status'), s) for i, s in human if i in src and src[i].get('status'))))
        old = [(src[i]['type'], NS.kind_of_note(by[i].get('ai_note'))) for i in src if i in by and NS.kind_of_note(by[i].get('ai_note'))]
        out.append('type, %s mot de gamle notatene: %s' % (name, share(old)))
        lab = [i for i in labels if i in src and labels[i].get('type') and labels[i].get('alvor')]   # (a half-labelled one is left out)
        if lab:
            out.append('type, %s mot Magnus: %s' % (name, share((src[i]['type'], labels[i]['type']) for i in lab)))
            out.append('alvor, %s mot Magnus: %s; innen én: %s' % (name, share((src[i]['alvor'], labels[i]['alvor']) for i in lab),
                                                                 share((abs(src[i]['alvor'] - labels[i]['alvor']) <= 1, True) for i in lab)))
    return out


def selftest():
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    rows = [{'id': i, 'topic': 'bug', 'body': 'x</script><b>' if i == 1 else 'y', 'status': 'seen', 'ai_status': 'seen' if i < 3 else 'fixed', 'ai_note': 'teknisk: x'} for i in range(1, 7)]
    eq('utvalget', [r['id'] for r in sample(rows, 3)], [1, 3, 5])
    h = page(rows[:2])
    eq('siden: spillerens tekst kan ikke lukke skriptet', ('x<\\/script><b>' in h, 'x</script>' in h), (True, False))
    lab = {'1': {'type': 'teknisk', 'alvor': 3}, '2': {'type': 'ønske', 'alvor': 1}}
    mod = {'1': {'type': 'teknisk', 'alvor': 4, 'status': 'seen'}, '2': {'type': 'ønske', 'alvor': 1, 'status': 'planned'}}
    rows[5]['status'] = 'fixed'; lab['3'] = {'type': 'ros'}   # (fixed is set by machine; a half-labelled one is left out)
    mod['3'] = {'type': 'ros', 'alvor': 1, 'status': 'seen'}
    eq('trygge stier', [safe_out(p) for p in (os.path.join(ROOT, 'tmp', 'at3', 'x.json'), os.path.join(ROOT, 'docs', 'x.json'), '/tmp/x.json')], [True, False, True])
    eq('sammenligningen', compare(rows, lab, mod, {}),
       ['status, de gamle notatene mot personens: 2 av 5 (40 %)', 'status, modellen mot personens: 2 av 3 (67 %)',
        'type, modellen mot de gamle notatene: 1 av 3 (33 %)', 'type, modellen mot Magnus: 2 av 2 (100 %)',
        'alvor, modellen mot Magnus: 1 av 2 (50 %); innen én: 2 av 2 (100 %)'])
    print(('FEIL maal selftest: %d' % bad) if bad else 'OK maal selftest')
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: sys.exit(selftest())
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('side'); s.add_argument('rows'); s.add_argument('out'); s.add_argument('--n', type=int, default=50)
    r = sub.add_parser('regler'); r.add_argument('rows'); r.add_argument('out')
    c = sub.add_parser('sammenlign'); c.add_argument('rows'); c.add_argument('--merker'); c.add_argument('--modell'); c.add_argument('--regler')
    o = ap.parse_args()
    out = getattr(o, 'out', None)
    if out and not safe_out(out): sys.exit('%s: player text is written only to tmp/ or outside the repo, never into git' % out)
    rows = json.load(open(o.rows))
    if o.cmd == 'side':
        open(o.out, 'w').write(page(sample(rows, o.n))); print('skrev', o.out)
    elif o.cmd == 'regler':
        json.dump({str(x['id']): dict(NS.from_rules(x), status='seen') for x in rows}, open(o.out, 'w'), ensure_ascii=False, indent=1); print('skrev', o.out)
    else:
        ld = lambda p: {str(k): v for k, v in json.load(open(p)).items()} if p else {}
        print('\n'.join(compare(rows, ld(o.merker), ld(o.modell), ld(o.regler))))


if __name__ == '__main__':
    main()
