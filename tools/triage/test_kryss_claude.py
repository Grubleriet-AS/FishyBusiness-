"""FS8: GitHub fixtures, real lock on an isolated bare repository. Never contact GitHub."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

import kryss_claude as fs
import laas

A, B = 'a' * 40, 'b' * 40
BOT = {'type': 'Bot', 'login': 'chatgpt-codex-connector[bot]'}


def pr(sha=A, **kw):
    p = dict(state='open', draft=False, number=12, author_association='MEMBER',
             base={'ref': fs.WORK}, head={'ref': 'claude/test', 'sha': sha, 'repo': {'full_name': fs.REPO}},
             body='bygget-av: claude\nfiler: a.py, b.py\nretting: driften ' + sha, labels=[])
    return dict(p, **kw)


def no(sha=A):
    return dict(user=BOT, commit_id=sha)


class Selection(unittest.TestCase):
    def test_head_only(self):
        self.assertEqual(fs.decision(pr(), [], [no()]), 'RETT')
        for review in [no(B), dict(no(), user={'login': BOT['login'], 'type': 'User'})]:
            self.assertIsNone(fs.decision(pr(), [], [review]))
        self.assertIsNone(fs.decision(pr(), [], []))
        self.assertEqual(fs.decision(pr(), [], [no(), no()]), 'RETT')
        self.assertEqual(fs.decision(pr(B, body=pr()['body']), [], [no(), no(B)]), 'VENT')

    def test_not_ours(self):
        # Not handed over to us: never a word about them.
        for p in [pr(state='closed'), pr(base={'ref': 'main'}), pr(body='bygget-av: claude\nfiler: a.py'),
                  pr(body='bygget-av: claude\nfiler: a.py\nretting: egen økt'),
                  pr(body=pr()['body'].replace('claude', 'codex')), pr(draft=True, head=dict(pr()['head'], ref='codex/test')),
                  pr(head=dict(pr()['head'], repo={'full_name': 'another/fork'})), pr(head=dict(pr()['head'], repo=None)),
                  pr(labels=[{'name': 'autofix'}]), pr(labels=[{'name': 'venter-pa-jonas'}])]:
            with self.subTest(p=p):
                self.assertIsNone(fs.decision(p, [], [no()]))

    def test_handed_over_but_not_taken_says_why(self):
        # Handed over, and Codex said no to the newest commit: never taken, and never silent.
        head, body = pr()['head'], pr()['body']
        for p, why in [(pr(draft=True), 'utkast'),
                       (pr(author_association='NONE'), 'forfatteren'),
                       (pr(head=dict(head, ref='ccr-abc')), 'grenen'), (pr(head=dict(head, ref='main')), 'grenen'),
                       (pr(body=body + '\nbygget-av: codex'), None),
                       (pr(body=body + '\nretting: egen økt'), 'retting:'),
                       (pr(body=body.replace('a.py, b.py', '')), 'filer:'),
                       (pr(body=body.replace('a.py, b.py', '(ny)')), 'filer:'),
                       (pr(body=body.replace('bygget-av: claude\n', '')), 'bygget-av:'),
                       (pr(body=body.replace(A, 'abc')), 'retting:'),
                       (pr(body=body.replace('retting:', '- retting:')), 'retting:'),
                       (pr(body=body.replace('retting: driften ' + A, '**retting:** `driften ' + A + '`')), 'retting:'),
                       (pr(body=body.replace(A, B)), 'eldre commit')]:
            with self.subTest(p=p):
                got = fs.decision(p, [], [no()])
                if why is None:
                    self.assertIsNone(got)
                else:
                    self.assertTrue(got.startswith('STÅR '), got)
                    self.assertIn(why, got)
                # Without a no for the newest commit there is nothing to say.
                self.assertIsNone(fs.decision(p, [], []))
                self.assertIsNone(fs.decision(p, [], [no(B)]))
        self.assertEqual(fs.decision(pr(), [], [no()], held='#14 har a.py'), 'STÅR #14 har a.py')
        # The second no waits for Jonas whoever holds the files.
        self.assertEqual(fs.decision(pr(), [], [no()], used=True, held='#14 har a.py'), 'VENT')

    def test_the_oldest_keeps_the_file(self):
        def at(day, **kw):
            return pr(created_at='2026-12-%02dT10:00:00Z' % day, **kw)
        mine, other = at(20), {'head': {'ref': 'codex/other', 'sha': B}}
        self.assertEqual(fs.blocker(mine, [mine]), '')
        for draft in (False, True):
            older = at(19, number=14, draft=draft, body='filer: b.py, c.py', **other)
            self.assertIn('#14', fs.blocker(mine, [mine, older]))
            self.assertIn('b.py', fs.blocker(mine, [mine, older]))
            self.assertEqual(fs.blocker(mine, [mine, at(21, number=14, draft=draft, body='filer: b.py, c.py', **other)]), '')
        self.assertEqual(fs.blocker(mine, [mine, at(19, number=14, body='filer: c.py', **other)]), '')
        # Another session on the same branch stops it, also a younger one.
        self.assertIn('#14', fs.blocker(mine, [mine, at(21, number=14, body='filer: c.py')]))
        # The routine's own fix that waits for Jonas holds the files it really touches, also a younger one.
        fix = at(21, number=14, body='**Risiko:** middels', files=['b.py'], head={'ref': 'fiks/x', 'sha': B})
        with patch.object(fs.prlaas, 'klasse', lambda p: 'middels' if p['number'] == 14 else None), \
                patch.object(fs, 'now', lambda: fs.datetime.datetime(2026, 12, 21, 12, tzinfo=fs.datetime.timezone.utc)):
            self.assertIn('#14', fs.blocker(mine, [mine, fix]))
            self.assertEqual(fs.blocker(mine, [mine, dict(fix, files=['c.py'])]), '')

    def test_words_are_not_files(self):
        mine = pr(body=pr()['body'].replace('a.py, b.py', 'a.py (ny), b.py og tools/c.py'))
        other = pr(number=11, body='filer: q.py (ny) og r.py', head={'ref': 'claude/other'})
        self.assertEqual(fs.blocker(mine, [mine, other]), '')
        self.assertEqual(fs.files(mine), ['a.py', 'b.py', 'tools/c.py'])
        self.assertIn('#11', fs.blocker(mine, [mine, dict(other, body='filer: q.py (ny), tools/c.py')]))


class Lock(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.remote = str(root / 'remote')
        self.dirs = [root / 'a', root / 'b']
        def git(*args):
            return subprocess.check_output(['git', *args], stderr=subprocess.PIPE, text=True).strip()
        git('init', '--bare', self.remote)
        git('clone', self.remote, self.dirs[0])
        self.cwd = self.dirs[0]
        git('-C', self.cwd, '-c', 'user.name=test', '-c', 'user.email=test@example.org',
            'commit', '--allow-empty', '-m', 'seed')
        git('-C', self.cwd, 'push', 'origin', 'HEAD:refs/heads/' + fs.WORK)
        git('clone', self.remote, self.dirs[1])
        self.assertTrue(laas.take(self.cwd, 'origin', 'test', 'seed')[0])
        self.assertTrue(laas.give(self.cwd, 'origin'))

    def test_race_and_restart(self):
        # Both clones see the same unlocked parent before either pushes.
        barrier = threading.Barrier(2)
        put = laas.put
        def together(*args):
            barrier.wait(timeout=8)
            return put(*args)
        with patch.object(laas, 'put', together), ThreadPoolExecutor(2) as pool:
            claims = list(pool.map(lambda d: fs.claim(d, 12, A), self.dirs))
        self.assertEqual(sum(bool(c) for c in claims), 1)
        token = next(c for c in claims if c)
        self.assertFalse(fs.claim(self.cwd, 13, A))
        self.assertFalse(fs.release(self.cwd, 12, B, token))
        self.assertTrue(fs.release(self.cwd, 12, A, token))
        self.assertFalse(fs.claim(self.cwd, 12, B))
        self.assertEqual(laas.takes(self.cwd, 'origin'), 1)
        with patch.object(fs, 'OPUS_TAK', 1):
            self.assertFalse(fs.claim(self.cwd, 13, A))
        self.assertTrue(fs.claim(self.cwd, 13, B))
        self.assertFalse(fs.release(self.cwd, 12, A, token))

    def test_handoff_and_review(self):
        # Push a single real commit to a throwaway remote, with all GitHub
        # requests replaced by local fixtures. Check the order of the calls.
        def git(*args):
            return laas.git(self.cwd, *args, check=True).stdout.strip()
        head = git('rev-parse', 'HEAD')
        git('push', 'origin', 'HEAD:refs/heads/claude/test')
        (self.cwd / 'a.py').write_text('pass\n')
        git('add', 'a.py')
        git('-c', 'user.name=test', '-c', 'user.email=test@example.org', 'commit', '-m', 'repair')
        child = git('rev-parse', 'HEAD')
        current = pr(head)
        sent = []
        def remote():
            return git('ls-remote', 'origin', 'refs/heads/claude/test').split()[0]
        def github(path, *args):
            if path == fs.API + '/pulls/12':
                return dict(current, head=dict(current['head'], sha=remote()))
            if path.startswith(fs.API + '/pulls?'):
                return [current]
            if '/reviews?' in path:
                return [no(head)]
            if '/comments?' in path:
                return []
            self.assertEqual(path, fs.API + '/issues/12/comments')
            self.assertEqual(remote(), child)
            sent.append(args)
        with patch.object(fs, 'gh', github), patch.object(fs, 'ROOT', self.cwd):
            self.assertEqual(fs.fresh(12, head), current)
            token = fs.claim(self.cwd, 12, head)
            with self.assertRaises(RuntimeError):
                fs.publish(self.cwd, 12, head, 'other', child)
            with self.assertRaises(RuntimeError):
                fs.publish(self.cwd, 12, head, token, head)
            current['body'] = current['body'].replace('a.py', 'c.py')
            with self.assertRaisesRegex(RuntimeError, 'reservasjonen'):
                fs.publish(self.cwd, 12, head, token, child)
            current['body'] = pr(head)['body']
            with patch.object(fs, 'fresh', return_value=current), patch.object(fs, 'gh', return_value=pr(B)):
                with self.assertRaisesRegex(RuntimeError, 'før push'):
                    fs.publish(self.cwd, 12, head, token, child)
            self.assertEqual(remote(), head)
            self.assertEqual(sent, [])
            fs.publish(self.cwd, 12, head, token, child)
            self.assertEqual(sent, [('-f', 'body=@codex review')])
            self.assertTrue(fs.release(self.cwd, 12, head, token, sent=True))
            self.assertEqual(laas.takes(self.cwd, 'origin'), 1)
            with self.assertRaises(RuntimeError):
                fs.publish(self.cwd, 12, head, token, child)
            self.assertEqual(len(sent), 1)

    def test_withdrawn_handoff_stops_before_launch(self):
        with patch.object(fs, 'ROOT', self.cwd), patch.object(fs, 'fresh', side_effect=[
                pr(), RuntimeError('withdrawn')]), patch.object(fs.sys, 'argv', [
                    'fs8', '--ta', '12', '--sha', A]):
            with self.assertRaisesRegex(RuntimeError, 'withdrawn'):
                fs.main()
        self.assertFalse(laas.busy(laas.head(self.cwd, 'origin')))

    @patch('builtins.print')
    def test_second_no_waits_even_without_old_review(self, output):
        token = fs.claim(self.cwd, 12, A)
        self.assertTrue(fs.release(self.cwd, 12, A, token, sent=True))
        current = pr(B, body=pr()['body'])
        def replies(path):
            return [no(B)] if path.endswith('/reviews') else []
        with patch.object(fs, 'ROOT', self.cwd), patch.object(fs, 'pages', replies), \
                patch.object(fs, 'reservations', return_value=[current]), \
                patch.object(fs, 'gh', return_value=current), patch.object(fs.kryss, 'label') as label:
            fs.listing(False)
            output.assert_called_once_with('VENT', 12, B)
            label.assert_not_called()
            fs.listing(True)
            label.assert_called_once_with(12, add=['venter-pa-jonas'])


    @patch('builtins.print')
    def test_list_says_why_a_handed_over_pr_stands(self, output):
        def replies(path):
            return [no(B)] if path.endswith('/reviews') else []
        # The base branch was merged in after the handoff, so the line names an older commit; and a draft alone in the list.
        for current, why in [(pr(B, body=pr()['body']), 'eldre commit'), (pr(B, draft=True), 'utkast')]:
            output.reset_mock()
            with self.subTest(why=why), patch.object(fs, 'ROOT', self.cwd), patch.object(fs, 'pages', replies), \
                    patch.object(fs, 'reservations', return_value=[current]), \
                    patch.object(fs, 'gh', return_value=current), patch.object(fs.kryss, 'label') as label:
                fs.listing(True)
                output.assert_called_once()
                self.assertEqual(output.call_args.args[:3], ('STÅR', 12, B))
                self.assertIn(why, output.call_args.args[3])
                label.assert_not_called()

    @patch('builtins.print')
    def test_list_asks_who_holds_the_files_and_the_lock(self, output):
        # The routine's own fix waits for Jonas with b.py, which only GitHub's list of its files says.
        fix = pr(number=11, body='**Risiko:** middels', head={'ref': 'fiks/x', 'sha': B}, created_at=fs.now().strftime('%Y-%m-%dT%H:%M:%SZ'))
        def replies(path):
            if path.startswith('pulls?'):
                return [pr(), dict(fix)]
            return {'pulls/11/files': [{'filename': 'b.py'}], 'pulls/12/reviews': [no()]}.get(path, [])
        with patch.object(fs, 'ROOT', self.cwd), patch.object(fs, 'pages', replies), \
                patch.object(fs.prlaas, 'klasse', lambda p: 'middels' if p['number'] == 11 else None):
            fs.listing(False)
            self.assertEqual(output.call_args.args[:3], ('STÅR', 12, A))
            self.assertIn('#11', output.call_args.args[3])
            output.reset_mock()
            self.assertTrue(laas.take(self.cwd, 'origin', 'driften', 'steg 1')[0])
            fs.listing(False)
        output.assert_called_once()
        self.assertTrue(output.call_args.args[0].startswith('STOPP'))

    def git(self, *args):
        return subprocess.check_output(['git', *map(str, args)], stderr=subprocess.PIPE, text=True).strip()

    def commits(self, branch, n):
        me = ['-C', self.cwd, '-c', 'user.name=test', '-c', 'user.email=test@example.org']
        for i in range(n):
            self.git(*me, 'commit', '--allow-empty', '-m', 'c%d' % i)
        self.git('-C', self.cwd, 'push', 'origin', 'HEAD:refs/heads/' + branch)

    def test_shallow_clone_takes_the_lock(self):
        # klynge.py --belonn fetches main with --depth=200 before 6c: the clone is shallow, the lock's own log is whole.
        self.commits('main', 5)
        clone = self.cwd.parent / 'driften'
        self.git('clone', 'file://' + self.remote, clone)
        self.git('-C', clone, 'fetch', '--depth=2', 'origin', '+main:refs/remotes/origin/main')
        self.assertEqual(self.git('-C', clone, 'rev-parse', '--is-shallow-repository'), 'true')
        token = fs.claim(clone, 12, A)
        self.assertTrue(token)
        self.assertTrue(fs.release(clone, 12, A, token))
        self.assertFalse(fs.claim(clone, 12, B))

    def test_cut_lock_log_is_fetched_before_it_is_trusted(self):
        # The one attempt on #12 lies deeper than the clone reaches: it must still count, and so must the day's agents.
        token = fs.claim(self.cwd, 12, A)
        self.assertTrue(fs.release(self.cwd, 12, A, token))
        for i in range(4):
            self.assertTrue(laas.take(self.cwd, 'origin', 'test', 'r%d' % i)[0])
            self.assertTrue(laas.give(self.cwd, 'origin'))
        def shallow(name):
            clone = self.cwd.parent / name
            self.git('clone', '--depth=2', '--no-single-branch', 'file://' + self.remote, clone)
            tip = laas.head(clone, 'origin')[0]
            self.assertEqual(self.git('-C', clone, 'rev-list', '--count', tip), '2')
            return clone
        self.assertFalse(fs.claim(shallow('used'), 12, B))
        with patch.object(fs, 'OPUS_TAK', 1):
            self.assertFalse(fs.claim(shallow('full'), 13, A))
        self.assertTrue(fs.claim(shallow('free'), 13, A))

    def test_cut_lock_log_that_cannot_be_fetched_stops(self):
        for i in range(3):
            self.assertTrue(laas.take(self.cwd, 'origin', 'test', 'r%d' % i)[0])
            self.assertTrue(laas.give(self.cwd, 'origin'))
        clone = self.cwd.parent / 'cut'
        self.git('clone', '--depth=2', '--no-single-branch', 'file://' + self.remote, clone)
        real = laas.git
        def offline(cwd, *args, **kw):
            if any(str(a).startswith('--deepen') for a in args):
                return subprocess.CompletedProcess(args, 1, '', 'offline')
            return real(cwd, *args, **kw)
        with patch.object(laas, 'git', offline), self.assertRaisesRegex(RuntimeError, 'historikk'):
            fs.claim(clone, 12, A)
        self.assertFalse(laas.busy(laas.head(self.cwd, 'origin')))


if __name__ == '__main__':
    unittest.main()
