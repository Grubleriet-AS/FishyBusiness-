#!/usr/bin/env python3
"""The second independent check of an automatic fix: what Codex, a model of another family, answered on the pull request (K1 of
docs/planer/grunnmuren-2.md, 15.12.2026). Jonas 15.12.2026: «Jeg sitter egentlig bare å endrer merkelapper til jonas-har-sett», and
of the way it runs: «nå har jeg et chatgpt abonnement med tilgang til codex og dermed må vi klare å bruke dette».

Codex reviews the pull request itself, as OpenAI's own GitHub app (chatgpt-codex-connector[bot]), on the ChatGPT subscription: no
API key and no job of ours runs a model. It is asked with the comment «@codex review» and reads AGENTS.md («Review guidelines»).
What it writes was read off pull request #707, 15.12.2026:

- one summary comment, changed in place, with the machine line
  `<!-- codex-review-state:v1 {"code_review": {"commit_sha": <40 hex>, "has_any_findings": false, "status": "completed"}, …} -->`;
- when it found nothing: a receipt, `<!-- codex-review-receipt:v1 -->`, «Codex Review: Didn't find any major issues.» and
  «**Reviewed commit:** `<10 hex>`», and a 👍 on the pull request;
- when it found something: a review on the pull request with its comments (OpenAI's documentation; not yet seen here).

This file reads that and says yes, no or no verdict. Yes only when the app itself says «completed, no findings» for exactly the
commit, its receipt for that commit stands as it was written, after the last push, and the app has no review with findings on the
commit. Anyone with write access can change the text of another's comment, so the receipt must be unchanged since it was made; nobody
but the app can write a comment or a review under its name. If OpenAI changes the wording, the answer is «no verdict», and the fix
waits for Jonas: never a yes.

tools/autofix/gate.py asks for the yes beside `kontroll-ok` when the repository variable CODEX_KONTROLL is `on`;
.github/workflows/kontroll-codex.yml sets the labels codex-ok and codex-nei from it, for the eye and for the coordinator.

    codexdom.py --dom COMMENTS.json --reviews REVIEWS.json --sha S [--etter T]   prints «CODEX: JA|NEI|INGEN <sha>», the reason, «RUNDE n»
    codexdom.py --selftest
"""
import argparse, datetime, json, re, sys

BOT = 'chatgpt-codex-connector[bot]'
STATE = re.compile(r'<!-- codex-review-state:v1 (\{.*?\}) -->')
KVITT = '<!-- codex-review-receipt:v1 -->'
RENT = "Didn't find any major issues"
LEST = re.compile(r'\*\*Reviewed commit:\*\* `([0-9a-f]{7,40})`')
JA, NEI, INGEN = 'ja', 'nei', 'ingen'


def _t(s):
    try: return datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp()
    except ValueError: return None


def fra_codex(o):
    """True when a comment or a review is the app's own (the login is the app's alone; a person cannot have a name in brackets)."""
    u = (o or {}).get('user') or {}
    return u.get('login') == BOT and u.get('type') == 'Bot'


def tilstand(comments, sha):
    """The app's own state of its code review of commit sha ({status, has_any_findings, …}) from its summary comment; None when it
    has none for that commit."""
    for c in reversed(comments or []):
        if not fra_codex(c): continue
        m = STATE.search(str(c.get('body') or ''))
        if not m: continue
        try: st = json.loads(m.group(1)).get('code_review')
        except (ValueError, AttributeError): continue
        if isinstance(st, dict) and st.get('commit_sha') == sha: return st
    return None


def kvittering(comments, sha, etter=None):
    """True when the app's receipt of a review without findings stands for commit sha: its own comment, not changed since it was
    made, naming the commit (at least ten characters of it), and made after the time etter (the last push; None: any time)."""
    for c in comments or []:
        b = str((c or {}).get('body') or '')
        if not fra_codex(c) or not b.startswith(KVITT) or RENT not in b: continue
        if not c.get('created_at') or c.get('created_at') != c.get('updated_at'): continue
        m = LEST.search(b)
        if not m or len(m.group(1)) < 10 or not str(sha).startswith(m.group(1)): continue
        if etter is not None and (_t(etter) is None or _t(c['created_at']) is None or _t(c['created_at']) <= _t(etter)): continue
        return True
    return False


def dom(comments, reviews, sha, etter=None):
    """(ja | nei | ingen, why): Codex' verdict on commit sha. reviews: the pull request's reviews ([{user, commit_id, state}])."""
    kort = str(sha)[:12]
    if any(fra_codex(r) and r.get('commit_id') == sha for r in reviews or []): return NEI, 'Codex har lagt en gjennomgang med funn på commit %s' % kort
    st = tilstand(comments, sha)
    if st is None: return INGEN, 'Codex har ingen gjennomgang av commit %s' % kort
    if st.get('has_any_findings') is True: return NEI, 'Codex fant noe i commit %s' % kort
    if st.get('status') != 'completed': return INGEN, 'Codex er ikke ferdig med commit %s' % kort
    if st.get('has_any_findings') is not False: return INGEN, 'Codex sier ikke om den fant noe i commit %s' % kort
    if not kvittering(comments, sha, etter): return INGEN, 'Codex sier «ingen funn» for commit %s, men kvitteringen mangler, er endret eller er eldre enn siste push' % kort
    return JA, ''


