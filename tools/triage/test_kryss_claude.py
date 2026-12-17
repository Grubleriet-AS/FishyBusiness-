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
        for p in [pr(draft=True), pr(state='closed'), pr(base={'ref': 'main'}),
                  pr(body='bygget-av: claude\nfiler: a.py'), pr(body=pr()['body'].replace(A, B)),
                  pr(body=pr()['body'] + '\nbygget-av: codex'), pr(author_association='NONE'),
                  pr(body=pr()['body'] + '\nretting: egen økt'),
                  pr(body=pr()['body'].replace('a.py, b.py', '')),
                  pr(head=dict(pr()['head'], repo={'full_name': 'another/fork'})),
                  pr(head=dict(pr()['head'], ref='codex/test')), pr(head=dict(pr()['head'], ref='main')),
                  pr(labels=[{'name': 'autofix'}]), pr(labels=[{'name': 'venter-pa-jonas'}])]:
            with self.subTest(p=p):
                self.assertIsNone(fs.decision(p, [], [no()]))

    def test_other_session(self):
        self.assertFalse(fs.free(pr(), [pr(), pr(number=14, draft=True, head={'ref': 'claude/new'})]))
        self.assertFalse(fs.free(pr(), [pr(), pr(number=14, body='filer: c.py')]))
        self.assertTrue(fs.free(pr(), [pr(), pr(number=14, body='filer: c.py', head={'ref':'claude/other'})]))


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

if __name__ == '__main__':
    unittest.main()
