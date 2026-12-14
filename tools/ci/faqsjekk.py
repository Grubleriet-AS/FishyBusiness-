#!/usr/bin/env python3
"""The answers to the players must not lie: a change of the mechanics takes the FAQ with it (G3, 11.12.2026; docs/planer/grunnmuren.md).

The routine answers players' questions by itself, and only from docs/spill-faq.md, where every paragraph names its source: the system
document, the file in src/ and the function or table in it. When a fix changes one of those files where the FAQ rests on it, and
touches neither docs/spill-faq.md nor the system document for the file, the answers may have gone stale without anyone knowing. Such
a fix does not go out by itself: the gate (tools/autofix/gate.py) makes it a PR for Jonas.

The list of the mechanics files stands here (MEKANIKK): each file the FAQ cites, with the system documents it is cited beside. The
selftest is red when the FAQ cites a file in src/ that is not in the list, or the list has a file or a document that is gone: the
list and the FAQ are changed together.

A change counts when the file is in the list and, when the diff is at hand, a changed line or the function the change is in (the
hunk header) names one of the functions, tables or keys the FAQ cites for that file. A fix somewhere else in a large file
(03-simulation.js) is not a change of what the FAQ says. Without the diff every change of a listed file counts.

A fix that changes the mechanics on purpose passes by updating the paragraph in docs/spill-faq.md; one that has read the paragraphs
(--avsnitt FILE) and found them still true says so with a line under «Sjekket mot koden» at the end of the FAQ.

    python3 tools/ci/faqsjekk.py --base REF [--head REF]   what stops the change since REF (exit 3), or OK (exit 0)
    python3 tools/ci/faqsjekk.py --avsnitt src/js/core/10-gear.js   the FAQ paragraphs that cite the file
    python3 tools/ci/faqsjekk.py --liste                    the mechanics files
    python3 tools/ci/faqsjekk.py --selftest
"""
import argparse, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAQ = 'docs/spill-faq.md'
MEKANIKK = {
    'src/js/core/01-world.js': ['docs/systemer/fysikk-og-styring.md', 'docs/systemer/skyen-og-felles-verden.md'],
    'src/js/core/02-species-gear.js': ['docs/handelssteder.md', 'docs/systemer/redskap.md'],
    'src/js/core/03-simulation.js': ['docs/systemer/autonav.md', 'docs/systemer/baater.md', 'docs/systemer/havner-og-mottak.md', 'docs/systemer/kvoter-og-regler.md', 'docs/systemer/priser-og-salg.md'],
    'src/js/core/03d-quota.js': ['docs/systemer/kvoter-og-regler.md'],
    'src/js/core/03e-rules.js': ['docs/systemer/kvoter-og-regler.md'],
    'src/js/core/03l-room.js': ['docs/systemer/kvoter-og-regler.md'],
    'src/js/core/04-crew.js': ['docs/systemer/priser-og-salg.md', 'docs/systemer/folk-om-bord.md'],
    'src/js/core/05-vessels.js': ['docs/systemer/autonav.md', 'docs/systemer/baater.md', 'docs/systemer/kvoter-og-regler.md', 'docs/systemer/vaer-og-hav.md'],
    'src/js/core/06c-steder.js': ['docs/handelssteder.md', 'docs/systemer/handel-og-steder.md'],
    'src/js/core/07-harbours.js': ['docs/systemer/havner-og-mottak.md'],
    'src/js/core/07d-rorbu.js': ['docs/systemer/folk-om-bord.md'],
    'src/js/core/09e-fartstid.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/core/09j-kystvakt.js': ['docs/systemer/kvoter-og-regler.md'],
    'src/js/core/09r-lag.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/core/10-gear.js': ['docs/handelssteder.md', 'docs/systemer/redskap.md'],
    'src/js/core/11-route.js': ['docs/systemer/autonav.md'],
    'src/js/core/13-work.js': ['docs/systemer/priser-og-salg.md'],
    'src/js/core/15-energy.js': ['docs/systemer/folk-om-bord.md'],
    'src/js/core/16c-hull.js': ['docs/systemer/fysikk-og-styring.md'],
    'src/js/ui/02-format-state.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/ui/03b-route.js': ['docs/systemer/autonav.md'],
    'src/js/ui/06f-fishguide.js': ['docs/systemer/redskap.md'],
    'src/js/ui/07b-first-trip.js': ['docs/systemer/opning-og-veiledning.md'],
    'src/js/ui/07c-handbook.js': ['docs/handelssteder.md', 'docs/systemer/autonav.md', 'docs/systemer/baater.md', 'docs/systemer/driftsplan.md', 'docs/systemer/folk-om-bord.md',
                                  'docs/systemer/havner-og-mottak.md', 'docs/systemer/kvoter-og-regler.md', 'docs/systemer/opning-og-veiledning.md', 'docs/systemer/priser-og-salg.md',
                                  'docs/systemer/redskap.md', 'docs/systemer/skyen-og-felles-verden.md', 'docs/systemer/vaer-og-hav.md'],
    'src/js/ui/08-actions.js': ['docs/systemer/havner-og-mottak.md', 'docs/systemer/skyen-og-felles-verden.md'],
    'src/js/ui/10f-cloud.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/ui/10h-world.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/ui/10x-lag.js': ['docs/systemer/skyen-og-felles-verden.md'],
    'src/js/ui/phone/03-regler.js': ['docs/systemer/kvoter-og-regler.md'],
    'src/js/ui/phone/09-vaer-post-salg-redning.js': ['docs/systemer/autonav.md', 'docs/systemer/vaer-og-hav.md'],
}
TICK = re.compile(r'`([^`]+)`')