def runde_av(reviews, sha):
    """The round of a verdict for commit sha: one more than the earlier commits Codex has a review with findings on."""
    return 1 + len({r.get('commit_id') for r in reviews or [] if fra_codex(r) and r.get('commit_id') and r.get('commit_id') != sha})


def tell(prs):
    """The week's numbers for the weekly report, from the pull requests of automatic fixes ([{number, merged_at, title, body,
    labels: [{name}]}]): {dommer, nei, omgjort, reversert}: fixes with a verdict (the label codex-ok or codex-nei), those with a no,
    those merged although the verdict was a no (Jonas overruled it), and those merged on a yes that a later pull request reverts."""
    lab = lambda p: {l.get('name') for l in p.get('labels') or []}
    med = [p for p in prs or [] if 'autofix' in lab(p) and lab(p) & {'codex-ok', 'codex-nei'}]
    snur = ' '.join('%s %s' % (p.get('title') or '', p.get('body') or '') for p in prs or [] if re.search(r'revert|reverser', (p.get('title') or '') + ' ' + (p.get('body') or ''), re.I))
    return {'dommer': len(med), 'nei': sum('codex-nei' in lab(p) for p in med), 'omgjort': sum(1 for p in med if 'codex-nei' in lab(p) and p.get('merged_at')),
            'reversert': sum(1 for p in med if 'codex-ok' in lab(p) and p.get('merged_at') and re.search(r'#%d\b' % p['number'], snur))}


def tell_linje(T):
    if not T or not T.get('dommer'): return 'Ingen rettinger med dom denne uka.'
    return '%d rettinger med dom, %d med nei. %d flettet av Jonas etter et nei. %d sluppet etter et ja og siden reversert.' % (T['dommer'], T['nei'], T['omgjort'], T['reversert'])