def paragraphs(text):
    """[(question, answer, source line)] for each ### paragraph of the FAQ."""
    out = []
    for sec in re.split(r'(?m)^(?=### )', text)[1:]:
        L = sec.split('\n')
        L = L[:next((i for i, l in enumerate(L) if l.startswith('## ')), len(L))]   # (the next chapter's heading and text are not this paragraph's)
        src = next((l for l in L if l.startswith('Kilde:')), '')
        ans = ' '.join(l.strip() for l in L[1:] if l.strip() and not l.startswith('Kilde:') and not l.startswith('#') and not l.startswith('- '))
        out.append((L[0][4:].strip(), ans, src))
    return out


def cited(text):
    """{file in src/: the names (functions, tables, keys) the FAQ cites for it}, from the source lines: «`src/…` (`name`, `name`)»."""
    out = {}
    for _, _, src in paragraphs(text):
        for part in src[len('Kilde:'):].split(';'):
            t = TICK.findall(part)
            if t and t[0].startswith('src/'): out.setdefault(t[0], set()).update(x for x in t[1:] if not x.startswith(('src/', 'docs/')))
    return out


def changed_names(diff, names):
    """The names among `names` that a -U0 diff of one file touches: on a changed line, or as the function the hunk is in."""
    hit = set()
    for l in (diff or '').split('\n'):
        if l.startswith(('+++', '---')): continue
        if l.startswith('@@'): l = l.split('@@', 2)[-1]
        elif not l.startswith(('+', '-')): continue
        hit |= {n for n in names if n in l}
    return hit


def stops(files, faq_text=None, diffs=None):
    """Why the change does not go out by itself (a list, empty when it may). files: the changed paths; faq_text: the FAQ on the working
    branch; diffs: {file: its -U0 diff} or None (then every change of a listed file counts)."""
    files = set(files)
    if FAQ in files: return []
    names = cited(faq_text or '')
    out = []
    for f in sorted(files & set(MEKANIKK)):
        if set(MEKANIKK[f]) & files: continue
        if diffs is not None and (diffs.get(f) or '').strip() and names.get(f):   # (an empty diff is a diff that could not be read: every change counts)
            hit = changed_names(diffs[f], names[f])
            if not hit: continue
            what = ' (%s)' % ', '.join(sorted(hit))
        else: what = ''
        out.append('%s%s er kilde for svar i %s, og verken den eller systemdokumentet (%s) er rørt: les avsnittene (faqsjekk.py --avsnitt %s) og oppdater dem'
                   % (f, what, FAQ, ', '.join(os.path.basename(d) for d in MEKANIKK[f]), f))
    return out


def git(repo, *a):
    return subprocess.run(['git', '-C', repo] + list(a), capture_output=True).stdout.decode('utf-8', 'surrogateescape')   # (bytes: no line break translated)


def from_git(base, head='HEAD', repo=ROOT, faq_root=ROOT):
    """stops() for the change between base and head in repo. The FAQ is read from faq_root (the gate's own tree: a fix cannot change the
    list it is judged by)."""
    mb = git(repo, 'merge-base', head, base).strip() or base
    files = [f for f in git(repo, 'diff', '--name-only', '--no-renames', mb, head).split('\n') if f]
    try: faq = open(os.path.join(faq_root, FAQ), encoding='utf-8').read()
    except OSError: faq = ''
    return stops(files, faq, {f: git(repo, 'diff', '-U0', '--no-renames', mb, head, '--', f) for f in files if f in MEKANIKK})