def selftest():
    bad = []
    def chk(what, got, want):
        if got != want: bad.append(what); print('FEIL %s: %r != %r' % (what, got, want))
    A, B = '57a58e0995b4f0a575f4c805c45ab50176d9bc6f', 'b' * 40
    bot = {'login': BOT, 'type': 'Bot'}
    # the two comments as the app wrote them on pull request #707, 15.12.2026 (the bodies shortened after the lines that are read)
    def sammendrag(sha=A, funn=False, status='completed', user=bot):
        st = {'code_review': {'commit_sha': sha, 'has_any_findings': funn, 'has_unresolved_findings': funn, 'status': status}, 'security_review': {'commit_sha': None, 'has_any_findings': None, 'has_unresolved_findings': None, 'status': None}}
        return {'user': user, 'created_at': '2026-12-15T10:43:32Z', 'updated_at': '2026-12-15T10:48:46Z',
                'body': '<!-- codex-pull-request-review-summary -->\n<!-- codex-review-state:v1 %s -->\n\n<details>\n<summary><strong>Codex Review Summary</strong>: ✅ Completed</summary>' % json.dumps(st, separators=(',', ':'))}
    def kvitt(sha=A, user=bot, at='2026-12-15T10:48:45Z', endret=None, tekst="Codex Review: Didn't find any major issues. Keep them coming!", n=10):
        return {'user': user, 'created_at': at, 'updated_at': endret or at, 'body': '%s\n\n%s\n\n**Reviewed commit:** `%s`\n\n<details>' % (KVITT, tekst, sha[:n])}
    push = '2026-12-15T10:40:00Z'
    d = lambda comments, reviews=(), sha=A, etter=push: dom(list(comments), list(reviews), sha, etter)[0]
    chk('som på #707: ferdig, ingen funn, kvittering etter siste push', d([sammendrag(), kvitt()]), JA)
    chk('ingenting fra Codex', d([]), INGEN)
    chk('en annen commit enn den som prøves', d([sammendrag(), kvitt()], sha=B), INGEN)
    chk('sammendraget uten kvitteringen', d([sammendrag()]), INGEN)
    chk('kvitteringen uten sammendraget', d([kvitt()]), INGEN)
    chk('Codex er ikke ferdig', d([sammendrag(status='in_progress'), kvitt()]), INGEN)
    chk('Codex fant noe', d([sammendrag(funn=True), kvitt()]), NEI)
    chk('funn er ikke sagt (null)', d([sammendrag(funn=None), kvitt()]), INGEN)
    chk('en gjennomgang med funn på commiten er et nei, hva enn kommentarene sier', d([sammendrag(), kvitt()], [{'user': bot, 'commit_id': A, 'state': 'COMMENTED'}]), NEI)
    chk('en gjennomgang på en eldre commit stopper ikke denne', d([sammendrag(), kvitt()], [{'user': bot, 'commit_id': B}]), JA)
    chk('en gjennomgang fra en annen enn Codex teller ikke', d([sammendrag(), kvitt()], [{'user': {'login': 'jonas', 'type': 'User'}, 'commit_id': A}]), JA)
    chk('kvitteringen er endret etter at den ble skrevet', d([sammendrag(), kvitt(endret='2026-12-15T11:00:00Z')]), INGEN)
    chk('kvitteringen er eldre enn siste push', d([sammendrag(), kvitt(at='2026-12-15T10:39:59Z')]), INGEN)
    chk('kvitteringen i samme sekund som siste push', d([sammendrag(), kvitt(at=push)]), INGEN)
    chk('tidspunktet for siste push er ukjent', dom([sammendrag(), kvitt()], [], A, 'i går')[0], INGEN)
    chk('uten krav om tid', dom([sammendrag(), kvitt()], [], A)[0], JA)
    chk('kvitteringen gjelder en annen commit', d([sammendrag(), kvitt(B)]), INGEN)
    chk('kvitteringen har for få tegn av commiten', d([sammendrag(), kvitt(n=7)]), INGEN)
    chk('kvitteringen har en annen ordlyd', d([sammendrag(), kvitt(tekst='Codex Review: Found 2 issues.')]), INGEN)
    folk = {'login': 'kodeagenten', 'type': 'User'}
    chk('sammendrag og kvittering skrevet av en annen', d([sammendrag(user=folk), kvitt(user=folk)]), INGEN)
    chk('et navn som ligner, av en bruker', d([sammendrag(user={'login': BOT, 'type': 'User'}), kvitt(user={'login': BOT, 'type': 'User'})]), INGEN)
    chk('kvitteringen av en annen, sammendraget ekte', d([sammendrag(), kvitt(user=folk)]), INGEN)
    chk('det siste sammendraget for commiten avgjør', (d([sammendrag(), sammendrag(funn=True), kvitt()]), d([sammendrag(funn=True), sammendrag(), kvitt()])), (NEI, JA))
    chk('en maskinlinje som ikke er JSON', d([dict(sammendrag(), body='<!-- codex-review-state:v1 {ja} -->'), kvitt()]), INGEN)
    chk('grunnen sier hva som mangler', ['kvitteringen' in dom([sammendrag()], [], A)[1], 'ingen gjennomgang' in dom([], [], A)[1], 'fant noe' in dom([sammendrag(funn=True)], [], A)[1]], [True] * 3)
    chk('runden: første dom', runde_av([], A), 1)
    chk('runden: Codex hadde funn på en eldre commit', runde_av([{'user': bot, 'commit_id': B}, {'user': bot, 'commit_id': B}], A), 2)
    chk('runden: samme commit, og andres gjennomganger, teller ikke', runde_av([{'user': bot, 'commit_id': A}, {'user': folk, 'commit_id': B}], A), 1)
    L = lambda *n: [{'name': x} for x in n]
    T = tell([{'number': 1, 'merged_at': 'x', 'labels': L('autofix', 'codex-nei')}, {'number': 2, 'merged_at': None, 'labels': L('autofix', 'codex-nei')},
              {'number': 3, 'merged_at': 'x', 'labels': L('autofix', 'codex-ok')}, {'number': 4, 'merged_at': 'x', 'labels': L('autofix')}, {'number': 5, 'merged_at': 'x', 'labels': L('codex-ok')},
              {'number': 9, 'merged_at': None, 'title': 'Reverserer #3: krasj i kartet', 'labels': []}])
    chk('ukas tall', T, {'dommer': 3, 'nei': 2, 'omgjort': 1, 'reversert': 1})
    chk('ukas linje', (tell_linje(T).startswith('3 rettinger med dom, 2 med nei'), tell_linje({})), (True, 'Ingen rettinger med dom denne uka.'))
    import os
    rot = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ag = open(os.path.join(rot, 'AGENTS.md'), encoding='utf-8').read()
    chk('AGENTS.md peker på regelfilene og har retningslinjene for gjennomgang', [r in ag for r in ('CLAUDE.md', 'docs/regler-bakgrunn.md', 'docs/engasjement.md', '## Review guidelines')], [True] * 4)
    print('codexdom selftest: %s' % ('OK' if not bad else 'FEIL (%d)' % len(bad)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dom'); ap.add_argument('--reviews'); ap.add_argument('--sha', default=''); ap.add_argument('--etter'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.dom:
        les = lambda p: json.load(open(p, encoding='utf-8')) if p else []
        rev = les(a.reviews); svar, hvorfor = dom(les(a.dom), rev, a.sha, a.etter)
        print('CODEX: %s %s' % (svar.upper(), a.sha)); print(hvorfor); print('RUNDE %d' % runde_av(rev, a.sha)); return 0
    ap.print_help(); return 2


if __name__ == '__main__':
    sys.exit(main())