def selftest():
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    faq = ('# x\n\n### Hva skjer over kvoten?\n\nDen inndras.\n\nKilde: `docs/systemer/kvoter-og-regler.md` («5.5»); `src/js/core/05-vessels.js` (`TI_RULE`); `src/js/ui/07c-handbook.js` (`HB`, `kvover`)\n\n'
           '### Hvor selger jeg?\n\nPå mottaket.\n\nKilde: `docs/systemer/priser-og-salg.md`; `src/js/core/03-simulation.js` (`clsPrice`)\n')
    core = 'src/js/core/05-vessels.js'
    eq('avsnittene og navnene', (len(paragraphs(faq)), cited(faq)[core], cited(faq)['src/js/ui/07c-handbook.js']), (2, {'TI_RULE'}, {'HB', 'kvover'}))
    eq('en mekanikkfil alene stoppes', len(stops([core, 'tests/x.py'], faq)), 1)
    eq('med FAQ-en rørt går den', stops([core, FAQ], faq), [])
    eq('med systemdokumentet for fila rørt går den', stops([core, 'docs/systemer/kvoter-og-regler.md'], faq), [])
    eq('et annet systemdokument teller ikke', len(stops([core, 'docs/systemer/redskap.md'], faq)), 1)
    eq('en fil utenfor lista stoppes ikke', stops(['src/js/ui/05-phone.js', 'src/styles.css'], faq), [])
    d_hit = '--- a/x\n+++ b/x\n@@ -10 +10 @@ const TI_RULE = {\n-  share: 0.2,\n+  share: 0.3,\n'
    d_miss = '--- a/x\n+++ b/x\n@@ -900 +900 @@ function drawWake(b){\n-  const a = 1;\n+  const a = 2;\n'
    eq('diffen rører det FAQ-en siterer: stoppes, med navnet', ['TI_RULE' in w for w in stops([core], faq, {core: d_hit})], [True])
    eq('diffen rører noe annet i fila: går', stops([core], faq, {core: d_miss}), [])
    eq('navnet på en endret linje teller også', len(stops([core], faq, {core: '@@ -1 +1 @@\n+const x = TI_RULE.share * 2;\n'})), 1)
    eq('en fil i lista uten siterte navn: hver endring teller', len(stops(['src/js/core/10-gear.js'], faq, {'src/js/core/10-gear.js': d_miss})), 1)
    eq('uten diffen teller hver endring', len(stops([core], faq, None)), 1)
    eq('en tom diff (git svarte ikke) teller som en endring', len(stops([core], faq, {core: ''})), 1)
    eq('teksten etter siste avsnitt (neste kapittel) er ikke svaret', paragraphs(faq + '\n## Sjekket mot koden\n\nBlir et svar galt, rettes det.\n')[-1][1], 'På mottaket.')
    # the list and the real FAQ together
    try: real = open(os.path.join(ROOT, FAQ), encoding='utf-8').read()
    except OSError: real = None
    eq('FAQ-en finnes', real is not None, True)
    if real is not None:
        P = paragraphs(real)
        eq('hvert avsnitt har en kilde som finnes', [q for q, _, s in P if not s or not all(os.path.exists(os.path.join(ROOT, p)) for p in TICK.findall(s) if p.startswith(('src/', 'docs/')))], [])
        eq('minst 30 avsnitt', len(P) >= 30, True)
        eq('hver fil FAQ-en siterer, står i lista', sorted(set(cited(real)) - set(MEKANIKK)), [])
        eq('hvert navn FAQ-en siterer, finnes i fila', sorted('%s: %s' % (f, n) for f, ns in cited(real).items() for n in ns
                                                           if n not in open(os.path.join(ROOT, f), encoding='utf-8').read()), [])
    eq('lista: hver fil og hvert dokument finnes', sorted(p for f, ds in MEKANIKK.items() for p in [f] + ds if not os.path.exists(os.path.join(ROOT, p))), [])
    print(('FEIL faqsjekk selftest: %d' % bad) if bad else 'OK faqsjekk selftest')
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base'); ap.add_argument('--head', default='HEAD'); ap.add_argument('--avsnitt'); ap.add_argument('--liste', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.liste:
        for f, ds in MEKANIKK.items(): print('%s  (%s)' % (f, ', '.join(ds)))
        return 0
    if a.avsnitt:
        for q, ans, src in paragraphs(open(os.path.join(ROOT, FAQ), encoding='utf-8').read()):
            if '`%s`' % a.avsnitt in src: print('### %s\n%s\n%s\n' % (q, ans, src))
        return 0
    if not a.base: ap.error('--base, --avsnitt, --liste eller --selftest')
    why = from_git(a.base, a.head)
    for w in why: print('FAQ: ' + w)
    if not why: print('OK faqsjekk: ingen mekanikkendring uten FAQ-en eller systemdokumentet')
    return 3 if why else 0


if __name__ == '__main__':
    sys.exit(main())
