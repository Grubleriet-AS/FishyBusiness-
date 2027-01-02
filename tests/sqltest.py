"""The cloud's database (supabase/migrations/, 04.10.2026) on a local PostgreSQL with Supabase's auth stubs: the game's functions as a
player (hello, consent, batches of events, errors, the cloud save with its conflict rule, deleting the account), and the lock Jonas
asked for («Dette må ingen andre enn meg ha tilgang til»): no player reads a table or the dashboard, an admin without the second
factor (aal1) is refused, the admin with aal2 gets every panel. Needs the PostgreSQL server binaries (initdb, pg_ctl); prints OK or
FEIL, and SKIP without them."""
import datetime
import glob, json, os, re, shlex, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = lambda c: 'OK  ' if c else 'FEIL'
# KYST_PGBIN: the server's binaries somewhere else (09.12.2026: unpacked from Debian's package without root, docs/systemer/testing.md)
BIN = os.environ.get('KYST_PGBIN') or (sorted(glob.glob('/usr/lib/postgresql/*/bin')) or [''])[-1]
if not os.path.exists(os.path.join(BIN, 'initdb')):
    print('SKIP no PostgreSQL server binaries'); sys.exit(0)

STUB = """
create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.jwt() returns jsonb language sql stable as $$ select coalesce(nullif(current_setting('request.jwt.claims', true), ''), '{}')::jsonb $$;
create function auth.uid() returns uuid language sql stable as $$ select (auth.jwt() ->> 'sub')::uuid $$;
grant execute on function auth.jwt(), auth.uid() to anon, authenticated;
grant usage on schema public to anon, authenticated;
-- as on Supabase: new tables, sequences and functions in public give anon and authenticated every right
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges in schema public grant all on sequences to anon, authenticated, service_role;
alter default privileges in schema public grant all on functions to anon, authenticated, service_role;
-- Supabase's Vault (supabase_vault: vault.decrypted_secrets), which rt_ticket reads its secret from (20261105160000_rt_ticket.sql)
create schema vault; create table vault.decrypted_secrets (id uuid primary key default gen_random_uuid(), name text unique, decrypted_secret text, created_at timestamptz default now());
"""


WHO_USED = 'admin_lop,ban_grant_left,haill_import,haill_on,haill_use,hop_use,hop_void,lop_leg,shop_pending,shop_refund,shop_state,yard_use'   # the functions that read grants.used_at (HS2–HS4, HO3; KL3: lop_leg, a hop made in the race, for the flag only, and admin_lop's sums)


def main():
    tmp = tempfile.mkdtemp(prefix='dsbpg'); data = os.path.join(tmp, 'data'); sock = tmp
    user = 'postgres'
    run = lambda *a, **k: subprocess.run(list(a), capture_output=True, text=True, **k)
    # (as root through su, whose shell gets every argument quoted; as anyone else, GitHub's machine for one (regresjon.yml), the
    # arguments as they are. Before 19.11.2026 the server's options were quoted for su's shell only, and pg_ctl got the quotes as text)
    as_pg = (lambda cmd: ['su', 'postgres', '-c', ' '.join(shlex.quote(c) for c in cmd)]) if os.geteuid() == 0 else (lambda cmd: cmd)
    if os.geteuid() == 0: shutil.chown(tmp, 'postgres')
    r = run(*as_pg([os.path.join(BIN, 'initdb'), '-D', data, '-U', user, '-A', 'trust']))
    if r.returncode: print('FEIL initdb', r.stderr[-400:]); return
    r = run(*as_pg([os.path.join(BIN, 'pg_ctl'), '-D', data, '-o', "-k %s -c listen_addresses=''" % sock, '-l', os.path.join(tmp, 'log'), '-w', 'start']))
    if r.returncode: print('FEIL pg_ctl', r.stderr[-400:], open(os.path.join(tmp, 'log')).read()[-400:] if os.path.exists(os.path.join(tmp, 'log')) else ''); return
    try:
        def sql(q, claims=None, role=None, expect_err=False):
            pre = ''
            if role: pre += "set role %s; " % role
            if claims is not None: pre += "set request.jwt.claims = '%s'; " % json.dumps(claims)
            p = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-qAt', '-c', pre + q)
            if expect_err: return p.returncode != 0, p.stderr.strip()[-200:]
            if p.returncode: raise RuntimeError(p.stderr.strip()[:300] + " … " + p.stderr.strip()[-200:] + ' :: ' + q[:120])
            return p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''
        sql(STUB)
        mig = sorted(glob.glob(os.path.join(ROOT, 'supabase', 'migrations', '*.sql')))
        for m in mig:
            if os.environ.get('SQL_SPL') == '0' and m.endswith('_spillere.sql'): continue   # (#1006: who is a player, seen red without the file)
            if os.environ.get('SQL_HVA') == '0' and m.endswith('_hvaler.sql'): continue
            if os.environ.get('SQL_LAGHID') == '0' and m.endswith('_lag2_hid.sql'): continue   # (#1086: the fiskarlag lookups' index and body, seen red without the file)   # (#1010: who the revenue comes from, seen red without the file)
            if os.environ.get('SQL_CB4') == '0' and m.endswith('_cb4_felles.sql'): continue   # (CB4: the filter's, the flag's and the funnel's checks seen red without the file)
            if os.environ.get('SQL_CB5') == '0' and m.endswith('_cb5_batnavn.sql'): continue   # (CB5: the boat names' checks seen red without the file)
            if os.environ.get('SQL_LOP') == '0' and m.endswith('_kapplop.sql'): continue   # (KL3: the race's checks seen red without the file)
            if os.environ.get('SQL_RANK') == '0' and m.endswith('_rank_fs.sql'): continue   # (RANK1-c: the tab's checks seen red without the file)
            if os.environ.get('SQL_LPID') == '0' and m.endswith('_landings_player_id.sql'): continue   # (#510: the plan check seen red without the index)
            if os.environ.get('SQL_POKER') == '0' and m.endswith('_poker_ledger.sql'): continue   # (Puben 2 P3: the card table's checks seen red without the file)
            if os.environ.get('SQL_LAG2') == '0' and (m.endswith('_lag2.sql') or m.endswith('_lag2_avtale.sql')): continue   # (Fiskarlag 2 FL1: the lag's checks seen red without the file)
            if os.environ.get('SQL_AVT') == '0' and m.endswith('_lag2_avtale.sql'): continue   # (Fiskarlag 2 FL3: the agreements' checks seen red without the file)
            if (os.environ.get('SQL_UKE') == '0' or os.environ.get('SQL_AVT') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_uke.sql'): continue   # (Fiskarlag 2 FL4: the week's checks seen red without the file)
            if (os.environ.get('SQL_KANAL') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_kanal.sql'): continue   # (Fiskarlag 2 FL2: the channel's checks seen red without the file)
            if (os.environ.get('SQL_LIGA') == '0' or os.environ.get('SQL_UKE') == '0' or os.environ.get('SQL_AVT') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_liga.sql'): continue   # (Fiskarlag 2 FL5: the league's checks seen red without the file)
            if (os.environ.get('SQL_REC') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_rec.sql'): continue   # (Fiskarlag 2 FL5: the records' checks seen red without the file)
            if (os.environ.get('SQL_LIGA') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_liga_ev.sql'): continue
            if os.environ.get('SQL_POS') == '0' and m.endswith('_lag2_pos.sql'): continue   # (steg 208: the members on the chart, its checks seen red without the file)
            if os.environ.get('SQL_KVL') == '0' and m.endswith('_lag2_kvote.sql'): continue   # (steg 209: the lag's quotas, its checks seen red without the file)
            if any(os.environ.get(e) == '0' for e in ('SQL_FAD', 'SQL_HELP', 'SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')) and m.endswith('_lag2_fadder.sql'): continue   # (Fiskarlag 2 FL8: the fadder's and the link's checks seen red without the file)
            if any(os.environ.get(e) == '0' for e in ('SQL_HELP', 'SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')) and m.endswith('_lag2_help.sql'): continue   # (Fiskarlag 2 FL7: «Be laget»'s checks seen red without the file)
            if any(os.environ.get(e) == '0' for e in ('SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')) and m.endswith('_lag2_rep.sql'): continue   # (Fiskarlag 2 FL6: the standing's checks seen red without the file)
            if (os.environ.get('SQL_COOP') == '0' or os.environ.get('SQL_AVT') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_coop.sql'): continue   # (Fiskarlag 2 FL4b B: the quota cooperation's checks seen red without the file)
            if (os.environ.get('SQL_HJEMMEL') == '0' or os.environ.get('SQL_LAG2') == '0') and m.endswith('_lag2_hjemmel.sql'): continue   # (Fiskarlag 2 FL4b C: the lag's day in the quota market, its checks seen red without the file)
            if os.environ.get('SQL_LANG') == '0' and m.endswith('_toplist_lang.sql'): continue   # (the long list: its checks seen red without the file)
            if os.environ.get('SQL_FIX') == '0' and m.endswith('_fixes.sql'): continue   # (fixes: its checks seen red without the file)
            if os.environ.get('SQL_SIDE') == '0' and m.endswith('_lagring_side.sql'): continue   # (steg 197: its checks seen red without the file)
            if os.environ.get('SQL_BAN') == '0' and m.endswith('_utestenging.sql'): continue   # (steg 180: its checks seen red without the file)
            if os.environ.get('SQL_VHF') == '0' and m.endswith('_vhf_ticket.sql'): continue   # (steg 208: the VHF ticket's checks seen red without the file)
            if os.environ.get('SQL_VALDER') == '0' and m.endswith('_vhf_alder.sql'): continue   # (steg 209: the talk's own birth year, its checks seen red without the file)
            if os.environ.get('SQL_AUTO') == '0' and m.endswith('_fb_auto.sql'): continue   # (G3, the answers that go by themselves: their checks seen red without the file)
            if os.environ.get('SQL_META') == '0' and m.endswith('_fb_note_fields.sql'): continue   # (AT3, the note's fields: its checks seen red without the file)
            if os.environ.get('SQL_DSAK') == '0' and m.endswith('_discord_saker.sql'): continue   # (Discord fase 2b, the findings in the cases and the queue: their checks seen red without the file)
            if os.environ.get('SQL_INBOX') == '0' and m.endswith('_fb_inbox.sql'): continue   # (AT5, the inbox: its checks seen red without the file)
            if os.environ.get('SQL_TEXTS') == '0' and m.endswith('_fb_case_texts.sql'): continue   # (AT6, the whole texts and the proposed issue text: its checks seen red without the file)
            if os.environ.get('SQL_GH') == '0' and m.endswith('_fb_case_gh.sql'): continue   # (AT4/AT7, the issue back to the players: its checks seen red without the file)
            if os.environ.get('SQL_PROP') == '0' and m.endswith('_fb_case_agent.sql'): continue   # (AT3, the agent's proposals: their checks seen red without the file)
            if os.environ.get('SQL_CASE') == '0' and m.endswith('_fb_case.sql'): continue   # (AT1, the feedback's cases: their checks seen red without the file)
            if os.environ.get('SQL_VRAP') == '0' and m.endswith('_vhf_rapport.sql'): continue   # (steg 210: the reports, the threshold and the counts, their checks seen red without the file)
            if os.environ.get('SQL_DASH') == '0' and m.endswith('_admin_dash_cache.sql'): continue   # (01.12.2026: its checks seen red without the file)
            if os.environ.get('SQL_REN') == '0' and m.endswith('_nullstill_ren.sql'): continue   # (01.12.2026: its check seen red without the file)
            if os.environ.get('SQL_SAFE') == '0' and m.endswith('_safeupdate_where.sql'): continue   # (02.12.2026: the check below seen red without the file)
            if os.environ.get('SQL_BOK') == '0' and m.endswith('_bokrevisjon.sql'): continue   # (steg 176: its checks seen red without the file)
            if os.environ.get('SQL_WORTH') == '0' and m.endswith('_cheat_worth.sql'): continue   # (HS5b: its checks seen red against the check of 10.11.2026)
            if os.environ.get('SQL_TOP') == '0' and m.endswith('_cheat_top.sql'): continue   # (the leaderboard's ceilings and the alert: their checks seen red without the file)
            if os.environ.get('SQL_SHARED') == '0' and m.endswith('_cheat_shared.sql'): continue   # (steg 159: its checks seen red without the file)
            if os.environ.get('SQL_RAFF') == '0' and m.endswith('_juks_raffinert.sql'): continue   # (15.12.2026, the cheat check refined: its checks seen red without the file)
            if os.environ.get('SQL_SIDECHK') == '0' and m.endswith('_lagring_side_sjekk.sql'): continue   # (08.12.2026: its check seen red without the file)
            if os.environ.get('SQL_TOPC') == '0' and m.endswith('_top_cache.sql'): continue   # (06.12.2026, the kept leaderboard: its checks seen red without the file)
            if os.environ.get('SQL_CHAT') == '0' and m.endswith('_pub_chat.sql'): continue   # (the pub's chat: its checks seen red without the file)
            if os.environ.get('SQL_MIDT') == '0' and m.endswith('_pub_midtpunkt.sql'): continue   # (Puben 2 P5: its checks seen red without the file)
            if os.environ.get('SQL_PKB') == '0' and m.endswith('_poker_bord.sql'): continue   # (Puben 2 P4: the table's checks seen red without the file)
            if os.environ.get('SQL_STAKK') == '0' and m.endswith('_poker_bordstakk.sql'): continue   # (table stakes and the check on time, 09.12.2026: seen red without the file)
            if (os.environ.get('SQL_BW') == '0' and m.endswith('_blackweek.sql')) or (os.environ.get('SQL_BW') in ('0', 'lop') and m.endswith('_lop_trim.sql')): continue   # (Black Week: its checks seen red without the file; SQL_BW=lop leaves out only the race's trim)
            if os.environ.get('SQL_JUL') == '0' and m.endswith('_romjul.sql'): continue   # (steg 270, romjula: its checks seen red without the file)
            if os.environ.get('SQL_JULF') == '0' and m.endswith('_juleflagg.sql'): continue   # (steg 271, the Christmas flag: its checks seen red without the file)
            p = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', m)
            print(ok(p.returncode == 0), 'the migration runs on PostgreSQL:', os.path.basename(m), p.stderr.strip()[-300:] if p.returncode else '')
            if p.returncode: return
        # The kept leaderboard (06.12.2026, 20261206150000_top_cache.sql) counts a list again when it is top_cfg.ttl_s old (60 s). Every check
        # below this line that lands fish and reads the list in the same breath runs with 0, «count at every call», so they go through
        # the new body and must answer as they did; the kept rows have their own checks (TC, after the long list), with 60.
        topc = sql("select to_regclass('public.top_cfg') is not null") == 't'
        if topc: sql("update public.top_cfg set ttl_s = 0 where one")
        # pg-safeupdate (02.12.2026, 20261202160000_safeupdate_where.sql): Supabase refuses an UPDATE or a DELETE without WHERE that comes
        # through PostgREST (21000, «UPDATE requires a WHERE clause»), so a function the game, an edge function or the dashboard calls over
        # /rest/v1/rpc fails though psql and pg_cron (and this test) let it pass. ban_mail_check failed so on every call for a day. Every
        # sql and plpgsql function in public as the migrations leave it: its comments and strings blanked, each update … set (an alias,
        # «as», «only» and a quoted name too) and delete from up to its «;», with what stands in brackets taken out (a WHERE in a
        # sub-select is not the statement's own), needs a where. Not statements of their own: «do update», «for update», «on update»,
        # «update of» (a trigger). Not seen: SQL built as text (EXECUTE; none in the migrations, 02.12.2026). The rows come as
        # name:base64 joined by «,», which neither holds: sql() keeps the last line, and splitlines also splits at \x1c–\x1e.
        UPD = re.compile(r'(?<![\w.$"])(?:update\s+(?:only\s+)?(?:"[^"]+"|[\w.]+)(?:\s+(?:as\s+)?(?!set\b)\w+)?\s+set\b|delete\s+from\b)', re.I)
        def nowhere_of(src):
            src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S); src = re.sub(r'--[^\n]*', '', src); src = re.sub(r"'(?:[^']|'')*'", "''", src)
            out = []
            for m in UPD.finditer(src):
                if re.search(r'\b(?:do|for|on|of)\s+$', src[max(0, m.start() - 12):m.start()], re.I): continue
                st = src[m.start():(src.find(';', m.end()) + 1 or len(src) + 1) - 1]
                while True:
                    s2 = re.sub(r'\([^()]*\)', ' _ ', st)
                    if s2 == st: break
                    st = s2
                if not re.search(r'\bwhere\b', st, re.I): out.append(' '.join(st.split())[:90])
            return out
        # (the check itself first, on what it must find and what it must leave)
        probe = {"begin update c set a = 1; end": 1, "update t as c set a = 1;": 1, 'update "T" set a = 1;': 1, "delete from t;": 1,
                 "if exists (select 1 from x where y) then update t set a = 1; end if;": 1, "update t set a = (select max(b) from u where k);": 1,
                 "update t c set a = 1 where c.id;": 0, "insert into t values (1) on conflict (id) do update set a = 1;": 0,
                 "select 1 from t where id = 1 for update;": 0, "raise notice 'update t set a = 1';": 0, "/* update t set a = 1; */ select 1;": 0,
                 "delete from t using u where t.id = u.id;": 0}
        probeBad = [q for q, n in probe.items() if len(nowhere_of(q)) != n]
        nowhere = []
        for row in sql("select coalesce(string_agg(p.proname || ':' || translate(encode(convert_to(p.prosrc, 'utf8'), 'base64'), E'\\n', ''), ','), '') from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prolang in (select oid from pg_language where lanname in ('sql', 'plpgsql'))").split(','):
            if not row: continue
            fn, src = row.split(':')
            nowhere += [fn + ': ' + st for st in nowhere_of(__import__('base64').b64decode(src).decode())]
        print(ok(not nowhere and not probeBad), 'no function in public has an UPDATE or a DELETE without WHERE (pg-safeupdate refuses them over PostgREST):', nowhere or '', ('the check itself misreads: %s' % probeBad) if probeBad else '')
        # Black Week (27.11.2026, 20261127130000_blackweek.sql, docs/planer/svart-fredag.md): the pack is sold till its end and refused from
        # it with nobody there to switch it off; every account here when the file runs gets the gift once, a second run gives no more, an
        # account that registers while the offer lasts gets it with its welcome gift, a guest and one that comes after the end do not;
        # the gift cannot be bought; a purchase of the pack gives 10 haill, a trim and a Skippertak. The end is a date in the file: the
        # checks move it round their own «now» (the file run with its date in the future, the product's end put in the past), and leave
        # the offer over, so nothing here or below depends on the day the test runs
        BWF = os.path.join(ROOT, 'supabase', 'migrations', '20261127130000_blackweek.sql'); BWS = open(BWF, encoding='utf-8').read() if os.path.exists(BWF) and os.environ.get('SQL_BW') != '0' else ''
        bwEnd = lambda iso: sql("update public.products set data = jsonb_set(data, '{until}', to_jsonb('%s'::text)) where id = 'pakke_blackweek'" % iso)
        bwN = lambda who: sql("select count(*) from public.grants where player_id = '%s' and data ? 'bw'" % who)
        bwQ = lambda prod, who: sql("select public.shop_quote('%s')" % prod, who, 'authenticated', expect_err=True)
        W0 = {'sub': 'user_01BW0', 'role': 'authenticated'}; W1 = {'sub': 'user_01BW1', 'role': 'authenticated'}; W2 = {'sub': 'user_01BW2', 'role': 'authenticated'}
        WG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000b7', 'role': 'authenticated', 'is_anonymous': True}
        BW = {'date': BWS.count('2026-11-30T23:00:00Z')}
        bwEnd('2000-01-01T00:00:00Z'); sql("select public.tm_hello('{}')", W0, 'authenticated')
        BW['over'] = [bwN('user_01BW0'), bwQ('pakke_blackweek', W0)[0], bwQ('trim_24', W0)[0]]
        if BWS:
            for _ in (1, 2): sql(BWS.replace('2026-11-30T23:00:00Z', '2099-01-01T00:00:00Z'))
        BW['here'] = bwN('user_01BW0')
        for _ in (1, 2): sql("select public.tm_hello('{}')", W1, 'authenticated')
        sql("select public.tm_hello('{}')", WG, 'authenticated')
        BW['reg'] = [bwN('user_01BW1'), bwN(WG['sub'])] + sql("select coalesce((select data::text from public.grants where player_id = 'user_01BW1' and data ? 'bw'), '') || '|' || coalesce((select product_id from public.grants where player_id = 'user_01BW1' and data ? 'bw'), '')").split('|')
        BW['pend'] = [g['data'] for g in json.loads(sql("select public.shop_pending()", W1, 'authenticated')) if g['data'].get('bw')]
        q = bwQ('pakke_blackweek', W1); BW['quote'] = json.loads(sql("select public.shop_quote('pakke_blackweek')", W1, 'authenticated')) if not q[0] else {'err': q[1]}
        BW['lop'] = sql("select public.lop_trim('user_01BW1') || '/' || public.lop_trim('user_01BW2')")   # (the race's speed guard knows the Turbotrim the gift is, 20261127131000_lop_trim.sql)
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_bw1', 'user_01BW1', 'pakke_blackweek', 499, 'open', '{\"boat\":\"v1\"}') on conflict do nothing", expect_err=True)
        sql("select public.shop_paid('cs_bw1', 'pi_bw1')", expect_err=True)
        BW['paid'] = sql("select coalesce(string_agg(x, ',' order by x), '') from (select (data ->> 'give') || coalesce(':' || (data ->> 'k'), '') || 'x' || count(*) x from public.grants where purchase_id = 'cs_bw1' group by data ->> 'give', data ->> 'k') y")
        bwEnd('ikke en dato'); BW['bad'] = sql("select public.tm_hello('{}')", {'sub': 'user_01BW3', 'role': 'authenticated'}, 'authenticated', expect_err=True)[0]   # (an end that cannot be read must not stop a new account)
        BW['badN'] = sql("select count(*) from public.players where id = 'user_01BW3'") + '/' + bwN('user_01BW3')
        bwEnd('2000-01-01T00:00:00Z'); sql("select public.tm_hello('{}')", W2, 'authenticated')
        BW['after'] = [bwN('user_01BW2'), bwQ('pakke_blackweek', W1)[0], bwQ('trim_24', W1)[0], bwN('user_01BW0'), bwN('user_01BW1')]
        # (these players, their grants and the purchase are taken away again: the checks below count the players and the purchases)
        bwIds = "('user_01BW0', 'user_01BW1', 'user_01BW2', 'user_01BW3', '%s')" % WG['sub']
        sql("delete from public.grants where player_id in %s; delete from public.purchases where id = 'cs_bw1'; delete from public.players where id in %s" % (bwIds, bwIds))
        print(ok(BW['date'] == 1 and BW['over'] == ['0', True, False]), 'Black Week: with the end passed an account that says hello gets no gift and the pack is refused, while the other products are sold', BW['over'])
        print(ok(BW['here'] == '1'), 'Black Week: the file gives every account that is here one gift, and a second run gives no more', BW['here'])
        print(ok(BW['reg'][:2] == ['1', '0'] and json.loads(BW['reg'][2] or '{}') == {'give': 'trim', 'k': 't2', 'comp': True, 'bw': True} and BW['reg'][3:] == ['trim_2'] and len(BW['pend']) == 1 and BW['lop'] == '2/1'),
              'Black Week: an account that registers while the offer lasts gets the gift once with its welcome gift (two hellos, one gift), a guest none, and the game gets it from shop_pending as a Turbotrim of 2 hours (the product trim_2) marked as a gift, and the race counts it as a trim', BW['reg'], BW['pend'], BW['lop'])
        print(ok(BW['quote'].get('price_nok') == 499 and BW['quote'].get('id') == 'pakke_blackweek' and BW['paid'] == 'haillx10,skip:s72x1,trim:t72x1'),
              'Black Week: the pack is quoted at 499 kr while it lasts, and a paid pack gives 10 haill, Turbotrim t72 and Skippertak s72', {k: BW['quote'].get(k) for k in ('id', 'price_nok', 'err')}, BW['paid'])
        print(ok(BW['bad'] is False and BW['badN'] == '1/0'), 'Black Week: an end that cannot be read gives no gift and does not stop a new account from coming in', BW['bad'], BW['badN'])
        print(ok(BW['after'] == ['0', True, False, '1', '1']), 'Black Week: from the end a new account gets no gift and the pack is refused, the other products are sold, and the gifts given stay', BW['after'])
        # Romjula 2026 (steg 270, 20261221150000_romjul.sql, docs/planer/romjul.md): the starter pack is sold to an account that has never
        # paid and refused after its first paid purchase (a refunded one counts), and gives 2 haill, a trim, a Skippertak and the yard
        # done now; the Christmas edition is sold till its end and gives 5 haill; a hatch is opened once on its own date and on no other
        # date, each gives the gift of the plan marked as a gift, the flags of 29.12 as an entitlement too; a guest opens none; the
        # game is told the hatches and whether the starter pack can be bought; and nobody calls the inner function from outside.
        # The dates are the file's own: the checks give the date themselves (jul_luke_gi) and move the pack's end round their «now»
        JF = os.path.join(ROOT, 'supabase', 'migrations', '20261221150000_romjul.sql'); JS = open(JF, encoding='utf-8').read() if os.path.exists(JF) and os.environ.get('SQL_JUL') != '0' else ''
        J0 = {'sub': 'user_01JUL0', 'role': 'authenticated'}; J1 = {'sub': 'user_01JUL1', 'role': 'authenticated'}; JG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000c8', 'role': 'authenticated', 'is_anonymous': True}
        jQ = lambda prod, who: sql("select public.shop_quote('%s')" % prod, who, 'authenticated', expect_err=True)[0]
        # (one call each, for opening a hatch is not to be asked twice; a function that is not there, the file left out, answers an error)
        def jJ(q, who=None, role=None):
            try: return json.loads(sql(q, who, role) or 'null') or {}
            except RuntimeError as e: return {'err': str(e)[-80:]}
        def jS(q):
            try: return sql(q)
            except RuntimeError: return ''
        jEnd = lambda iso: sql("update public.products set data = jsonb_set(data, '{until}', to_jsonb('%s'::text)) where id = 'pakke_jul'" % iso, expect_err=True)
        jGr = lambda sid: jS("select coalesce(string_agg(x, ',' order by x), '') from (select (data ->> 'give') || coalesce(':' || (data ->> 'k'), '') || 'x' || count(*) x from public.grants where purchase_id = '%s' group by data ->> 'give', data ->> 'k') y" % sid)
        # (the Black Week checks above ran that file again, and with it the shop_quote of before: this file again, twice, as a release
        # runs them in order; it is safe to run again)
        if JS:
            for _ in (1, 2): sql(JS)
        JU = {'date': JS.count('2027-01-01T23:00:00Z')}
        JD = [{'sub': 'user_01JUL%d' % i, 'role': 'authenticated'} for i in (2, 3, 4, 5, 6, 7)]   # (the accounts of the double-purchase checks below)
        for w in [J0, J1, JG] + JD: sql("select public.tm_hello('{}')", w, 'authenticated')
        JU['st0'] = [jJ("select public.tilbud_state()", w, 'authenticated').get('start') for w in (J0, JG)]
        q = jJ("select public.shop_quote('pakke_start')", J0, 'authenticated'); JU['q'] = [q.get('id'), q.get('price_nok')]
        # (a purchase begun and not paid does not close the offer; the paid one does, and a refund does not open it again)
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_jst1', 'user_01JUL0', 'pakke_start', 49, 'open', '{\"boat\":\"v1\"}') on conflict do nothing", expect_err=True)
        JU['open'] = jQ('pakke_start', J0)
        sql("select public.shop_paid('cs_jst1', 'pi_jst1')", expect_err=True); JU['paid'] = jGr('cs_jst1')
        JU['yard'] = jS("select coalesce((select data::text from public.grants where purchase_id = 'cs_jst1' and data ->> 'give' = 'yard'), '')")
        JU['after'] = [jQ('pakke_start', J0), jQ('trim_24', J0), jQ('pakke_start', J1), jJ("select public.tilbud_state()", J0, 'authenticated').get('start'), jJ("select public.tilbud_state()", J1, 'authenticated').get('start')]
        sql("select public.shop_refund('pi_jst1')", expect_err=True); JU['ref'] = jQ('pakke_start', J0)
        jEnd('2099-01-01T00:00:00Z'); q = jJ("select public.shop_quote('pakke_jul')", J1, 'authenticated'); JU['jq'] = [q.get('id'), q.get('price_nok')]
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_jjul', 'user_01JUL1', 'pakke_jul', 249, 'open', '{\"boat\":\"v1\"}') on conflict do nothing", expect_err=True)
        jEnd('2000-01-01T00:00:00Z'); JU['jover'] = [jQ('pakke_jul', J1), jQ('pakke_sesong', J1)]
        sql("select public.shop_paid('cs_jjul', 'pi_jjul')", expect_err=True); JU['jpaid'] = jGr('cs_jjul')   # (begun before the end, paid after: delivered)
        jEnd('2027-01-01T23:00:00Z')
        # the hatches: every date of the plan, the days round them, and a second opening
        DAYS = {'2026-12-24': 'trim_2', '2026-12-25': 'haill', '2026-12-26': 'skip_2', '2026-12-27': 'verft_na', '2026-12-28': 'trim_2', '2026-12-29': 'des_flagg', '2026-12-30': 'skip_2', '2026-12-31': 'haill', '2027-01-01': 'trim_2'}
        gi = lambda d, who='user_01JUL1': jJ("select public.jul_luke_gi('%s', '%s')" % (who, d))
        JU['out'] = [gi(d).get('why') for d in ('2026-12-23', '2027-01-02', '2025-12-24')]
        JU['gi'] = {d: gi(d).get('product') for d in DAYS}; JU['two'] = [gi(d).get('why') for d in ('2026-12-24', '2026-12-29')]
        JU['gr'] = jS("select coalesce(string_agg((data ->> 'jul') || '=' || product_id || ':' || (data ->> 'give') || ':' || (data ->> 'comp'), ',' order by data ->> 'jul'), '') from public.grants where player_id = 'user_01JUL1' and data ? 'jul'")
        JU['ent'] = sql("select coalesce(string_agg(product_id || '/' || source, ',' order by product_id), '') from public.entitlements where player_id = 'user_01JUL1'")
        t = jJ("select public.tilbud_state()", J1, 'authenticated'); JU['tl'] = t.get('luker'); JU['tdag'] = t.get('dag')
        st = jJ("select public.shop_state()", J1, 'authenticated'); JU['ss'] = [sorted(g['data'].get('jul') for g in st.get('list', []) if g['data'].get('jul') and g['data'].get('comp')), 'des_flagg' in st.get('owned', [])]
        JU['lop'] = jS("select public.lop_trim('user_01JUL1')")   # (the race's speed guard knows the Turbotrim of a hatch)
        # today's hatch, the date the server's own in Norwegian time: opened on a date of the calendar, refused on any other; a guest never; and the inner function is not the player's to call
        import datetime, zoneinfo
        today = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Oslo')).date().isoformat()
        r = jJ("select public.jul_luke()", J0, 'authenticated'); JU['now'] = [JU['tdag'] == today, r.get('ok') is True and r.get('dag') == today if today in DAYS else r.get('why') == 'date']
        JU['guest'] = jJ("select public.jul_luke()", JG, 'authenticated').get('why')
        JU['deny'] = [sql("select public.jul_luke_gi('user_01JUL0', '2026-12-25')", J0, 'authenticated', expect_err=True)[0], sql("select count(*) from public.jul_luker", J0, 'authenticated', expect_err=True)[0], sql("select public.jul_luke()", None, 'anon', expect_err=True)[0]]
        # One starter pack per account (Jonas 21.12.2026, after Codex paid two pages opened at once on one account in a local PostgreSQL:
        # 98 kr and the content twice): an account has one page for it open at a time (purchases_first_open), so a second request gets
        # the same page again (shop-checkout, _shared/forstekjop.mjs firstPage; tests/unit/forstekjop.test.mjs) and a page is paid once.
        #   two pages: the second purchase begun while the first is open is refused, and a confirmation for each id books one pack
        #   at once from two devices: two connections that insert in the same moment leave one page
        #   again after a page that ran out or a payment that failed; a page left (cancelled) is still the one page, and still sold
        #   confirmations late and again: booked once; one for a page held as run out is still delivered (nobody pays for nothing)
        #   paid while a request is on its way: a purchase begun after the account's pack is paid is refused by the database itself
        #     (purchases_first_only), also when the payment is booked in the same moment by another connection, for shop_quote was
        #     asked before it and said yes
        #   other products as before: two pages of one product open at once, both paid, both delivered; and another account its own
        jIns = lambda sid, who, prod='pakke_start', kr=49: sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('%s', '%s', '%s', %d, 'open', '{\"boat\":\"v1\"}')" % (sid, who, prod, kr), expect_err=True)[0]
        jPay = lambda sid: jS("select public.shop_paid('%s', 'pi_%s')" % (sid, sid))
        jHas = lambda who: [jS("select count(*) || '/' || coalesce(sum(amount_nok), 0) from public.purchases where player_id = '%s' and product_id = 'pakke_start' and paid_at is not null" % who),
                            jS("select coalesce(string_agg(x, ',' order by x), '') from (select (data ->> 'give') || coalesce(':' || (data ->> 'k'), '') || 'x' || count(*) x from public.grants where player_id = '%s' and product_id = 'pakke_start' group by data ->> 'give', data ->> 'k') y" % who)]
        PACK = 'haillx2,skip:s8x1,trim:t8x1,yardx1'
        D = {'two': [jIns('cs_jd0', 'user_01JUL2'), jIns('cs_jd1', 'user_01JUL2'), jIns('cs_jdo', 'user_01JUL6')]}
        D['twoN'] = jS("select count(*) from public.purchases where player_id = 'user_01JUL2' and status = 'open'")
        D['twoPay'] = [jPay('cs_jd0'), jPay('cs_jd1'), jPay('cs_jd0')] + jHas('user_01JUL2')
        D['twoQ'] = jQ('pakke_start', JD[0])
        # (two connections: the first holds its insert open for a second and a half, the second comes in 0.4 s later and must wait for it)
        one = lambda q: subprocess.Popen(['psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-qAt', '-c', q], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        row = "insert into public.purchases (id, player_id, product_id, amount_nok, status) values ('%s', 'user_01JUL3', 'pakke_start', 49, 'open')"
        a = one("begin; " + row % 'cs_je0' + "; select pg_sleep(1.5); commit;"); time.sleep(0.4); b = one(row % 'cs_je1')
        a.communicate(); b.communicate()
        D['sim'] = [a.returncode, b.returncode != 0, jS("select count(*) from public.purchases where player_id = 'user_01JUL3' and status = 'open'")]
        D['simPay'] = [jPay('cs_je0'), jPay('cs_je1')] + jHas('user_01JUL3')
        # (again: the page left is the one open; run out, a new one; a payment that failed, a new one; paid, and the confirmations again)
        D['again'] = [jIns('cs_jf0', 'user_01JUL4'), jS("select string_agg(id, ',') from public.purchases where player_id = 'user_01JUL4' and product_id = 'pakke_start' and status = 'open'"), jQ('pakke_start', JD[2])]
        jS("select public.shop_ended('cs_jf0', 'expired')"); D['again'] += [jIns('cs_jf1', 'user_01JUL4')]
        jS("select public.shop_ended('cs_jf1', 'failed')"); D['again'] += [jIns('cs_jf2', 'user_01JUL4'), jIns('cs_jf3', 'user_01JUL4')]
        D['late'] = [jPay('cs_jf2'), jPay('cs_jf2'), jPay('cs_jf2')] + jHas('user_01JUL4') + [jQ('pakke_start', JD[2])]
        # (paid, and a purchase begun after it: refused by the database, whatever shop_quote said a moment before; and booked in the
        # same moment: the payment's connection holds its booking open, the new purchase waits for it and is refused when it is in)
        D['after'] = [jIns('cs_jf4', 'user_01JUL4'), jS("select count(*) from public.purchases where player_id = 'user_01JUL4' and status = 'open'")]
        jIns('cs_jk0', 'user_01JUL7')
        a = one("begin; select public.shop_paid('cs_jk0', 'pi_cs_jk0'); select pg_sleep(1.5); commit;"); time.sleep(0.4); b = one(row.replace('user_01JUL3', 'user_01JUL7') % 'cs_jk1')
        a.communicate(); b.communicate()
        D['race'] = [a.returncode, b.returncode != 0, jS("select coalesce(string_agg(id || ':' || status, ',' order by id), '') from public.purchases where player_id = 'user_01JUL7'"), jPay('cs_jk1')] + jHas('user_01JUL7')
        jIns('cs_jg0', 'user_01JUL5'); jS("select public.shop_ended('cs_jg0', 'expired')"); D['ranout'] = [jPay('cs_jg0'), jPay('cs_jg0')] + jHas('user_01JUL5')
        # (the other products: two pages of one product at once, as before, and both delivered)
        D['other'] = [jIns('cs_jh0', 'user_01JUL5', 'trim_24', 99), jIns('cs_jh1', 'user_01JUL5', 'trim_24', 99), jPay('cs_jh0'), jPay('cs_jh1'),
                      jS("select count(*) from public.grants where player_id = 'user_01JUL5' and product_id = 'trim_24'")]
        # (the index names the product: a product sold once that it does not know would be sold twice)
        D['idx'] = [jS("select count(*) from public.products where data ? 'first' and id <> 'pakke_start'"), jS("select count(*) from pg_indexes where schemaname = 'public' and indexname = 'purchases_first_open'"),
                    jS("select count(*) from pg_trigger where tgname = 'purchases_first_only' and not tgisinternal")]
        # (Stripe is asked about an open starter pack at most once in 3 s, shop_first_slot: the reuse of a page writes no purchase, so
        # shop_quote's 30 an hour does not count it. A clock of its own, first_at: the game's own questions about a purchase, verify
        # at the start and every 30 s, do not hold a tap on «Kjøp» back. user_01JUL6's page cs_jdo is open, user_01JUL2's cs_jd0 is paid)
        def jSl(q, role='service_role'):
            try: return sql(q, None, role)
            except RuntimeError: return 'ERR'
        D['slot'] = [jSl("select public.shop_verify_slot('cs_jdo', 'user_01JUL6')"), jSl("select public.shop_first_slot('cs_jdo')"), jSl("select public.shop_first_slot('cs_jdo')"), jSl("select public.shop_verify_slot('cs_jdo', 'user_01JUL6')")]
        jSl("update public.purchases set first_at = now() - interval '4 seconds' where id = 'cs_jdo'", None)
        D['slot'] += [jSl("select public.shop_first_slot('cs_jdo')"), jSl("select public.shop_first_slot('cs_jd0')"), jSl("select public.shop_first_slot('cs_finnes_ikke')"),
                      jSl("select public.shop_first_slot('cs_jdo')", 'authenticated'), jSl("select public.shop_first_slot('cs_jdo')", 'anon')]
        # Juleflagget (steg 271, 20261222100000_juleflagg.sql; Jonas 21.12.2026): the Christmas flag is the account's when it has opened
        # six hatches, given by the server at the sixth (a trigger on jul_luker) and to those who had six when the file was run; no one
        # else has it, it is not sold, and the others see it on the boat only of an account that owns it, with or without the flags
        F = {}; FA, FB, FC = [{'sub': 'user_01JUL' + c, 'role': 'authenticated'} for c in 'ABC']
        for w in (FA, FB, FC): sql("select public.tm_hello('{}')", w, 'authenticated')
        fEnt = lambda who: jS("select coalesce(string_agg(product_id || '/' || coalesce(source, ''), ',' order by product_id), '') from public.entitlements where player_id = '%s'" % who)
        def fLiv(w, code):
            sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Jul', 'trebat', 'h:gul;%s;m:T.1.LK')" % code, w, 'authenticated', expect_err=True)
            return jS("select liv from public.presence where player_id = '%s'" % w['sub'])
        F['prod'] = jS("select kind || '|' || price_nok || '|' || active || '|' || (data ->> 'k') from public.products where id = 'des_julflagg'"); F['quote'] = jQ('des_julflagg', FA)
        # (five hatches, none of them the flags' own of 29.12: no flag, and the others are not shown one)
        F['five'] = [gi(d, 'user_01JULA').get('ok') for d in ('2026-12-24', '2026-12-25', '2026-12-26', '2026-12-27', '2026-12-28')] + [fEnt('user_01JULA'), fLiv(FA, 'f:JUL.nisse')]
        # (the sixth: the flag, once, and the seventh changes nothing; the game is told with what the account owns; the others see the
        # Christmas flag, and no nation's flag or house flag with it)
        F['six'] = [gi('2026-12-30', 'user_01JULA').get('ok'), fEnt('user_01JULA'), gi('2026-12-31', 'user_01JULA').get('ok'), fEnt('user_01JULA')]
        F['told'] = ['des_julflagg' in jJ("select public.tm_hello('{}')", FA, 'authenticated').get('owned', []), 'des_julflagg' in jJ("select public.shop_state()", FA, 'authenticated').get('owned', [])]
        F['seen'] = [fLiv(FA, 'f:JUL.nisse'), fLiv(FA, 'f:JUL.rekt'), fLiv(FA, 'f:SE.vimpel'), fLiv(FA, 'f:LOGO.rekt')]
        # (the flags alone, the hatch of 29.12: a nation's flag and not the Christmas flag; an account with neither is shown with none)
        F['flagg'] = [gi('2026-12-29', 'user_01JULB').get('ok'), fEnt('user_01JULB'), fLiv(FB, 'f:JUL.nisse'), fLiv(FB, 'f:SE.vimpel'), fLiv(FC, 'f:JUL.nisse;f:SE.rekt')]
        F['deny'] = [sql("select public.jul_flagg()", FA, 'authenticated', expect_err=True)[0], jS("select count(*) from pg_trigger where tgname = 'jul_flagg' and not tgisinternal")]
        # (those who had six before the file was run: their rows taken away, as it was before the file, and the file run again, twice)
        jS("delete from public.entitlements where product_id = 'des_julflagg'"); F['gone'] = fEnt('user_01JULA')
        jfMig = os.path.join(ROOT, 'supabase', 'migrations', '20261222100000_juleflagg.sql')
        F['run'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', jfMig).returncode for _ in (0, 1)] if os.environ.get('SQL_JULF') != '0' else []
        F['back'] = [fEnt('user_01JULA'), fEnt('user_01JULB'), fEnt('user_01JULC'), jS("select coalesce(string_agg(player_id, ',' order by player_id), '') from public.entitlements where product_id = 'des_julflagg'")]
        F['seen2'] = fLiv(FA, 'f:JUL.nisse')
        sql("delete from public.grants where player_id in ('user_01JULA', 'user_01JULB', 'user_01JULC'); delete from public.players where id in ('user_01JULA', 'user_01JULB', 'user_01JULC')")
        jIds = "('user_01JUL0', 'user_01JUL1', 'user_01JUL2', 'user_01JUL3', 'user_01JUL4', 'user_01JUL5', 'user_01JUL6', 'user_01JUL7', '%s')" % JG['sub']
        sql("delete from public.grants where player_id in %s; delete from public.purchases where id in ('cs_jst1', 'cs_jjul') or player_id in %s; delete from public.players where id in %s" % (jIds, jIds, jIds))
        print(ok(JU['st0'] == [True, False] and JU['q'] == ['pakke_start', 49] and JU['open'] is False), 'Romjula: the starter pack is quoted at 49 kr for an account that has never paid, also with a purchase begun and not paid, and the game is told it can be bought (a guest: not)', JU['st0'], JU['q'], JU['open'])
        print(ok(JU['paid'] == 'haillx2,skip:s8x1,trim:t8x1,yardx1' and json.loads(JU['yard'] or '{}') == {'give': 'yard', 'boat': 'v1'}), 'Romjula: a paid starter pack gives 2 haill, Turbotrim t8, Skippertak s8 and the yard done now for the boat it was bought on', JU['paid'], JU['yard'])
        print(ok(JU['after'] == [True, False, False, False, True] and JU['ref'] is True), 'Romjula: after its first paid purchase the account is refused the starter pack (also after a refund) and told so, the other products are sold, and another account can still buy it', JU['after'], JU['ref'])
        print(ok(D['two'] == [False, True, False] and D['twoN'] == '1' and D['twoPay'] == ['t', 'f', 'f', '1/49', PACK] and D['twoQ'] is True),
              'Startpakken: a second page begun while one is open on the account is refused (another account has its own), a confirmation for each of the two ids books one pack for 49 kr, and the account is then refused it', D['two'], D['twoN'], D['twoPay'], D['twoQ'])
        print(ok(D['sim'] == [0, True, '1'] and D['simPay'][2:] == ['1/49', PACK] and sorted(D['simPay'][:2]) == ['f', 't']), 'Startpakken: two connections that begin a purchase in the same moment leave one page, and one pack for 49 kr when both ids are confirmed', D['sim'], D['simPay'])
        print(ok(D['again'] == [False, 'cs_jf0', False, False, False, True]), 'Startpakken: a page left open is still the one page and the pack still sold; after a page that ran out, and after a payment that failed, a new page can be begun (and no second beside it)', D['again'])
        print(ok(D['late'] == ['t', 'f', 'f', '1/49', PACK, True] and D['ranout'] == ['t', 'f', '1/49', PACK]), 'Startpakken: a confirmation that comes again, and again, books nothing more; one that comes for a page held as run out is delivered, once', D['late'], D['ranout'])
        print(ok(D['other'] == [False, False, 't', 't', '2'] and D['idx'] == ['0', '1', '1']), 'Startpakken: another product is sold as before (two pages open at once, both paid, both delivered), and the index and the trigger know every product sold once', D['other'], D['idx'])
        print(ok(D['slot'] == ['ask', 't', 'f', 'wait', 't', 'f', 'f', 'ERR', 'ERR']), 'Startpakken: Stripe is asked about an open purchase at most once in 3 s by a request for its page (shop_first_slot: yes right after verify has asked, then no; yes again after 3 s), never about one that is paid or unknown, verify keeps its own clock, and only the service role may ask', D['slot'])
        print(ok(D['after'] == [True, '0'] and D['race'] == [0, True, 'cs_jk0:paid', 'f', '1/49', PACK]), 'Startpakken: a purchase begun after the pack is paid is refused by the database, also when the payment is booked by another connection in the same moment: one pack for 49 kr', D['after'], D['race'])
        print(ok(JU['date'] == 1 and JU['jq'] == ['pakke_jul', 249] and JU['jover'] == [True, False] and JU['jpaid'] == 'haillx5,skip:s24x1,trim:t24x1'), 'Romjula: the Christmas edition is quoted at 249 kr till its end and refused from it while Sjøværspakken is sold, and one begun before the end and paid after gives 5 haill, Turbotrim t24 and Skippertak s24', JU['date'], JU['jq'], JU['jover'], JU['jpaid'])
        print(ok(JU['out'] == ['date'] * 3 and JU['gi'] == DAYS and JU['two'] == ['open', 'open']), 'Romjula: a hatch is opened on each of the nine dates with the gift of the plan, never on another date, and never twice', JU['out'], JU['gi'], JU['two'])
        print(ok(JU['gr'] == ','.join('%s=%s:%s:true' % (d, p_, {'trim_2': 'trim', 'haill': 'haill', 'skip_2': 'skip', 'verft_na': 'yard', 'des_flagg': 'cos'}[p_]) for d, p_ in sorted(DAYS.items())) and JU['ent'] == 'des_flagg/jul:2026-12-29,des_julflagg/jul:6'),
              'Romjula: each hatch is one grant with no purchase, marked as a gift and with its date, the flags of 29.12 are an entitlement too, and so is the Christmas flag for the account that opened them all (steg 271)', JU['gr'], JU['ent'])
        print(ok(F['prod'] == 'skin|0|false|julflagg' and F['quote'] is True and F['five'] == [True] * 5 + ['', 'h:gul;m:T.1.LK']), 'Juleflagget: the product is a skin that is not sold, and an account with five hatches has no flag and is shown with none', F['prod'], F['quote'], F['five'])
        print(ok(F['six'] == [True, 'des_julflagg/jul:6', True, 'des_julflagg/jul:6'] and F['told'] == [True, True]), 'Juleflagget: the sixth hatch gives the flag, once (the seventh changes nothing), and the game is told with what the account owns (tm_hello, shop_state)', F['six'], F['told'])
        print(ok(F['seen'] == ['h:gul;f:JUL.nisse;m:T.1.LK', 'h:gul;f:JUL.rekt;m:T.1.LK', 'h:gul;m:T.1.LK', 'h:gul;m:T.1.LK']), 'Juleflagget: the others see it on the boat of the account that owns it, without the flags bought: no nation\'s flag and no house flag with it', F['seen'])
        print(ok(F['flagg'] == [True, 'des_flagg/jul:2026-12-29', 'h:gul;m:T.1.LK', 'h:gul;f:SE.vimpel;m:T.1.LK', 'h:gul;m:T.1.LK'] and F['deny'] == [True, '1']), 'Juleflagget: an account with the flags and not the Christmas flag flies a nation\'s and not it, an account with neither flies none, and the trigger\'s function is no one\'s to call', F['flagg'], F['deny'])
        print(ok(F['gone'] == '' and F['run'] == [0, 0] and F['back'] == ['des_julflagg/jul:6', 'des_flagg/jul:2026-12-29', '', 'user_01JUL1,user_01JULA'] and F['seen2'] == 'h:gul;f:JUL.nisse;m:T.1.LK'), 'Juleflagget: the accounts that had six hatches when the file is run get the flag from it (run twice), and no one else', F['gone'], F['run'], F['back'], F['seen2'])
        print(ok(JU['tl'] == sorted(DAYS) and JU['ss'] == [sorted(DAYS), True] and JU['lop'] == '2'), 'Romjula: the game is told the hatches opened (tilbud_state), gets the gifts from shop_state with the flags as owned, and the race counts the Turbotrim', JU['tl'], JU['ss'], JU['lop'])
        print(ok(JU['now'] == [True, True] and JU['guest'] == 'guest' and JU['deny'] == [True, True, True]), 'Romjula: today\'s hatch goes by the date in Norway (opened inside the calendar, refused outside it), a guest opens none, and the inner function, the table and an unsigned call are refused', today, JU['now'], JU['guest'], JU['deny'])
        A = {'sub': 'user_01AAA', 'role': 'authenticated'}; B = {'sub': 'user_01BBB', 'role': 'authenticated'}
        ADMIN_ID = '7f1c2a3e-0000-4000-8000-000000000001'
        sql("insert into public.admins values ('%s', 'Jonas')" % ADMIN_ID)
        AD2 = {'sub': ADMIN_ID, 'role': 'authenticated', 'aal': 'aal2'}; AD1 = dict(AD2, aal='aal1')
        R = {}
        R['hello'] = json.loads(sql("select public.tm_hello('{\"lang\":\"nb\",\"tz\":\"Europe/Oslo\",\"browser\":\"chrome\",\"platform\":\"android\",\"pwa\":true}')", A, 'authenticated'))
        # Kystposten (Ø11.7, 20261108190000_news_sos.sql): help in distress keeps k, b and min and never a name; a salvage after a PAN-PAN keeps sos
        sql("select public.news_put('sos', 1000, 850, 350, 'Havbris', '', '{\"k\":\"mob\",\"b\":1,\"min\":8,\"name\":\"Ola Hansen\"}'::jsonb)", A, 'authenticated')
        sql("select public.news_put('salv', 1000.5, 850, 350, 'Havbris', '', '{\"towed\":2,\"port\":\"mT369\",\"pay\":40000,\"val\":750000,\"sos\":1}'::jsonb)", A, 'authenticated')
        NS = {k: json.loads(sql("select d::text from public.news where kind = '%s' order by at desc limit 1" % k) or 'null') for k in ('sos', 'salv')}
        print(ok(NS['sos'] == {'k': 'mob', 'b': 1, 'min': 8} and (NS['salv'] or {}).get('sos') == 1), 'Kystposten: the sos story keeps k, b and min and no name, and a salvage keeps sos (Ø11.7)', json.dumps(NS))
        # the game's Admin app: only the account flagged by hand; a player cannot flag himself
        R['admSelf'] = sql("update public.players set game_admin = true where id = 'user_01AAA'", A, 'authenticated', expect_err=True)
        sql("update public.players set game_admin = true where id = 'user_01AAA'")
        R['admA'] = json.loads(sql("select public.tm_hello('{}')", A, 'authenticated')).get('admin'); R['admB'] = json.loads(sql("select public.tm_hello('{}')", B, 'authenticated')).get('admin')
        # before consent a batch is dropped; with it the session and the events land
        sid = '11111111-1111-4111-8111-111111111111'
        batch = lambda c, ended='false', reason='null': sql("select public.tm_batch('%s', '{\"version\":\"t1\",\"browser\":\"chrome\",\"boat\":\"sjark\",\"cash\":125000,\"fleet\":2,\"fleetValue\":900000,\"streak\":3}', 120, '[{\"k\":\"app\",\"t\":%d,\"d\":{\"app\":\"redskap\"}},{\"k\":\"sale\",\"t\":%d,\"d\":{\"kr\":5400,\"kg\":180,\"tripMin\":240,\"port\":\"husoy\"}}]', %s, %s)" % (sid, int(time.time() * 1000) - 60000, int(time.time() * 1000), ended, reason), c, 'authenticated')
        batch(A); R['before'] = sql("select count(*) from public.events")
        R['devBefore'] = sql("select coalesce(browser, '-') from public.players where id = 'user_01AAA'")
        sql("select public.tm_consent(true, 1990)", A, 'authenticated'); batch(A); batch(A, 'true', "'rage'")
        sql("select public.tm_hello('{\"lang\":\"nb\",\"tz\":\"Europe/Oslo\",\"browser\":\"chrome\",\"platform\":\"android\",\"pwa\":true}')", A, 'authenticated')
        R['devAfter'] = sql("select coalesce(browser, '-') from public.players where id = 'user_01AAA'")
        R['after'] = sql("select count(*) || '/' || (select active_s from public.sessions) || '/' || (select end_reason from public.sessions) from public.events")
        # under 13 a yes is not consent
        sql("select public.tm_hello('{}')", B, 'authenticated'); sql("select public.tm_consent(true, %d)" % 2020, B, 'authenticated')
        R['child'] = sql("select consent || '/' || coalesce(birth_year::text, '-') from public.players where id = 'user_01BBB'")
        # errors also without consent, then without a name
        sql("select public.tm_error('TypeError: x', 'view3d.js:1', 'at f', '{\"version\":\"t1\"}')", B, 'authenticated')
        sql("select public.tm_error('TypeError: y', 'core.js:2', '', '{}')", {}, 'anon')
        # the device behind the frame rate and the errors (20261006160000_device_data.sql), and the agent's and the admin's view of them
        dev = '{"version":"t2","platform":"android","browser":"chrome","gpu":"Adreno (TM) 642L","cores":"8","mem":"6","scr":"412x915@2.6","lvl":"1","view":"3d"}'
        sql("select public.tm_perf(41.5, 18, 3, '%s')" % dev, {}, 'anon'); sql("select public.tm_perf(55, 40, 0, '%s')" % dev.replace('"cores":"8"', '"cores":"lots"'), {}, 'anon')
        sql("select public.tm_error('WebGL: shader x', 'view3d.js:9', 'at s', '%s')" % dev, {}, 'anon')
        R['devPerf'] = sql("select string_agg(gpu || '|' || coalesce(cores::text, '-') || '|' || mem || '|' || scr || '|' || lvl || '|' || view, ' ; ' order by id) from public.perf where gpu is not null")
        TV = json.loads(sql("select public.agent_tech(7)", None, 'service_role'))
        R['devTech'] = {'err': [e for e in TV['errors'] if e['msg'] == 'WebGL: shader x'], 'fps': [f for f in TV['fps_device'] if f['gpu'] == 'Adreno (TM) 642L'], 'keys': sorted(TV)}
        R['devPl'] = sql("select public.agent_tech(7)", B, 'authenticated', expect_err=True); R['devAdm1'] = sql("select public.admin_devices(7)", AD1, 'authenticated', expect_err=True)
        R['devAdm'] = sorted(json.loads(sql("select public.admin_devices(7)", AD2, 'authenticated')))
        R['errors'] = sql("select count(*) || '/' || count(player_id) from public.errors where msg <> 'WebGL: shader x'")
        # a save error never falls outside the triage (steg 227, 20261211150000_tech_save.sql): 45 kinds of error more frequent than the save
        # errors push them off agent_tech's 40; agent_tech2 has them by themselves, with the sizes the game sent in the stack
        sql("insert into public.errors (msg, src, stack, version, platform) select 'Felles feil ' || i, 'ui/08-actions.js:1:1', 'at f', 't3', 'ios' from generate_series(1, 45) i, generate_series(1, 3)")
        sql("""insert into public.errors (msg, src, stack, version, platform, browser) values
          ('Lagringen feilet: QuotaExceededError: The quota has been exceeded.', 'save', '{"kb":1400,"store":2700}', 't3', 'ios', 'safari'),
          ('Lagringen feilet: QuotaExceededError: The quota has been exceeded.', 'save', '{"kb":1481,"store":2776,"keys":{"kystfiske_v2":1400}}', 't4', 'ios', 'safari'),
          ('Lagringen har ugyldige tall: boat.fuel', 'save', 'ikke json', 't3', 'android', 'chrome'),
          ('Error: save_put4 401 tre ganger på rad: innloggingen er trolig utløpt', 'console', 'Error: "kb":7 at cloudSaveSoon', 't3', 'ios', 'safari'),
          ('TypeError: saveputter is not a function', 'ui/08-actions.js:2:2', 'at g', 't3', 'ios', 'safari')""")
        T1 = json.loads(sql("select public.agent_tech(7)", None, 'service_role')); T2 = json.loads(sql("select public.agent_tech2(7)", None, 'service_role'))
        sv = {e['msg'].split(':')[0] + ('' if e['src'] == 'save' else ' ' + e['src']): e for e in T2.get('save') or []}; q = sv.get('Lagringen feilet') or {}
        R['techSave'] = {'old_n': len(T1['errors']), 'old_has': [e['msg'] for e in T1['errors'] if 'agring' in e['msg'] or 'save_put' in e['msg']], 'keys': sorted(set(T2) - set(T1)), 'same': {k: T2[k] for k in T1} == T1,
                         'kinds': sorted(sv), 'q': [q.get(k) for k in ('n', 'kb', 'store', 'src')] + [sorted(q.get('versions') or []), q.get('platforms')],
                         'tall': [(sv.get('Lagringen har ugyldige tall') or {}).get(k, 'x') for k in ('kb', 'store')], 'put': [(sv.get('Error console') or {}).get(k, 'x') for k in ('n', 'kb')],
                         'pl': sql("select public.agent_tech2(7)", B, 'authenticated', expect_err=True)[0], 'pl2': sql("select public.tech_save(7)", B, 'authenticated', expect_err=True)[0],
                         'anon': sql("select public.agent_tech2(7)", {}, 'anon', expect_err=True)[0]}
        sql("delete from public.errors where version in ('t3', 't4') and (msg like 'Felles feil %' or msg like 'Lagringen %' or msg like '%save_put4 401%' or msg like '%saveputter%')")
        # the cloud save: newer wins, older is refused unless forced, and each player sees only his own
        R['save1'] = json.loads(sql("select public.save_put('KYST2:AAA', '2026-10-04T10:00:00Z', 100, false)", A, 'authenticated'))
        R['save2'] = json.loads(sql("select public.save_put('KYST2:OLD', '2026-10-04T09:00:00Z', 90, false)", A, 'authenticated'))
        R['save3'] = json.loads(sql("select public.save_put('KYST2:OLD', '2026-10-04T09:00:00Z', 90, true)", A, 'authenticated'))
        R['getA'] = json.loads(sql("select public.save_get()", A, 'authenticated')); R['getB'] = json.loads(sql("select public.save_get()", B, 'authenticated'))
        # the lock: a player reads no table and not the dashboard; the admin needs aal2
        R['readEv'] = sql("select count(*) from public.events", A, 'authenticated'); R['readPl'] = sql("select count(*) from public.players", A, 'authenticated')
        R['readAnon'] = sql("select count(*) from public.players", {}, 'anon', expect_err=True)
        R['writePl'] = sql("insert into public.events (kind) values ('x')", A, 'authenticated', expect_err=True)
        R['dashPlayer'] = sql("select public.admin_dashboard(30)", A, 'authenticated', expect_err=True)
        R['dashAal1'] = sql("select public.admin_dashboard(30)", AD1, 'authenticated', expect_err=True)
        R['anonDash'] = sql("select public.admin_dashboard(30)", {}, 'anon', expect_err=True)
        R['anonTrunc'] = sql("truncate public.admins", {}, 'anon', expect_err=True)
        R['plTrunc'] = sql("truncate public.admins", A, 'authenticated', expect_err=True)
        R['anonSave'] = sql("select public.save_get()", {}, 'anon', expect_err=True)
        R['anonSeq'] = sql("select nextval('public.events_id_seq')", {}, 'anon', expect_err=True)
        D = json.loads(sql("select public.admin_dashboard(30)", AD2, 'authenticated'))
        R['adminRead'] = sql("select count(*) from public.events", AD2, 'authenticated')
        # «slett kontoen»
        sql("insert into public.products values ('boat-skin-1', 'skin', 'Rød skrog', 'Red hull', 49, null, true, '{}')")
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, paid_at) values ('cs_test_1', 'user_01AAA', 'boat-skin-1', 49, 'paid', now())")
        # push notifications (20261005120000_push.sql): only the browsers' push services, a plan only with a subscription and only two
        # days ahead, the tables closed to players, and the sender (service role) takes what is due once
        import datetime as _dt
        ts = lambda sec: (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(seconds=sec)).isoformat()
        plan = lambda *secs: "select public.push_plan('%s')" % json.dumps([{'at': ts(x), 'tag': 'gear-%d' % i, 'title': 'Snekka', 'body': 'Garnene har stått i 20 timer.'} for i, x in enumerate(secs)])
        R['pushBad'] = sql("select public.push_sub('https://evil.example/x', 'k', 'a', 'no')", A, 'authenticated', expect_err=True)
        R['pushNoSub'] = sql(plan(-30), A, 'authenticated')
        sql("select public.push_sub('https://fcm.googleapis.com/fcm/send/abc', 'BPkey', 'authkey', 'no')", A, 'authenticated')
        R['pushPlan'] = sql(plan(-30, 3600, 5 * 86400), A, 'authenticated')
        R['pushAnon'] = sql("select public.push_plan('[]')", {}, 'anon', expect_err=True)
        R['pushClaimPl'] = sql("select count(*) from public.push_claim(10)", A, 'authenticated', expect_err=True)
        R['pushRead'] = sql("select count(*) from public.push_subs", A, 'authenticated', expect_err=True)
        NOON = "set dsb.clock = '2026-10-06 12:00:00+02'; "   # the tests' clock for the weekly message; push_claim has no quiet hours since 20261008000000_push_ops.sql
        # nothing is sent sooner than five minutes after the plan was laid (push_plan): the tests make what is five minutes off due now
        DUE = "update public.push_queue set send_at = now() - interval '1 second' where sent_at is null and send_at > now() and send_at < now() + interval '6 minutes'; "
        R['pushFloor'] = sql("select (min(send_at) > now() + interval '4 minutes')::text from public.push_queue where player_id = 'user_01AAA' and sent_at is null")   # the -30 s item was held back to five minutes from now
        R['pushClaim'] = sql(DUE + "select count(*) from public.push_claim(10)", None, 'service_role') + '/' + sql(DUE + "select count(*) from public.push_claim(10)", None, 'service_role')
        R['pushReplan'] = sql(plan(600), A, 'authenticated') + '/' + sql("select count(*) from public.push_queue where sent_at is null")
        # feedback (20261005180000_feedback.sql): a player sends and reads only their own, without the pictures; no player reads the
        # table or the list; the admin with aal2 lists them, opens a picture, sets the status and answers; at most 20 a day; a picture
        # that is not an image data URL, an unknown topic and the anonymous are refused; they go with the account
        IMG = 'data:image/jpeg;base64,' + 'A' * 400
        R['fbSend'] = sql("select public.fb_send('bug', 'Båten gikk på land', 4, '%s', '{\"version\":\"t1\",\"pos\":[69.5,17.6]}')" % IMG, A, 'authenticated')
        R['fbBadImg'] = sql("select public.fb_send('idea', 'Hei der', null, 'https://evil.example/x.png', '{}')", A, 'authenticated', expect_err=True)
        R['fbBadTopic'] = sql("select public.fb_send('spam', 'Hei der', null, null, '{}')", A, 'authenticated', expect_err=True)
        R['fbAnon'] = sql("select public.fb_send('bug', 'Hei der', null, null, '{}')", {}, 'anon', expect_err=True)
        R['fbMineA'] = json.loads(sql("select public.fb_mine()", A, 'authenticated')); R['fbMineB'] = json.loads(sql("select public.fb_mine()", B, 'authenticated'))
        R['fbRead'] = sql("select count(*) from public.feedback", A, 'authenticated', expect_err=True)
        R['fbAdmPl'] = sql("select public.admin_feedback(10, null, null)", A, 'authenticated', expect_err=True)
        R['fbAdm1'] = sql("select public.admin_feedback(10, null, null)", AD1, 'authenticated', expect_err=True)
        F = json.loads(sql("select public.admin_feedback(10, null, null)", AD2, 'authenticated')); fid = F['rows'][0]['id'] if F['rows'] else 0
        R['fbImg'] = sql("select length(public.admin_feedback_img(%d))" % fid, AD2, 'authenticated')
        sql("select public.admin_feedback_set(%d, 'fixed', 'Takk, rettet!')" % fid, AD2, 'authenticated')
        R['fbMine2'] = json.loads(sql("select public.fb_mine()", A, 'authenticated'))
        # several pictures and video (20261006010000_feedback_media.sql)
        I2 = 'data:image/png;base64,' + 'B' * 300; I3 = 'data:image/webp;base64,' + 'C' * 200
        R['fb2'] = sql("""select public.fb_send2('bug', 'Tre bilder', null, '["%s", "%s", "%s"]', '{}')""" % (IMG, I2, I3), A, 'authenticated')
        R['fb2Bad'] = sql("""select public.fb_send2('bug', 'Feil bilde', null, '["%s", "javascript:x"]', '{}')""" % IMG, A, 'authenticated', expect_err=True)
        R['fb2Five'] = sql("""select public.fb_send2('bug', 'Fem bilder', null, '["%s", "%s", "%s", "%s", "%s"]', '{}')""" % ((IMG,) * 5), A, 'authenticated', expect_err=True)
        R['fb2None'] = sql("select public.fb_send2('idea', 'Uten bilder', null, null, '{}')", A, 'authenticated')
        f2 = int(R['fb2'])
        R['slot1'] = sql("select public.fb_media_slot(%d, 'video/mp4', 30000000, 42)" % f2, A, 'authenticated')
        R['slotOk'] = sql("select public.fb_media_ok('%s')" % R['slot1'], A, 'authenticated') + '/' + sql("select public.fb_media_ok('%s')" % R['slot1'], B, 'authenticated') + '/' + sql("select public.fb_media_own('%s')" % R['slot1'], A, 'authenticated') + '/' + sql("select public.fb_media_own('%s')" % R['slot1'], B, 'authenticated')
        sql("select public.fb_media_done('%s')" % R['slot1'], A, 'authenticated')
        R['slotDone'] = sql("select public.fb_media_ok('%s')" % R['slot1'], A, 'authenticated')
        R['slot2a'] = sql("select public.fb_media_slot(%d, 'video/webm', 1000, 2)" % f2, A, 'authenticated')
        R['slot2'] = sql("select public.fb_media_slot(%d, 'video/webm', 1000, 2)" % f2, A, 'authenticated')   # the first try failed: a new name in its place
        sql("select public.fb_media_done('%s')" % R['slot2'], A, 'authenticated')
        R['slot3'] = sql("select public.fb_media_slot(%d, 'video/mp4', 1000, 2)" % f2, A, 'authenticated', expect_err=True)
        R['slotBig'] = sql("select public.fb_media_slot(%d, 'video/mp4', 60000000, 2)" % int(R['fb2None']), A, 'authenticated', expect_err=True)
        R['slotType'] = sql("select public.fb_media_slot(%d, 'text/html', 1000, 2)" % int(R['fb2None']), A, 'authenticated', expect_err=True)
        R['slotOther'] = sql("select public.fb_media_slot(%d, 'video/mp4', 1000, 2)" % f2, B, 'authenticated', expect_err=True)
        R['mediaList'] = json.loads(sql("select public.fb_media_list()", A, 'authenticated')); R['mediaListB'] = json.loads(sql("select public.fb_media_list()", B, 'authenticated'))
        R['mine2'] = [m for m in json.loads(sql("select public.fb_mine()", A, 'authenticated')) if m['id'] == f2]
        R['admImgs'] = json.loads(sql("select public.admin_feedback_imgs(%d)" % f2, AD2, 'authenticated'))
        R['admImgsPl'] = sql("select public.admin_feedback_imgs(%d)" % f2, A, 'authenticated', expect_err=True)
        F2 = json.loads(sql("select public.admin_feedback(50, null, null)", AD2, 'authenticated')); R['admRow2'] = [r for r in F2['rows'] if r['id'] == f2]; R['admVmb'] = F2.get('vmb'); R['admOrph'] = F2.get('orphans')
        sql("select public.admin_media_gone('%s')" % R['slot2'], AD2, 'authenticated'); R['mediaAfterGone'] = json.loads(sql("select public.fb_media_list()", A, 'authenticated'))
        R['mediaRead'] = sql("select count(*) from public.feedback_media", A, 'authenticated', expect_err=True)
        # Ø6 funn 1 (20261105120000_fb_meta.sql): meta.pos is kept only as two numbers, so no HTML reaches the admin page that way
        PX = {'sub': 'user_01XSS', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", PX, 'authenticated')
        fbp = lambda m: sql("select public.fb_send('bug', 'Pos', null, null, '%s')" % m, PX, 'authenticated')
        R['fbPos'] = [sql("select coalesce((meta -> 'pos')::text, '-') || '|' || coalesce(meta ->> 'version', '-') from public.feedback where id = %s" % fbp(m))
                      for m in ('{"version":"t3","pos":[69.5,17.6]}', '{"version":"t3","pos":["\\"><img src=x onerror=alert(1)>",0]}', '{"pos":[1e400,5]}', '{"pos":"69,17"}', '{"pos":null}')]
        # the feedback agent (20261006120000_feedback_agent.sql): only service_role (the Edge Function feedback-agent) reads, without who wrote it
        R['agMail'] = sql("select public.fb_send('ui', 'Skriv til ola.nordmann@example.no eller 912 34 567, knappen virker ikke', 2, null, '{\"version\":\"t2\",\"boat\":\"skiff\",\"email\":\"x@y.no\"}')", A, 'authenticated')
        AG = json.loads(sql("select public.agent_feedback(50)", None, 'service_role')); agm = [r for r in AG['rows'] if r['id'] == int(R['agMail'])]
        R['agRows'] = len(AG['rows']); R['agRow'] = agm[0] if agm else {}; R['agWho'] = 'user_01' in json.dumps(AG)
        R['agPl'] = sql("select public.agent_feedback(5)", A, 'authenticated', expect_err=True); R['agAdm'] = sql("select public.agent_feedback(5)", AD2, 'authenticated', expect_err=True)
        R['agImgs'] = json.loads(sql("select public.agent_feedback_imgs(%d)" % f2, None, 'service_role'))
        sql("select public.agent_note(%s, 'Knappen i UI virker ikke (1 spiller)', 3, 'seen', 'Takk! Vi ser på det.')" % R['agMail'], None, 'service_role')
        R['agNoteBad'] = sql("select public.agent_note(%s, 'x', 1, 'deleted', null)" % R['agMail'], None, 'service_role', expect_err=True)
        R['agNotePl'] = sql("select public.agent_note(%s, 'x', 1, 'seen', null)" % R['agMail'], A, 'authenticated', expect_err=True)
        AG2 = json.loads(sql("select public.agent_feedback(50)", None, 'service_role'))
        R['agAfter'] = [r['id'] for r in AG2['rows'] if r['id'] == int(R['agMail'])]; R['agNoted'] = [n for n in AG2['noted'] if n['id'] == int(R['agMail'])]
        R['agRun'] = sql("select public.agent_run('# Rapport\n1 ny', '[{\"url\":\"https://github.com/x/pull/1\",\"title\":\"t\"}]', 1)", None, 'service_role')
        R['agRunPl'] = sql("select public.agent_run('x', '[]', 0)", A, 'authenticated', expect_err=True)
        R['agRuns'] = json.loads(sql("select public.admin_agent_runs(5)", AD2, 'authenticated')); R['agRunsPl'] = sql("select public.admin_agent_runs(5)", A, 'authenticated', expect_err=True)
        # the Discord findings as rows (20261222140000_discord_funn.sql; fase 2a of docs/planer/discord-lytting.md): a finding is stored
        # and grows, its severity and documentation never sink, a stale bookmark stores nothing (the same message is never counted
        # twice), a finding outside the schema is refused with the bookmark where it was, no column holds a text or a name, and only
        # service_role writes and only the admin reads
        DF = lambda **k: dict({'type': 'teknisk', 'omraade': 'fiske', 'alvor': 3, 'kort': 'Garn som står ute, lar seg ikke hale inn', 'dok': 'svak', 'meldinger': 2, 'skrivere': 1,
                               'enige': 1, 'server': '111111', 'kanal_id': '222222', 'kanal': 'feil-og-hjelp', 'msg_id': '333333', 'ts': '2026-12-22T10:00:00Z', 'siste': '2026-12-22T10:05:00Z'}, **k)
        LES = lambda fra, til: {'222222': {'kanal': 'feil-og-hjelp', 'fra': fra, 'til': til}}
        dput = lambda funn, les, **kw: sql("select public.agent_discord_put('%s'::jsonb, '%s'::jsonb)" % (json.dumps(funn).replace("'", "''"), json.dumps(les)), None, 'service_role', **kw)
        dlist = lambda: json.loads(sql("select public.agent_discord_list(14, 50)", None, 'service_role'))
        dd = {'put1': json.loads(dput([DF()], LES(None, '400000')))}; did = dlist()[0]['id']
        dd['put2'] = json.loads(dput([DF(id=did, alvor=4, dok='middels', kort='Garn og teiner som står ute, kan ikke hales', meldinger=3, skrivere=2, enige=0)], LES('400000', '500000')))
        dd['stale'] = dput([DF()], LES('400000', '600000'), expect_err=True)[0]
        dput([DF(id=did, alvor=1, dok='svak', meldinger=1, skrivere=1, enige=0)], LES('500000', '500001'))
        dd['bad'] = [dput([DF(**k)], LES('500001', '700000'), expect_err=True)[0] for k in ({'type': 'rangering'}, {'kort': 'x' * 201}, {'meldinger': 0}, {'alvor': 6}, {'id': 999999})]
        dd['row'] = {k: v for k, v in dlist()[0].items() if k in ('alvor', 'dok', 'meldinger', 'skrivere', 'enige', 'kort', 'status')}; dd['n'] = len(dlist())
        dd['les'] = json.loads(sql("select public.agent_discord_les()", None, 'service_role'))
        # the day's report reads what each storing added (discord_vekst), not the finding's own latest time: the three storings above
        # are in the day they were made in whatever the finding's «siste» says, and a day before them has nothing
        ddag = lambda fra, til: json.loads(sql("select public.agent_discord_dag(now() + interval '%s', now() + interval '%s')" % (fra, til), None, 'service_role'))
        sql("update discord_funn set siste = now() + interval '3 days' where id = %d" % did)   # (as when it grows again after the day is over)
        dd['dag'] = [[(r['id'] == did, r['dag']) for r in ddag('-1 hour', '1 hour')], ddag('-2 days', '-1 hour'), int(sql("select count(*) from discord_vekst where funn_id = %d" % did)),
                     sql("select public.agent_discord_dag(now(), now() - interval '1 hour')", None, 'service_role', expect_err=True)[0],
                     sql("select public.agent_discord_dag(now() - interval '9 days', now())", None, 'service_role', expect_err=True)[0]]
        # which time the morning's reports have covered is kept in the database, and moved only when a report is acknowledged as sent
        # (Codex on PR 946: marked when it was given out, a report whose answer was lost was never sent). Asking gives the time since
        # the last acknowledged report (a day the first time, at most eight days), again and again until it is acknowledged; then
        # nothing until a new day is over. An acknowledgement from where the reports no longer stand moves nothing
        drap = lambda t, **kw: sql("select public.agent_discord_rapport(%s)" % t, None, 'service_role', **kw)
        dkv = lambda w, **kw: sql("select public.agent_discord_kvitter('%s'::timestamptz, '%s'::timestamptz)" % (w['fra'], w['til']), None, 'service_role', **kw)
        dsec = lambda w: int(float(sql("select extract(epoch from '%s'::timestamptz - '%s'::timestamptz)" % (w['til'], w['fra']))))
        t2 = "'%s'::timestamptz" % sql("select date_trunc('second', now()) - interval '2 hours'")
        dr1 = json.loads(drap(t2)); dr1b = json.loads(drap(t2)); kv1 = dkv(dr1); dr2 = drap(t2); dr3 = drap("now() - interval '3 hours'")
        dr4 = json.loads(drap("now()"))   # (everything since the last acknowledged report: the storings above are in it, with what they added)
        kvold = dkv(dr1); dr4b = json.loads(drap("now()")); kv4 = dkv(dr4)
        sql("update discord_rapport set til = til - interval '20 days'"); dr5 = json.loads(drap("now()"))
        dd['rap'] = [dsec(dr1), dr1['funn'], dr1b == dr1, kv1, dr2, dr3, dr4['fra'] == dr1['til'],
                     [r['dag']['meldinger'] for r in dr4['funn'] if r['id'] == did] == [int(sql("select sum(meldinger) from discord_vekst where funn_id = %d" % did))],
                     kvold, dr4b['fra'] == dr4['fra'], kv4, dsec(dr5), int(sql("select count(*) from discord_rapport")), drap("now() + interval '1 minute'", expect_err=True)[0],
                     sql("select public.agent_discord_kvitter(now() - interval '1 day', now() + interval '1 minute')", None, 'service_role', expect_err=True)[0]]
        dd['pl'] = [sql(q, A, 'authenticated', expect_err=True)[0] for q in ("select public.agent_discord_rapport(now() - interval '1 hour')", "select count(*) from discord_rapport",
                                                                             "select public.agent_discord_kvitter(now() - interval '1 day', now() - interval '1 hour')","select public.agent_discord_list(14, 50)", "select public.agent_discord_les()", "select count(*) from discord_funn",
                                                                             "select count(*) from discord_les", "select count(*) from discord_vekst",
                                                                             "select public.agent_discord_dag(now() - interval '1 day', now())", "select public.admin_discord(50)", "select public.admin_discord_set(%d, 'no')" % did)]
        sql("select public.admin_discord_set(%d, 'seen')" % did, AD2, 'authenticated'); dadm = json.loads(sql("select public.admin_discord(50)", AD2, 'authenticated'))
        dd['adm'] = [dadm['rows'][0]['status'], dadm['rows'][0]['msg_id'], [x['kanal'] for x in dadm['les']]]
        dd['cols'] = sql("select string_agg(column_name, ',' order by column_name) from information_schema.columns where table_schema = 'public' and table_name = 'discord_funn'")
        # two runs at once in a channel that has no bookmark yet (Codex on PR 946): the first holds its transaction open while the
        # second stores the same hour; the second is refused, so the messages are counted once and the bookmark is the first run's
        race = lambda til, tail='': "set role service_role; select public.agent_discord_put('%s'::jsonb, '%s'::jsonb)%s" % (
            json.dumps([DF(kanal_id='888888', msg_id='900001')]).replace("'", "''"), json.dumps({'888888': {'kanal': 'generell-chat', 'fra': None, 'til': til}}), tail)
        psq = lambda q: ['psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-qAt', '-c', q]
        first = subprocess.Popen(psq(race('900000', '; select pg_sleep(1.5)')), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True); time.sleep(0.6)
        second = run(*psq(race('900005'))); first.communicate()
        dd['race'] = [first.returncode, second.returncode != 0, json.loads(sql("select public.agent_discord_les()", None, 'service_role')).get('888888'),
                      int(sql("select count(*) from discord_funn where kanal_id = '888888'"))]
        # new messages on a finding Jonas has set to «Fikset» open it again (Codex on PR 946: they were stored on a closed row that the
        # admin's list hides); one set to «Ikke nå» counts on and stays as he set it
        dstat = lambda: sql("select status || ' ' || meldinger from discord_funn where id = %d" % did)
        sql("select public.admin_discord_set(%d, 'fixed')" % did, AD2, 'authenticated'); dput([DF(id=did, meldinger=1, enige=0)], LES('500001', '500002')); dd['reopen'] = [dstat()]
        sql("select public.admin_discord_set(%d, 'no')" % did, AD2, 'authenticated'); dput([DF(id=did, meldinger=1, enige=0)], LES('500002', '500003')); dd['reopen'].append(dstat())
        # one reading can hold more than a hundred findings (discord.py reads up to 150 messages in each of four channels, and each
        # can be a finding of its own): all of them are stored in one call with the bookmark, so the reading never stands still on a
        # full hour (Codex on PR 946: the limit was 100). Last in the block: it adds 600 messages to the finding
        dmany = lambda n, fra, til, **kw: sql("select public.agent_discord_put((select jsonb_agg('%s'::jsonb) from generate_series(1, %d)), '%s'::jsonb)" % (
            json.dumps(DF(id=did, meldinger=1, enige=0)).replace("'", "''"), n, json.dumps({'777777': {'kanal': 'triks-og-tips', 'fra': fra, 'til': til}})), None, 'service_role', **kw)
        # the admin's list: every open finding is in it however many newer closed ones there are, and the counts are of all the findings,
        # not of the rows given (Codex on PR 946: the newest N by latest message left an older open game-stopper out, and the tab said none)
        dopen = lambda: sorted(int(x) for x in sql("select id from discord_funn where status in ('new', 'seen', 'planned')").split())
        sql("select public.admin_discord_set(%d, 'new')" % did, AD2, 'authenticated'); sql("update discord_funn set siste = now() - interval '5 days' where id = %d" % did)
        sql("update discord_funn set status = 'fixed', siste = now() where id <> %d" % did); da1 = json.loads(sql("select public.admin_discord(1)", AD2, 'authenticated'))
        dd['adm1'] = [dopen() == [did], sorted(r['id'] for r in da1['rows'] if r['status'] == 'new') == [did], len(da1['rows']), da1['tall'],
                      int(sql("select count(*) from discord_funn"))]
        dd['mange'] = [json.loads(dmany(600, None, '700001')), dmany(1001, '700001', '700002', expect_err=True)[0], json.loads(sql("select public.agent_discord_les()", None, 'service_role')).get('777777')]
        print(ok(dd['put1'] == {'nye': 1, 'vokst': 0} and dd['put2'] == {'nye': 0, 'vokst': 1} and dd['stale'] and dd['reopen'] == ['new 7', 'no 8']
                 and dd['mange'] == [{'nye': 0, 'vokst': 600}, True, '700001'] and dd['adm1'] == [True, True, 2, {'aapne': 1, 'stopper': 1, 'alle': 2}, 2] and all(dd['bad']) and dd['n'] == 1 and dd['les'] == {'222222': '500001'}
                 and dd['race'] == [0, True, '900000', 1]
                 and dd['dag'] == [[(True, {'ny': True, 'meldinger': 6, 'skrivere': 4, 'enige': 1})], [], 3, True, True]
                 and dd['rap'] == [86400, [], True, 't', '', '', True, True, 'f', True, 't', 8 * 86400, 1, True, True]
                 and dd['row'] == {'alvor': 4, 'dok': 'middels', 'meldinger': 6, 'skrivere': 4, 'enige': 1, 'kort': 'Garn som står ute, lar seg ikke hale inn', 'status': 'new'}
                 and all(dd['pl']) and dd['adm'] == ['seen', '333333', ['feil-og-hjelp']]
                 and dd['cols'] == 'alvor,case_id,case_seen_at,case_skip,dok,enige,handled_at,id,kanal,kanal_id,klynge,kort,meldinger,msg_id,omraade,server,siste,skrivere,status,ts,type,utfall,utfall_at,utfall_notat,utfall_nr'),
              'Discord findings: one is stored and grows, its severity and documentation never sink, a stale bookmark and a finding outside the schema store nothing, two runs at once in a new channel store one, a fixed finding that gets new messages is open again, a full reading of 600 findings is stored in one call, an old open finding is in the admin list behind newer closed ones, the report of a day is what was stored in that day and is given out until it is acknowledged as sent, no column holds a text or a name, and only the agent writes and the admin reads', dd)
        # the groundings and the blows for the agent (20261117160000_agent_incidents.sql): agent_incidents, service_role only, never who; and
        # the grounding report's meta.ag in agent_feedback
        sql("insert into public.events (session_id, player_id, kind, data) values ('%s', 'user_01AAA', 'aground', '{\"x\":1071.94,\"y\":148.71,\"boat\":\"trebat\",\"v\":3.9,\"how\":\"leia\"}'),"
            " ('%s', 'user_01AAA', 'hit', '{\"k\":\"kai\",\"kn\":2.1,\"how\":\"helm\"}'), ('%s', 'user_01AAA', 'clash', '{\"k\":\"npc\",\"kn\":4,\"how\":\"route\"}'), ('%s', 'user_01AAA', 'app', '{}')" % (sid, sid, sid, sid))
        INC = json.loads(sql("select public.agent_incidents(30)", None, 'service_role'))
        R['incKinds'] = sorted(r['kind'] for r in INC['rows']); R['incWho'] = 'user_01' in json.dumps(INC); R['incVer'] = INC['rows'][0].get('version') if INC['rows'] else None
        R['incTot'] = {t['kind'] + '/' + str(t['how']): t['n'] for t in INC['totals']}
        R['incPl'] = sql("select public.agent_incidents(30)", A, 'authenticated', expect_err=True); R['incAdm'] = sql("select public.agent_incidents(30)", AD2, 'authenticated', expect_err=True)
        R['agAg'] = sql("select public.ag_put('[Grunnstøting] test', null, '{\"version\":\"t2\",\"ag\":{\"how\":\"leia\",\"wps\":[[71,23.8,1]],\"hd\":220}}')", A, 'authenticated')
        AG3 = json.loads(sql("select public.agent_feedback(80)", None, 'service_role')); R['agAgMeta'] = [r['meta'].get('ag') for r in AG3['rows'] if r['id'] == int(R['agAg'])]
        print(ok(R['incKinds'] == ['aground', 'clash', 'hit'] and not R['incWho'] and R['incTot'].get('aground/leia') == 1 and R['incPl'][0] and R['incAdm'][0]
                 and R['agAgMeta'] == [{'how': 'leia', 'wps': [[71, 23.8, 1]], 'hd': 220}]),
              'feedback agent: the groundings, the blows and the collisions (agent_incidents) for service_role only, without who; the grounding report\'s meta.ag in agent_feedback',
              {k: R[k] for k in ('incKinds', 'incWho', 'incVer', 'incTot', 'agAgMeta')} | {'incPl': R['incPl'][0], 'incAdm': R['incAdm'][0]})
        R['agAdmRow'] = [r for r in json.loads(sql("select public.admin_feedback(50, null, null)", AD2, 'authenticated'))['rows'] if r['id'] == int(R['agMail'])]
        # the thank-you (20261006140000_feedback_reward.sql): «Kommer» or «Fikset» gives the player one takk-haill grant, once per feedback
        fA = int(R['agMail']); cnt = lambda f: sql("select count(*) from public.grants where product_id = 'fb_haill' and (data->>'fid')::bigint = %d" % f)
        sql("select public.admin_feedback_set(%d, 'seen', null)" % fA, AD2, 'authenticated'); R['rwSeen'] = cnt(fA)
        sql("select public.admin_feedback_set(%d, 'planned', 'Kommer snart')" % fA, AD2, 'authenticated'); sql("select public.admin_feedback_set(%d, 'fixed', 'Rettet!')" % fA, AD2, 'authenticated')
        R['rwOnce'] = cnt(fA); R['rwFirst'] = cnt(fid)
        R['rwPend'] = [g for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if g['product'] == 'fb_haill']
        R['rwMine'] = {m['id']: m.get('rewarded') for m in json.loads(sql("select public.fb_mine()", A, 'authenticated'))}
        R['rwBuy'] = sql("select public.shop_quote('fb_haill')", A, 'authenticated', expect_err=True)
        R['rwAdm'] = [r.get('rewarded') for r in json.loads(sql("select public.admin_feedback(50, null, null)", AD2, 'authenticated'))['rows'] if r['id'] == fA]
        R['rwPl'] = sql("select public.admin_feedback_set(%d, 'fixed', null)" % fA, A, 'authenticated', expect_err=True)
        if R['rwPend']: sql("select public.shop_done(array[%s]::bigint[])" % ','.join(str(g['id']) for g in R['rwPend']), A, 'authenticated')
        # the thank-you when a fix is out (20261118200000_agent_fixed.sql, live-drift fase 2): only for a planned feedback, once, and
        # only through service_role (feedback-agent op 'fixed', called by tools/triage/klynge.py --belonn)
        fx = lambda f: json.loads(sql("select public.agent_fixed(%d, 'https://github.com/x/y/pull/9', 'v9')" % f, None, 'service_role'))
        fB = int(sql("select public.fb_send('bug', 'Spillet krasjet ved lossing', null, null, '{\"version\":\"t2\"}')", A, 'authenticated'))
        R['fxNotPlanned'] = fx(fB); R['fxGrants0'] = cnt(fB)
        sql("select public.agent_note(%d, 'Krasj ved lossing, PR /pull/9', 15, 'planned', 'En retting er på vei.')" % fB, None, 'service_role')
        R['fxFirst'] = fx(fB); R['fxGrants1'] = cnt(fB); R['fxAgain'] = fx(fB); R['fxGrants2'] = cnt(fB)
        R['fxRow'] = sql("select status || '|' || coalesce(ai_status, '-') || '|' || (rewarded_at is not null) || '|' || left(reply, 40) || '|' || (ai_note like '%%Rettet og sluppet: https://github.com/x/y/pull/9, versjon v9%%') from public.feedback where id = %d" % fB)
        R['fxDoneBefore'] = fx(fA)
        fC = int(sql("select public.fb_send('bug', 'Knappen henger', null, null, '{}')", A, 'authenticated'))
        sql("select public.admin_feedback_set(%d, 'planned', 'Kommer')" % fC, AD2, 'authenticated')
        R['fxPlannedByJonas'] = fx(fC); R['fxGrantsC'] = cnt(fC)
        R['fxReplyC'] = sql("select reply from public.feedback where id = %d" % fC)
        R['fxPl'] = sql("select public.agent_fixed(%d, 'x', 'y')" % fB, A, 'authenticated', expect_err=True)
        R['fxAdm'] = sql("select public.agent_fixed(%d, 'x', 'y')" % fB, AD2, 'authenticated', expect_err=True)
        R['fxNone'] = sql("select public.agent_fixed(999999, 'x', 'y')", None, 'service_role', expect_err=True)
        fxp = [g for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if g['product'] == 'fb_haill']
        if fxp: sql("select public.shop_done(array[%s]::bigint[])" % ','.join(str(g['id']) for g in fxp), A, 'authenticated')
        # the brake's numbers (20261118210000_brems_tall.sql, live-drift fase 4): counts only, through the publishable key; the new edition
        # since it went out, the one before over the day before; a crash and a black 3D picture are severe, a plain error is not
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '30 minutes', 'bn1' from generate_series(1, 4)")
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '5 hours', 'bg1' from generate_series(1, 10)")
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '60 hours', 'bg1' from generate_series(1, 7)")
        sid = lambda v, ago: "(select id from public.sessions where version = '%s' and started_at < now() - interval '%s' order by started_at desc limit 1)" % (v, ago)
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '20 minutes', %s, 'Krasj: siden stoppet mens den var på skjermen · 3d', 'crash', 'bn1')" % sid('bn1', '1 minute'))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '19 minutes', null, '3D svart skjerm på dagtid 42', 'view3d gfx', 'bn1')")
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '18 minutes', null, 'TypeError: x is undefined', 'ui/08-actions.js:3:1', 'bn1')")
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '4 hours', %s, 'Krasj: siden stoppet mens den var på skjermen · kart', 'crash', 'bg1')" % sid('bg1', '4 hours'))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '59 hours', null, 'Krasj: gammel', 'crash', 'bg1')")
        R['bremsAnon'] = json.loads(sql("select public.brems_tall('bn1', 'bg1', now() - interval '1 hour', now() - interval '25 hours')", {}, 'anon'))
        R['bremsVidt'] = json.loads(sql("select public.brems_tall('bn1', 'bg1', now() - interval '30 days', now() - interval '90 days')", {}, 'anon'))
        R['bremsHemmelig'] = sql("select count(*) from public.errors", {}, 'anon', expect_err=True)
        # brems_tall2 (20261214160000_brems_tall2.sql, 14.12.2026): a crash is told by the next page, so it counts for the edition that
        # died (the start of its stack), not the one that told of it; a stack cut short still says it, one without it keeps the row's version
        for st in ('{"version":"bg1","up_s":140,"view":"kart","min_ago":11181}', '{"version":"bg1","up_s":7,"view":"3d","min_ago":1,"spor":[[0,"sta'):
            sql("insert into public.errors (ts, session_id, msg, src, stack, version) values (now() - interval '10 minutes', null, 'Krasj: siden stoppet mens den var på skjermen · kart', 'crash', '%s', 'bn1')" % st)
        sql("insert into public.errors (ts, session_id, msg, src, stack, version) values (now() - interval '9 minutes', null, 'Krasj: siden stoppet mens den var på skjermen · 3d', 'crash', '{\"version\":\"bn1\",\"up_s\":30,\"spor\":[[0', 'bx9')")
        R['brems2'] = json.loads(sql("select public.brems_tall2('bn1', 'bg1', now() - interval '1 hour', now() - interval '25 hours')", {}, 'anon'))
        R['brems2Gml'] = json.loads(sql("select public.brems_tall('bn1', 'bg1', now() - interval '1 hour', now() - interval '25 hours')", {}, 'anon'))
        # brems_tall3 (20261221120000_brems_tall3.sql, 21.12.2026): a device that restarts over and over is one bout, not a session
        # per row. The same rows asked both ways: one phone without consent in a loop (eleven crashes and a black picture in four
        # minutes, and one more half an hour later), another phone once, a player with three sessions that die within two minutes,
        # another player once; and a loop of four in the edition before
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '55 minutes', 'bn3' from generate_series(1, 20)")
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '5 hours', 'bg3' from generate_series(1, 10)")
        kr = lambda v, ago, who, dev: "(now() - interval '%s', %s, 'Krasj: siden stoppet mens den var på skjermen · 3d', 'crash', '{\"version\":\"%s\",\"up_s\":12,\"min_ago\":1}', '%s', 'iOS', 'Safari', 'Apple GPU', '%s')" % (ago, who, v, v, dev)
        ins = lambda rows: sql("insert into public.errors (ts, player_id, session_id, msg, src, stack, version, platform, browser, gpu, scr) values " + ', '.join(rows))
        ins([kr('bn3', '%d seconds' % (3000 - 20 * i), 'null, null', '393x852@3') for i in range(11)] + [kr('bn3', '15 minutes', 'null, null', '393x852@3'), kr('bn3', '14 minutes', 'null, null', '390x844@3')])
        sql("insert into public.errors (ts, session_id, msg, src, version, platform, browser, gpu, scr) values (now() - interval '2900 seconds', null, '3D svart skjerm på dagtid 42', 'view3d gfx', 'bn3', 'iOS', 'Safari', 'Apple GPU', '393x852@3')")
        ins([kr('bn3', '%d seconds' % (1500 - 40 * i), "'user_01AAA', gen_random_uuid()", '412x915@2.6') for i in range(3)] + [kr('bn3', '20 minutes', "'user_01BBB', gen_random_uuid()", '412x915@2.6')])
        ins([kr('bg3', '%d seconds' % (14400 - 30 * i), 'null, null', '393x852@3') for i in range(4)])
        R['brems3'] = json.loads(sql("select public.brems_tall3('bn3', 'bg3', now() - interval '1 hour', now() - interval '25 hours')", {}, 'anon'))
        R['brems3Gml'] = json.loads(sql("select public.brems_tall2('bn3', 'bg3', now() - interval '1 hour', now() - interval '25 hours')", {}, 'anon'))
        R['brems3Lik'] = [json.loads(sql("select public.%s('bn1', 'bg1', now() - interval '1 hour', now() - interval '25 hours')" % f, {}, 'anon')) for f in ('brems_tall2', 'brems_tall3')]
        sql("delete from public.errors where version in ('bn1', 'bg1', 'bn3', 'bg3')"); sql("delete from public.sessions where version in ('bn1', 'bg1', 'bn3', 'bg3')")   # (the checks below count errors)
        # the week's numbers (20261118220000_agent_uke.sql): sessions without a crash, hang or severe 3D fault (with consent), and crashes and
        # hangs from the error list itself, also those without a session; service_role only
        U0 = json.loads(sql("select public.agent_uke()", None, 'service_role'))
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '2 days', 'uk1' from generate_series(1, 10)")
        sql("insert into public.sessions (id, player_id, started_at, version) select gen_random_uuid(), 'user_01AAA', now() - interval '9 days', 'uk0' from generate_series(1, 4)")
        one = lambda v, n: "(select id from public.sessions where version = '%s' order by id limit 1 offset %d)" % (v, n)
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '2 days', %s, 'Krasj: siden stoppet · 3d', 'crash', 'uk1')" % one('uk1', 0))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '2 days', %s, 'Krasj: siden stoppet · kart', 'crash', 'uk1')" % one('uk1', 0))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '2 days', %s, 'Heng: spillet sto stille i 6 s · 3d', 'hang', 'uk1')" % one('uk1', 1))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '2 days', null, 'Krasj: uten samtykke', 'crash', 'uk1')")
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '2 days', %s, 'TypeError: x', 'ui/x.js:1:1', 'uk1')" % one('uk1', 2))
        sql("insert into public.errors (ts, session_id, msg, src, version) values (now() - interval '9 days', %s, '3D svart skjerm på dagtid', 'view3d gfx', 'uk0')" % one('uk0', 0))
        U1 = json.loads(sql("select public.agent_uke()", None, 'service_role'))
        d = lambda w, k: (U1.get(w) or {}).get(k, 0) - (U0.get(w) or {}).get(k, 0)
        R['ukeDelta'] = {w: {k: d(w, k) for k in ('okter', 'okter_med_feil', 'krasj', 'heng', 'alvorlig3d', 'uten_okt')} for w in ('denne', 'forrige')}
        R['ukeFeilfri'] = (U1.get('denne') or {}).get('feilfrie')
        R['ukeAnon'] = sql("select public.agent_uke()", {}, 'anon', expect_err=True); R['ukePl'] = sql("select public.agent_uke()", A, 'authenticated', expect_err=True)
        # the crashes per session on iPhone for each version (20261228120000_agent_uke_ios.sql): a version with fewer than 50 sessions, and other devices, are left out
        for v, n, pl in (('ui1', 60, 'ios'), ('ui2', 49, 'ios'), ('ui1', 30, 'android')):
            sql("insert into public.sessions (id, player_id, started_at, version, platform) select gen_random_uuid(), 'user_01AAA', now() - interval '3 days', '%s', '%s' from generate_series(1, %d)" % (v, pl, n))
        for n, src, msg in ((0, 'crash', 'Krasj: a'), (0, 'crash', 'Krasj: b'), (1, 'crash', 'Krasj: a'), (2, 'hang', 'Heng: a')):
            sql("insert into public.errors (ts, session_id, msg, src, version) values (now(), (select id from public.sessions where version = 'ui1' and platform = 'ios' order by id limit 1 offset %d), '%s', '%s', 'ui1')" % (n, msg, src))
        R['ukeIos'] = [x for x in json.loads(sql("select public.agent_uke()", None, 'service_role')).get('ios') or [] if x['versjon'].startswith('ui')]
        sql("delete from public.errors where version = 'ui1'"); sql("delete from public.sessions where version in ('ui1', 'ui2')")
        sql("delete from public.errors where version in ('uk0', 'uk1')"); sql("delete from public.sessions where version in ('uk0', 'uk1')")
        for i in range(20): sql("select public.fb_send('other', 'nr %d', null, null, '{}')" % i, B, 'authenticated')
        R['fbLimit'] = sql("select public.fb_send('other', 'nr 21', null, null, '{}')", B, 'authenticated', expect_err=True)
        # the cloud save by revision (20261005200000_save_sync.sql): a device that has not met the cloud's newest save cannot write over
        # it (the phone left open with an old game), a forced save keeps the one it replaces, and the history is the player's own
        PD = {'sub': 'user_01DDD', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", PD, 'authenticated')
        put2 = lambda data, at, base, force='false': json.loads(sql("select public.save_put2('%s', '%s', %d, %s, %s, '{\"day\":%d}')" % (data, at, 100, "'%s'" % base if base else 'null', force, len(data)), PD, 'authenticated'))
        R['sv1'] = put2('KYST2:TABLET1', '2026-10-05T10:00:00Z', None)
        r1 = R['sv1'].get('saved_at')
        R['sv2'] = put2('KYST2:TABLET2', '2026-10-05T10:03:00Z', r1); r2 = R['sv2'].get('saved_at')
        R['svPhone'] = put2('KYST2:PHONEOLD', '2026-10-05T11:00:00Z', None)              # the phone, never met the cloud
        R['svStale'] = put2('KYST2:PHONEOLD', '2026-10-05T11:03:00Z', r1)               # or met it at the first save only
        R['svCloud'] = json.loads(sql("select public.save_get()", PD, 'authenticated'))
        R['svForce'] = put2('KYST2:PHONEOLD', '2026-10-05T11:06:00Z', None, 'true')
        R['svHist'] = json.loads(sql("select public.save_hist_list()", PD, 'authenticated'))
        hid = [h['id'] for h in R['svHist'] if h['saved_at'].startswith('2026-10-05T10:03')]
        R['svBack'] = json.loads(sql("select public.save_hist_get(%d)" % (hid[0] if hid else 0), PD, 'authenticated'))
        R['svOther'] = sql("select public.save_hist_get(%d)" % (hid[0] if hid else 0), B, 'authenticated')
        R['svRead'] = sql("select count(*) from public.save_hist", PD, 'authenticated', expect_err=True)
        R['svOld'] = json.loads(sql("select public.save_put('KYST2:OLDPAGE', '2026-10-05T12:00:00Z', 5, false)", PD, 'authenticated'))   # an old page left open

        # the save by the server's own revision (20261011120000_sync.sql): a device that has not met the newest revision cannot write over
        # it, the refusal says another device made it, a forced save keeps the one it replaces, save_head is the save without the game
        PE = {'sub': 'user_01EEE', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", PE, 'authenticated')
        put3 = lambda data, base, dev, force='false', who=PE: json.loads(sql("select public.save_put3('%s', '2026-10-11T10:00:00Z', 100, %s, %s, '{\"day\":3}', '%s', '%s')" % (data, base if base is not None else 'null', force, dev, {'devA': 'iPhone', 'devB': 'Android'}.get(dev, 'PC')), who, 'authenticated'))
        R['p3a'] = put3('KYST2:A1', None, 'devA')
        R['p3b0'] = put3('KYST2:B0', None, 'devB')                       # B never met the cloud
        R['p3a2'] = put3('KYST2:A2', R['p3a'].get('rev'), 'devA')
        R['p3bStale'] = put3('KYST2:B1', R['p3a'].get('rev'), 'devB')    # B met only the first
        R['p3Head'] = json.loads(sql("select public.save_head()", PE, 'authenticated'))
        R['p3Force'] = put3('KYST2:B2', 0, 'devB', 'true')
        R['p3Get'] = json.loads(sql("select public.save_get()", PE, 'authenticated'))
        R['p3Hist'] = json.loads(sql("select public.save_hist_list()", PE, 'authenticated'))
        sql("select public.save_put2('KYST2:OLDCODE', '2026-10-11T11:00:00Z', 100, '%s', true, '{\"day\":4}')" % R['p3Get']['saved_at'], PE, 'authenticated')
        R['p3Old'] = json.loads(sql("select public.save_head()", PE, 'authenticated'))
        R['p3Anon'] = sql("select public.save_put3('x', now(), 1, null, false, '{}', 'd', 'n')", {}, 'anon', expect_err=True)
        R['p3Other'] = json.loads(sql("select public.save_head()", B, 'authenticated'))
        # one device at a time (20261013120000_active.sql): the device that starts takes the game, the other's saves are refused (taken),
        # except its last state as the hand-over while nothing has been saved since; a beat tells every device who has the game
        PF = {'sub': 'user_01FFF', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", PF, 'authenticated')
        put4 = lambda data, base, dev, hand='false', force='false': json.loads(sql("select public.save_put4('%s', '2026-10-13T10:00:00Z', 100, %s, %s, '{\"day\":5}', '%s', '%s', %s)" % (data, base if base is not None else 'null', force, dev, {'devA': 'Nettbrett', 'devB': 'iPhone'}.get(dev, 'PC'), hand), PF, 'authenticated'))
        R['acA'] = put4('KYST2:A1', None, 'devA')
        R['acClaim'] = json.loads(sql("select public.save_claim('devB', 'iPhone')", PF, 'authenticated'))
        R['acPutA'] = put4('KYST2:A2', 1, 'devA')
        R['acHand'] = put4('KYST2:A3', 1, 'devA', 'true')
        R['acBeatB'] = json.loads(sql("select public.save_beat('devB')", PF, 'authenticated'))
        R['acBeatA'] = json.loads(sql("select public.save_beat('devA')", PF, 'authenticated'))
        R['acPutB'] = put4('KYST2:B1', 2, 'devB')
        R['acHand2'] = put4('KYST2:A4', 2, 'devA', 'true')
        R['acOld'] = json.loads(sql("select public.save_put3('KYST2:A5', '2026-10-13T10:00:00Z', 100, 3, false, '{}', 'devA', 'Nettbrett')", PF, 'authenticated'))
        R['acGet'] = json.loads(sql("select public.save_get()", PF, 'authenticated'))
        R['acBeatAnon'] = sql("select public.save_beat('x')", {}, 'anon', expect_err=True)
        # the shared world V3: where the boats are (20261005220000_presence.sql)
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat')", A, 'authenticated')
        sql("select public.pos_put(851, 350.5, 180, 0, 'fishing', 'Fjordbris', 'skiff')", B, 'authenticated')
        R['nearB'] = json.loads(sql("select public.pos_near(850, 350, 20)", B, 'authenticated'))
        R['nearA'] = json.loads(sql("select public.pos_near(850, 350, 20)", A, 'authenticated'))
        R['nearFar'] = json.loads(sql("select public.pos_near(100, 100, 20)", B, 'authenticated'))
        # pos_world (20261008120000_pos_world.sql): every active player whatever the distance, the paint only on the near ones
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul')", A, 'authenticated')
        R['allNear'] = json.loads(sql("select public.pos_world(850, 350, 20)", B, 'authenticated'))
        R['allFar'] = json.loads(sql("select public.pos_world(100, 100, 20)", B, 'authenticated'))
        R['allAnon'] = sql("select public.pos_world(850, 350, 20)", {}, 'anon', expect_err=True)
        # the looks (20261010140000_look.sql): the near boats carry the skipper's and the crew's looks, the far ones do not; strange characters go;
        # the old call without them still works and clears them
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul', null, 'f.2.braid.4.none.bucket.3.oilskin.3.8.boot.9<script>', 'm.1.short.2.full.beanie.-.parka.2.0.boot.9;m.3.curl.1.none.none.-.fleece.5.8.shoe.15')", A, 'authenticated')
        R['lkNear'] = json.loads(sql("select public.pos_world(850, 350, 20)", B, 'authenticated'))
        R['lkFar'] = json.loads(sql("select public.pos_world(100, 100, 20)", B, 'authenticated'))
        R['lkNear2'] = json.loads(sql("select public.pos_near(850, 350, 20)", B, 'authenticated'))
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul')", A, 'authenticated')
        R['lkOld'] = json.loads(sql("select public.pos_world(850, 350, 20)", B, 'authenticated'))
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat')", A, 'authenticated')
        sql("update public.presence set at = now() - interval '5 minutes' where player_id = 'user_01BBB'")
        R['nearStale'] = json.loads(sql("select public.pos_near(850, 350, 20)", A, 'authenticated'))
        R['allStale'] = json.loads(sql("select public.pos_world(850, 350, 20)", A, 'authenticated'))
        R['posRead'] = sql("select count(*) from public.presence", A, 'authenticated', expect_err=True)
        R['posBad'] = sql("select public.pos_put('NaN', 1, 0, 0, '', '', '')", A, 'authenticated', expect_err=True)
        R['posAnon'] = sql("select public.pos_near(850, 350, 20)", {}, 'anon', expect_err=True)
        R['posOff'] = sql("select public.pos_off()", A, 'authenticated', expect_err=True)   # no hiding the boat (20261007130000_seen.sql)
        # the shared world V2: one quota, one market and one sea (20261006000000_world_v2.sql)
        sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":500,"kgq":500},{"sp":"hyse","kg":100,"kgq":0}]')""", A, 'authenticated')
        sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":300,"kgq":300}]')""", B, 'authenticated')
        R['wB'] = json.loads(sql("select public.world_get(0, 2025, 1010)", B, 'authenticated'))
        R['wA'] = json.loads(sql("select public.world_get(0, 2025, 1000)", A, 'authenticated'))
        sql("""select public.land_put(1001, 2025, 'senjahopen', 'open', '[{"sp":"torsk","kg":90000,"kgq":90000}]')""", A, 'authenticated')
        sql("update public.world_agg set at = now() - interval '2 minutes'")   # B4: the year's shared picture is at most a minute old
        R['wCap'] = json.loads(sql("select public.world_get(0, 2025, 1001)", B, 'authenticated'))
        R['wOtherY'] = json.loads(sql("select public.world_get(0, 2028, 1001)", B, 'authenticated'))
        sql("select public.catch_put(1000, '[[549755813890, 200], [549755813891, 50]]')", A, 'authenticated')
        R['cB'] = json.loads(sql("select public.world_get(0, 2025, 1000)", B, 'authenticated'))
        R['cB2'] = json.loads(sql("select public.world_get(%d, 2025, 1000)" % R['cB']['cur'], B, 'authenticated'))
        R['cA'] = json.loads(sql("select public.world_get(0, 2025, 1000)", A, 'authenticated'))
        # the open group's leaderboard (20261006020000_toplist.sql): game week 5 is game hours 840-1008, so A's landings above are in it
        sql("""select public.land_put(1002, 2025, 'botnhamn', 'open', '[{"sp":"torsk","kg":200,"kgq":200}]', 'Fjordbris')""", B, 'authenticated')
        sql("""select public.land_put(1003, 2025, 'botnhamn', 'lukket', '[{"sp":"torsk","kg":9999,"kgq":0}]', 'Fjordbris', 'Fjordbris <b>Fiskeri</b> AS')""", B, 'authenticated')
        sql("""select public.land_put(1005, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":100,"kgq":100}]', 'Havbris')""", A, 'authenticated')
        R['topB'] = json.loads(sql("select public.world_top(5)", B, 'authenticated')); R['topA'] = json.loads(sql("select public.world_top(5)", A, 'authenticated'))
        R['top4'] = json.loads(sql("select public.world_top(4)", B, 'authenticated'))
        R['topL'] = json.loads(sql("select public.world_top(5, 'lukket')", A, 'authenticated'))
        R['topAnon'] = sql("select public.world_top(5)", {}, 'anon', expect_err=True)
        sql("""select public.land_put(1200, 2025, 'botnhamn', 'open', '[{"sp":"torsk","kg":50,"kgq":50}]', '<i>Ond</i>')""", B, 'authenticated')
        R['topEvil'] = json.loads(sql("select public.world_top(7)", A, 'authenticated'))['rows']
        sql("select public.pos_put(860, 350, 0, 0, 'sailing', '<img src=x>Ond', 'skiff')", B, 'authenticated')
        R['posEvil'] = [q['boat'] for q in json.loads(sql("select public.pos_near(860, 350, 20)", A, 'authenticated'))]
        # the paint goes along (20261007090000_livery.sql): kept to its own characters and length, and handed on
        sql("select public.pos_put(860, 350, 0, 0, 'sailing', 'Fjordbris', 'skiff', 'h:kobolt<script>' || repeat('x', 300))", B, 'authenticated')
        R['posLiv'] = [q.get('liv') for q in json.loads(sql("select public.pos_near(860, 350, 20)", A, 'authenticated'))]
        sql("select public.pos_put(860, 350, 0, 0, 'sailing', 'Fjordbris', 'skiff')", B, 'authenticated')
        R['posLiv0'] = [q.get('liv') for q in json.loads(sql("select public.pos_near(860, 350, 20)", A, 'authenticated'))]
        # push rules (20261006030000_push_rules.sql, then 20261008000000_push_ops.sql): one message for what is due at once, a cap a day that follows
        # how much she plays (6, 12 with two sessions a day, 24 with four, 2 when the last five were not answered), no quiet night, nothing
        # stale, five minutes at the earliest, and the world's one message a week: Norway's best fisher
        sql("select public.push_sub('https://fcm.googleapis.com/fcm/send/bbb', 'BPkey2', 'authkey2', 'no')", B, 'authenticated')
        item = lambda secs, tag, exp=None, pri=None: dict({'at': ts(secs), 'tag': tag, 'title': 'Havbris', 'body': tag + ' skjedde.'}, **({'exp': ts(exp)} if exp is not None else {}), **({'pri': pri} if pri is not None else {}))
        sql("select public.push_plan('%s')" % json.dumps([item(-30, 'a1', None, 2), item(-20, 'a2', None, 0)]), A, 'authenticated')
        R['pMerge'] = json.loads(sql(DUE + "select coalesce(json_agg(c), '[]') from public.push_claim(10) c", None, 'service_role'))
        caps = []
        for i in range(8):
            sql("select public.push_plan('%s')" % json.dumps([item(-10, 'b%d' % i)]), B, 'authenticated')
            caps.append(sql(DUE + "select count(*) from public.push_claim(10) c where c.player_id = 'user_01BBB'", None, 'service_role'))
        R['pCap'] = '/'.join(caps)      # six a day for a new player, then none
        # two sessions a day for three days lift it to twelve; the sessions are the analytics' (sessions)
        sql("update public.push_queue set sent_at = sent_at - interval '25 hours' where player_id = 'user_01BBB'")
        sql("insert into public.sessions (id, player_id, started_at) select gen_random_uuid(), 'user_01BBB', now() - (i * interval '5 hours') - interval '1 hour' from generate_series(0, 6) i")
        R['pCap12'] = sql("select public.push_cap('user_01BBB')")
        sql("insert into public.sessions (id, player_id, started_at) select gen_random_uuid(), 'user_01BBB', now() - (i * interval '3 hours') - interval '30 minutes' from generate_series(0, 14) i")
        R['pCap24'] = sql("select public.push_cap('user_01BBB')")
        # the last five unanswered (no session within half an hour of each): two a day
        sql("delete from public.sessions where player_id = 'user_01BBB'")
        sql("insert into public.push_queue (player_id, send_at, tag, title, body, kind, sent_at) select 'user_01BBB', now() - (i * interval '2 hours'), 'u' || i, 't', 'b', 'plan', now() - (i * interval '2 hours') from generate_series(1, 5) i")
        R['pCap2'] = sql("select public.push_cap('user_01BBB')")
        sql("delete from public.push_queue where tag like 'u_'")
        # no quiet night: what is due at 23:30 goes
        sql("select public.push_plan('%s')" % json.dumps([item(-10, 'night')]), B, 'authenticated')
        R['pNight'] = sql("set dsb.clock = '2026-10-06 23:30:00+02'; " + DUE + "select count(*) from public.push_claim(10)", None, 'service_role')
        sql("select public.push_plan('%s')" % json.dumps([item(-30, 'old', -5)]), B, 'authenticated')
        R['pStale'] = sql(DUE + "select count(*) from public.push_claim(10)", None, 'service_role') + '/' + sql("select count(*) from public.push_queue where tag = 'old' and dropped")
        # the leaderboard's «passed you» is gone, and the week's message goes once a week to everyone who has it on: the best fisher in each group
        sql("""select public.land_put(2000, 2025, 'botnhamn', 'open', '[{"sp":"torsk","kg":300,"kgq":300}]', 'Fjordbris')""", B, 'authenticated')
        sql("""select public.land_put(2001, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":500,"kgq":500}]', 'Havbris')""", A, 'authenticated')
        R['pPass'] = sql("select count(*) from public.push_queue where tag = 'top-pass'")
        sql("select public.push_prefs(false)", B, 'authenticated')
        R['pWeekOff'] = sql("select public.push_week(true)", None, 'service_role')
        R['pWeekOffQ'] = sql("select count(*) from public.push_queue where tag = 'top-week' and player_id = 'user_01BBB'")
        sql("delete from public.push_queue where tag = 'top-week'"); sql("select public.push_prefs(true)", B, 'authenticated')
        R['pWeek'] = sql("select public.push_week(true)", None, 'service_role') + '/' + sql("select string_agg(body, ' | ' order by body) from public.push_queue where tag = 'top-week'")
        R['pWeekMe'] = sql("select body from public.push_queue where tag = 'top-week' and player_id = 'user_01BBB'")
        sql("delete from public.push_queue where tag = 'top-week'")
        # the day gate: Monday 08:00 once, not on Tuesday, not twice in a week
        R['pWeekTue'] = sql("set dsb.clock = '2026-10-06 09:00:00+02'; select public.push_week()", None, 'service_role')
        R['pWeekSun18'] = sql("set dsb.clock = '2026-10-11 18:30:00+02'; select public.push_week()", None, 'service_role')
        R['pWeekMon'] = sql("set dsb.clock = '2026-10-11 19:30:00+02'; select public.push_week()", None, 'service_role') + '/' + sql("set dsb.clock = '2026-10-11 20:30:00+02'; select public.push_week()", None, 'service_role')
        R['pWeekTitle'] = sql("select string_agg(distinct title, '|') from public.push_queue where tag = 'top-week'")
        R['pWeekPl'] = sql("select public.push_week(true)", A, 'authenticated', expect_err=True)
        R['pPaper'] = sql("select public.push_paper()", None, 'service_role')   # Kystposten sends no push (20261008000000_push_ops.sql)
        R['wBadT'] = sql("select public.land_put('NaN', 2025, 'x', 'open', '[]')", A, 'authenticated', expect_err=True)
        R['wBadC'] = sql("select public.catch_put(1, (select jsonb_agg(jsonb_build_array(i, 1)) from generate_series(1, 601) i))", A, 'authenticated', expect_err=True)
        R['wRead'] = sql("select count(*) from public.landings", A, 'authenticated', expect_err=True)
        R['wAnon'] = sql("select public.world_get(0, 2025, 1)", {}, 'anon', expect_err=True)
        R['wAdmPl'] = sql("select public.admin_world()", A, 'authenticated', expect_err=True)
        # the welcome gift (HS1, 20261110150000_reg_gift.sql): tm_hello makes one grant per account however often it is called, the game
        # takes it from shop_pending and says done, and it never comes again; it is no product to buy (the guest and the merge further down)
        RG = {'rowsA': sql("select count(*) from public.grants where player_id = 'user_01AAA' and product_id = 'reg_luksus'")}
        RG['pendA'] = [g for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if g['product'] == 'reg_luksus']
        RG['pendB'] = [g for g in json.loads(sql("select public.shop_pending()", B, 'authenticated')) if g['product'] == 'reg_luksus']
        for who, pend in ((A, RG['pendA']), (B, RG['pendB'])):
            if pend: sql("select public.shop_done(array[%d]::bigint[])" % pend[0]['id'], who, 'authenticated')
        RG['helloAfter'] = json.loads(sql("select public.tm_hello('{}')", A, 'authenticated')); sql("select public.tm_hello('{}')", B, 'authenticated')
        RG['rowsAfter'] = sql("select count(*) || '/' || count(done_at) from public.grants where player_id in ('user_01AAA', 'user_01BBB') and product_id = 'reg_luksus'")
        RG['pendAfter'] = [g for who in (A, B) for g in json.loads(sql("select public.shop_pending()", who, 'authenticated')) if g['product'] == 'reg_luksus' and not g.get('held')]
        RG['heldAfter'] = len([g for who in (A, B) for g in json.loads(sql("select public.shop_pending()", who, 'authenticated')) if g['product'] == 'reg_luksus' and g.get('held')])   # (HS2: kept on the server until it is switched on)
        RG['quote'] = sql("select public.shop_quote('reg_luksus')", A, 'authenticated', expect_err=True)
        RG['two'] = sql("insert into public.grants (player_id, product_id) values ('user_01AAA', 'reg_luksus')", expect_err=True)
        # the shop (20261006040000_shop.sql): a quote only for a signed-in player and a real product; a paid purchase books one grant
        # however often Stripe tells it; the game takes it and says done; a refund takes back what is not given yet; no player books a payment
        R['sQuote'] = json.loads(sql("select public.shop_quote('trim_24')", A, 'authenticated'))   # (the price ladder, 16.11.2026: the old trims are no longer sold)
        R['sNoProd'] = sql("select public.shop_quote('gratis')", A, 'authenticated', expect_err=True)
        R['sAnon'] = sql("select public.shop_quote('haill')", {}, 'anon', expect_err=True)
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_s1', 'user_01AAA', 'trim_turbo', 49, 'open', '{\"boat\":\"v1\"}'), ('cs_s2', 'user_01AAA', 'haill', 29, 'open', '{}')")
        R['sPaid1'] = sql("select public.shop_paid('cs_s1', 'pi_1')"); R['sPaid2'] = sql("select public.shop_paid('cs_s1', 'pi_1')")
        R['sPend'] = [g for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if not g.get('held')]; R['sPendB'] = [g for g in json.loads(sql("select public.shop_pending()", B, 'authenticated')) if not g.get('held')]   # (not the haill kept on the server, HS2 below)
        R['sPlPaid'] = sql("select public.shop_paid('cs_s2', 'pi_2')", A, 'authenticated', expect_err=True)
        R['sPlRead'] = sql("select count(*) from public.grants", A, 'authenticated', expect_err=True)
        if R['sPend']: sql("select public.shop_done(array[%d]::bigint[])" % R['sPend'][0]['id'], A, 'authenticated')
        sql("select public.shop_paid('cs_s2', 'pi_2')"); sql("select public.shop_refund('pi_2')"); sql("select public.shop_ended('cs_s9', 'expired')")
        R['sAfter'] = sql("select (select count(*) from public.grants where player_id = 'user_01AAA' and done_at is null and revoked_at is null) || '/' || (select status from public.purchases where id = 'cs_s2') || '/' || (select count(*) from public.grants where revoked_at is not null and product_id not in ('fb_haill', 'reg_luksus')) || '/' || (select count(*) from public.grants where done_at is not null and product_id not in ('fb_haill', 'reg_luksus'))")
        R['sEnd'] = [g for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if not g.get('held')]
        # shop-checkout verify (tilbakemelding #185, 20261118180000_kjop_verify.sql): Stripe is asked at most once every 5 s per purchase,
        # only about an open one of the last 24 hours among the player's five newest; another player's is 'gone', a paid one says so;
        # no player calls it. The rows are taken out again after, so the checks below see the purchases they had
        SV = lambda sid, p='user_01AAA': sql("select public.shop_verify_slot('%s', '%s')" % (sid, p), None, 'service_role')
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_v1', 'user_01AAA', 'verft_na', 19, 'open', '{}'), ('cs_vold', 'user_01AAA', 'verft_na', 19, 'open', '{}')")
        sql("update public.purchases set created_at = now() - interval '25 hours' where id = 'cs_vold'")
        V = {'ask': SV('cs_v1'), 'wait': SV('cs_v1')}
        sql("update public.purchases set verify_at = now() - interval '6 seconds' where id = 'cs_v1'")
        V.update({'again': SV('cs_v1'), 'other': SV('cs_v1', 'user_01BBB'), 'none': SV('cs_nix'), 'old': SV('cs_vold'), 'paid': SV('cs_s1')})
        V['player'] = sql("select public.shop_verify_slot('cs_v1', 'user_01AAA')", A, 'authenticated', expect_err=True)[0]
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, created_at) select 'cs_vn' || g, 'user_01AAA', 'verft_na', 19, 'open', now() + g * interval '1 second' from generate_series(1, 5) g")
        sql("update public.purchases set verify_at = null where id = 'cs_v1'"); V['many'] = SV('cs_v1'); V['newest'] = SV('cs_vn5')
        sql("delete from public.purchases where id in ('cs_v1', 'cs_vold', 'cs_vn1', 'cs_vn2', 'cs_vn3', 'cs_vn4', 'cs_vn5')")
        R['sVerify'] = V
        # haill kept on the server until it is switched on (HS2, 20261110180000_haill_use.sql): shop_pending gives the open grants and
        # the haill that is delivered and not used (held), haill_use takes the player's own haill once and nothing else, a refund takes
        # back a haill that is not used also after delivery, and the haill delivered before the migration counts as used
        H = {'sub': 'user_01HS2', 'role': 'authenticated'}; HS = {}
        sql("select public.tm_hello('{}')", H, 'authenticated')
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_h1', 'user_01HS2', 'haill', 29, 'open', '{}'), ('cs_h2', 'user_01HS2', 'luksus', 59, 'open', '{}'), ('cs_h3', 'user_01HS2', 'trim_turbo', 49, 'open', '{\"boat\":\"v1\"}'), ('cs_h4', 'user_01HS2', 'haill', 29, 'open', '{}')")
        for i in (1, 2, 3, 4): sql("select public.shop_paid('cs_h%d', 'pi_h%d')" % (i, i))
        hp = lambda who=H: json.loads(sql("select public.shop_pending()", who, 'authenticated'))
        hid = {r.split('=')[0]: int(r.split('=')[1]) for r in sql("select string_agg(coalesce(purchase_id, product_id) || '=' || id, ',') from public.grants where player_id = 'user_01HS2'").split(',')}
        HS['pend0'] = [(g['product'], g.get('held')) for g in hp()]
        sql("select public.shop_done(array[%d,%d,%d,%d]::bigint[])" % (hid['reg_luksus'], hid['cs_h1'], hid['cs_h2'], hid['cs_h3']), H, 'authenticated')
        HS['pend1'] = [(g['product'], g.get('held')) for g in hp()]; HS['data1'] = [g['data'] for g in hp() if g['id'] == hid['cs_h1']]
        HS['other'] = sql("select public.haill_use(%d)" % hid['cs_h1'], B, 'authenticated'); HS['anon'] = sql("select public.haill_use(%d)" % hid['cs_h1'], {}, 'anon', expect_err=True)
        HS['use'] = [sql("select public.haill_use(%d)" % hid['cs_h1'], H, 'authenticated') for _ in (0, 1)]
        HS['trim'] = sql("select public.haill_use(%d)" % hid['cs_h3'], H, 'authenticated'); HS['none'] = sql("select public.haill_use(999999)", H, 'authenticated')
        HS['pend2'] = [(g['product'], g.get('held')) for g in hp()]
        sql("select public.shop_refund('pi_h2')"); sql("select public.shop_refund('pi_h1')")   # (h2 delivered and not used: taken back. h1 used: stays)
        HS['refund'] = sql("select string_agg(purchase_id || ':' || (revoked_at is not null) || ':' || (used_at is not null), ',' order by purchase_id) from public.grants where purchase_id in ('cs_h1', 'cs_h2', 'cs_h3')")
        HS['gone'] = sql("select public.haill_use(%d)" % hid['cs_h2'], H, 'authenticated'); HS['pend3'] = [(g['product'], g.get('held')) for g in hp()]
        HS['early'] = sql("select public.haill_use(%d)" % hid['cs_h4'], H, 'authenticated') + '/' + sql("select (done_at is not null) || '/' || (used_at is not null) from public.grants where id = %d" % hid['cs_h4'])   # (switched on with no network, before shop_done)
        HS['pend4'] = [(g['product'], g.get('held')) for g in hp()]
        HS['who'] = sql("select string_agg(p.proname, ',' order by p.proname) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prosrc ~ 'used_at'")
        HS['share'] = sql("select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prosrc ~ '\\mgrants\\M' and p.proname ~ '^(pos_|land_|lb_|board|top|news|paper|week|season|lop_top)'")
        # the migration itself: what is delivered when it runs counts as used, what is open does not, a trim is left alone, and a second run takes nothing
        sql("drop index if exists public.grants_haill_held; alter table public.grants drop column used_at")
        sql("insert into public.grants (player_id, product_id, data, done_at) values ('user_01HS2', 'fb_haill', '{\"give\":\"haill\",\"type\":\"takk\",\"reward\":true}', now() - interval '1 day'), ('user_01HS2', 'fb_haill', '{\"give\":\"haill\",\"type\":\"takk\",\"reward\":true,\"open\":1}', null)")
        hsMig = os.path.join(ROOT, 'supabase', 'migrations', '20261110180000_haill_use.sql')
        HS['run'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', hsMig).returncode
        HS['moved'] = sql("select count(*) filter (where data ->> 'give' = 'haill' and done_at is not null and used_at = done_at) || '/' || count(*) filter (where data ->> 'give' = 'haill' and done_at is not null and used_at is distinct from done_at) || '/' || count(*) filter (where used_at is not null and (done_at is null or data ->> 'give' <> 'haill')) from public.grants")
        HS['pend5'] = [(g['product'], g.get('held'), g['data'].get('open')) for g in hp()]
        sql("select public.shop_done(array[%d]::bigint[])" % [g['id'] for g in hp()][0], H, 'authenticated')
        HS['run2'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', hsMig).returncode
        HS['pend6'] = [(g['product'], g.get('held')) for g in hp()]
        sql("delete from public.purchases where player_id = 'user_01HS2'"); sql("delete from public.players where id = 'user_01HS2'")   # (out of the way of the checks below)
        print(ok(HS['pend0'] == [('reg_luksus', None), ('haill', None), ('luksus', None), ('trim_turbo', None), ('haill', None)]),
              'HS2: the open grants come from shop_pending as before, none marked held', HS['pend0'])
        print(ok(HS['pend1'] == [('reg_luksus', True), ('haill', True), ('luksus', True), ('trim_turbo', True), ('haill', None)] and HS['data1'] == [{'give': 'haill', 'type': 'haill'}]),
              'HS2: after shop_done the haill that is not used still comes, marked held (the welcome gift, haill, luksus); so does the trim just delivered (HS3)', HS['pend1'])
        print(ok(HS['other'] == 'f' and HS['anon'][0] and HS['use'] == ['t', 'f'] and HS['trim'] == 'f' and HS['none'] == 'f' and HS['pend2'] == [('reg_luksus', True), ('luksus', True), ('trim_turbo', True), ('haill', None)]),
              "HS2: haill_use takes the player's own haill once (true, then false), never another player's, a trim or an id that is not there, and not without a sign-in; a used haill is gone from shop_pending", {k: HS[k] for k in ('other', 'anon', 'use', 'trim', 'none', 'pend2')})
        print(ok(HS['refund'] == 'cs_h1:false:true,cs_h2:true:false,cs_h3:false:false' and HS['gone'] == 'f' and HS['pend3'] == [('reg_luksus', True), ('trim_turbo', True), ('haill', None)]),
              'HS2: a refund takes back a haill that is delivered and not used, and it can no longer be switched on; a used haill and a delivered trim stay', {k: HS[k] for k in ('refund', 'gone', 'pend3')})
        print(ok(HS['early'] == 't/true/true' and HS['pend4'] == [('reg_luksus', True), ('trim_turbo', True)]), 'HS2: a haill switched on before the game said shop_done (no network) is used and delivered in one', {k: HS[k] for k in ('early', 'pend4')})
        print(ok(HS['who'] == WHO_USED and HS['share'] == '0'), 'HS2: only shop_pending, haill_use, shop_refund and HS4\'s own (haill_import, haill_on, shop_state, yard_use) read used_at, and nothing that shares with other players reads the grants', {k: HS[k] for k in ('who', 'share')})
        print(ok(HS['run'] == 0 and HS['moved'].split('/')[1:] == ['0', '0'] and int(HS['moved'].split('/')[0]) >= 4 and HS['pend5'] == [('fb_haill', None, 1)] and HS['run2'] == 0 and HS['pend6'] == [('fb_haill', True)]),
              'HS2, the migration: every haill delivered when it runs counts as used (used_at = done_at), an open one and a trim do not, and a second run takes nothing from a haill delivered after the first', {k: HS[k] for k in ('run', 'moved', 'pend5', 'run2', 'pend6')})
        # trim, Skippertak and the yard done now given again to a save without them (HS3, 20261111120000_shop_back.sql): shop_pending
        # also answers those delivered the last 7 days, held and with done_at; not older ones, not another player's, not one taken
        # back, and not a paint design. (HS2's file, run again above, put its own shop_pending back: this one is run again here, as
        # in the real order. SQL_HS3=0 leaves it out, to see the checks red against HS2's shop_pending)
        B3 = {'sub': 'user_01HS3', 'role': 'authenticated'}; BK = {}
        if os.environ.get('SQL_HS3') != '0': BK['run'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261111120000_shop_back.sql')).returncode
        sql("select public.tm_hello('{}')", B3, 'authenticated')
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_b1', 'user_01HS3', 'trim_turbo', 49, 'open', '{\"boat\":\"v1\"}'), ('cs_b2', 'user_01HS3', 'skip', 39, 'open', '{}'), ('cs_b3', 'user_01HS3', 'verft_na', 19, 'open', '{\"boat\":\"v1\"}'), ('cs_b4', 'user_01HS3', 'trim_pump', 29, 'open', '{\"boat\":\"v1\"}'), ('cs_b5', 'user_01HS3', 'des_ripe', 29, 'open', '{}'), ('cs_b6', 'user_01HS3', 'skip_max', 49, 'open', '{}')")
        for i in range(1, 7): sql("select public.shop_paid('cs_b%d', 'pi_b%d')" % (i, i))
        bp = lambda who=B3: [g for g in json.loads(sql("select public.shop_pending()", who, 'authenticated')) if g['data'].get('give') in ('trim', 'skip', 'yard', 'cos')]   # (not the welcome gift, a haill the server keeps)
        bid = {r.split('=')[0]: int(r.split('=')[1]) for r in sql("select string_agg(purchase_id || '=' || id, ',') from public.grants where player_id = 'user_01HS3' and purchase_id is not null").split(',')}
        BK['open'] = [(g['product'], g.get('held'), 'done_at' in g) for g in bp()]
        sql("select public.shop_done(array[%s]::bigint[])" % ','.join(str(bid['cs_b%d' % i]) for i in range(1, 6)), B3, 'authenticated')
        BK['done'] = [(g['product'], g.get('held')) for g in bp()]; BK['data'] = [g['data'] for g in bp() if g['id'] == bid['cs_b1']]
        def age(g):
            try: return (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(g['done_at'])).total_seconds()
            except Exception: return None
        BK['at'] = [age(g) for g in bp() if g.get('held')]
        sql("update public.grants set done_at = now() - interval '6 days 23 hours' where id = %d" % bid['cs_b1']); sql("update public.grants set done_at = now() - interval '7 days 1 hour' where id = %d" % bid['cs_b4'])
        BK['week'] = [(g['product'], g.get('held')) for g in bp()]; BK['old'] = [round(age(g) / 3600) for g in bp() if g['id'] == bid['cs_b1']]
        sql("update public.grants set done_at = now() - interval '23 hours' where id = %d" % bid['cs_b3']); BK['yard23'] = [g['product'] for g in bp() if g['id'] == bid['cs_b3']]
        sql("update public.grants set done_at = now() - interval '25 hours' where id = %d" % bid['cs_b3']); BK['yard25'] = [g['product'] for g in bp() if g['id'] == bid['cs_b3']]
        BK['other'] = [g['product'] for g in bp(B)] + [g['product'] for g in bp(A) if g['id'] in bid.values()]
        sql("update public.grants set revoked_at = now() where id = %d" % bid['cs_b2']); BK['gone'] = [(g['product'], g.get('held')) for g in bp()]
        BK['anon'] = sql("select public.shop_pending()", {}, 'anon', expect_err=True)[0]
        BK['who'] = sql("select string_agg(p.proname, ',' order by p.proname) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prosrc ~ 'used_at'")
        sql("delete from public.entitlements where player_id = 'user_01HS3'"); sql("delete from public.purchases where player_id = 'user_01HS3'"); sql("delete from public.players where id = 'user_01HS3'")   # (out of the way of the checks below)
        print(ok(BK.get('run') == 0 and BK['open'] == [('trim_turbo', None, False), ('skip', None, False), ('verft_na', None, False), ('trim_pump', None, False), ('des_ripe', None, False), ('skip_max', None, False)]),
              'HS3: the migration runs again after HS2\'s, and the open grants come as before, none held and none with done_at', {k: BK.get(k) for k in ('run', 'open')})
        print(ok(BK['done'] == [('trim_turbo', True), ('skip', True), ('verft_na', True), ('trim_pump', True), ('skip_max', None)] and BK['data'] == [{'give': 'trim', 'k': 'turbo', 'boat': 'v1'}] and len(BK['at']) == 4 and all(a is not None and 0 <= a < 120 for a in BK['at'])),
              'HS3: after shop_done the trim, the Skippertak and the yard done now still come, held and with done_at and their data (the boat); a delivered paint design does not, and an open one is as before', {k: BK[k] for k in ('done', 'data', 'at')})
        print(ok(BK['week'] == [('trim_turbo', True), ('skip', True), ('verft_na', True), ('skip_max', None)] and BK['old'] == [167]),
              'HS3: one delivered just under 7 days ago still comes, with its own done_at; one delivered over 7 days ago does not', {k: BK[k] for k in ('week', 'old')})
        print(ok(BK['yard23'] == ['verft_na'] and BK['yard25'] == []), 'HS3: the yard done now comes again only the first day after it was delivered (23 hours: yes, 25 hours: no)', {k: BK[k] for k in ('yard23', 'yard25')})
        print(ok(BK['other'] == [] and BK['anon'] and BK['gone'] == [('trim_turbo', True), ('skip_max', None)] and BK['who'] == WHO_USED),
              'HS3: never another player\'s, not without a sign-in, and not one that is taken back; shop_pending still keeps the haill that is not used', {k: BK[k] for k in ('other', 'anon', 'gone', 'who')})
        # The server is the truth for haill and everything bought (HS4, 20261111140000_haill_srv.sql): the pub drawn on the server, the
        # chapter's haill once, the save's own numbers made into grants once within a cap, the minute a haill was switched on, the
        # yard credit as a grant, and shop_state with all the game writes over its copy from. The server's game minute is set by
        # the test (game_min reads a setting), and the file is run again at the end, which puts the real one back
        H4 = {'sub': 'user_01HS4', 'role': 'authenticated'}; H4b = {'sub': 'user_01HS4b', 'role': 'authenticated'}; Q = {}
        h4Mig = os.path.join(ROOT, 'supabase', 'migrations', '20261111140000_haill_srv.sql')
        Q['run0'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', h4Mig).returncode   # (HS2's and HS3's files, run again above, put their own shop_pending back: this one last, as in the real order)
        # (and the import as 20261112210000_haill_tak.sql has it, after it in the real order; Jonas 12.11.2026, valg 36: «La alle spillere
        # som har haill beholde det.» A missing file, SQL_TAK=0, shows the checks below red against the cap of HS4's own file)
        takMig = os.path.join(ROOT, 'supabase', 'migrations', '20261112210000_haill_tak.sql')
        Q['runTak'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', takMig).returncode if os.environ.get('SQL_TAK') != '0' else 0
        for w in (H4, H4b): sql("select public.tm_hello('{}')", w, 'authenticated')
        sql("create or replace function public.game_min() returns double precision language sql stable as $$ select current_setting('test.gm')::double precision $$")
        gm = lambda m, q, who=H4, role='authenticated', **k: sql("select set_config('test.gm', '%s', false); " % m + q, who, role, **k)
        js = lambda m, q, who=H4: json.loads(gm(m, "select public.%s" % q, who))
        # (game hour 0 is 06:00: minute 0 is closed, hour 10 is 16:00 and hour 20 is 02:00 the same evening, hour 34 the next)
        Q['closed'] = js(0, 'pub_spin()'); Q['r1'] = js(600, 'pub_spin()'); Q['r2'] = js(1200, 'pub_spin()'); Q['r3'] = js(34 * 60, 'pub_spin()'); Q['r4'] = js(1200, 'pub_spin()', H4b)
        Q['anon'] = [gm(600, "select public.%s" % f, {}, 'anon', expect_err=True)[0] for f in ('pub_spin()', 'ach_haill(1)', "haill_import('{}')", 'haill_on(1, 0)', 'yard_use(1)', 'shop_state()')]
        sql("delete from public.pub_rounds where player_id = 'user_01HS4'"); sql("delete from public.grants where player_id = 'user_01HS4' and product_id like 'pub\\_%'")
        Q['wheel'] = dict((r.split(':')[0], int(r.split(':')[1])) for r in sql("select setseed(0.5); select set_config('request.jwt.claims', '%s', false); create temp table tw (k text); do $$ begin for i in 0..399 loop perform set_config('test.gm', (600 + i * 1440)::text, false); insert into tw select public.pub_spin() ->> 'k'; end loop; end $$; select string_agg(k || ':' || n, ',' order by k) from (select k, count(*) n from tw group by k) q" % json.dumps(H4)).split(','))
        Q['pubg'] = sql("select count(*) filter (where product_id = 'pub_haill') || '/' || count(*) filter (where product_id = 'pub_luksus') || '/' || count(*) filter (where done_at is null or used_at is not null) from public.grants where player_id = 'user_01HS4' and product_id like 'pub\\_%'")
        Q['pubr'] = sql("select count(*) || '/' || count(grant_id) from public.pub_rounds where player_id = 'user_01HS4'")
        sql("delete from public.pub_rounds where player_id = 'user_01HS4' and e > 3"); sql("delete from public.grants where player_id = 'user_01HS4'")
        Q['ach'] = [js(600, 'ach_haill(1)').get('ok'), js(600, 'ach_haill(1)').get('ok'), js(600, 'ach_haill(2)').get('ok'), js(600, 'ach_haill(null)').get('ok')]
        Q['achg'] = sql("select count(*) || '/' || count(done_at) || '/' || count(used_at) from public.grants where player_id = 'user_01HS4' and product_id = 'ach_haill'")
        # the import: every haill, luksus and thank-you haill the save has, up to 1 000 of a kind (valg 36, Jonas 12.11.2026); the yard
        # credit only within what the server delivered into the save before it kept them (used_at = done_at); the haill aboard as used,
        # never later than the server's minute; once
        sql("insert into public.grants (player_id, product_id, data, done_at, used_at) select 'user_01HS4', x.p, x.d::jsonb, t.t, t.t from (select now() - interval '8 days' t) t, (values ('fb_haill', '{\"give\":\"haill\",\"type\":\"takk\",\"reward\":true}'), ('haill', '{\"give\":\"haill\",\"type\":\"haill\"}'), ('verft_na', '{\"give\":\"yard\"}')) x(p, d)")
        Q['imp'] = js(5000, "haill_import('{\"haill\":50,\"luksus\":50,\"takk\":50,\"yard\":5,\"on\":{\"type\":\"luksus\",\"t0\":999999999}}')")
        Q['imp2'] = js(5000, "haill_import('{\"haill\":50,\"luksus\":50,\"takk\":50,\"yard\":5,\"on\":{\"type\":\"luksus\",\"t0\":1}}')")
        Q['impg'] = sql("select string_agg(product_id || ':' || n, ',' order by product_id) from (select product_id, count(*) n from public.grants where player_id = 'user_01HS4' and product_id like 'imp\\_%' and used_at is null group by 1) q")
        Q['impon'] = sql("select product_id || '/' || t0 || '/' || (used_at is not null) from public.grants where player_id = 'user_01HS4' and product_id like 'imp\\_%' and used_at is not null")
        Q['impbad'] = js(5000, "haill_import('{\"haill\":\"mange\",\"luksus\":-4,\"takk\":1.9,\"yard\":null,\"on\":{\"type\":\"takk\"}}')", H4b)
        Q['impb'] = sql("select count(*) from public.grants where player_id = 'user_01HS4b' and product_id like 'imp\\_%'")
        Q['impbig'] = js(5000, "haill_import('{\"haill\":5000,\"luksus\":2}')", {'sub': 'user_01HS4f', 'role': 'authenticated'})
        # haill_on: the player's own unused haill once, with the minute it was switched on; a minute after the server's own is the server's
        hq = lambda t: [int(x) for x in sql("select string_agg(id::text, ',' order by id) from public.grants where player_id = 'user_01HS4' and data ->> 'type' = '%s' and used_at is null" % t).split(',')]
        hh = hq('haill'); tk = hq('takk')
        Q['on1'] = js(5000, 'haill_on(%d, 4900)' % hh[0]); Q['on1b'] = js(5000, 'haill_on(%d, 4950)' % hh[0]); Q['on2'] = js(5000, 'haill_on(%d, 99999)' % hh[1]); Q['on3'] = js(5000, 'haill_on(%d, null)' % hh[2])
        Q['ont'] = sql("select string_agg(t0::text, ',' order by id) from public.grants where id in (%d, %d, %d)" % tuple(hh[:3]))
        Q['onother'] = js(5000, 'haill_on(%d, 4900)' % tk[0], H4b); sql("update public.grants set revoked_at = now() where id = %d" % tk[0]); Q['ongone'] = js(5000, 'haill_on(%d, 4900)' % tk[0]); Q['onnone'] = js(5000, 'haill_on(999999, 4900)')
        # shop_state: the open grants of the kinds the server is the truth for are delivered by the call (new the first time), a paint
        # design stays open; the trim and Skippertak of the last 7 days, the yard grants not used, the haill not used; the haill on last
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_q1', 'user_01HS4', 'trim_turbo', 49, 'open', '{\"boat\":\"v1\"}'), ('cs_q2', 'user_01HS4', 'skip', 39, 'open', '{}'), ('cs_q3', 'user_01HS4', 'verft_na', 19, 'open', '{\"boat\":\"v1\"}'), ('cs_q4', 'user_01HS4', 'des_ripe', 29, 'open', '{}'), ('cs_q5', 'user_01HS4', 'trim_pump', 19, 'open', '{\"boat\":\"v1\"}')")
        for i in range(1, 6): sql("select public.shop_paid('cs_q%d', 'pi_q%d')" % (i, i))
        sql("insert into public.grants (player_id, product_id, data, done_at) values ('user_01HS4', 'des_lakk', '{\"give\":\"cos\",\"k\":\"lakk\",\"comp\":true}', now())")   # (a design given by the admin as a correction: a grant and no entitlement)
        qid = {r.split('=')[0]: int(r.split('=')[1]) for r in sql("select string_agg(purchase_id || '=' || id, ',') from public.grants where player_id = 'user_01HS4' and purchase_id is not null").split(',')}
        st = lambda who=H4: js(5000, 'shop_state()', who); row = lambda S_: sorted((g['product'], bool(g.get('held')), bool(g.get('new')), 'done_at' in g) for g in S_['list'] if g['id'] in qid.values())
        S1 = st(); S2 = st(); Q['st1'] = row(S1); Q['st2'] = row(S2); Q['stmeta'] = [S1.get('v'), S1.get('t'), S1.get('imp'), S1.get('pub'), S1.get('on'), S1.get('owned')]
        Q['sthaill'] = sorted(g['product'] for g in S2['list'] if g['data'].get('give') == 'haill')
        Q['yard'] = [gm(5000, "select public.yard_use(%d)" % qid['cs_q3']) for _ in (0, 1)] + [gm(5000, "select public.yard_use(%d)" % qid['cs_q1']), gm(5000, "select public.yard_use(%d)" % qid['cs_q3'], H4b)]
        sql("update public.grants set done_at = now() - interval '8 days' where id = %d" % qid['cs_q5']); Q['st8'] = row(st())
        sql("update public.grants set done_at = now() - interval '91 days' where id = %d" % qid['cs_q5'])
        Q['st3'] = row(st()); Q['stb'] = [[g for g in st(H4b)['list'] if g['id'] in qid.values()], st(H4b)['on'], st(H4b)['imp']]
        Q['pend'] = sorted((g['product'], bool(g.get('held'))) for g in json.loads(sql("select public.shop_pending()", H4, 'authenticated')) if g['id'] in qid.values())   # (a page from before HS4)
        # a guest's grants moved to an account (guest_merge's update of player_id): never past «once per account». Guest c has the
        # chapter's haill, imported haill and pub haill from two evenings (7 and 8); the account b has had its own chapter haill and
        # import and a round on evening 7: only the pub haill of evening 8 stays. A new account d gets all of c2's, once
        for w in ('user_01HS4c', 'user_01HS4c2', 'user_01HS4d'): sql("insert into public.players (id) values ('%s')" % w)
        js(600, 'ach_haill(1)', H4b); sql("insert into public.pub_rounds (player_id, e, k) values ('user_01HS4b', 7, 'tom')")
        for w in ('user_01HS4c', 'user_01HS4c2'):
            sql("insert into public.haill_once (player_id, what) values ('%s', 'ach1'), ('%s', 'import')" % (w, w))
            sql("insert into public.grants (player_id, product_id, data, done_at) select '%s', pr.id, pr.data, now() from public.products pr where pr.id in ('ach_haill', 'imp_haill', 'imp_luksus', 'pub_haill', 'pub_luksus', 'fb_haill')" % w)
            sql("insert into public.pub_rounds (player_id, e, k, grant_id) select '%s', case g.product_id when 'pub_haill' then 7 else 8 end, g.data ->> 'type', g.id from public.grants g where g.player_id = '%s' and g.product_id like 'pub\\_%%'" % (w, w))
        # (only the grants that were moved are read: the account's own pub round earlier in the test is drawn with random() and may be
        # a luxury haill of its own, which made the line red now and then, steg 44 12.11.2026)
        mv = lambda a, b: (ids := sql("select coalesce(string_agg(id::text, ','), '0') from public.grants where player_id = '%s'" % a), sql("update public.grants set player_id = '%s' where player_id = '%s'" % (b, a)), sql("select string_agg(product_id || ':' || (revoked_at is null), ',' order by product_id) from public.grants where player_id = '%s' and id in (%s) and product_id in ('ach_haill', 'imp_haill', 'imp_luksus', 'pub_haill', 'pub_luksus', 'fb_haill')" % (b, ids)))[2]
        Q['mvb'] = mv('user_01HS4c', 'user_01HS4b'); Q['mvd'] = mv('user_01HS4c2', 'user_01HS4d')
        Q['mvonce'] = sql("select string_agg(what, ',' order by what) from public.haill_once where player_id = 'user_01HS4d'") + '/' + sql("select string_agg(e::text, ',' order by e) from public.pub_rounds where player_id = 'user_01HS4d'") + '/' + sql("select string_agg(e::text, ',' order by e) from public.pub_rounds where player_id = 'user_01HS4b' and e in (7, 8)")
        Q['mvd2'] = js(5000, 'ach_haill(1)', {'sub': 'user_01HS4d', 'role': 'authenticated'}).get('ok'), js(5000, "haill_import('{\"haill\":2}')", {'sub': 'user_01HS4d', 'role': 'authenticated'}).get('ok')
        for w in ('user_01HS4c', 'user_01HS4c2', 'user_01HS4d'): sql("delete from public.players where id = '%s'" % w)
        Q['share'] = sql("select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prosrc ~ '\\m(grants|pub_rounds|haill_once)\\M' and p.proname ~ '^(pos_|land_|lb_|board|top|news|paper|week|season|lop_top|world_|bygde_)'")
        # the file itself: the yard grants delivered when it first runs count as used, and a second run takes nothing
        sql("alter table public.grants drop column t0")
        sql("insert into public.grants (player_id, product_id, data, done_at) values ('user_01HS4', 'verft_na', '{\"give\":\"yard\",\"mig\":1}', now() - interval '1 hour')")
        Q['run'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', h4Mig).returncode
        Q['mig1'] = sql("select count(*) filter (where used_at = done_at) || '/' || count(*) from public.grants where data ->> 'mig' = '1'")
        sql("insert into public.grants (player_id, product_id, data, done_at) values ('user_01HS4', 'verft_na', '{\"give\":\"yard\",\"mig\":2}', now())")
        Q['run2'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', h4Mig).returncode
        Q['mig2'] = sql("select count(*) filter (where used_at is null) || '/' || count(*) from public.grants where data ->> 'mig' = '2'")
        Q['real'] = float(sql("select public.game_min()")) - (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime(2026, 10, 5, 15, tzinfo=datetime.timezone.utc)).total_seconds() / 10
        for w in ('user_01HS4', 'user_01HS4b'): sql("delete from public.entitlements where player_id = '%s'" % w); sql("delete from public.purchases where player_id = '%s'" % w); sql("delete from public.players where id = '%s'" % w)
        W = Q['wheel']
        print(ok(Q['run0'] == 0 and Q['closed'] == {'ok': False, 'why': 'closed', 'e': -1} and Q['r1'].get('ok') is True and Q['r1'].get('e') == 0 and Q['r1'].get('k') in ('tom', 'rykte', 'haill', 'luksus') and Q['r2'] == {'ok': False, 'why': 'had', 'e': 0, 'k': Q['r1']['k']} and Q['r3'].get('ok') is True and Q['r3'].get('e') == 1 and Q['r4'].get('ok') is True and all(Q['anon'])),
              'HS4: pub_spin gives one round per evening by the server\'s clock (16:00 yes, 02:00 the same evening no and the same answer, the next evening yes, another player yes), none while the pub is closed (06:00), and nothing here without a sign-in', {k: Q[k] for k in ('closed', 'r1', 'r2', 'r3', 'r4', 'anon')})
        print(ok(sum(W.values()) == 400 and 205 <= W.get('tom', 0) <= 275 and 70 <= W.get('rykte', 0) <= 130 and 28 <= W.get('haill', 0) <= 70 and 2 <= W.get('luksus', 0) <= 26 and Q['pubg'] == '%d/%d/0' % (W.get('haill', 0), W.get('luksus', 0)) and Q['pubr'] == '400/%d' % (W.get('haill', 0) + W.get('luksus', 0))),
              'HS4: 400 evenings at the pub give the wheel\'s shares (empty 60 %, rumour 25 %, haill 12 %, luksus 3 %), and every haill won is a grant, delivered and not used', {k: Q[k] for k in ('wheel', 'pubg', 'pubr')})
        print(ok(Q['ach'] == [True, False, False, False] and Q['achg'] == '1/1/0'), 'HS4: ach_haill gives the haill of chapter 2 once per account (true, then false), and nothing for another chapter', {k: Q[k] for k in ('ach', 'achg')})
        print(ok(Q['runTak'] == 0 and Q['imp'] == {'ok': True, 'haill': 50, 'luksus': 50, 'takk': 50, 'yard': 1, 'on': 'luksus'} and Q['imp2'] == {'ok': False} and Q['impg'] == 'imp_haill:50,imp_luksus:50,imp_takk:50,imp_yard:1' and Q['impon'] == 'imp_luksus/5000/true'
                 and Q['impbig'] == {'ok': True, 'haill': 1000, 'luksus': 2, 'takk': 0, 'yard': 0}),
              'HS4 (valg 36): haill_import keeps every haill, luksus and thank-you haill the save has (50 of each, and the luksus aboard as used, never later than the server\'s minute), up to 1 000 of a kind; the yard credit only within what the server delivered (one); only once', {k: Q[k] for k in ('runTak', 'imp', 'imp2', 'impg', 'impon', 'impbig')})
        print(ok(Q['impbad'] == {'ok': True, 'haill': 0, 'luksus': 0, 'takk': 1, 'yard': 0, 'on': 'takk'} and Q['impb'] == '2'), 'HS4 (valg 36): haill_import with words and a negative number gives nothing of those; a fraction is cut to the whole (1.9: 1) and the thank-you haill aboard is kept, as every haill the save has', {k: Q[k] for k in ('impbad', 'impb')})
        print(ok(Q['on1'] == {'ok': True} and Q['on1b'] == {'ok': False, 'why': 'used'} and Q['on2'] == {'ok': True} and Q['on3'] == {'ok': True} and Q['ont'] == '4900,5000,5000' and Q['onother'] == {'ok': False, 'why': 'gone'} and Q['ongone'] == {'ok': False, 'why': 'gone'} and Q['onnone'] == {'ok': False, 'why': 'gone'}),
              'HS4: haill_on takes the player\'s own haill once and keeps the minute it was switched on (4900), never one after the server\'s own (99999 and none: 5000); used before says so, and another player\'s, one taken back and one not there are gone', {k: Q[k] for k in ('on1', 'on1b', 'on2', 'on3', 'ont', 'onother', 'ongone', 'onnone')})
        print(ok(Q['st1'] == [('des_ripe', False, False, False), ('skip', True, True, True), ('trim_pump', True, True, True), ('trim_turbo', True, True, True), ('verft_na', True, True, True)] and Q['st2'] == [('des_ripe', False, False, False), ('skip', True, False, True), ('trim_pump', True, False, True), ('trim_turbo', True, False, True), ('verft_na', True, False, True)]),
              'HS4: shop_state delivers the open trim, Skippertak and yard grants itself (new the first time, not the second), and a paint design stays open for shop_done', {k: Q[k] for k in ('st1', 'st2')})
        print(ok(Q['stmeta'][0] == 4 and Q['stmeta'][1] == 5000 and Q['stmeta'][2] is True and Q['stmeta'][3] == {'e': 3, 'k': Q['stmeta'][3]['k']} and Q['stmeta'][4] == {'id': Q['stmeta'][4]['id'], 'type': 'luksus', 't0': 5000} and Q['stmeta'][5] == ['des_lakk', 'des_ripe'] and {k: Q['sthaill'].count(k) for k in set(Q['sthaill'])} == {'imp_haill': 48, 'imp_luksus': 50, 'imp_takk': 49}),
              'HS4: shop_state answers the server\'s minute, that the import is done, the last round at the pub, the haill switched on last with its minute, the paint designs the account owns (one bought, one given by a grant alone), and the haill that is not used (never one used or taken back)', {'stmeta': Q['stmeta'], 'sthaill': {k: Q['sthaill'].count(k) for k in set(Q['sthaill'])}})
        print(ok(Q['yard'] == ['t', 'f', 'f', 'f'] and ('trim_pump', True, False, True) in Q['st8'] and Q['st3'] == [('des_ripe', False, False, False), ('skip', True, False, True), ('trim_turbo', True, False, True)] and Q['stb'][0] == [] and (Q['stb'][1] or {}).get('type') == 'takk' and Q['stb'][2] is True),
              'HS4: yard_use takes the player\'s own yard grant once (never a trim, never another player\'s), a used one and a trim delivered over 90 days ago are gone from shop_state (one delivered 8 days ago is still there: a long row keeps its end), and another player gets nothing of it', {k: Q[k] for k in ('yard', 'st3', 'stb')})
        print(ok(Q['mvb'].replace('ach_haill:true,ach_haill:false', 'ach_haill:false,ach_haill:true') in ('ach_haill:false,ach_haill:true,fb_haill:true,imp_haill:false,imp_luksus:false,pub_haill:false,pub_luksus:true', 'ach_haill:false,fb_haill:true,imp_haill:false,imp_luksus:false,pub_haill:false,pub_luksus:true')
                 and Q['mvd'] == 'ach_haill:true,fb_haill:true,imp_haill:true,imp_luksus:true,pub_haill:true,pub_luksus:true' and Q['mvonce'] == 'ach1,import/7,8/7,8' and Q['mvd2'] == (False, False)),
              'HS4: a guest\'s grants moved to an account that has had its own are taken back (the chapter\'s haill, the imported ones, a pub haill from an evening the account had a round), the rest stay (a thank-you, a pub haill from another evening); a new account keeps them all, and has then had its once', {k: Q[k] for k in ('mvb', 'mvd', 'mvonce', 'mvd2')})
        print(ok(Q['pend'] == [('des_ripe', False), ('skip', True), ('trim_turbo', True)] and Q['share'] == '0'), 'HS4: shop_pending answers a page from before HS4 as after HS3, and nothing that shares with other players reads the grants, the pub rounds or the imports', {k: Q[k] for k in ('pend', 'share')})
        print(ok(Q['run'] == 0 and Q['mig1'] == '1/1' and Q['run2'] == 0 and Q['mig2'] == '1/1' and abs(Q['real']) < 5),
              'HS4, the migration: a yard grant delivered when it first runs counts as used, a second run takes nothing from one delivered after, and game_min is the world\'s minute (seconds since 05.10.2026 15:00 UTC / 10)', {k: Q[k] for k in ('run', 'mig1', 'run2', 'mig2', 'real')})
        # a paint design (20261007100000_designs.sql): the account owns it after paying (tm_hello's owned), and a refund takes it away
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_d1', 'user_01AAA', 'des_ripe', 29, 'open', '{}')")
        sql("select public.shop_paid('cs_d1', 'pi_d1')"); R['dOwn'] = json.loads(sql("select public.tm_hello('{}')", A, 'authenticated')).get('owned')
        R['dGive'] = [g['data'].get('give') for g in json.loads(sql("select public.shop_pending()", A, 'authenticated')) if g['product'] == 'des_ripe']
        # Ø6 funn 5 (20261105140000_liv_owned.sql): the others see a paid design on the boat only when the account owns it; the colours,
        # the registration mark and the pennants are free
        livA = lambda: (sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul;r:raud;t:blaa;k:m1234;f:SE.rekt;f:LOGO.vimpel;n:a.gull;l:abc;m:T.1.LK;p:2;x:-9')", A, 'authenticated'), sql("select liv from public.presence where player_id = 'user_01AAA'"))[1]
        R['livOwn'] = livA()
        # TP2 (20261113160000_liv_navn.sql): the name's lettering ('n:') only with des_navn, the home port ('k:') always; 320 characters
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_n1', 'user_01AAA', 'des_navn', 29, 'open', '{}')")
        R['nPrice'] = sql("select price_nok || '|' || kind from public.products where id = 'des_navn'")
        sql("select public.shop_paid('cs_n1', 'pi_n1')"); R['livNavn'] = livA()
        R['nOwn'] = json.loads(sql("select public.tm_hello('{}')", A, 'authenticated')).get('owned')
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul;' || repeat('k:m1;', 60) || 'n:a.gull')", A, 'authenticated')
        R['livLong'] = sql("select liv from public.presence where player_id = 'user_01AAA'")
        sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul;' || repeat('k:m1;', 62) || 'n:a.gull')", A, 'authenticated')
        R['livCut'] = sql("select liv from public.presence where player_id = 'user_01AAA'")
        R['livPaid'] = sql("select count(*) from public.liv_paid", A, 'authenticated', expect_err=True)
        sql("select public.shop_refund('pi_n1')"); R['livNavnGone'] = livA()
        sql("select public.shop_refund('pi_d1')"); R['dGone'] = json.loads(sql("select public.tm_hello('{}')", A, 'authenticated')).get('owned')
        R['livGone'] = livA(); sql("select public.pos_put(850, 350, 90, 7, 'sailing', 'Havbris', 'trebat', 'h:gul')", A, 'authenticated')
        # one's own registration number: one player's per mark
        R['rgA'] = sql("select public.reg_claim('T-777-LK')", A, 'authenticated'); R['rgB'] = sql("select public.reg_claim('T-777-LK')", B, 'authenticated')
        R['rgA2'] = sql("select public.reg_claim('T-777-LK')", A, 'authenticated'); R['rgBad'] = sql("select public.reg_claim('<b>')", A, 'authenticated', expect_err=True)
        R['rgRead'] = sql("select count(*) from public.reg_claims", A, 'authenticated', expect_err=True)
        # the company logo (20261007110000_logos.sql): only an account that owns it puts up a picture; the others get it by the id the world
        # gives; the admin takes it away with a reason, then nobody gets it, the player is told why and may put up another at no cost
        import hashlib; hidA = hashlib.md5(b'dsbuser_01AAA').hexdigest()[:10]; LIMG = 'data:image/png;base64,iVBORw0KGgo='
        # sponsors (M6): nobody but the admin with aal2 adds one or reads the tables; sp_now gives only what is active, to anyone
        R['spPl'] = sql("select public.sp_admin_put(null, 'Testmerke', 'vare', null, 'https://example.no', 'Avtale 1')", A, 'authenticated', expect_err=True)
        R['spAd1'] = sql("select public.sp_admin_put(null, 'Testmerke', 'vare', null, 'https://example.no', 'Avtale 1')", AD1, 'authenticated', expect_err=True)
        R['spNoAgr'] = sql("select public.sp_admin_put(null, 'Testmerke', 'vare', null, null, '')", AD2, 'authenticated', expect_err=True)
        R['spBadUrl'] = sql("select public.sp_admin_put(null, 'Testmerke', 'vare', null, 'javascript:alert(1)', 'Avtale 1')", AD2, 'authenticated', expect_err=True)
        spid = sql("select public.sp_admin_put(null, 'Testmerke', 'vare', null, 'https://example.no', 'Avtale 1')", AD2, 'authenticated')
        plid = sql("select public.sp_admin_place(%s, 'item', 'garnhaler', '{\"model\": \"GH-200\"}')" % spid, AD2, 'authenticated')
        R['spNow'] = json.loads(sql("select public.sp_now()", {'role': 'anon'}, 'anon'))
        sql("select public.sp_admin_on('p', %s, false)" % plid, AD2, 'authenticated'); R['spOff'] = json.loads(sql("select public.sp_now()", A, 'authenticated'))
        sql("select public.sp_admin_on('p', %s, true)" % plid, AD2, 'authenticated'); sql("select public.sp_admin_on('s', %s, false)" % spid, AD2, 'authenticated'); R['spOffS'] = json.loads(sql("select public.sp_now()", A, 'authenticated'))
        # steg 44 (20261112020000_sp_paint.sql): a paint design's colours, active or not, to anyone; no sponsor, no logo; never another kind
        pdid = sql("select public.sp_admin_place(%s, 'look', 'paint', '{\"name\": \"Drakt\", \"hull\": \"petrol\", \"ripe\": \"gul\", \"sym\": \"stjerne\", \"site\": \"x\"}')" % spid, AD2, 'authenticated')
        R['spPaint'] = json.loads(sql("select public.sp_paint(array[%s, %s, 999999]::bigint[])" % (pdid, plid), {'role': 'anon'}, 'anon'))
        R['spPaintPid'] = pdid
        R['spList'] = json.loads(sql("select public.sp_admin_list()", AD2, 'authenticated')); R['spListPl'] = sql("select public.sp_admin_list()", A, 'authenticated', expect_err=True)
        sql("insert into public.events (player_id, kind, data) values ('user_01AAA', 'sp_view', '{\"pl\": %s, \"imp\": 3, \"sec\": 40}'), ('user_01BBB', 'sp_view', '{\"pl\": %s, \"imp\": 1, \"sec\": 9000}'), ('user_01AAA', 'sp_click', '{\"pl\": %s}')" % (plid, plid, plid))
        R['spRep'] = json.loads(sql("select public.admin_sp_report(30)", AD2, 'authenticated')); R['spRepPl'] = sql("select public.admin_sp_report(30)", A, 'authenticated', expect_err=True)
        sql("delete from public.events where kind in ('sp_view', 'sp_click')")
        # after IAB 2.0 (steg 66, 20261108231000_sp_view_iab.sql): per session and placement one rendered impression in one of three buckets.
        # S1 (AAA) seen, twice sent; S2 (BBB) measured, too briefly; S3 (BBB) on WebGL 1; S4 (AAA) seen, longer
        sql("""insert into public.sessions (id, player_id) values ('55555555-5555-4555-8555-555555555551', 'user_01AAA'), ('55555555-5555-4555-8555-555555555552', 'user_01BBB'),
            ('55555555-5555-4555-8555-555555555553', 'user_01BBB'), ('55555555-5555-4555-8555-555555555554', 'user_01AAA') on conflict do nothing""")
        sql("""insert into public.events (session_id, player_id, kind, data) values
            ('55555555-5555-4555-8555-555555555551', 'user_01AAA', 'sp_view', '{"pl": %(p)s, "imp": 1, "re": 2, "sec": 3.5, "m": 1, "u": 0}'),
            ('55555555-5555-4555-8555-555555555551', 'user_01AAA', 'sp_view', '{"pl": %(p)s, "imp": 0, "re": 1, "sec": 1.5, "m": 0, "u": 0}'),
            ('55555555-5555-4555-8555-555555555552', 'user_01BBB', 'sp_view', '{"pl": %(p)s, "imp": 0, "re": 0, "sec": 0.8, "m": 1, "u": 0}'),
            ('55555555-5555-4555-8555-555555555553', 'user_01BBB', 'sp_view', '{"pl": %(p)s, "imp": 0, "re": 0, "sec": 0, "m": 0, "u": 1}'),
            ('55555555-5555-4555-8555-555555555554', 'user_01AAA', 'sp_view', '{"pl": %(p)s, "imp": 1, "re": 0, "sec": 9, "m": 1, "u": 0}')""" % {'p': plid})
        R['spIab'] = json.loads(sql("select public.admin_sp_report(30)", AD2, 'authenticated'))
        sql("delete from public.events where kind in ('sp_view', 'sp_click')"); sql("delete from public.sessions where id::text like '55555555-%'")   # (the deletion check further down counts every event)
        R['spRead'] = sql("select count(*) from public.sponsors", A, 'authenticated', expect_err=True); R['spReadAnon'] = sql("select count(*) from public.sponsor_placements", {'role': 'anon'}, 'anon', expect_err=True)   # (Ø6 funn 12: no rights on the table at all, not only no rows)
        R['lgNo'] = sql("select public.logo_put('%s')" % LIMG, A, 'authenticated', expect_err=True)
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_l1', 'user_01AAA', 'des_logo', 49, 'open', '{}')"); sql("select public.shop_paid('cs_l1', 'pi_l1')")
        R['lgV'] = [sql("select public.logo_put('%s')" % LIMG, A, 'authenticated'), sql("select public.logo_put('%s')" % LIMG, A, 'authenticated')]
        R['lgBad'] = sql("select public.logo_put('<svg onload=x>')", A, 'authenticated', expect_err=True)
        R['lgGet'] = json.loads(sql("select public.logo_get('%s')" % hidA, B, 'authenticated') or 'null')
        R['lgRead'] = sql("select count(*) from public.logos", B, 'authenticated', expect_err=True)
        R['lgAdmPl'] = sql("select public.admin_logos(10)", A, 'authenticated', expect_err=True)
        R['lgAdm'] = json.loads(sql("select public.admin_logos(10)", AD2, 'authenticated'))
        R['lgRmPl'] = sql("select public.admin_logo_remove('%s', 'x')" % hidA, B, 'authenticated', expect_err=True)
        R['lgRm'] = sql("select public.admin_logo_remove('%s', 'Støtende innhold')" % hidA, AD2, 'authenticated')
        R['lgGone'] = sql("select coalesce(public.logo_get('%s')::text, 'null')" % hidA, B, 'authenticated')
        R['lgMine'] = json.loads(sql("select public.logo_mine()", A, 'authenticated'))
        R['lgAgain'] = sql("select public.logo_put('%s')" % LIMG, A, 'authenticated'); R['lgMine2'] = json.loads(sql("select public.logo_mine()", A, 'authenticated'))
        sql("select public.delete_me()", A, 'authenticated')
        # delete_me2 (20261011160000_delete_me2.sql): the same, and the answer names the account for the Edge Function account-delete
        D2U = {'sub': 'user_01DDD', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", D2U, 'authenticated')
        R['del2'] = sql("select public.delete_me2()", D2U, 'authenticated') + '/' + sql("select count(*) from public.players where id = 'user_01DDD'")
        R['del2Anon'] = sql("select public.delete_me2()", None, 'anon', expect_err=True)
        R['wGone'] = sql("select (select count(*) from public.landings where player_id = 'user_01AAA') || '/' || (select count(*) from public.catches where player_id = 'user_01AAA') || '/' || (select count(*) from public.landings)")
        R['fbGone'] = sql("select count(*) from public.feedback where player_id = 'user_01AAA'")
        R['pushGone'] = sql("select count(*) || '/' || (select count(*) from public.push_queue where player_id = 'user_01AAA') from public.push_subs where player_id = 'user_01AAA'")
        R['deleted'] = sql("select (select count(*) from public.players where id = 'user_01AAA') || '/' || (select count(*) from public.events) || '/' || (select count(*) from public.saves where player_id = 'user_01AAA') || '/' || (select string_agg(distinct coalesce(player_id, 'anon'), ',') from public.purchases)")
        # a yes taken back: the sessions, events, device, state and year of birth go, the account and the save stay
        C = {'sub': 'user_01CCC', 'role': 'authenticated'}; sid = '22222222-2222-4222-8222-222222222222'
        sql("select public.tm_hello('{}')", C, 'authenticated'); sql("select public.tm_consent(true, 1985)", C, 'authenticated')
        sql("select public.tm_hello('{\"browser\":\"firefox\",\"tz\":\"Europe/Oslo\"}')", C, 'authenticated'); batch(C)
        sql("select public.save_put('KYST2:CCC', '2026-10-04T10:00:00Z', 5, false)", C, 'authenticated')
        sql("select public.tm_error('TypeError: z', 'core.js:3', '', '{\"sid\":\"%s\"}')" % sid, C, 'authenticated')
        R['withdrawYes'] = sql("select (select count(*) from public.events where player_id = 'user_01CCC') || '/' || (select browser || '/' || birth_year from public.players where id = 'user_01CCC') || '/' || (select count(*) from public.errors where player_id = 'user_01CCC')")
        sql("select public.tm_consent(false, null)", C, 'authenticated')
        R['withdrawNo'] = sql("select (select count(*) from public.events where player_id = 'user_01CCC') || '/' || (select count(*) from public.sessions where player_id = 'user_01CCC') || '/' || (select coalesce(browser, '-') || '/' || coalesce(tz, '-') || '/' || coalesce(boat, '-') || '/' || coalesce(birth_year::text, '-') || '/' || consent from public.players where id = 'user_01CCC') || '/' || (select count(*) from public.errors where player_id = 'user_01CCC') || '/' || (select count(*) from public.saves where player_id = 'user_01CCC')")
        print('sql:', json.dumps({k: v for k, v in R.items() if k not in ('readAnon', 'writePl', 'dashPlayer', 'dashAal1', 'anonDash', 'anonTrunc', 'plTrunc', 'anonSave', 'anonSeq', 'admSelf')}, ensure_ascii=False, default=str))
        print(ok(R['hello']['consent'] is None and R['hello']['owned'] == []), 'hello makes the player and says consent is not asked yet')
        print(ok(R['hello']['admin'] is False and R['admA'] is True and R['admB'] is False and R['admSelf'][0]), "hello says admin only for the account flagged by hand, and a player cannot flag himself", [R['admA'], R['admB'], R['admSelf'][1][:50]])
        print(ok(R['before'] == '0' and R['after'] == '4/240/rage'), 'no consent, nothing stored; with consent the session, its active time, the events and a rage quit are', R['after'])
        print(ok(R['devBefore'] == '-' and R['devAfter'] == 'chrome'), 'the device is stored only with consent (the privacy page)', [R['devBefore'], R['devAfter']])
        print(ok(R['child'] == 'false/-'), 'under 13 a yes does not count as consent (personopplysningsloven § 5), and the year of birth is not kept', R['child'])
        print(ok(R['withdrawYes'] == '2/firefox/1985/1' and R['withdrawNo'] == '0/0/-/-/-/-/false/0/1'), 'taking the yes back deletes the sessions, events, device, state and year of birth and unnames the errors; the save stays', [R['withdrawYes'], R['withdrawNo']])
        print(ok(R['errors'] == '2/0'), 'errors come in also without consent and from the anonymous, and then without a name', R['errors'])
        print(ok(R['save1']['ok'] and not R['save2']['ok'] and R['save3']['ok'] and R['getA']['data'] == 'KYST2:OLD' and R['getB'] is None), 'the cloud save: the newest wins, an older one is refused unless forced, and each sees only his own')
        print(ok(R['readEv'] == '0' and R['readPl'] == '0' and all(R[k][0] for k in ('readAnon', 'writePl', 'dashPlayer', 'dashAal1', 'anonDash'))), 'the lock: a player sees no rows and cannot write a table or open the dashboard, the admin without the second factor is refused, the anonymous too',
              [R[k][1][:50] for k in ('writePl', 'dashPlayer', 'dashAal1')])
        print(ok(R['p3a'].get('ok') and R['p3a']['rev'] == 1 and not R['p3b0'].get('ok') and R['p3b0'].get('moved') is True and R['p3b0']['cloud']['device_name'] == 'iPhone'
                 and R['p3a2'].get('ok') and R['p3a2']['rev'] == 2 and not R['p3bStale'].get('ok') and R['p3bStale']['cloud']['rev'] == 2 and R['p3bStale'].get('moved') is True
                 and R['p3Head']['rev'] == 2 and 'data' not in R['p3Head'] and R['p3Head']['device'] == 'devA'
                 and R['p3Force'].get('ok') and R['p3Force']['rev'] == 3 and R['p3Get']['data'] == 'KYST2:B2' and R['p3Get']['device_name'] == 'Android' and R['p3Get'].get('updated_at')
                 and any(h['summary'].get('day') == 3 for h in R['p3Hist']) and R['p3Old']['rev'] == 4 and R['p3Old']['device'] is None
                 and R['p3Anon'][0] and R['p3Other'] is None), 'the server counts the saves: a device that has not met the newest revision is refused (and told another device made it), a forced one keeps the replaced game, save_head is the save without the game, the older puts bump the revision, and anon cannot write',
              {k: R[k] for k in ('p3a', 'p3b0', 'p3a2', 'p3bStale', 'p3Head', 'p3Force', 'p3Old')})
        ts_ = R['techSave']
        print(ok(ts_['old_n'] == 40 and ts_['old_has'] == [] and ts_['keys'] == ['save'] and ts_['same'] and ts_['kinds'] == ['Error console', 'Lagringen feilet', 'Lagringen har ugyldige tall']
                 and ts_['q'] == [2, 1481, 2776, 'save', ['t3', 't4'], {'ios': 2}] and ts_['tall'] == [None, None] and ts_['put'] == [1, None] and ts_['pl'] and ts_['pl2'] and ts_['anon']),
              'a save error never falls outside the triage (steg 227): with 45 more frequent kinds agent_tech\'s 40 have none of them, and agent_tech2 has the same answer with the save errors added (the source save, «Lagringen feilet», save_put; not a message that only looks like it), with the largest sizes from the stack, and only for the agent',
              ts_)
        print(ok(R['acA'].get('ok') and R['acClaim'].get('prev_dev') == 'devA' and R['acClaim'].get('prev_age') is not None and R['acClaim']['prev_age'] < 60
                 and not R['acPutA'].get('ok') and R['acPutA'].get('taken') is True and R['acPutA']['cloud']['active_name'] == 'iPhone'
                 and R['acHand'].get('ok') and R['acHand']['rev'] == 2 and R['acBeatB']['active_dev'] == 'devB' and R['acBeatB']['rev'] == 2 and R['acBeatB']['device'] == 'devA' and R['acBeatB'].get('active_age') is not None
                 and R['acBeatA']['active_dev'] == 'devB' and R['acPutB'].get('ok') and R['acPutB']['rev'] == 3 and not R['acHand2'].get('ok')
                 and not R['acOld'].get('ok') and R['acOld'].get('taken') is True and R['acGet']['data'] == 'KYST2:B1' and R['acBeatAnon'][0]),
              'one device at a time: the device that starts takes the game, the other one\'s saves are refused (taken), its last state goes up as the hand-over only while nothing has been saved since, a beat tells who has the game, and the old put is refused too',
              {k: R[k] for k in ('acA', 'acClaim', 'acPutA', 'acHand', 'acBeatB', 'acPutB', 'acHand2', 'acOld')})
        print(ok(R['sv1'].get('ok') and R['sv2'].get('ok') and not R['svPhone'].get('ok') and not R['svStale'].get('ok') and R['svStale'].get('cloud', {}).get('summary', {}).get('day') == 13
                 and R['svCloud']['data'] == 'KYST2:TABLET2' and not R['svOld'].get('ok')), 'the cloud save: a device that has not met the newest save cannot write over it (the old phone, also an old page), and is told what the cloud has',
              {k: R[k] for k in ('sv1', 'sv2', 'svPhone', 'svStale')})
        print(ok(R['svForce'].get('ok') and R['svBack'] and R['svBack']['data'] == 'KYST2:TABLET2' and R['svOther'] == 'null' and R['svRead'][0] and len(R['svHist']) >= 2),
              'a forced save keeps the game it replaced in the history, and only the player can take it back', {'hist': len(R['svHist']), 'back': (R['svBack'] or {}).get('data'), 'other': R['svOther']})
        print(ok(R['fbSend'].isdigit() and all(R[k][0] for k in ('fbBadImg', 'fbBadTopic', 'fbAnon')) and len(R['fbMineA']) == 1 and R['fbMineA'][0]['img'] is True and 'data:' not in json.dumps(R['fbMineA']) and R['fbMineB'] == []),
              'feedback: a player sends one with a picture and sees only their own, without the picture; a bad picture, an unknown topic and the anonymous are refused', [R[k][1][:40] for k in ('fbBadImg', 'fbBadTopic', 'fbAnon')])
        print(ok(all(R[k][0] for k in ('fbRead', 'fbAdmPl', 'fbAdm1')) and F['rows'] and F['rows'][0]['meta'].get('version') == 't1' and F['topics'].get('bug') == 1 and R['fbImg'] == str(len(IMG)) and R['fbMine2'][0]['status'] == 'fixed' and R['fbMine2'][0]['reply'] == 'Takk, rettet!'),
              'feedback: no player reads the table or the list, nor the admin without the second factor; the admin lists them, opens the picture, sets the status and answers, and the player sees it', {'topics': F.get('topics'), 'img': R['fbImg'], 'mine': R['fbMine2'][0] if R['fbMine2'] else None})
        print(ok(R['fbLimit'][0] and R['fbGone'] == '0'), 'feedback: at most 20 a day, and they go with the account', [R['fbLimit'][1][:40], R['fbGone']])
        print(ok(R['fbPos'] == ['[69.5, 17.6]|t3', '-|t3', '-|-', '-|-', '-|-']), 'feedback: meta.pos is kept only as two numbers within latitude and longitude, anything else is dropped (Ø6 funn 1)', R['fbPos'])
        dt = R['devTech']; de = dt['err'][0] if dt['err'] else {}; df = dt['fps'][0] if dt['fps'] else {}
        print(ok(R['devPerf'] == 'Adreno (TM) 642L|8|6|412x915@2.6|1|3d ; Adreno (TM) 642L|-|6|412x915@2.6|1|3d' and de.get('n') == 1 and de.get('gpus') == ['Adreno (TM) 642L'] and de.get('platforms') == {'android': 1}
                 and df.get('n') == 2 and df.get('fps') == 48.3 and 'user_' not in json.dumps(dt) and R['devPl'][0] and R['devAdm1'][0] and R['devAdm'] == dt['keys']),
              'the device: the frame rate and the errors keep the graphics chip, cores, memory, screen and 3D level (a bad number left out); the agent and the admin with aal2 see them put together, never who, and no player does', {'perf': R['devPerf'], 'err': de.get('gpus'), 'fps': df})
        ar = R['agRow']; aa = (R['agAdmRow'][0] if R['agAdmRow'] else {}).get('ai') or {}
        print(ok(R['agRows'] >= 3 and ar and not R['agWho'] and len(ar.get('who', '')) == 6 and '@' not in ar.get('body', '') and '912' not in ar.get('body', '') and '[e-post]' in ar.get('body', '')
                 and ar.get('meta') == {'version': 't2', 'boat': 'skiff'} and R['agPl'][0] and R['agAdm'][0] and len(R['agImgs']) == 3),
              'feedback agent: only service_role reads the new ones, without the player id, with e-mail and phone masked and only the known meta; not a player, not the admin login', {'body': ar.get('body'), 'meta': ar.get('meta'), 'who': ar.get('who')})
        print(ok(not R['agAfter'] and R['agNoted'] and R['agNoted'][0].get('note', '').startswith('Knappen') and R['agNoteBad'][0] and R['agNotePl'][0] and R['agRun'].isdigit() and R['agRunPl'][0]
                 and R['agRuns'] and R['agRuns'][0]['prs'][0]['url'].endswith('/pull/1') and R['agRunsPl'][0] and aa.get('reply') == 'Takk! Vi ser på det.' and aa.get('status') == 'seen'),
              'feedback agent: a note takes the feedback out of the new ones and into what it noted; its report and suggested reply reach the admin, and no player writes or reads them', {'ai': aa, 'runs': len(R['agRuns'])})
        rp = R['rwPend']
        print(ok(R['rwSeen'] == '0' and R['rwOnce'] == '1' and R['rwFirst'] == '1' and len(rp) == 2 and all(g['data'].get('type') == 'takk' and g['data'].get('reward') for g in rp)
                 and R['rwMine'].get(fA) is True and R['rwMine'].get(fid) is True and R['rwBuy'][0] and R['rwAdm'] == [True] and R['rwPl'][0]),
              'the thank-you: «Kommer» or «Fikset» gives the player one takk-haill grant per feedback («Lest» none, both statuses one), the player and the admin see it was given, it cannot be bought, and no player sets it',
              {'seen': R['rwSeen'], 'once': R['rwOnce'], 'pend': len(rp), 'mine': R['rwMine'], 'buy': R['rwBuy'][1][:40]})
        print(ok(R['fxNotPlanned'] == {'ok': False, 'why': 'not planned'} and R['fxGrants0'] == '0'
                 and R['fxFirst'].get('ok') is True and R['fxFirst'].get('rewarded') is True and R['fxGrants1'] == '1'
                 and R['fxAgain'] == {'ok': False, 'why': 'status fixed'} and R['fxGrants2'] == '1'
                 and R['fxRow'].startswith('fixed|fixed|true|Takk! Feilen du meldte, er rettet i spil|') and R['fxRow'].endswith('|true')
                 and R['fxDoneBefore'] == {'ok': False, 'why': 'status fixed'}
                 and R['fxPlannedByJonas'].get('ok') is True and R['fxPlannedByJonas'].get('rewarded') is False and R['fxGrantsC'] == '1'
                 and R['fxReplyC'] == 'Takk! Feilen du meldte, er rettet i spillet nå.'
                 and R['fxPl'][0] and R['fxAdm'][0] and R['fxNone'][0]),
              'the thank-you when a fix is out: only a planned feedback gets «Fikset», a confirmation and the takk-haill once; one Jonas already rewarded gets the confirmation only; no player or admin login calls it',
              {k: R[k] for k in ('fxNotPlanned', 'fxFirst', 'fxAgain', 'fxRow', 'fxDoneBefore', 'fxPlannedByJonas', 'fxGrantsC', 'fxReplyC')})
        bn, bg, bv = R['bremsAnon'].get('ny') or {}, R['bremsAnon'].get('gml') or {}, R['bremsVidt'].get('gml') or {}
        print(ok(bn.get('okter') == 4 and bn.get('alvorlige') == 2 and bg.get('okter') == 10 and bg.get('alvorlige') == 1
                 and any(x['melding'] == '3D svart skjerm på dagtid #' for x in bn.get('signaturer', []))
                 and not any('TypeError' in x['melding'] for x in bn.get('signaturer', [])) and bv.get('okter') == 10 and bv.get('alvorlige') == 1
                 and 'user_01' not in json.dumps(R['bremsAnon']) and R['bremsHemmelig'][0]),
              "the brake's numbers: the publishable key gets counts only (sessions, severe faults, their messages without numbers), the new edition since it went out and the one before the day before, never older than 48 hours, and the error table itself stays closed",
              {'ny': bn, 'gml': bg, 'vidt': bv})
        b2, b2g, b1 = R['brems2'].get('ny') or {}, R['brems2'].get('gml') or {}, R['brems2Gml'].get('ny') or {}
        print(ok(b2.get('okter') == 4 and b2.get('alvorlige') == 3 and b2g.get('okter') == 10 and b2g.get('alvorlige') == 1 and b1.get('alvorlige') == 4
                 and 'user_01' not in json.dumps(R['brems2'])),
              "the brake's numbers, brems_tall2: a crash counts for the edition that died, not the one whose page told of it (two crashes of the edition before, told by the new one's pages, are not the new one's; one of the new edition's, told by another, is), where brems_tall counted the two against the new edition",
              {'ny': b2, 'gml': b2g, 'gammel funksjon': b1})
        b3, b3g, b3o, b3og = R['brems3'].get('ny') or {}, R['brems3'].get('gml') or {}, R['brems3Gml'].get('ny') or {}, R['brems3Gml'].get('gml') or {}
        sg3 = {x['melding']: x['okter'] for x in b3.get('signaturer', [])}; ulik = lambda d: {k: {kk: vv for kk, vv in (d.get(k) or {}).items() if kk != 'signaturer'} for k in ('ny', 'gml')}
        print(ok(b3.get('okter') == 20 and b3.get('alvorlige') == 5 and b3o.get('alvorlige') == 18 and b3g.get('okter') == 10 and b3g.get('alvorlige') == 1 and b3og.get('alvorlige') == 4
                 and sg3 == {'Krasj: siden stoppet mens den var på skjermen · 3d': 5, '3D svart skjerm på dagtid #': 1}
                 and ulik(R['brems3Lik'][0]) == ulik(R['brems3Lik'][1]) and 'user_01' not in json.dumps(R['brems3'])),
              "the brake's numbers, brems_tall3: a device that restarts over and over counts once (eleven crashes and a black picture in four minutes from one phone without consent are one bout, the same phone half an hour later one more, another phone one, a player with three dying sessions in two minutes one, another player one: 5, where brems_tall2 says 18; four in the edition before: 1, not 4), and rows that are no loop count as before",
              {'ny': b3, 'gml': b3g, 'brems_tall2 på de samme radene': {'ny': b3o.get('alvorlige'), 'gml': b3og.get('alvorlige')}, 'uten sløyfe (tall2, tall3)': [ulik(x) for x in R['brems3Lik']]})
        print(ok(R['ukeDelta'] == {'denne': {'okter': 10, 'okter_med_feil': 2, 'krasj': 3, 'heng': 1, 'alvorlig3d': 0, 'uten_okt': 1},
                                   'forrige': {'okter': 4, 'okter_med_feil': 1, 'krasj': 0, 'heng': 0, 'alvorlig3d': 1, 'uten_okt': 0}}
                 and R['ukeFeilfri'] is not None and 0 < R['ukeFeilfri'] < 1 and R['ukeAnon'][0] and R['ukePl'][0]),
              "the week's numbers: sessions with a crash, hang or severe 3D fault counted once each (a plain error not), crashes and hangs from the error list also without consent, this week and the one before; service_role only",
              {'delta': R['ukeDelta'], 'feilfri': R['ukeFeilfri']})
        print(ok(R['ukeIos'] == [{'versjon': 'ui1', 'okter': 60, 'krasj': 2}]), 'agent_uke: krasj per økt på iPhone for hver versjon: to krasj i samme økt er én, et heng er ikke et krasj, og en versjon med under 50 økter er ute', R['ukeIos'])
        a2 = R['admRow2'][0] if R['admRow2'] else {}; m2 = R['mine2'][0] if R['mine2'] else {}
        print(ok(R['fb2'].isdigit() and R['fb2Bad'][0] and R['fb2Five'][0] and R['fb2None'].isdigit() and R['admImgs'] == [IMG, I2, I3] and R['admImgsPl'][0] and m2.get('nimg') == 3 and a2.get('nimg') == 3),
              'feedback: up to four pictures, each checked; the admin gets them all in order, a player not', {'mine': m2, 'bad': R['fb2Bad'][1][:30], 'five': R['fb2Five'][1][:30]})
        print(ok(R['slot1'].startswith('user_01AAA/%d-1-' % f2) and R['slot1'].endswith('.mp4') and R['slotOk'] == 't/f/t/f' and R['slotDone'] == 'f' and R['slot2'].endswith('.webm')
                 and all(R[k][0] for k in ('slot3', 'slotBig', 'slotType', 'slotOther', 'mediaRead')) and R['mediaListB'] == [] and m2.get('vids') == 2
                 and len(a2.get('vids', [])) == 2 and R['admVmb'] == 28.6 and R['slot2a'] != R['slot2'] and R['slot2a'] not in [v['path'] for v in a2.get('vids', [])] and R['admOrph'] == 0 and R['mediaAfterGone'] == [R['slot1']]),
              "feedback video: a name in the player's own folder for their own feedback, which only they may upload to and only once; two a feedback, 50 MB, video types only; the admin sees them and drops a deleted one",
              {'slot': R['slot1'], 'ok': R['slotOk'], 'refused': [R[k][1][:30] for k in ('slot3', 'slotBig', 'slotType', 'slotOther')], 'vmb': R['admVmb'], 'vids': a2.get('vids')})
        nb = R['nearB'][0] if R['nearB'] else {}
        print(ok(len(R['nearB']) == 1 and nb.get('boat') == 'Havbris' and nb.get('vtype') == 'trebat' and len(nb.get('id', '')) == 10 and 'user_' not in json.dumps(R['nearB'])
                 and len(R['nearA']) == 1 and R['nearA'][0]['boat'] == 'Fjordbris' and R['nearFar'] == [] and R['nearStale'] == []),
              'the shared world: each player sees the other boats near by (name, type, place, heading, speed), never their own or an account, and not one gone quiet for two minutes', {'B': nb, 'far': R['nearFar'], 'stale': R['nearStale']})
        print(ok(R['lkNear'][0]['lk'] == 'f.2.braid.4.none.bucket.3.oilskin.3.8.boot.9script' and R['lkNear'][0]['ck'].count(';') == 1 and R['lkFar'][0]['lk'] == '' and R['lkFar'][0]['ck'] == ''
                 and R['lkNear2'][0]['lk'].startswith('f.2.braid') and R['lkOld'][0]['lk'] == '' and R['lkOld'][0]['ck'] == '' and R['lkOld'][0]['liv'] == 'h:gul'),
              'pos_put/pos_world/pos_near: the skipper\'s and the crew\'s looks go along with the position, on the near boats only, strange characters are stripped, and the old call clears them', {'near': R['lkNear'], 'far': R['lkFar'], 'old': R['lkOld']})
        print(ok(len(R['allNear']) == 1 and R['allNear'][0]['boat'] == 'Havbris' and R['allNear'][0]['liv'] == 'h:gul' and len(R['allFar']) == 1 and R['allFar'][0]['boat'] == 'Havbris' and R['allFar'][0]['liv'] == ''
                 and R['allStale'] == [] and R['allAnon'][0] and 'user_' not in json.dumps(R['allFar'])),
              'pos_world: every active player whatever the distance (pos_near gave none from 100 km away), the paint only on the near ones, no one gone quiet, no anonymous', {'near': R['allNear'], 'far': R['allFar'], 'stale': R['allStale']})
        print(ok(R['posRead'][0] and R['posBad'][0] and R['posAnon'][0] and R['posOff'][0]),
              'the shared world: no one reads the table, a bad position and the anonymous are refused, and there is no hiding the boat', [R[k][1][:40] for k in ('posRead', 'posBad', 'posAnon', 'posOff')])
        mk = {(a, b): c for a, b, c in R['wB']['mkt']}
        print(ok(R['wB']['open'] == 500 and R['wA']['open'] == 300 and R['wB']['boats'] == 1 and abs(mk.get(('finnsnes', 'torsk'), 0) - 500 * 0.97 ** 10) < 0.2
                 and abs(mk.get(('finnsnes', 'hyse'), 0) - 100 * 0.97 ** 10) < 0.2 and R['wCap']['open'] == 60000 and R['wOtherY']['open'] == 0),
              "the shared world: each player gets the others' open-group cod this year (capped at 60 t a player) and what they delivered to each plant, decayed by the game hours since",
              {'B': R['wB'], 'cap': R['wCap']['open']})
        cl = {a: b for a, b in R['cB']['cells']}
        print(ok(cl.get(549755813890) == 200 and cl.get(549755813891) == 50 and R['cB']['cur'] > 0 and R['cB2']['cells'] == [] and R['cA']['cells'] == []),
              "the shared world: the fish another player took comes cell by cell once (the cursor), never one's own", {'B': R['cB']['cells'], 'again': R['cB2']['cells'], 'A': R['cA']['cells']})
        tb = R['topB']['rows']
        print(ok(len(tb) == 2 and tb[0]['boat'] == 'Havbris' and tb[0]['kg'] == 10700 and tb[0]['port'] == 'senjahopen' and not tb[0]['me'] and tb[1]['boat'] == 'Fjordbris' and tb[1]['kg'] == 500
                 and tb[1]['port'] == 'finnsnes' and tb[1]['me'] and R['topB']['mine'] == {'rank': 2, 'kg': 500} and R['topA']['mine']['rank'] == 1 and R['topA']['rows'][0]['me'] and R['top4']['rows'] == [] and R['topAnon'][0]
                 and 'user_' not in json.dumps(R['topB']) and all(r['company'] == '' for r in tb)
                 and R['topL']['grp'] == 'lukket' and len(R['topL']['rows']) == 1 and R['topL']['rows'][0]['boat'] == 'Fjordbris' and R['topL']['rows'][0]['company'] == 'Fjordbris bFiskeri/b AS' and R['topL']['rows'][0]['kg'] == 9999 and R['topL']['mine'] is None
                 and R['topEvil'] and R['topEvil'][0]['boat'] == 'iOnd/i' and R['posEvil'] == ['img src=xOnd']),
              "the leaderboards: the players of the whole coast by what they landed in the open or the closed group that game week (the closed group with the company's name); in the open in the open group that game week, under the boat's latest name and the plant they delivered most to (a closed-group landing does not count, a landing at most 10 t), with one's own rank, never an account; a boat's name loses anything that could make markup (also on the AIS)",
              R['topB'])
        lv = (R['posLiv'] or [''])[0] or ''
        print(ok(lv.startswith('h:koboltscript') and len(lv) == 314 and '<' not in lv and R['posLiv0'] == ['']),
              "a boat's paint goes along with her position, kept to letters, digits and separators and 320 characters (TP2; 160 before), and empty when the game sends none", {'liv': lv[:30], 'n': len(lv), 'none': R['posLiv0']})
        print(ok(all(R[k][0] for k in ('wBadT', 'wBadC', 'wRead', 'wAnon', 'wAdmPl')) and R['wGone'].startswith('0/0/')),
              'the shared world: a bad time, too many cells, reading the tables, the anonymous and a player asking the admin sums are refused; the landings and catches go with the account',
              [R[k][1][:40] for k in ('wBadT', 'wBadC', 'wRead', 'wAnon', 'wAdmPl')] + [R['wGone']])
        keys = ['overview', 'daily', 'heatmap', 'churn', 'rage', 'features', 'gear', 'boats', 'groundings', 'trips', 'economy', 'money', 'tech', 'geo']
        print(ok(all(k in D for k in keys) and D['overview']['players'] == 2 and D['overview']['sessions'] == 1 and D['rage']['share'] == 1 and D['trips']['avg_kr'] == 5400 and R['adminRead'] == '4'),
              'the admin with aal2 gets every panel of the dashboard and reads the tables', {k: D[k] for k in ('overview', 'rage', 'trips')})
        # the dashboard worked out ahead (20261202090000_admin_dash_cache.sql, 01.12.2026): cron (as postgres) fills the cache, the admin
        # gets the same answer from it with «spillere nå» counted live, an old cache or another window is worked out as before, and no
        # player, aal1 or anon reads the cache or calls the two new functions
        DC = {}
        try:
            sql("select public.admin_dash_refresh()")
            strip = lambda d: {k: v for k, v in d.items() if k != 'generated'} | {'overview': {k: v for k, v in d['overview'].items() if k != 'active_now'}}
            c1 = json.loads(sql("select public.admin_dashboard(30)", AD2, 'authenticated')); live = json.loads(sql("select public.admin_dashboard_calc(30)"))
            DC['same'] = strip(c1) == strip(live); DC['gen'] = c1['generated'] == sql("select data ->> 'generated' from public.admin_dash_cache where days = 30")
            n0 = c1['overview']['active_now']
            sql("insert into public.players (id) values ('dash_live') on conflict do nothing")
            sql("insert into public.sessions (id, player_id, started_at, last_beat) values (gen_random_uuid(), 'dash_live', now() - interval '1 minute', now())")
            c2 = json.loads(sql("select public.admin_dashboard(30)", AD2, 'authenticated'))
            DC['live'] = (n0, c2['overview']['active_now'], c2['generated'] == c1['generated'])
            DC['w7'] = json.loads(sql("select public.admin_dashboard(7)", AD2, 'authenticated'))['days']
            sql("update public.admin_dash_cache set at = now() - interval '20 minutes'")
            DC['stale'] = json.loads(sql("select public.admin_dashboard(30)", AD2, 'authenticated'))['generated'] != c1['generated']
            DC['no'] = [sql(q, who, role, expect_err=True)[0] for q, who, role in (
                ("select count(*) from public.admin_dash_cache", AD2, 'authenticated'), ("select public.admin_dashboard_calc(30)", AD2, 'authenticated'),
                ("select public.admin_dash_refresh()", AD2, 'authenticated'), ("select public.admin_dashboard(30)", AD1, 'authenticated'),
                ("select public.admin_dashboard_calc(30)", {}, 'anon'), ("select public.admin_dashboard(30)", A, 'authenticated'))]
        except Exception as e: DC['err'] = str(e)[:200]
        sql("delete from public.sessions where player_id = 'dash_live'; delete from public.players where id = 'dash_live'")   # (the later checks count players)
        print(ok(DC.get('same') and DC.get('gen') and DC.get('live', (0, 0, 0))[1] == DC.get('live', (0, 0, 0))[0] + 1 and DC.get('live', (0, 0, 0))[2]
                 and DC.get('w7') == 7 and DC.get('stale') and all(DC.get('no') or [False])),
              'the dashboard from the cache: the same panels as worked out live, its own time, «spillere nå» counted live, 7 days and an old cache worked out as before; no player, aal1 or anon reads the cache or calls the new functions', DC)
        print(ok(all(R[k][0] for k in ('anonTrunc', 'plTrunc', 'anonSave', 'anonSeq'))), "Supabase's default rights are taken back: no one empties the admin list, and the anonymous call no player function and touch no sequence", [R[k][1][:45] for k in ('anonTrunc', 'plTrunc', 'anonSave', 'anonSeq')])
        print(ok(R['pushBad'][0] and R['pushNoSub'] == '0' and R['pushPlan'] == '2' and all(R[k][0] for k in ('pushAnon', 'pushClaimPl', 'pushRead')) and R['pushClaim'] == '1/0' and R['pushReplan'] == '1/1'),
              'push: only the browsers\' push services; no plan without a subscription; only what is due within two days; players never read the tables or claim; the sender takes what is due once; a new plan replaces the old', {k: R[k] for k in ('pushNoSub', 'pushPlan', 'pushClaim', 'pushReplan')})
        print(ok(R['pushGone'] == '0/0'), 'deleting the account takes the push subscriptions and the queue', R['pushGone'])
        pm = R['pMerge'][0] if R['pMerge'] else {}
        print(ok(R['pushFloor'] == 'true'), 'push: nothing is sent sooner than five minutes after the plan was laid', R['pushFloor'])
        print(ok(len(R['pMerge']) == 1 and pm.get('title') == 'Det Store Blå' and 'a1 skjedde' in pm.get('body', '') and 'a2 skjedde' in pm.get('body', '') and pm.get('body', '').index('a2') < pm.get('body', '').index('a1')
                 and R['pCap'] == '1/1/1/1/1/0/0/0' and R['pCap12'] == '12' and R['pCap24'] == '24' and R['pCap2'] == '2' and R['pNight'] == '1' and R['pStale'] == '0/1'),
              'push: what is due at once goes as one message, the most important first; six a day for a new player (but five unanswered ones in a row cut it to two until she opens the app), 12 and 24 with more sessions; no quiet night; what has stopped mattering is dropped',
              {'merge': pm, 'cap': R['pCap'], '12': R['pCap12'], '24': R['pCap24'], '2': R['pCap2'], 'night': R['pNight'], 'stale': R['pStale']})
        print(ok(R['pPass'] == '0' and R['pWeekOff'] == '1' and R['pWeekOffQ'] == '0' and R['pWeek'].startswith('2/') and 'Ukas beste fisker i åpen gruppe er «Havbris» med ' in R['pWeek'] and ' I lukket gruppe: «' in R['pWeek']
                 and R['pWeekTue'] == '0' and R['pWeekSun18'] == '0' and R['pWeekMon'] == '2/0' and R['pWeekPl'][0] and R['pPaper'] == '0'
                 and R['pWeekMe'].startswith('Du leverte ') and ' i åpen gruppe. Ukas beste fisker i åpen gruppe er «Havbris»' in R['pWeekMe'] and R['pWeekTitle'] == 'Ukas fangst'),
              "push from the server: no leaderboard message; once a week (Sunday from 19:00) «Ukas fangst»: her own kilos and place in her group over the last seven days, and the best fisher, to each who has it on (not with it turned off); players cannot call it", {'pass': R['pPass'], 'off': [R['pWeekOff'], R['pWeekOffQ']], 'week': R['pWeek'], 'me': R['pWeekMe'], 'tue': R['pWeekTue'], 'sun18': R['pWeekSun18'], 'mon': R['pWeekMon'], 'title': R['pWeekTitle']})
        q, pd = R['sQuote'], R['sPend']
        V = R['sVerify']
        print(ok(V == {'ask': 'ask', 'wait': 'wait', 'again': 'ask', 'other': 'gone', 'none': 'gone', 'old': 'old', 'paid': 'paid', 'player': True, 'many': 'old', 'newest': 'ask'}),
              '#185 verify: Stripe asked at most once every 5 s per purchase, only an open one of the last day among the player\'s five newest; another player\'s is gone, a paid one says paid; no player may call it', V)
        print(ok(q.get('price_nok') == 149 and q.get('data', {}).get('k') == 't24' and R['sNoProd'][0] and R['sAnon'][0] and R['sPaid1'] == 't' and R['sPaid2'] == 'f'
                 and len(pd) == 1 and pd[0]['product'] == 'trim_turbo' and pd[0]['data'].get('give') == 'trim' and pd[0]['data'].get('boat') == 'v1' and R['sPendB'] == []
                 and R['sPlPaid'][0] and R['sPlRead'][0] and R['sAfter'] == '0/refunded/1/1' and R['sEnd'] == []),
              'the shop: a quote only for a real product and a signed-in player, one grant per paid purchase however often Stripe tells it, given and done once, a refund takes back what is not given, and no player books a payment or reads the grants',
              {'quote': q, 'paid': (R['sPaid1'], R['sPaid2']), 'pending': pd, 'after': R['sAfter'], 'end': R['sEnd']})
        sn = R['spNow']
        print(ok(R['spPl'][0] and R['spAd1'][0] and R['spNoAgr'][0] and R['spBadUrl'][0] and len(sn) == 1 and sn[0]['target'] == 'garnhaler' and sn[0]['sponsor']['name'] == 'Testmerke' and sn[0]['data'].get('model') == 'GH-200'
                 and R['spOff'] == [] and R['spOffS'] == [] and len(R['spList']) == 1 and len(R['spList'][0]['placements']) == 2 and R['spListPl'][0] and R['spRead'][0] and R['spReadAnon'][0] and R['spRepPl'][0] and len(R['spRep']) == 1 and R['spRep'][0]['imp'] == 2 and R['spRep'][0]['sec'] == 640 and R['spRep'][0]['clicks'] == 1 and R['spRep'][0]['sponsor'] == 'Testmerke'),
              'sponsors: only the admin with the second factor adds one, and only with an agreement and an https site; sp_now gives anyone what is active and nothing switched off; no player reads the tables; the report per placement and week (views, seconds capped at 600 a send, clicks) only for the admin',
              {k: R[k] for k in ('spPl', 'spAd1', 'spNoAgr', 'spBadUrl', 'spOff', 'spOffS', 'spListPl', 'spRead', 'spReadAnon')})
        si = (R['spIab'] or [{}])[0]
        print(ok(R['spPaint'] == {str(R['spPaintPid']): {'name': 'Drakt', 'hull': 'petrol', 'ripe': 'gul'}}),
              "a partner's paint design: sp_paint gives anyone its colours and name, also when the sponsor is switched off (steg 44: «Fargene blir»), never the mark, the link or another kind", R['spPaint'])
        print(ok(len(R['spIab']) == 1 and si.get('imp') == 2 and si.get('nonview') == 1 and si.get('undet') == 1 and si.get('rendered') == 4 and si.get('measured') == 0.75
                 and abs((si.get('viewable') or 0) - 0.667) < 0.001 and si.get('re') == 3 and si.get('sec') == 14.8 and si.get('med') == 7.0 and si.get('mean') == 7.0 and si.get('players') == 2),
              'the sponsors\' report after IAB 2.0: one viewable impression per session and placement, the three buckets (viewable, not viewable, undetermined), the measured and viewable shares, re-views, and the median and mean seconds of a viewable session', si)
        print(ok(R['lgNo'][0] and R['lgV'] == ['1', '2'] and R['lgBad'][0] and R['lgGet'] and R['lgGet'].get('img', '').startswith('data:image/png') and R['lgRead'][0] and R['lgAdmPl'][0] and R['lgRmPl'][0]
                 and len(R['lgAdm']) == 1 and R['lgAdm'][0]['who'] == hidA and R['lgRm'] == 't' and R['lgGone'] == 'null' and R['lgMine'].get('removed') is True and R['lgMine'].get('reason') == 'Støtende innhold'
                 and R['lgAgain'] == '3' and R['lgMine2'].get('removed') is False),
              "the logo: put up only once owned, a bad picture refused, the others get it by the world's id; only the admin lists and takes it away, then nobody gets it, the player is told why and may put up another",
              {k: R[k] for k in ('lgV', 'lgRm', 'lgGone', 'lgMine', 'lgAgain', 'lgMine2')})
        print(ok(R['rgA'] == 't' and R['rgB'] == 'f' and R['rgA2'] == 't' and R['rgBad'][0] and R['rgRead'][0]), "one's own registration number: the first player's, refused to another, kept for the first; a bad mark and reading the claims are refused", {k: R[k] for k in ('rgA', 'rgB', 'rgA2')})
        print(ok(R['livNavn'] == 'h:gul;r:raud;k:m1234;n:a.gull;m:T.1.LK;p:2;x:-9' and R['livNavnGone'] == 'h:gul;r:raud;k:m1234;m:T.1.LK;p:2;x:-9' and R['nPrice'] == '29|skin'
                 and 'des_navn' in (R['nOwn'] or []) and len(R['livLong'] or '') == 314 and (R['livLong'] or '').endswith(';n:a.gull') and len(R['livCut'] or '') == 320 and R['livPaid'][0]),
              "TP2: the name's lettering (n:) goes to the others only while the account owns des_navn (29 kr), the home port (k:) always, 320 characters are kept, and nobody reads liv_paid", {'navn': R['livNavn'], 'gone': R['livNavnGone'], 'price': R['nPrice'], 'long': len(R['livLong'] or ''), 'cut': len(R['livCut'] or ''), 'paid': str(R['livPaid'])[:80]})
        print(ok(R['livOwn'] == 'h:gul;r:raud;k:m1234;m:T.1.LK;p:2;x:-9' and R['livGone'] == 'h:gul;k:m1234;m:T.1.LK;p:2;x:-9'),
              "the others see a paid paint design only while the account owns it (bought, not refunded); colours, the registration mark, the pennants and a partner's design (x:<id>, steg 44) always (Ø6 funn 5)", {'own': R['livOwn'], 'gone': R['livGone']})
        print(ok(R['dOwn'] == ['des_ripe'] and R['dGive'] == ['cos'] and R['dGone'] == []), 'a paint design: paid, it is the account\'s on every device (owned) and a grant for the game; a refund takes it away', {'own': R['dOwn'], 'give': R['dGive'], 'gone': R['dGone']})
        print(ok(R['deleted'] == '0/0/0/anon'), 'deleting the account takes the player, the events and the save; the purchase stays without a name for the books', R['deleted'])
        print(ok(R['del2'] == 'user_01DDD/0' and R['del2Anon'] is not None), 'delete_me2 deletes the account and names it (for the sign-in at WorkOS); signed out it is refused', {'del2': R['del2'], 'anon': str(R['del2Anon'])[:60]})
        # guests (20261006180000_guest.sql): an anonymous sign-in plays and saves like a player, cannot buy, and registering moves it all
        G = {'sub': '9a1c2a3e-0000-4000-8000-0000000000aa', 'role': 'authenticated', 'is_anonymous': True}; C = {'sub': 'user_01GGG', 'role': 'authenticated'}
        sql("select public.tm_hello('{}')", G, 'authenticated'); sql("select public.tm_consent(true, 1990)", G, 'authenticated')
        sql("select public.save_put2('KYST2:guest', '2026-10-06T10:00:00Z', 100, null, false, '{\"day\":3}')", G, 'authenticated')
        # Ø6 funn 2 og 3 (20261105130000_guest_world.sql): what a guest lands and catches is the guest's alone until the account is made:
        # not in the open group's quota or the boats, the plants' market, the cells or the season's event list (the guest sees its own)
        wgA = lambda since=0: (sql("delete from public.world_agg"), json.loads(sql("select public.world_get(%d, 2025, 1500)" % since, A, 'authenticated')))[1]
        wA0 = wgA()
        sql("""select public.land_put(1500, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":700,"kgq":700}]', 'Gjest', '', 'skrei')""", G, 'authenticated')
        sql("select public.catch_put(1500, '[[549755813999, 400]]')", G, 'authenticated')
        wA1 = wgA(wA0['cur'])
        GW = {'open': wA1['open'] - wA0['open'], 'boats': wA1['boats'] - wA0['boats'], 'mkt': sorted(map(tuple, wA1['mkt'])) == sorted(map(tuple, wA0['mkt'])),
              'cells': [c for c in wA1['cells'] if c[0] == 549755813999], 'wy': sql("select count(*) from public.world_year where player_id = '%s'" % G['sub']),
              'evA': [r['boat'] for r in json.loads(sql("select public.ev_top('skrei', 2025)", A, 'authenticated'))['rows']],
              'evG': [r['boat'] for r in json.loads(sql("select public.ev_top('skrei', 2025)", G, 'authenticated'))['rows'] if r['me']]}
        gNoShop = sql("select public.shop_quote('trim_turbo')", G, 'authenticated', expect_err=True)
        gNotGuest = sql("select public.guest_claim()", A, 'authenticated', expect_err=True)
        code = sql("select public.guest_claim()", G, 'authenticated')
        gSelf = sql("select public.guest_merge('%s')" % code, G, 'authenticated', expect_err=True)
        RG['guest'] = sql("select count(*) from public.grants where player_id = '%s' and product_id = 'reg_luksus'" % G['sub'])
        gMerge = json.loads(sql("select public.guest_merge('%s')" % code, C, 'authenticated'))
        RG['merged'] = sql("select count(*) from public.grants where player_id = 'user_01GGG' and product_id = 'reg_luksus'")
        sql("select public.tm_hello('{}')", C, 'authenticated'); sql("select public.tm_hello('{}')", C, 'authenticated')
        RG['account'] = sql("select count(*) || '/' || count(done_at) || '/' || min(data::text) from public.grants where player_id = 'user_01GGG' and product_id = 'reg_luksus'")
        # the accounts that are there when the migration runs count as given (run once more here, with an account and a guest it has not seen)
        sql("insert into public.players (id) values ('user_01OLD'), ('9a1c2a3e-0000-4000-8000-0000000000cc')")
        rgRun = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261110150000_reg_gift.sql'))
        RG['again'] = rgRun.returncode
        RG['old'] = sql("select string_agg(player_id || '=' || (done_at is not null), ',' order by player_id) from public.grants where product_id = 'reg_luksus' and player_id in ('user_01OLD', '9a1c2a3e-0000-4000-8000-0000000000cc', 'user_01GGG')")
        sql("select public.tm_hello('{}')", {'sub': 'user_01OLD', 'role': 'authenticated'}, 'authenticated')
        RG['oldPend'] = [g for g in json.loads(sql("select public.shop_pending()", {'sub': 'user_01OLD', 'role': 'authenticated'}, 'authenticated')) if g['product'] == 'reg_luksus' and not g.get('held')]   # (run here after HS2's migration the delivered row is a haill the server keeps; in the real order HS2's migration came after and counted it as used)
        gAfter = sql("select (select count(*) from public.players where id = '%s') || '/' || (select data from public.saves where player_id = 'user_01GGG') || '/' || (select consent from public.players where id = 'user_01GGG')" % G['sub'])
        gAgain = json.loads(sql("select public.guest_merge('%s')" % code, C, 'authenticated'))
        # the guest's fish on the account's all-time total and profile too (17.11.2026, 20261117020000_gjest_totalt.sql): four new players were
        # missing from «Totalt» after the release, as player_tot went with the guest's row
        GW['tot'] = sql("select coalesce((select round(kg)::int from public.player_tot where player_id = 'user_01GGG'), -1) || '/' || coalesce((select round(sum(least(kg, public.land_cap(acc))))::int from public.landings where player_id = 'user_01GGG'), 0)")
        # with the account the guest's landings count (guest_merge), and for everyone: no landing ahead of the shared clock, the year from
        # the game hour and not from the call, the plant and the species cleaned (Ø6 funn 2c)
        GW['wyC'] = sql("select coalesce(sum(kgq), 0) from public.world_year where player_id = 'user_01GGG' and y = 2025 and acc = 'open' and sp = 'torsk'")
        GW['openAfter'] = wgA()['open'] - wA0['open']
        GW['ahead'] = sql("""select public.land_put(%s, 2025, 'finnsnes', 'none', '[{"sp":"torsk","kg":1}]')""" % sql("select public.world_gh() + 100"), C, 'authenticated', expect_err=True)
        sql("""select public.land_put(1600, 2031, '<b>mØF50</b>', 'none', '[{"sp":"<i>torsk","kg":1}]')""", C, 'authenticated')
        GW['clean'] = sql("select y || '/' || port || '/' || sp from public.landings where player_id = 'user_01GGG' order by id desc limit 1")
        gRead = sql("select count(*) from public.guest_links", A, 'authenticated', expect_err=True)
        print(ok(gNoShop[0] and 'guest' in gNoShop[1] and gNotGuest[0] and len(code) >= 32 and gSelf[0] and gMerge == {'merged': True, 'save': True} and gAfter == '0/KYST2:guest/true'
                 and gAgain.get('merged') is False and gRead[0]),
              'guests: an anonymous sign-in plays and saves, cannot buy; registering with its one-time code moves the save and the consent to the account and the guest is gone; the code works once and no player reads the codes',
              {'shop': gNoShop, 'merge': gMerge, 'after': gAfter, 'again': gAgain})
        gift = {'gift': True, 'give': 'haill', 'type': 'luksus'}
        print(ok(RG['rowsA'] == '1' and len(RG['pendA']) == 1 and RG['pendA'][0]['data'] == gift and len(RG['pendB']) == 1 and RG['rowsAfter'] == '2/2' and RG['pendAfter'] == [] and RG['heldAfter'] == 2
                 and set(RG['helloAfter']) == {'consent', 'created', 'birth_year', 'admin', 'owned', 'shop'} and RG['quote'][0] and 'no such product' in RG['quote'][1] and RG['two'][0]
                 and RG['guest'] == '0' and RG['merged'] == '0' and RG['account'] == '1/0/' + json.dumps(gift, sort_keys=True).replace('true', 'true')
                 and RG['again'] == 0 and RG['old'] == 'user_01GGG=false,user_01OLD=true' and RG['oldPend'] == []),
              'the welcome gift: tm_hello makes one grant per account however often it is called and answers as before, given and done once and never again, not for sale, never two rows; a guest gets none and the merge adds none, the account one at its first hello; the accounts there when the migration runs count as given, the guests do not (HS1)', RG)
        print(ok(abs(GW['open']) < 0.01 and GW['boats'] == 0 and GW['mkt'] and GW['cells'] == [] and GW['wy'] == '0' and 'Gjest' not in GW['evA'] and GW['evG'] == ['Gjest']
                 and GW['wyC'] == '700' and GW['tot'].split('/')[0] == GW['tot'].split('/')[1] and int(GW['tot'].split('/')[0]) >= 700 and abs(GW['openAfter'] - 700) < 0.01 and GW['ahead'][0] and 'ahead' in GW['ahead'][1] and GW['clean'] == '2025/bmØF50b/itorsk'),
              "a guest's landings and catch are the guest's alone (not in the open group's quota, the boats, the market, the cells or the event list) until the account is made, and then they count; no landing ahead of the shared clock, the year from the game hour, the plant and species cleaned (Ø6 funn 2 og 3)",
              {k: (v[1][:60] if isinstance(v, tuple) else v) for k, v in GW.items()})
        # the player's name (20261007120000_names.sql): an account takes one, unique whatever the case; a guest cannot; the admin takes an
        # offensive one away with a reason, it is barred for good, and a new one is free
        G2 = {'sub': '9a1c2a3e-0000-4000-8000-0000000000bb', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", G2, 'authenticated')
        hidB = hashlib.md5(b'dsbuser_01BBB').hexdigest()[:10]
        N = {}
        N['free0'] = sql("select public.name_free('Kystjenta')", G2, 'authenticated')
        N['guest'] = sql("select public.name_claim('Kystjenta')", G2, 'authenticated', expect_err=True)
        N['bad'] = sql("select public.name_claim('a b')", B, 'authenticated')
        N['ok'] = sql("select public.name_claim('Kystjenta')", B, 'authenticated')
        N['again'] = sql("select public.name_claim('Kystjenta')", B, 'authenticated')
        N['taken'] = sql("select public.name_claim('KYSTJENTA')", C, 'authenticated')
        N['free1'] = sql("select public.name_free('kystjenta')", C, 'authenticated') + sql("select public.name_free('kystjenta')", B, 'authenticated')
        N['read'] = sql("select count(*) from public.names", B, 'authenticated', expect_err=True)
        N['admPl'] = sql("select public.admin_names(10)", B, 'authenticated', expect_err=True)
        N['adm1'] = sql("select public.admin_names(10)", AD1, 'authenticated', expect_err=True)
        N['list'] = json.loads(sql("select public.admin_names(10)", AD2, 'authenticated'))
        N['rmPl'] = sql("select public.admin_name_remove('%s', 'x')" % hidB, C, 'authenticated', expect_err=True)
        N['rm'] = sql("select public.admin_name_remove('%s', 'Upassende navn')" % hidB, AD2, 'authenticated')
        N['mine'] = json.loads(sql("select public.name_mine()", B, 'authenticated'))
        N['barred'] = sql("select public.name_claim('kystJENTA')", C, 'authenticated') + '/' + sql("select public.name_claim('Kystjenta')", B, 'authenticated')
        N['new'] = sql("select public.name_claim('Havfisker88')", B, 'authenticated'); N['mine2'] = json.loads(sql("select public.name_mine()", B, 'authenticated'))
        print(ok(N['free0'] == 't' and N['guest'][0] and N['bad'] == 'bad' and N['ok'] == 'ok' and N['again'] == 'ok' and N['taken'] == 'taken' and N['free1'] == 'ft'
                 and N['read'][0] and N['admPl'][0] and N['adm1'][0] and len(N['list']) == 1 and N['list'][0]['who'] == hidB and N['list'][0]['name'] == 'Kystjenta'
                 and N['rmPl'][0] and N['rm'] == 't' and N['mine'] == {'name': 'Kystjenta', 'removed': True, 'reason': 'Upassende navn'} and N['barred'] == 'taken/taken'
                 and N['new'] == 'ok' and N['mine2'] == {'name': 'Havfisker88', 'removed': False, 'reason': None}),
              "the player's name: an account takes one, a guest cannot, a bad one is refused, the same name in another case is taken; no player reads the names; only the admin (with MFA) lists and takes one away with a reason the player reads, the name is barred for good, and a new one is free",
              N)
        # seen by the others (20261007130000_seen.sql): every account's boat with the owner's name and sea time; a guest's boat and landings
        # only for the guest; the sea time held to what the real time allows
        V = {}
        sql("select public.pos_put(900, 300, 0, 3, 'sailing', 'Gjestebåt', 'trebat', '', 100)", G2, 'authenticated')
        sql("select public.pos_put(900.5, 300, 0, 3, 'sailing', 'Fjordbris', 'skiff', '', 40000)", B, 'authenticated')
        V['first'] = sql("select fs from public.players where id = 'user_01BBB'")
        sql("select public.pos_put(900.5, 300, 0, 3, 'sailing', 'Fjordbris', 'skiff', '', 900000)", B, 'authenticated')
        V['jump'] = sql("select round(fs) from public.players where id = 'user_01BBB'")
        sql("update public.players set fs_at = now() - interval '2 hours' where id = 'user_01BBB'")
        sql("select public.pos_put(900.5, 300, 0, 3, 'sailing', 'Fjordbris', 'skiff', '', 900000)", B, 'authenticated')
        V['later'] = sql("select round(fs / 100) * 100 from public.players where id = 'user_01BBB'")
        sql("select public.pos_put(900.5, 300, 0, 3, 'sailing', 'Fjordbris', 'skiff', '', 10)", B, 'authenticated')
        V['down'] = sql("select round(fs / 100) * 100 from public.players where id = 'user_01BBB'")
        sql("select public.pos_put(901, 300, 0, 0, 'port', 'Havørn', 'sjark')", C, 'authenticated')
        V['nearC'] = json.loads(sql("select public.pos_near(900, 300, 20)", C, 'authenticated'))
        V['nearG'] = json.loads(sql("select public.pos_near(900, 300, 20)", G2, 'authenticated'))
        V['flag'] = sql("select string_agg(id || '=' || guest, ',' order by id) from public.players where id in ('user_01BBB', '%s')" % G2['sub'])
        sql("""select public.land_put(1200, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":800,"kgq":800}]', 'Gjestebåt')""", G2, 'authenticated')
        sql("""select public.land_put(1201, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":300,"kgq":300}]', 'Fjordbris')""", B, 'authenticated')
        V['topG'] = json.loads(sql("select public.world_top(7)", G2, 'authenticated'))
        V['topB'] = json.loads(sql("select public.world_top(7)", B, 'authenticated'))
        nb = [q for q in V['nearC'] if q['boat'] == 'Fjordbris']
        print(ok(V['first'] == '40000' and V['jump'] == '40000' and V['later'] == '50000' and V['down'] == '50000'
                 and len(V['nearC']) == 1 and nb and nb[0]['user'] == 'Havfisker88' and nb[0]['fs'] == 50000
                 and sorted(q['boat'] for q in V['nearG']) == ['Fjordbris', 'Havørn'] and V['flag'] == '%s=true,user_01BBB=false' % G2['sub']
                 and [r['boat'] for r in V['topG']['rows']] == ['Gjestebåt', 'Fjordbris'] and V['topG']['rows'][0]['me'] and V['topG']['rows'][1]['user'] == 'Havfisker88'
                 and [r['boat'] for r in V['topB']['rows']] == ['Fjordbris'] and V['topB']['n'] == 1),
              "seen by the others: an account's boat comes with the owner's name and sea time, a guest's only to the guest (on the AIS and the leaderboard); the sea time starts as reported, grows at most 5 000 an hour and never falls",
              V)
        # the badges' funnel (20261007140000_ach.sql): the milestones reached and the chapters finished, by player, for the admin only
        for who, ev in ((B, '{"id":"took","ch":0}'), (B, '{"id":"fish","ch":0}'), (C, '{"id":"took","ch":0}')):
            sql("insert into public.events (player_id, kind, data) values ('%s', 'ach', '%s')" % (who['sub'], ev))
        sql("insert into public.events (player_id, kind, data) values ('%s', 'ach', '{\"id\":\"took\",\"ch\":0}')" % B['sub'])
        sql("insert into public.events (player_id, kind, data) values ('%s', 'ach_ch', '{\"ch\":0}')" % B['sub'])
        AC = {'pl': sql("select public.admin_ach()", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_ach()", AD1, 'authenticated', expect_err=True),
              'r': json.loads(sql("select public.admin_ach()", AD2, 'authenticated'))}
        print(ok(AC['pl'][0] and AC['mfa'][0] and AC['r']['ms'].get('took') == 2 and AC['r']['ms'].get('fish') == 1 and AC['r']['ch'].get('0') == 1 and isinstance(AC['r']['players'], int)),
              "the badges' funnel: each milestone counted once per player, the chapters finished; only the admin with MFA reads it", AC['r'])
        # the funnel (20261007150000_funnel.sql): from the first session to the third landing and the account, and coming back after
        # 1, 7 and 30 days of those who have had that long; counted as the change three new players make
        F0 = json.loads(sql("select public.admin_funnel(8)", AD2, 'authenticated'))['all']
        # the status page's lines (20261117120000_admin_trend.sql): a row per day for this period and the one before, taken before and after
        T0 = json.loads(sql("select public.admin_trend(14)", AD2, 'authenticated'))
        sql("""insert into public.players (id, guest) values ('user_01FN1', false), ('33333333-3333-4333-8333-333333333333', true), ('user_01FN3', false);
          insert into public.sessions (id, player_id, started_at) values ('44444444-4444-4444-8444-444444444441', 'user_01FN1', now() - interval '10 days'),
            ('44444444-4444-4444-8444-444444444442', 'user_01FN1', now() - interval '2 days'), ('44444444-4444-4444-8444-444444444443', '33333333-3333-4333-8333-333333333333', now() - interval '2 hours'),
            ('44444444-4444-4444-8444-444444444444', 'user_01FN3', now() - interval '3 days'), ('44444444-4444-4444-8444-444444444445', 'user_01FN3', now() - interval '36 hours');
          insert into public.events (player_id, kind, data) values ('user_01FN1', 'ach', '{"id":"fish"}'), ('user_01FN1', 'sale', '{}'), ('user_01FN1', 'sale', '{}'), ('user_01FN1', 'sale', '{}'),
            ('user_01FN3', 'sale', '{}'), ('33333333-3333-4333-8333-333333333333', 'ach', '{"id":"took"}')""")
        # (OPP4, 20261107160000_funnel_tier.sql: a tier bought in the first seven days, from shop_buy {w:'equip', k, lv} and the yard's upg
        # {k, lv}; a buy without lv is not a tier)
        sql("""insert into public.events (player_id, kind, data, ts) values ('user_01FN1', 'shop_buy', '{"w":"equip","k":"kniv","lv":2}', now() - interval '8 days'),
            ('user_01FN1', 'shop_buy', '{"w":"equip","k":"jukse"}', now() - interval '9 days'), ('user_01FN3', 'upg', '{"k":"prop","lv":1}', now() - interval '1 day'), ('33333333-3333-4333-8333-333333333333', 'upg', '{"k":"cabin","lv":1}', now() - interval '1 hour'),
            ('33333333-3333-4333-8333-333333333333', 'shop_buy', '{"w":"equip","k":"vhf"}', now() - interval '1 hour')""")
        F1 = json.loads(sql("select public.admin_funnel(8)", AD2, 'authenticated'))
        FD = {k: F1['all'][k] - F0.get(k, 0) for k in F1['all']}
        FX = {'pl': sql("select public.admin_funnel(8)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_funnel(8)", AD1, 'authenticated', expect_err=True)}
        T1 = json.loads(sql("select public.admin_trend(14)", AD2, 'authenticated'))
        TX = {'pl': sql("select public.admin_trend(14)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_trend(14)", AD1, 'authenticated', expect_err=True)}
        TS = lambda T, k: sum(r[k] for r in T['rows'])
        TD = {k: TS(T1, k) - TS(T0, k) for k in ('new', 'reg', 'sales', 'sessions')}
        print(ok(len(T1['rows']) == 28 and T1['rows'][-1]['day'] == T1['to'] and TD == {'new': 3, 'reg': 2, 'sales': 4, 'sessions': 5} and T1['rows'][-1]['reg'] - T0['rows'][-1]['reg'] == 2 and TX['pl'][0] and TX['mfa'][0]),
              "the status page's trend: a row per day for two periods, the new players on their first session's day, the accounts, landings and sessions; only the admin with MFA", TD)
        print(ok(FD == {'start': 3, 'catch': 2, 'land1': 2, 'land3': 1, 'reg': 2, 'd1': 2, 'd1n': 2, 'd7': 1, 'd7n': 1, 'd30': 0, 'd30n': 0, 'tier': 2, 'tier7': 1} and FX['pl'][0] and FX['mfa'][0]
                 and F1['weeks'] and sum(w['start'] for w in F1['weeks']) >= 3 and all('tier' in w and 'tier7' in w for w in F1['weeks'])),
              "the funnel: started, first catch, first and third landing, an account, back after 1, 7 and 30 days of those who have had that long, and a tier bought within day 7 (OPP4); by the week they started; only the admin with MFA reads it", FD)
        # a tier bought after the first seven days is not counted, but the player is among those who have had them (d7n); the yard's other
        # rebuilds (upg cabin above) are not tiers
        sql("""insert into public.players (id, guest) values ('user_01FN4', false);
          insert into public.sessions (id, player_id, started_at) values ('44444444-4444-4444-8444-444444444446', 'user_01FN4', now() - interval '20 days');
          insert into public.events (player_id, kind, data, ts) values ('user_01FN4', 'shop_buy', '{"w":"equip","k":"hott","lv":2}', now() - interval '12 days')""")
        F2 = json.loads(sql("select public.admin_funnel(8)", AD2, 'authenticated'))['all']; sql("delete from public.players where id = 'user_01FN4'")
        FT = {k: F2.get(k, 0) - F1['all'].get(k, 0) for k in ('start', 'tier', 'tier7', 'd7n')}
        print(ok(FT == {'start': 1, 'tier': 0, 'tier7': 0, 'd7n': 1}), "the funnel's tier: one bought on day 8 is not within day 7", FT)
        # the first trip's steps (20261010100000_tut_steps.sql): players per step, the median seconds (settled steps not counted), the
        # trips finished and their median; only the admin with MFA reads it
        sql("""insert into public.events (player_id, kind, data) values ('user_01FN1', 'tut_step', '{"id":"gps","s":12}'), ('user_01FN1', 'tut_step', '{"id":"route1","s":40}'),
            ('user_01FN3', 'tut_step', '{"id":"gps","s":30}'), ('user_01FN3', 'tut_step', '{"id":"route1","s":0,"settled":true}'), ('user_01FN1', 'tut_done', '{"s":1500}')""")
        TUr = json.loads(sql("select public.admin_tut(8)", AD2, 'authenticated'))
        TUx = {'pl': sql("select public.admin_tut(8)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_tut(8)", AD1, 'authenticated', expect_err=True)}
        print(ok(TUr['started'] == 2 and TUr['steps']['gps']['n'] == 2 and TUr['steps']['gps']['med'] == 21 and TUr['steps']['route1']['n'] == 2 and TUr['steps']['route1']['med'] == 40
                 and TUr['steps']['route1']['settled'] == 1 and TUr['done'] == 1 and TUr['doneMed'] == 1500 and TUx['pl'][0] and TUx['mfa'][0]),
              "the first trip's steps: players and median seconds per step, settled steps without time, the trips finished; only the admin with MFA reads it", TUr)
        # the first trip's clock (20261027120000_tut_time.sql, Onboarding 2 O0): per region and for the whole coast, the players who began,
        # got a fish and finished, the median seconds to the first fish and how many within five minutes, the map and the naust after
        # «Start her», and the loads without the naust; the steps above have no region ('ukjent'); only the admin with MFA reads it
        sql("""insert into public.events (player_id, kind, data) values ('user_01FN1', 'tut_step', '{"id":"n1","s":3,"r":"vest"}'), ('user_01FN3', 'tut_step', '{"id":"n1","s":4,"r":"troms"}'),
            ('user_01FN1', 'tut_load', '{"r":"vest","letter":40,"map":8,"naust":14}'), ('user_01FN3', 'tut_load', '{"r":"troms","letter":30,"map":6,"naust":null}'),
            ('user_01FN1', 'tut_fish', '{"r":"vest","s":240,"sBoat":150}'), ('user_01FN3', 'tut_fish', '{"r":"troms","s":420,"sBoat":300}'), ('user_01FN1', 'tut_done', '{"s":900,"r":"vest"}')""")
        TT = json.loads(sql("select public.admin_tut_time(8)", AD2, 'authenticated'))
        TTx = {'pl': sql("select public.admin_tut_time(8)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_tut_time(8)", AD1, 'authenticated', expect_err=True)}
        A, V = TT.get('alle', {}), TT.get('vest', {})
        print(ok(A.get('fish') == 2 and A.get('fishMed') == 330 and A.get('fish5') == 1 and A.get('naustMed') == 14 and A.get('noRoom') == 1 and A.get('mapMed') == 7
                 and V.get('started') == 1 and V.get('fish') == 1 and V.get('done') == 1 and V.get('fishMed') == 240 and V.get('fishBoatMed') == 150
                 and TT.get('troms', {}).get('naustMed') is None and 'ukjent' in TT and TTx['pl'][0] and TTx['mfa'][0]),
              "the first trip's clock: per region and in all, the time to the first fish and how many within five minutes, the map and the naust after «Start her», the starts without the naust; only the admin with MFA reads it", TT)
        # Håndboka's drips (20261010120000_hb.sql): per tip, the players who read it and who put the chapter to rest from it; only the
        # admin with MFA reads it
        sql("""insert into public.events (player_id, kind, data) values ('user_01FN1', 'hb', '{"id":"guide","how":"seen"}'), ('user_01FN1', 'hb', '{"id":"guide","how":"seen"}'),
            ('user_01FN3', 'hb', '{"id":"guide","how":"seen"}'), ('user_01FN3', 'hb', '{"id":"ekko","how":"skip"}')""")
        HBr = json.loads(sql("select public.admin_hb(8)", AD2, 'authenticated'))
        HBx = {'pl': sql("select public.admin_hb(8)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_hb(8)", AD1, 'authenticated', expect_err=True)}
        print(ok(HBr['players'] == 2 and HBr['tips']['guide']['seen'] == 2 and HBr['tips']['guide']['skip'] == 0 and HBr['tips']['ekko']['skip'] == 1 and HBr['tips']['ekko']['seen'] == 0 and HBx['pl'][0] and HBx['mfa'][0]),
              "Håndboka's drips: players who read and who skipped from each tip; only the admin with MFA reads it", HBr)
        # Håndboka as a reference work (OV7, steg 246, 20261215120000_oppslag.sql): pages opened (times, players), «Fant du svaret?» per page,
        # opened from a web page and shared; the searches without an answer, the same text in another case or with spaces one, an empty one
        # left out; the links used per place and page, and the grey ones; what is older than the weeks asked for is left out; only the
        # admin with MFA reads it
        sql("""insert into public.events (player_id, kind, data) values ('user_01FN1', 'hbs', '{"id":"lott"}'), ('user_01FN1', 'hbs', '{"id":"lott"}'), ('user_01FN3', 'hbs', '{"id":"lott"}'),
            ('user_01FN3', 'hbs', '{"id":"hjemmel"}'), ('user_01FN1', 'hbsvar', '{"id":"lott","ja":true}'), ('user_01FN3', 'hbsvar', '{"id":"lott","ja":false}'), ('user_01FN1', 'hblink', '{"id":"lott","ok":true}'),
            ('user_01FN3', 'hbdel', '{"id":"hjemmel"}'), ('user_01FN1', 'hbq', '{"q":"Hvor er Seien ","n":0}'), ('user_01FN3', 'hbq', '{"q":"hvor er seien","n":2}'), ('user_01FN3', 'hbq', '{"q":"  "}'),
            ('user_01FN1', 'hjelp', '{"s":"kvote","a":"torskekvoten"}'), ('user_01FN3', 'hjelp', '{"s":"kvote","a":"torskekvoten"}'), ('user_01FN3', 'hjelp', '{"s":"ord:sløy","a":"lasterommet-fullt"}'),
            ('user_01FN1', 'hjelp_mangler', '{"s":"bank"}'), ('user_01FN3', 'hjelp_mangler', '{"s":"bank"}')""")
        sql("""insert into public.events (player_id, kind, data, ts) values ('user_01FN1', 'hbs', '{"id":"gammel"}', now() - interval '20 weeks'),
            ('user_01FN1', 'hjelp', '{"s":"ord:lott","a":"lott"}', now() - interval '1 hour'), ('user_01FN1', 'hbs', '{"id":"lott"}', now() - interval '1 hour' + interval '300 milliseconds'),
            ('user_01FN1', 'hblink', '{"id":"hjemmel","ok":false}', now() - interval '2 hours')""")
        OVr = json.loads(sql("select public.admin_oppslag(8)", AD2, 'authenticated'))
        OVx = {'pl': sql("select public.admin_oppslag(8)", B, 'authenticated', expect_err=True), 'mfa': sql("select public.admin_oppslag(8)", AD1, 'authenticated', expect_err=True)}
        OVs = {x['id']: x for x in OVr.get('sider', [])}
        # (opened: lott 3 hbs, the hbs after «Les mer» inside the book, whose hjelp is not counted again, and the web link with ok; torskekvoten
        # and lasterommet-fullt only from the links outside the book; hjemmel's web link without ok came but opened nothing)
        print(ok(OVr.get('players') == 2 and OVs.get('lott', {}).get('n') == 5 and OVs['lott'].get('p') == 2 and OVs['lott'].get('ja') == 1 and OVs['lott'].get('nei') == 1 and OVs['lott'].get('lenke') == 1
                 and OVs.get('torskekvoten', {}).get('n') == 2 and OVs['torskekvoten'].get('p') == 2 and OVs.get('lasterommet-fullt', {}).get('n') == 1
                 and OVs.get('hjemmel', {}).get('del') == 1 and OVs['hjemmel'].get('n') == 1 and OVs['hjemmel'].get('lenke') == 1 and 'gammel' not in OVs and OVr.get('sok') == [{'q': 'hvor er seien', 'n': 2, 'p': 2, 'treff': 1.0}]
                 and {(x['s'], x['a'], x['n'], x['p']) for x in OVr.get('hjelp', [])} == {('kvote', 'torskekvoten', 2, 2), ('ord:sløy', 'lasterommet-fullt', 1, 1), ('ord:lott', 'lott', 1, 1)}
                 and OVr.get('mangler') == [{'s': 'bank', 'n': 2, 'p': 2}] and OVx['pl'][0] and OVx['mfa'][0]),
              "Håndboka as a reference work: pages read with «Fant svaret», the searches without an answer (one text whatever the case), the links and the grey «?»; only the admin with MFA reads it", OVr)
        # friends (20261009180000_friends.sql): a code, a request by code and by the hashed id, accepted both ways, the friend's boat
        # wherever it is and also when it went quiet long ago, no guest, no stranger reads, and either can end it
        sql("insert into public.players (id, guest) values ('user_01FRA', false), ('user_01FRB', false), ('user_01FRC', false) on conflict do nothing")
        A = {'sub': 'user_01FRA', 'role': 'authenticated'}; B = {'sub': 'user_01FRB', 'role': 'authenticated'}; C = {'sub': 'user_01FRC', 'role': 'authenticated'}; GU = {'sub': '33333333-3333-4333-8333-333333333333', 'role': 'authenticated'}
        hid = lambda p: sql("select left(md5('dsb' || '%s'), 10)" % p)
        FR = {}
        FR['codeA'] = sql("select public.friend_code()", A, 'authenticated'); FR['codeA2'] = sql("select public.friend_code()", A, 'authenticated')
        FR['guest'] = sql("select coalesce(public.friend_code(), 'null')", GU, 'authenticated') + '/' + sql("select public.friend_ask('%s')" % FR['codeA'], GU, 'authenticated')
        FR['self'] = sql("select public.friend_ask('%s')" % FR['codeA'], A, 'authenticated')
        FR['ask'] = sql("select public.friend_ask('%s')" % FR['codeA'].lower(), B, 'authenticated')
        gA = json.loads(sql("select public.friends_get()", A, 'authenticated')); FR['inA'] = [r['id'] for r in gA['in']] == [hid('user_01FRB')]
        FR['outB'] = [r['id'] for r in json.loads(sql("select public.friends_get()", B, 'authenticated'))['out']] == [hid('user_01FRA')]
        FR['yes'] = sql("select public.friend_answer('%s', true)" % hid('user_01FRB'), A, 'authenticated')
        FR['again'] = sql("select public.friend_ask('%s')" % hid('user_01FRA'), B, 'authenticated')
        # C asks A, A asks C back: that makes them friends without an answer
        FR['cross'] = sql("select public.friend_ask('%s')" % hid('user_01FRA'), C, 'authenticated') + '/' + sql("select public.friend_ask('%s')" % hid('user_01FRC'), A, 'authenticated')
        sql("delete from public.presence where player_id = 'user_01FRB'; insert into public.presence (player_id, boat, vtype, x, y, st, at) values ('user_01FRB', 'Havbris', 'trebat', 900, 300, 'port', now() - interval '3 days')")
        gA = json.loads(sql("select public.friends_get()", A, 'authenticated')); fb = [f for f in gA['friends'] if f['id'] == hid('user_01FRB')]
        FR['far'] = bool(fb) and fb[0]['boat'] == 'Havbris' and fb[0]['x'] == 900 and fb[0]['age'] > 200000 and len(gA['friends']) == 2 and gA['code'] == FR['codeA']
        FR['tables'] = sql("select * from public.friends", A, 'authenticated', expect_err=True)[0] and sql("select public.friend_who('%s')" % FR['codeA'], A, 'authenticated', expect_err=True)[0]
        FR['rm'] = sql("select public.friend_remove('%s')" % hid('user_01FRA'), B, 'authenticated')
        FR['after'] = len(json.loads(sql("select public.friends_get()", A, 'authenticated'))['friends'])
        print(ok(len(FR['codeA']) == 6 and FR['codeA'] == FR['codeA2'] and FR['guest'] == 'null/no' and FR['self'] == 'no' and FR['ask'] == 'ok' and FR['inA'] and FR['outB'] and FR['yes'] == 'ok'
                 and FR['again'] == 'already' and FR['cross'] == 'ok/friends' and FR['far'] and FR['tables'] and FR['rm'] == 'ok' and FR['after'] == 1),
              'friends: a lasting code, asked by code or boat, accepted (or asked both ways), the boat seen far away and long after, no guest, no table open, ended by either', FR)
        # shared catch marks (20261009200000_shared_marks.sql): to friends or the fiskarlag, seen by them and not by a stranger, five in four hours
        D = {'sub': 'user_01FRD', 'role': 'authenticated'}
        sql("insert into public.players (id, guest) values ('user_01FRD', false) on conflict do nothing")
        sql("select public.friend_ask('%s')" % hid('user_01FRC'), A, 'authenticated')   # A and C are friends again (C asked before)
        sql("select public.friend_ask('%s')" % hid('user_01FRA'), C, 'authenticated')
        SM = {}
        share = lambda who, sc, x: sql("select public.mark_share('%s', %s, 300, 32, '', null, null, 1.2)" % (sc, x), who, 'authenticated')
        SM['f'] = share(A, 'f', 900); SM['nolag'] = share(A, 'l', 901)
        sql("select public.lag_join('senjahopen')", A, 'authenticated'); sql("select public.lag_join('senjahopen')", D, 'authenticated')
        SM['l'] = share(A, 'l', 902)
        SM['bad'] = sql("select public.mark_share('f', 900, 300, 32, '<b>', null, null, null)", A, 'authenticated')
        SM['guest'] = sql("select public.mark_share('f', 900, 300, 32, '', null, null, null)", GU, 'authenticated')
        gC = json.loads(sql("select public.marks_get()", C, 'authenticated')); gD = json.loads(sql("select public.marks_get()", D, 'authenticated'))
        gB = json.loads(sql("select public.marks_get()", B, 'authenticated')); gA = json.loads(sql("select public.marks_get()", A, 'authenticated'))
        SM['seen'] = [[m['x'] for m in g] for g in (gC, gD, gB, gA)]
        SM['max'] = [share(A, 'f', 903 + i) for i in range(4)]
        sql("update public.shared_marks set at = now() - interval '5 hours' where x = 900")
        SM['old'] = [m['x'] for m in json.loads(sql("select public.marks_get()", C, 'authenticated'))]
        SM['table'] = sql("select * from public.shared_marks", A, 'authenticated', expect_err=True)[0]
        print(ok(SM['f'] == 'ok' and SM['nolag'] == 'nolag' and SM['l'] == 'ok' and SM['bad'] == 'no' and SM['guest'] == 'no' and SM['seen'] == [[900], [902], [], []]
                 and SM['max'] == ['ok', 'ok', 'ok', 'max'] and 900 not in SM['old'] and SM['table']),
              'shared catch marks: a friend sees the one to friends, a club member the one to the club, a stranger and the sharer none; five in four hours; gone after four hours; no table open', SM)
        # the guestbooks (20261009220000_guestbook.sql): sign once a day per place with a preset line, the boat's name with it, the book's
        # last rows and count, my places, no guest, no bad place, no table open
        sql("delete from public.presence where player_id = 'user_01FRA'; insert into public.presence (player_id, boat, vtype, x, y, st) values ('user_01FRA', 'Sjø<b>bris', 'trebat', 900, 300, 'port')")
        GB = {'a1': sql("select public.gb_sign('finnsnes', 2)", A, 'authenticated'), 'a2': sql("select public.gb_sign('finnsnes', 3)", A, 'authenticated'),
              'a3': sql("select public.gb_sign('rb12', -1)", A, 'authenticated'), 'b1': sql("select public.gb_sign('finnsnes', -1)", B, 'authenticated'),
              'bad': sql("select public.gb_sign('fin snes', 1)", A, 'authenticated'), 'badk': sql("select public.gb_sign('husoy', 40)", A, 'authenticated'),
              'guest': sql("select public.gb_sign('finnsnes', 1)", GU, 'authenticated')}
        bk = json.loads(sql("select public.gb_get('finnsnes')", C, 'authenticated'))
        GB['n'] = bk['n']; GB['rows'] = [(r['k'], r['boat'], r['me']) for r in bk['rows']]
        GB['mine'] = sorted(json.loads(sql("select public.gb_mine()", A, 'authenticated')))
        GB['table'] = sql("select * from public.guestbook", A, 'authenticated', expect_err=True)[0]
        print(ok(GB['a1'] == 'ok' and GB['a2'] == 'wait' and GB['a3'] == 'ok' and GB['b1'] == 'ok' and GB['bad'] == 'no' and GB['badk'] == 'no' and GB['guest'] == 'no'
                 and GB['n'] == 2 and GB['rows'] == [(-1, 'Havbris', False), (2, 'Sjøbbris', False)] and GB['mine'] == ['finnsnes', 'rb12'] and GB['table']),
              'guestbooks: once a day per place, a preset line and the boat (markup stripped), the book with its count, my places; no guest, no bad place or line, no table open', GB)
        # tuting and the phrases (20261009240000_hails.sql): the horn within 1 nm, a line within 5 nm, both boats fresh, once a minute per
        # boat; the other gets them with the sender's name, boat and whether they are friends; no guest, no table open
        sql("""delete from public.presence where player_id in ('user_01FRA', 'user_01FRB', 'user_01FRC');
          insert into public.presence (player_id, boat, vtype, x, y, st) values ('user_01FRA', 'Sjøbris', 'trebat', 900, 300, 'sailing'), ('user_01FRB', 'Havbris', 'trebat', 901.2, 300, 'sailing'),
            ('user_01FRC', 'Nordlys', 'trebat', 906, 300, 'fishing')""")
        H = {'horn': sql("select public.hail_send('%s', -1)" % hid('user_01FRB'), A, 'authenticated'), 'again': sql("select public.hail_send('%s', -1)" % hid('user_01FRB'), A, 'authenticated'),
             'hornFar': sql("select public.hail_send('%s', -1)" % hid('user_01FRC'), A, 'authenticated'), 'line5': sql("select public.hail_send('%s', 2)" % hid('user_01FRC'), A, 'authenticated'),
             'badk': sql("select public.hail_send('%s', 9)" % hid('user_01FRB'), C, 'authenticated'), 'self': sql("select public.hail_send('%s', 1)" % hid('user_01FRA'), A, 'authenticated'),
             'guest': sql("select public.hail_send('%s', 1)" % hid('user_01FRB'), GU, 'authenticated')}
        sql("update public.presence set at = now() - interval '5 minutes' where player_id = 'user_01FRB'")
        H['stale'] = sql("select public.hail_send('%s', 3)" % hid('user_01FRB'), C, 'authenticated')
        gB = json.loads(sql("select public.hails_get(0)", B, 'authenticated')); gC = json.loads(sql("select public.hails_get(0)", C, 'authenticated'))
        H['gotB'] = [(g['k'], g['boat'], g['fid'] == hid('user_01FRA'), g['friend']) for g in gB]; H['gotC'] = [(g['k'], g['friend']) for g in gC]
        H['since'] = json.loads(sql("select public.hails_get(%d)" % gB[-1]['id'], B, 'authenticated')) if gB else None
        H['table'] = sql("select * from public.hails", A, 'authenticated', expect_err=True)[0]
        print(ok(H['horn'] == 'ok' and H['again'] == 'wait' and H['hornFar'] == 'far' and H['line5'] == 'ok' and H['badk'] == 'no' and H['self'] == 'no' and H['guest'] == 'no' and H['stale'] == 'far'
                 and H['gotB'] == [(-1, 'Sjøbris', True, False)] and H['gotC'] == [(2, True)] and H['since'] == [] and H['table']),
              'hails: the horn within 1 nm and a line within 5 nm of a fresh boat, once a minute; the other gets the sender, the boat and the friendship; no guest, no table open', H)
        # towing between players (20261009260000_tows.sql): an ask seen near and not far, taken once, hooked only within 200 m, done in a
        # harbour with the game's pay at most once a day for the same player; a guest can do nothing; no table open
        sql("""delete from public.presence where player_id in ('user_01FRA', 'user_01FRB', 'user_01FRC', 'user_01FRD');
          insert into public.presence (player_id, boat, vtype, x, y, st) values ('user_01FRA', 'Sjøbris', 'trebat', 900, 300, 'out'), ('user_01FRB', 'Havbris', 'trebat', 905, 300, 'sailing'),
            ('user_01FRC', 'Nordlys', 'trebat', 990, 300, 'sailing')""")
        T = {}
        tid = int(sql("select public.tow_ask(900, 300)", A, 'authenticated'))
        T['seenB'] = [o['id'] for o in json.loads(sql("select public.tow_open(905, 300, 55)", B, 'authenticated'))] == [tid]
        T['farC'] = json.loads(sql("select public.tow_open(990, 300, 55)", C, 'authenticated')) == []
        T['ownA'] = json.loads(sql("select public.tow_open(900, 300, 55)", A, 'authenticated')) == []
        T['guest'] = sql("select coalesce(public.tow_ask(1, 1)::text, 'null')", GU, 'authenticated') + '/' + sql("select public.tow_take(%d)" % tid, GU, 'authenticated')
        T['take'] = sql("select public.tow_take(%d)" % tid, B, 'authenticated'); T['take2'] = sql("select public.tow_take(%d)" % tid, D, 'authenticated')
        T['hookFar'] = sql("select public.tow_hook(%d)" % tid, B, 'authenticated')
        sql("update public.presence set x = 900.1, at = now() where player_id = 'user_01FRB'")
        T['hook'] = sql("select public.tow_hook(%d)" % tid, B, 'authenticated')
        mA = json.loads(sql("select public.tow_mine()", A, 'authenticated')); T['mineA'] = [mA['role'], mA['st'], mA['other']['boat']]
        T['bad'] = json.loads(sql("select public.tow_done(%d, 'fin snes')" % tid, B, 'authenticated'))['ok']
        T['done'] = json.loads(sql("select public.tow_done(%d, 'finnsnes')" % tid, B, 'authenticated'))
        mA = json.loads(sql("select public.tow_mine()", A, 'authenticated')); T['mineA2'] = [mA['st'], mA['port']]
        # the same pair again the same day: done, but not paid
        t2 = int(sql("select public.tow_ask(900, 300)", A, 'authenticated')); sql("select public.tow_take(%d)" % t2, B, 'authenticated'); sql("select public.tow_hook(%d)" % t2, B, 'authenticated')
        T['done2'] = json.loads(sql("select public.tow_done(%d, 'finnsnes')" % t2, B, 'authenticated'))
        # a helper gives it back: open again
        t3 = int(sql("select public.tow_ask(900, 300)", A, 'authenticated')); sql("select public.tow_take(%d)" % t3, B, 'authenticated'); sql("select public.tow_cancel(%d)" % t3, B, 'authenticated')
        T['back'] = [o['id'] for o in json.loads(sql("select public.tow_open(905, 300, 55)", B, 'authenticated'))] == [t3]
        T['table'] = sql("select * from public.tows", A, 'authenticated', expect_err=True)[0]
        print(ok(T['seenB'] and T['farC'] and T['ownA'] and T['guest'] == 'null/no' and T['take'] == 'ok' and T['take2'] == 'taken' and T['hookFar'] == 'far' and T['hook'] == 'ok'
                 and T['mineA'] == ['needer', 'tow', 'Havbris'] and T['bad'] is False and T['done'] == {'ok': True, 'pay': True} and T['mineA2'] == ['done', 'finnsnes']
                 and T['done2'] == {'ok': True, 'pay': False} and T['back'] and T['table']),
              'towing between players: an ask seen near, taken once, hooked within 200 m, done in a harbour, paid once a day for the same player, handed back; no guest, no table open', T)
        # B4 (02.11.2026, supabase/migrations/20261102120000_register.sql): the closed group's register is one for all players: a right
        # bought by one is gone from the NPC owners for the others; refused when none is left; a holder who neither lands nor buys for
        # 90 days gives the place back; the world brings the register, the open group's active players and the others' catch per group;
        # the stock comes from the server only when the admin turns it on; only the admin with the second factor reaches the switches
        G = {}; wg = lambda who: json.loads(sql("select public.world_get(0, 2025, 1000)", who, 'authenticated'))
        G['r0'] = wg(A)['reg']['h9']
        G['a1'] = json.loads(sql("select public.reg_take('h9')", A, 'authenticated'))['h9']
        G['b1'] = json.loads(sql("select public.reg_take('h9')", B, 'authenticated'))['h9']
        G['seenA'] = wg(A)['reg']['h9']; G['seenB'] = wg(B)['reg']['h9']
        sql("update public.reg_rights set total = 1 where id = 'h20'")
        G['last'] = json.loads(sql("select public.reg_take('h20')", A, 'authenticated'))['h20']
        G['full'] = sql("select public.reg_take('h20')", B, 'authenticated', expect_err=True)
        G['bad'] = sql("select public.reg_take('h99')", A, 'authenticated', expect_err=True)[0]
        # B has neither landed nor bought for 100 days: the place goes back
        sql("update public.reg_held set at = now() - interval '100 days' where player_id = '%s'; update public.landings set at = now() - interval '100 days' where player_id = '%s'" % (B['sub'], B['sub']))
        G['idle'] = wg(A)['reg']['h9']
        G['freed'] = json.loads(sql("select public.reg_free('h9')", A, 'authenticated'))['h9']
        W = wg(A); G['keys'] = sorted(k for k in ('reg', 'open_boats', 'grp', 'stock') if k in W); G['stockOff'] = W['stock'] is None
        G['cfgA'] = sql("select public.admin_cfg_set('stock_server', 'true')", A, 'authenticated', expect_err=True)[0]
        G['cfg1'] = sql("select public.admin_cfg_set('stock_server', 'true')", AD1, 'authenticated', expect_err=True)[0]
        sql("select public.admin_cfg_set('stock_server', 'true')", AD2, 'authenticated')
        G['cfgBad'] = sql("select public.admin_cfg_set('share_limit', '7')", AD2, 'authenticated', expect_err=True)[0]
        sql("select public.admin_stock_set('torsk', 2028, 400000, 330000, 320000)", AD2, 'authenticated')
        G['stockOn'] = wg(B)['stock']
        G['shareA'] = sql("select public.admin_share(2025)", A, 'authenticated', expect_err=True)[0]
        SH = json.loads(sql("select public.admin_share(2025)", AD2, 'authenticated')); G['share'] = sorted(SH.keys())
        G['tables'] = all(sql("select * from public.%s" % t, A, 'authenticated', expect_err=True)[0] for t in ('reg_held', 'reg_rights', 'world_cfg', 'world_stock'))
        print(ok(G['r0'] == 200 and G['a1'] == 199 and G['b1'] == 198 and G['seenA'] == G['seenB'] == 198),
              'the register is one for all: 200 NPC owners at 9-9.9 m, 199 after a purchase by one account and 198 after the other, the same seen by both', G)
        print(ok(G['last'] == 0 and G['full'][0] and 'no owner left' in G['full'][1] and G['bad']), 'refused when no NPC owner is left at that length, and for a length the game does not sell')
        print(ok(G['idle'] == 199 and G['freed'] == 200), 'a holder idle for 90 days gives the place back, and a right sold goes back to the NPCs')
        print(ok(G['keys'] == ['grp', 'open_boats', 'reg', 'stock'] and G['stockOff'] and G['stockOn'] == [['torsk', 2028, 400000, 330000, 320000]]),
              'the world brings the register, the open group\'s active players and the others\' catch per group; the stock only when the admin has turned it on')
        print(ok(G['cfgA'] and G['cfg1'] and G['cfgBad'] and G['shareA'] and G['share'] == ['cfg', 'grp', 'open_boats', 'reg', 'reg_total', 'stock'] and G['tables']),
              'only the admin with the second factor turns the switches and sees the share; no player reads the tables')
        # H1 of the ocean step (03.11.2026, 20261103180000_havkonsesjon.sql): the ocean permits are in the same register, as many as in life; one bought is gone for everybody, and a permit the game does not have is refused
        H1 = {'tral': json.loads(sql("select public.reg_take('tral')", A, 'authenticated'))['tral'], 'seen': wg(B)['reg'], 'bad': sql("select public.reg_take('reke')", A, 'authenticated', expect_err=True)[0]}
        H1['back'] = json.loads(sql("select public.reg_free('tral')", A, 'authenticated'))['tral']
        print(ok(H1['tral'] == 34 and H1['seen'].get('tral') == 34 and H1['seen'].get('konv') == 26 and H1['seen'].get('rnot') == 69 and H1['seen'].get('krab') == 30 and H1['bad'] and H1['back'] == 35),
              'the ocean permits in the shared register, as many as in life: 35 trawl permits (20261223180000_tral_35.sql), 34 after one is bought (seen by the other account), 26 conventional, 69 purse seine, 30 snow crab (20261106120000_snokrabbe_30.sql); back to 35 when sold', {k: H1[k] for k in ('tral', 'bad', 'back')})
        # whose gear it is (02.11.2026, 20261102130000_gear_owner.sql): gear_near2 gives B's sets to A with B's player name and boat, never
        # A's own, and gear_near still gives them with nothing of the owner
        sql("select public.gear_put('[[\"g1\", \"garn\", 900.1, 300.1, 900.3, 300.1]]'::jsonb)", B, 'authenticated')
        sql("delete from public.presence where player_id = '%s'; insert into public.presence (player_id, boat, vtype, x, y, st) values ('%s', 'Havbris', 'trebat', 900, 300, 'port')" % (B['sub'], B['sub']))
        g2 = json.loads(sql("select public.gear_near2(900, 300, 5)", A, 'authenticated')); g1 = json.loads(sql("select public.gear_near(900, 300, 5)", A, 'authenticated'))
        own = json.loads(sql("select public.gear_near2(900, 300, 5)", B, 'authenticated'))
        mine = [q for q in g2 if q[0] == 'garn' and abs(q[1] - 900.1) < 1e-3]; nmB = sql("select coalesce((select name from public.names where player_id = '%s' and removed_at is null), '')" % B['sub']).strip()
        print(ok(len(mine) == 1 and mine[0][5] == nmB and mine[0][6] == 'Havbris' and all(len(q) == 5 for q in g1) and not any(abs(q[1] - 900.1) < 1e-3 for q in own)),
              'gear_near2 gives the others\' sets with the owner\'s player name and boat, never your own; gear_near still has nothing of the owner', (mine, nmB, len(g1), len(own)))
        # the admin told at once (20261102150000_err_alert.sql): the first look starts the cursor; a new message and three crashes give one
        # push to the admin with a subscription; within half an hour no other, and the cursor waits; then the next; no player runs it
        E = {}
        adm = sql("select id from public.players order by id limit 1")
        sql("update public.players set game_admin = true where id = '%s'; insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.test/adm', '%s', 'k', 'a', 'no') on conflict do nothing" % (adm, adm))
        E['first'] = sql("select public.err_alert()")
        sql("insert into public.errors (msg, src) values ('errtest ny 1282 feil', 'x'), ('Krasj: siden stoppet mens den var på skjermen · 3d', 'crash'), ('Krasj: siden stoppet mens den var på skjermen · 3d', 'crash'), ('Krasj: siden stoppet mens den var på skjermen · kart', 'crash'), ('TypeError: x', 'view3d.js:5')")
        E['one'] = sql("select public.err_alert()")
        E['body'] = sql("select replace(body, E'\\n', ' | ') from public.push_queue where tag = 'dsb-err' and player_id = '%s' order by id desc limit 1" % adm)
        sql("insert into public.errors (msg, src) values ('errtest annen', 'x')")
        E['wait'] = sql("select public.err_alert()")
        sql("update public.push_state set v = v - 3600 where k = 'err_alert_at'")
        E['next'] = sql("select public.err_alert()"); E['body2'] = sql("select replace(body, E'\\n', ' | ') from public.push_queue where tag = 'dsb-err' order by id desc limit 1")
        sql("insert into public.errors (msg, src) values ('errtest ny 999 feil', 'x')"); sql("update public.push_state set v = v - 3600 where k = 'err_alert_at'")
        E['same'] = sql("select public.err_alert()")
        E['anon'] = sql("select public.err_alert()", {}, 'anon', expect_err=True)[0]; E['pl'] = sql("select public.err_alert()", A, 'authenticated', expect_err=True)[0]
        sql("update public.players set game_admin = false where id = '%s'; delete from public.push_subs where endpoint = 'https://push.test/adm'; delete from public.push_queue where tag = 'dsb-err'" % adm)
        print(ok(E['first'] == '0' and E['one'] == '1' and '«errtest ny 1282 feil»' in E['body'] and 'nye feil' in E['body'] and 'krasj' not in E['body'] and 'TypeError: x' not in E['body']
                 and E['wait'] == '0' and E['next'] == '1' and 'errtest annen' in E['body2'] and E['same'] == '0' and E['anon'] and E['pl']),
              'a new error pushes the admin once, never a known one (three crashes alone no longer: the rate decides, below); half an hour between, nothing lost; numbers do not make a message new; no player runs it', E)
        # the crashes go on the rate (20261213170000_err_alert_rate.sql): at least 5 in the last hour and twice as many per hour of play
        # as the seven days before; a month ahead (AT), so nothing else in the table is in the windows
        K = {}
        AT = "(now() + interval '30 days')"
        CR = "'Krasj: siden stoppet mens den var på skjermen · 3d', 'crash'"
        try:
            sql("update public.players set game_admin = true where id = '%s'; insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.test/adm', '%s', 'k', 'a', 'no') on conflict do nothing" % (adm, adm))
            sql("insert into public.sessions (id, player_id, started_at, last_beat) values ('00000000-0000-4000-8000-0000000c4a51', '%s', %s - interval '8 days', %s)" % (adm, AT, AT))
            K['play'] = sql("select round(public.err_play_h(%s - interval '1 hour', %s), 2) || '/' || round(public.err_play_h(%s - interval '7 days', %s - interval '1 hour'), 2)" % (AT, AT, AT, AT))
            sql("delete from public.push_state where k like 'err_alert_at%'; delete from public.push_queue where tag = 'dsb-err'")
            sql("insert into public.errors (msg, src, ts) select %s, %s - interval '10 minutes' from generate_series(1, 4)" % (CR, AT))
            K['four'] = sql("select public.err_alert(%s)" % AT)
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src, ts) values (%s, %s - interval '5 minutes')" % (CR, AT))
            K['five'] = sql("select public.err_alert(%s)" % AT)
            K['body'] = sql("select coalesce((select replace(body, E'\n', ' | ') from public.push_queue where tag = 'dsb-err' order by id desc limit 1), '')")
            # exactly twice the week's rate (8 an hour against 668 in 167 hours) pushes; just under (9 against 753) does not
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src, ts) select %s, %s - interval '3 days' from generate_series(1, 668)" % (CR, AT))
            sql("insert into public.errors (msg, src, ts) select %s, %s - interval '2 minutes' from generate_series(1, 3)" % (CR, AT))
            K['twice'] = sql("select public.err_alert(%s)" % AT)
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src, ts) select %s, %s - interval '3 days' from generate_series(1, 85)" % (CR, AT))
            sql("insert into public.errors (msg, src, ts) values (%s, %s - interval '1 minute')" % (CR, AT))
            K['usual'] = sql("select public.err_alert(%s)" % AT)
            K['anon'] = sql("select public.err_play_h(now(), now())", {}, 'anon', expect_err=True)[0]
        except RuntimeError as e:
            K['err'] = str(e)[:200]
        finally:
            sql("delete from public.errors where ts > now() + interval '20 days'; delete from public.sessions where id = '00000000-0000-4000-8000-0000000c4a51'")
            sql("update public.players set game_admin = false where id = '%s'; delete from public.push_subs where endpoint = 'https://push.test/adm'; delete from public.push_queue where tag = 'dsb-err'" % adm)
        print(ok(K.get('play') == '1.00/167.00' and K.get('four') == '0' and K.get('five') == '1' and K.get('body', '').startswith('5 krasj siste time: 500 per 100 spilletimer, vanlig 0')
                 and K.get('twice') == '1' and K.get('usual') == '0' and K.get('anon')),
              'crashes push only on a rate: 4 in the hour no, 5 against a quiet week yes (with the rate and the usual), exactly twice the week\'s rate yes, just under no; the hours of play from start to last beat; no player reads them', K)
        # L1d, the error alert (20261110190000_err_kanal_uptime.sql): the page's channel is kept with the error (meta.ch, and an older
        # page without it still gets through); an error from the test edition pushes with «[test]» first and never at night (23-07
        # Norwegian time: the cursor waits and it is told at seven), at most one each half hour as before, and the production's alert
        # is as it was; «Spillet hang i N s» pushes each time, «kom tilbake» not by itself. Down: two misses in a row (pg_net behind a
        # stand-in, the test has no net) give «svarer ikke», the answer after gives «oppe igjen», the relay is up on a 404, and the
        # test edition is never told at night.
        L = {}
        try:
            DAY, NIGHT, MORN = "'2026-11-12 12:00+01'", "'2026-11-12 23:30+01'", "'2026-11-13 07:05+01'"
            sql("update public.players set game_admin = true where id = '%s'; insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.test/adm', '%s', 'k', 'a', 'no') on conflict do nothing" % (adm, adm))
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("select public.tm_error('l1d fra test', 'x', '', '{\"ch\":\"test\",\"version\":\"v1\"}')", {}, 'anon'); sql("select public.tm_error('l1d uten kanal', 'x', '', '{\"version\":\"v1\"}')", {}, 'anon')
            sql("select public.tm_error('l1d rar kanal', 'x', '', '{\"ch\":\"<b>hei\"}')", {}, 'anon')
            L['ch'] = sql("select string_agg(coalesce(ch, '-'), ',' order by id) from public.errors where msg like 'l1d %'")
            L['first'] = sql("select public.err_alert(%s)" % DAY)   # (the test edition's cursor was started by the migration: its first error is told)
            sql("delete from public.push_queue where tag like 'dsb-err%'; delete from public.push_state where k like 'err_alert_at%'")
            q = lambda tag: sql("select coalesce((select title || ' / ' || replace(body, E'\\n', ' | ') from public.push_queue where tag = '%s' order by id desc limit 1), '')" % tag)
            nq = lambda tag: int(sql("select count(*) from public.push_queue where tag = '%s'" % tag))
            sql("insert into public.errors (msg, src, ch) values ('l1d ny testfeil', 'x', 'test')")
            L['night'] = sql("select public.err_alert(%s)" % NIGHT); L['night_q'] = nq('dsb-err-test')
            L['morn'] = sql("select public.err_alert(%s)" % MORN); L['test'] = q('dsb-err-test')
            sql("insert into public.errors (msg, src, ch) values ('l1d enda en testfeil', 'x', 'test'), ('l1d ny i produksjon', 'x', null)")
            L['half'] = sql("select public.err_alert(%s::timestamptz + interval '10 minutes')" % MORN); L['prod'] = q('dsb-err'); L['half_test'] = nq('dsb-err-test')
            L['later'] = sql("select public.err_alert(%s::timestamptz + interval '40 minutes')" % MORN); L['test2'] = q('dsb-err-test')
            # the production at night is told as before
            sql("insert into public.errors (msg, src) values ('l1d natt i produksjon', 'x')")
            L['prod_night'] = sql("select public.err_alert(%s::timestamptz + interval '1 day')" % NIGHT); L['prod_night_q'] = q('dsb-err')
            # a hang from the watchdog: told each time, the return alone not
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src) values ('Spillet hang i 15 s · kart · sailing', 'watchdog')"); L['hang1'] = sql("select public.err_alert(%s)" % DAY)
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src) values ('Spillet hang i 16 s · kart · sailing', 'watchdog')"); L['hang2'] = sql("select public.err_alert(%s)" % DAY); L['hang_q'] = q('dsb-err')
            sql("delete from public.push_state where k like 'err_alert_at%'")
            sql("insert into public.errors (msg, src) values ('Spillet hang i 57 s, kom tilbake · 3d · fishing', 'watchdog')"); L['back'] = sql("select public.err_alert(%s)" % DAY)   # (a shape never seen before)
            L['anon'] = sql("select public.err_alert()", {}, 'anon', expect_err=True)[0]; L['pl'] = sql("select public.err_alert()", A, 'authenticated', expect_err=True)[0]
            print(ok(L['ch'] == 'test,-,-' and L['first'] == '2'), 'the error keeps the channel the page says (test), nothing for the production or for anything else; the first error from the test edition is told', (L['ch'], L['first']))
            print(ok(L['night'] == '0' and L['night_q'] == 0 and L['morn'] == '1' and L['test'].startswith('[test] Feil i spillet / ') and 'l1d ny testfeil' in L['test']),
                  'an error from the test edition pushes with «[test]» first, never between 23 and 07: the cursor waits and it is told at seven', (L['night'], L['night_q'], L['morn'], L['test']))
            print(ok(L['half'] == '1' and L['prod'].startswith('Feil i spillet / ') and 'l1d ny i produksjon' in L['prod'] and 'testfeil' not in L['prod'] and L['half_test'] == 1
                     and L['later'] == '1' and 'l1d enda en testfeil' in L['test2']),
                  'at most one push each half hour for each edition, nothing lost; the production\'s alert has no «[test]» and nothing from the test edition', (L['half'], L['prod'], L['half_test'], L['later'], L['test2']))
            print(ok(L['prod_night'] == '1' and 'l1d natt i produksjon' in L['prod_night_q']), 'the production is told at night as before', (L['prod_night'], L['prod_night_q']))
            print(ok(L['hang1'] == '1' and L['hang2'] == '1' and 'Alvorlig: Spillet hang i 16 s' in L['hang_q'] and L['back'] == '0' and L['anon'] and L['pl']),
                  '«Spillet hang i N s» pushes each time (a grave one), «kom tilbake» not by itself; no player runs err_alert', (L['hang1'], L['hang2'], L['hang_q'], L['back']))
            # down, with pg_net behind a stand-in: http_get gives an id, and the test writes the answers
            sql("""create schema if not exists net; create sequence if not exists net.seq;
                   create table if not exists net._http_response (id bigint primary key, status_code int, timed_out boolean, error_msg text);
                   create or replace function net.http_get(url text, params jsonb default '{}', headers jsonb default '{}', timeout_milliseconds int default 5000) returns bigint language sql as $f$ select nextval('net.seq') $f$;""")
            def answer(prod, rt, test, com=200):   # the answers to the questions asked last: a status, or None for no answer (timed out)
                for site, st in (('prod', prod), ('rt', rt), ('test', test), ('com', com)):
                    sql("insert into net._http_response (id, status_code, timed_out, error_msg) select req, %s, %s, %s from public.uptime where site = '%s' and req is not null on conflict do nothing"
                        % ('null' if st is None else st, 'true' if st is None else 'false', "'timeout'" if st is None else 'null', site))
            tick = lambda at: sql("select public.uptime_tick(%s)" % at)
            ups = lambda: sql("select coalesce(string_agg(title, ' ; ' order by id), '') from public.push_queue where tag like 'dsb-up-%'")
            U = {'ask': tick(DAY)}; U['sites'] = sql("select string_agg(site || ':' || (req is not null), ',' order by site) from public.uptime")
            answer(200, 404, 200); U['up'] = tick(DAY)
            answer(None, 404, 200); U['miss1'] = tick(DAY); U['q1'] = ups()
            answer(502, 404, 200); U['miss2'] = tick(DAY); U['q2'] = ups()
            answer(None, 404, 200); U['miss3'] = tick(DAY); U['q3'] = ups()
            answer(200, 404, 200); U['back'] = tick(DAY); U['q4'] = ups()
            sql("delete from public.push_queue where tag like 'dsb-up-%'")
            answer(200, 502, 200); tick(DAY); answer(200, 502, 200); U['rt'] = tick(DAY); U['q_rt'] = ups()
            answer(200, 404, 200); tick(DAY); sql("delete from public.push_queue where tag like 'dsb-up-%'")
            # the test edition: down in the night says nothing; still down at seven: told then, with «[test]» first
            answer(200, 404, None); tick(NIGHT); answer(200, 404, None); U['t_night'] = tick(NIGHT); U['q_night'] = ups()
            answer(200, 404, None); U['t_morn'] = tick(MORN); U['q_morn'] = ups()
            answer(200, 404, 200); U['t_back'] = tick(MORN); U['q_back'] = ups()
            # down and up again within the night: nothing at all
            sql("delete from public.push_queue where tag like 'dsb-up-%'")
            answer(200, 404, None); tick(NIGHT); answer(200, 404, None); tick(NIGHT); answer(200, 404, 200); tick(NIGHT); answer(200, 404, 200); U['t_quiet'] = tick(MORN); U['q_quiet'] = ups()
            # no answer row at all (pg_net not running): neither up nor down
            sql("delete from public.push_queue where tag like 'dsb-up-%'"); tick(DAY); tick(DAY); U['none'] = tick(DAY); U['q_none'] = ups()
            U['anon'] = sql("select public.uptime_tick()", {}, 'anon', expect_err=True)[0]; U['tab'] = sql("select count(*) from public.uptime", A, 'authenticated', expect_err=True)[0]
            # The Cold Blue's own address (20261211170000_uptime_com.sql): down on its own while detstorebla.no answers
            sql("delete from public.push_queue where tag like 'dsb-up-%'")
            answer(200, 404, 200, None); tick(DAY); answer(200, 404, 200, None); U['com'] = tick(DAY); U['q_com'] = ups()
            answer(200, 404, 200); tick(DAY)
            print(ok(U['ask'] == '0' and U['sites'] == 'com:true,prod:true,rt:true,test:true' and U['up'] == '0' and U['miss1'] == '0' and U['q1'] == ''
                     and U['miss2'] == '1' and U['q2'] == 'detstorebla.no svarer ikke' and U['miss3'] == '0' and U['q3'] == U['q2']
                     and U['back'] == '1' and U['q4'] == 'detstorebla.no svarer ikke ; detstorebla.no er oppe igjen'),
                  'down: one miss says nothing, two in a row (no answer, or a 502) push «svarer ikke» once, and the answer after pushes «oppe igjen»', U)
            print(ok(U['rt'] == '1' and U['q_rt'] == 'Sanntidsreléet på detstorebla.no svarer ikke'), 'the relay is up on its own 404 without a ticket, and down on Caddy\'s 502', (U['rt'], U['q_rt']))
            print(ok(U['t_night'] == '0' and U['q_night'] == '' and U['t_morn'] == '1' and U['q_morn'] == '[test] test.detstorebla.no svarer ikke'
                     and U['t_back'] == '1' and U['q_back'].endswith('[test] test.detstorebla.no er oppe igjen') and U['t_quiet'] == '0' and U['q_quiet'] == ''),
                  'the test edition: «[test]» first, never a push between 23 and 07 (told at seven if it still holds, nothing when it came back in the night)', (U['t_night'], U['q_night'], U['q_morn'], U['q_back'], U['q_quiet']))
            print(ok(U['none'] == '0' and U['q_none'] == '' and U['anon'] and U['tab']), 'no answer row at all (pg_net not running) is neither up nor down; no player runs uptime_tick or reads the table', (U['none'], U['q_none']))
            print(ok(U['com'] == '1' and U['q_com'] == 'thecoldbluegame.com svarer ikke'), 'thecoldbluegame.com is watched on its own: down there while detstorebla.no answers pushes «thecoldbluegame.com svarer ikke»', (U['com'], U['q_com']))
        except Exception as e:
            print('FEIL', 'L1d, the error alert with the channel, the night and down (20261110190000_err_kanal_uptime.sql)', str(e)[:400], L)
        sql("update public.players set game_admin = false where id = '%s'; delete from public.push_subs where endpoint = 'https://push.test/adm'; delete from public.push_queue where tag like 'dsb-err%%' or tag like 'dsb-up-%%'" % adm)
        # Ø6 ryddejobbene (20261105150000_rydd.sql), last, so the ceilings stop nothing above. Funn 9: without a sign-in the errors and the
        # frame rate stop at a ceiling that grows with the active players; an event's data is kept to 4 000 bytes. Funn 10: a guest's berth gives way to an account and is not shown to it. Funn 12: anon runs only what it should.
        PY = {'sub': 'user_01RYD', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", PY, 'authenticated'); sql("select public.tm_consent(true, 1990)", PY, 'authenticated')
        cnt = lambda q: int(sql("select count(*) from " + q))
        RY = {'act': int(sql("select public.tm_active()"))}; a_ = RY['act']
        e0m, e0h = cnt("public.errors where ts > now() - interval '1 minute'"), cnt("public.errors where ts > now() - interval '1 hour'")
        sql("select count(*) from (select public.tm_error('flood ' || g, 's', '', '{}') from generate_series(1, 400) g) z", {}, 'anon')
        RY['err'] = [cnt("public.errors where msg like 'flood %'"), max(0, min(30 + a_ - e0m, 200 + 20 * a_ - e0h))]
        p0 = cnt("public.perf where ts > now() - interval '1 hour'"); NP = 1200 + 60 * a_
        sql("select count(*) from (select public.tm_perf(30, 20, 0, '{}') from generate_series(1, %d) g) z" % NP, {}, 'anon')
        RY['perf'] = [cnt("public.perf where ts > now() - interval '1 hour'") - p0, max(0, min(NP, 500 + 60 * a_ - p0))]
        sid3 = '33333333-3333-4333-8333-333333333333'
        sql("""select public.tm_batch('%s', '{}', 10, ('[{"k":"big","t":%d,"d":{"x":"' || repeat('y', 5000) || '"}},{"k":"small","t":%d,"d":{"x":1}}]')::jsonb, false, null)"""
            % (sid3, int(time.time() * 1000), int(time.time() * 1000)), PY, 'authenticated')
        RY['ev'] = sql("select string_agg(kind || '=' || data::text, ' ' order by kind) from public.events where session_id = '%s'" % sid3)
        sql("select public.berth_put('h_ry:k1:0', 'h_ry', 'v1', 900, 300, 0, 10, 3)", G2, 'authenticated')
        RY['bSeen'] = [len(json.loads(sql("select public.berth_get('h_ry')", who, 'authenticated'))) for who in (G2, PY)]
        RY['bTake'] = sql("select public.berth_put('h_ry:k1:0', 'h_ry', 'v2', 900, 300, 0, 10, 3)", PY, 'authenticated')
        RY['bBack'] = sql("select public.berth_put('h_ry:k1:0', 'h_ry', 'v1', 900, 300, 0, 10, 3)", G2, 'authenticated')
        # the queue at the plants (20261107120000_landing_q.sql, K2): one place at 'p_ko': the first goes, the second waits behind her with
        # a wait of about her landing, the third behind both; the first's end frees the place for the second; a wait not renewed in a
        # minute is gone (seen set back); land_look counts them; anon runs none of it
        KO = {}
        KO['g1'] = json.loads(sql("select public.land_begin('p_ko', 500, 600, 1)", PY, 'authenticated'))
        KO['w2'] = json.loads(sql("select public.land_begin('p_ko', 300, 600, 1)", G2, 'authenticated'))
        KO['w3'] = json.loads(sql("select public.land_begin('p_ko', 300, 600, 1)", A, 'authenticated'))
        KO['look'] = json.loads(sql("select public.land_look(array['p_ko', 'p_other'])", A, 'authenticated'))
        sql("select public.land_end()", PY, 'authenticated')
        KO['g2'] = json.loads(sql("select public.land_begin('p_ko', 300, 600, 1)", G2, 'authenticated'))
        sql("update public.landing_q set seen = now() - interval '2 minutes' where player_id = '%s'" % A['sub'])
        KO['w3gone'] = json.loads(sql("select public.land_look(array['p_ko'])", G2, 'authenticated'))
        KO['two'] = json.loads(sql("select public.land_begin('p_two', 300, 600, 2)", A, 'authenticated'))
        KO['anon'] = sql("select public.land_begin('p_ko', 1, 60, 1)", {}, 'anon', expect_err=True)
        sql("select public.land_end()", G2, 'authenticated'); sql("select public.land_end()", A, 'authenticated')
        print(ok(KO['g1'].get('go') is True and KO['w2'].get('go') is False and KO['w2'].get('ahead') == 0 and KO['w2'].get('active') == 1 and 0 < KO['w2'].get('wait_s', 0) <= 600
                 and KO['w3'].get('go') is False and KO['w3'].get('ahead') == 1 and KO['w3'].get('wait_s', 0) > 600
                 and KO['look'] == [{'port': 'p_ko', 'active': 1, 'waiting': 2}] and KO['g2'].get('go') is True
                 and KO['w3gone'] == [{'port': 'p_ko', 'active': 1, 'waiting': 0}] and KO['two'].get('go') is True and KO['anon'][0]),
              "the queue at the plants: the first lands, the next wait in order with a wait of about a landing each, the place frees at land_end, a wait a page stopped renewing is gone, land_look counts, anon is refused (K2)", KO)
        # boat sales between players at Kystmegleren (20261107140000_broker.sql, B1–B8): the limits on the start and buy-now prices against
        # the boat's value and the type's price, three listings a player, the bids with 2 % steps and the money bound and released in the
        # ledger, buy-now, the settlement (the winner gets the boat, the seller the price less 5 %, an unsold boat back), cancelling only
        # without bids, the right moving in the register, the wish's push, a deleted seller, the cash check, and guests and anon refused
        MB = {}
        S1 = {'sub': 'user_01MS1', 'role': 'authenticated'}; K1 = {'sub': 'user_01MK1', 'role': 'authenticated'}; K2 = {'sub': 'user_01MK2', 'role': 'authenticated'}; S2 = {'sub': 'user_01MS2', 'role': 'authenticated'}
        for who in (S1, K1, K2, S2): sql("select public.tm_hello('{}')", who, 'authenticated')
        sql("select public.tm_consent(true, 1990)", S1, 'authenticated')
        sql("insert into public.saves (player_id, data, saved_at, summary) values ('user_01MK1', 'x', now(), '{\"cash\":100000}'), ('user_01MS1', 'x', now(), '{\"cash\":0}') on conflict (player_id) do update set summary = excluded.summary")
        sql("insert into public.reg_held (player_id, id) values ('user_01MS1', 'h9') on conflict do nothing")
        VES = lambda nm, lic='null': "'{\"type\":\"sjark\",\"name\":\"%s\",\"engH\":1200,\"equip\":{\"vhf\":true},\"lic\":%s,\"pgear\":{\"nets\":[1]},\"at\":\"Myre\"}'" % (nm, lic)
        def sqle(q, claims, role):   # the whole error (sql() keeps only its last 200 characters, which the PL/pgSQL context can fill)
            pre = "set role %s; set request.jwt.claims = '%s'; " % (role, json.dumps(claims))
            pp = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-qAt', '-c', pre + q)
            return (pp.returncode != 0, pp.stderr)
        put = lambda who, vid, start, buynow='null', hours=24, value=1000000, lic_kr=0, ves=None: sqle(
            "select public.listing_put('%s', %s, %d, %d, %d, %s, %d, 'p_yard', 800, 300, 'Testrederi')" % (vid, ves or VES('Havbris ' + vid), value, lic_kr, start, buynow, hours), who, 'authenticated')
        err = lambda r: (r[1].split('ERROR:')[1].strip().split('\n')[0] if r[0] else 'ok')
        MB['lim'] = [err(put(S1, 'v9', 399999)), err(put(S1, 'v9', 500000, 1600001)), err(put(S1, 'v9', 500000, 500000)), err(put(S1, 'v9', 500000, hours=2)),
                     err(put(S1, 'v9', 500000, value=5000000)), err(put(S1, 'v9', 2000001, value=1250000)), err(put(G2, 'v9', 500000)),
                     err(put(S1, 'v9', 500000, ves="'{\"type\":\"autoliner\",\"name\":\"X\"}'"))]
        L1 = json.loads(sql("select public.listing_put('v2', %s, 1000000, 300000, 500000, 900000, 24, 'p_yard', 800, 300, 'Testrederi')" % VES('Havbris', '{\"id\":\"h9\"}'), S1, 'authenticated'))['id']
        MB['dup'] = err(put(S1, 'v2', 500000))
        L2 = json.loads(sql("select public.listing_put('v3', %s, 1000000, 0, 400000, null, 6, 'p_yard', 800, 300, '')" % VES('Polarlys'), S1, 'authenticated'))['id']
        L3 = json.loads(sql("select public.listing_put('v4', %s, 1000000, 0, 400000, null, 1, 'p_yard', 810, 300, '')" % VES('Bølgen'), S1, 'authenticated'))['id']
        MB['four'] = err(put(S1, 'v5', 500000))
        bid = lambda who, lid, kr, dl='null': err(sqle("select public.listing_bid(%d, %d, %s)" % (lid, kr, dl), who, 'authenticated'))
        led = lambda who: [(r['kind'], r['kr']) for r in json.loads(sql("select public.broker_pending()", who, 'authenticated'))]
        MB['bids'] = [bid(K1, L1, 499999), bid(K1, L1, 500000), bid(K1, L1, 600000), bid(K2, L1, 509999), bid(K2, L1, 510000, "'p_far'"), bid(S1, L1, 700000), bid(K1, L1, 900000), bid(K1, L2, 1300000), bid(G2, L2, 500000)]
        MB['ledK1'] = led(K1); MB['ledK2'] = led(K2)
        MB['top'] = sql("select top_kr || '/' || bids_n || '/' || (select count(*) from public.bids where listing = %d and state = 'held') from public.listings where id = %d" % (L1, L1))
        MB['cancel'] = [err(sqle("select public.listing_cancel(%d)" % L1, S1, 'authenticated')), err(sqle("select public.listing_cancel(%d)" % L3, K1, 'authenticated')),
                        err(sqle("select public.listing_cancel(%d)" % L3, S1, 'authenticated'))]
        # buy-now: K2's bid is released, K1 pays 900 000 and gets the boat, the seller 855 000, the right h9 moves to K1
        MB['buy'] = json.loads(sql("select public.listing_buy(%d, null)" % L1, K1, 'authenticated'))
        MB['buyAgain'] = err(sqle("select public.listing_buy(%d, null)" % L1, K2, 'authenticated'))
        MB['ledK1b'] = json.loads(sql("select public.broker_pending()", K1, 'authenticated')); MB['ledK2b'] = led(K2)
        MB['reg'] = sql("select coalesce(string_agg(player_id || ':' || id, ',' order by player_id), '') from public.reg_held where player_id in ('user_01MS1', 'user_01MK1')")
        # the end of the time: L2 with K2's bid at the start price and delivery, sold at the settlement; a fourth listing with no bid back
        MB['bidL2'] = bid(K2, L2, 400000, "'p_far'")
        L4 = json.loads(sql("select public.listing_put('v5', %s, 1000000, 0, 400000, null, 1, 'p_yard', 800, 300, '')" % VES('Ternen'), S1, 'authenticated'))['id']
        sql("update public.listings set until = now() - interval '1 second' where id in (%d, %d)" % (L2, L4))
        MB['settle'] = sql("select public.listing_settle()", None, 'service_role')
        MB['states'] = sql("select string_agg(state, ',' order by id) from public.listings where id in (%d, %d, %d, %d)" % (L1, L2, L3, L4))
        P1 = json.loads(sql("select public.broker_pending()", S1, 'authenticated'))
        MB['ledS1'] = [(r['kind'], r['kr'], r['data'].get('vid'), r['data'].get('why')) for r in P1]
        MB['ledK2c'] = json.loads(sql("select public.broker_pending()", K2, 'authenticated'))
        sql("select public.broker_done(array[%s]::bigint[])" % ','.join(str(r['id']) for r in P1), S1, 'authenticated')
        sql("select public.broker_done(array[%s]::bigint[])" % ','.join(str(r['id']) for r in P1), K1, 'authenticated')   # (someone else's ids do nothing)
        MB['doneS1'] = len(json.loads(sql("select public.broker_pending()", S1, 'authenticated'))); MB['stillK1'] = len(json.loads(sql("select public.broker_pending()", K1, 'authenticated')))
        # the cash check counts what the broker paid out: the seller's cash up by the sales is not flagged
        f0 = int(sql("select count(*) from public.cash_flags where player_id = 'user_01MS1'"))
        sql("update public.saves set summary = '{\"cash\":1235000}', updated_at = now() where player_id = 'user_01MS1'")
        MB['flag'] = int(sql("select count(*) from public.cash_flags where player_id = 'user_01MS1'")) - f0
        # what is for sale: the open ones nearest first, without the gear in the sea, the sold ones without the buyer
        sql("select public.listing_put('v6', %s, 1000000, 0, 400000, null, 72, 'p_near', 801, 300, '')" % VES('Skarven'), S1, 'authenticated')
        G = json.loads(sql("select public.listings_get(800, 300, 50)", K1, 'authenticated'))
        MB['get'] = {'n': len(G['list']), 'names': [x['name'] for x in G['list']], 'pgear': any('pgear' in x['vessel'] for x in G['list']), 'mine': [x['mine'] for x in G['list']],
                     'sold': [(s['type'], s['price']) for s in G['sold']], 'soldWho': any('buyer' in s or 'player' in s for s in G['sold']), 'far': len(json.loads(sql("select public.listings_get(2000, 2000, 50)", K1, 'authenticated'))['list'])}
        MB['getS1'] = [(m['name'], m['state']) for m in json.loads(sql("select public.listings_get(null, null, null)", S1, 'authenticated'))['mine']]
        MB['getGuest'] = len(json.loads(sql("select public.listings_get(null, null, null)", G2, 'authenticated'))['list'])
        # the wish: K2 with a push subscription and no presence is told once; a second boat within twelve hours is not told again
        sql("insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://fcm.googleapis.com/x/mk2', 'user_01MK2', 'k', 'a', 'nb') on conflict do nothing")
        sql("select public.broker_wish_set('open', 2000000)", K2, 'authenticated')
        sql("select public.listing_put('v7', %s, 1000000, 0, 400000, null, 6, 'p_yard', 800, 300, '')" % VES('Kvalbein'), S1, 'authenticated')
        MB['wish1'] = sql("select count(*) || '/' || coalesce(max(body), '') from public.push_queue where player_id = 'user_01MK2' and tag = 'mkt-wish'")
        sql("select public.listing_cancel(%d)" % json.loads(sql("select public.listings_get(null, null, null)", S1, 'authenticated'))['mine'][0]['id'], S1, 'authenticated')
        sql("select public.listing_put('v8', %s, 1000000, 0, 400000, null, 6, 'p_yard', 800, 300, '')" % VES('Ingrid'), S1, 'authenticated')
        MB['wish2'] = sql("select count(*) from public.push_queue where player_id = 'user_01MK2' and tag = 'mkt-wish'")
        # a seller who deletes his account: his listing is called off and the bid in it given back
        LS2 = json.loads(sql("select public.listing_put('v2', %s, 1000000, 0, 400000, null, 24, 'p_yard', 800, 300, '')" % VES('Morgenrød'), S2, 'authenticated'))['id']
        bid(K1, LS2, 400000); sql("select public.broker_pending()", K1, 'authenticated')
        sql("delete from public.players where id = 'user_01MS2'"); sql("select public.listing_settle()", None, 'service_role')
        MB['gone'] = [sql("select state from public.listings where id = %d" % LS2), [(r['kind'], r['kr']) for r in json.loads(sql("select public.broker_pending()", K1, 'authenticated')) if r['listing'] == LS2]]
        MB['anon'] = [sql("select public.%s" % q, {}, 'anon', expect_err=True)[0] for q in ("listings_get(null, null, null)", "broker_pending()", "listing_bid(1, 1, null)")]
        MB['tabs'] = [sql("select count(*) from public.%s" % tb, K1, 'authenticated', expect_err=True)[0] for tb in ('listings', 'bids', 'broker_ledger', 'broker_wish')]
        MB['priv'] = [sql("select has_function_privilege('authenticated', 'public.%s', 'execute')" % f) for f in ('listing_settle()', 'broker_sold(listings, text, bigint, text)', 'broker_reg_move(text, text, text)')]
        lim_ok = MB['lim'] == ['start', 'buynow', 'buynow', 'bad hours', 'bad value', 'start', 'guest', 'bad type']
        bids_ok = MB['bids'] == ['low 500000', 'ok', 'top', 'low 510000', 'ok', 'own', 'buynow', 'cash', 'guest'] and MB['ledK1'] == [('bid', -500000), ('release', 500000)] and MB['ledK2'] == [('bid', -520200)] and MB['top'] == '510000/2/1'
        b1 = {r['kind']: r for r in MB['ledK1b']}
        buy_ok = (MB['buy'].get('price') == 900000 and MB['buyAgain'] == 'gone' and b1.get('buy', {}).get('kr') == -900000 and b1.get('boat', {}).get('data', {}).get('port') == 'p_yard'
                  and b1.get('boat', {}).get('data', {}).get('vessel', {}).get('pgear') == {'nets': [1]} and MB['ledK2b'] == [('bid', -520200), ('release', 520200)] and MB['reg'] == 'user_01MK1:h9')
        k2c = [(r['kind'], r['kr'], r['data'].get('port')) for r in MB['ledK2c']]
        settle_ok = (int(MB['settle']) == 2 and MB['states'] == 'sold,sold,cancelled,unsold' and ('paid', 855000, 'v2', None) in MB['ledS1'] and ('paid', 380000, 'v3', None) in MB['ledS1']
                     and ('back', 0, 'v4', 'cancelled') in MB['ledS1'] and ('back', 0, 'v5', 'unsold') in MB['ledS1'] and ('bid', -408000, None) in k2c and ('boat', 0, 'p_far') in k2c
                     and MB['doneS1'] == 0 and MB['stillK1'] == len(MB['ledK1b']))
        get_ok = (MB['get']['names'] == ['Skarven'] and not MB['get']['pgear'] and MB['get']['mine'] == [False] and MB['get']['far'] == 0 and (('sjark', 900000) in MB['get']['sold']) and ('sjark', 400000) in MB['get']['sold']
                  and not MB['get']['soldWho'] and ('Skarven', 'open') in MB['getS1'] and ('Havbris', 'sold') in MB['getS1'] and MB['getGuest'] >= 1)
        print(ok(lim_ok and bids_ok and buy_ok and settle_ok and get_ok and MB['dup'] == 'listed' and MB['four'] == 'too many' and MB['cancel'] == ['bids', 'not yours', 'ok']
                 and MB['flag'] == 0 and MB['wish1'].startswith('1/') and 'Kvalbein' in MB['wish1'] and 'Myre' in MB['wish1'] and MB['wish2'] == '1' and MB['gone'] == ['cancelled', [('bid', -400000), ('release', 400000)]]
                 and all(MB['anon']) and all(MB['tabs']) and MB['priv'] == ['f', 'f', 'f']),
              "Kystmegleren: start ≥ 40 % and buy-now ≤ 160 % of the value, the value held to the type, three listings, bids 2 % apart with the money bound and released in the ledger, buy-now, the settlement (boat to the winner, price less 5 % to the seller, unsold back), cancel only without bids, the right moves, the wish told once, a deleted seller's bid given back, the cash check counts the broker, guests and anon refused (B1–B8)", MB)
        # the quota market on the server (KM2, 20261108230000_kvotemarked.sql): a right and a structure quota put out in the same auction house
        # as the boats, the value held in a band around the takst from quota_ref, the item rebuilt without anything about who, B's limits shared
        # with the boats, bids and buy-now with no delivery fee, the settlement with the right's place in the register moved and the structure
        # quota's not, the quota rows only for a game that asks for them (km), listings_get per kind, «Ønsket hjemmel», and the admin's line
        KM = {}
        KS = {'sub': 'user_01KMS', 'role': 'authenticated'}; KB1 = {'sub': 'user_01KB1', 'role': 'authenticated'}; KB2 = {'sub': 'user_01KB2', 'role': 'authenticated'}; KS2 = {'sub': 'user_01KS2', 'role': 'authenticated'}
        for who in (KS, KB1, KB2, KS2): sql("select public.tm_hello('{}')", who, 'authenticated')
        sql("insert into public.saves (player_id, data, saved_at, summary) values ('user_01KB1', 'x', now(), '{\"cash\":20000000}'), ('user_01KB2', 'x', now(), '{\"cash\":20000000}') on conflict (player_id) do update set summary = excluded.summary")
        sql("insert into public.reg_held (player_id, id) values ('user_01KMS', 'h14') on conflict do nothing")
        U14, KF14 = 7.2662, 5.2289
        SY = int(sql("select public.km_year()"))   # (the game year on the shared clock: the goods are packed in it)
        own14 = KF14 * U14 * 1000 * 260
        RI = {'kind': 'right', 'id': 'h14', 'hl': 'x', 'flen': 14.5, 'st': [{'id': 'h14', 'kf': 4.70601, 'from': SY, 'until': SY + 20}], 'landY': 2026, 'used': {'torsk': 1200, 'hyse': 0, 'sei': 50}, 'y': SY}
        vR = round(own14 + 4.70601 * U14 * 1000 * 260)   # (the structure quota with all its 20 years)
        SQ = {'kind': 'struct', 'id': 'h14', 'hl': '14–14,9 m', 'kf': 4.70601, 'from': SY - 4, 'until': SY + 6, 'used': {'torsk': 300, 'hyse': 10, 'sei': 0}, 'y': SY}
        vS = round(4.70601 * U14 * 1000 * 260 * 5.5 / 20)   # (5.5 years left, as the game counts them in the middle of the year)
        J = lambda o: "'%s'::jsonb" % json.dumps(o, ensure_ascii=False)
        kput = lambda who, vid, it, value, start, buynow='null', hours=24: sqle("select public.km_put('%s', %s, %d, %d, %s, %d, 'Kvoterederi')" % (vid, J(it), value, start, buynow, hours), who, 'authenticated')
        KM['ref'] = sql("select count(*) || '/' || (select kf || ':' || grp || ':' || hl from public.quota_ref where id = 'h14') from public.quota_ref")
        KM['lim'] = [err(kput(KS, 'v1', RI, 1000, 400)), err(kput(KS, 'v1', RI, 100000000, 50000000)), err(kput(KS, 'v1', RI, vR, round(vR * 0.39))),
                     err(kput(KS, 'v1', RI, vR, round(vR * 0.5), round(vR * 1.61))), err(kput(KS, 'v1', RI, vR, round(vR * 0.5), hours=2)),
                     err(kput(KS, 'v1', dict(RI, kind='boat'), vR, round(vR * 0.5))), err(kput(KS, 'v1', dict(RI, id='h99'), vR, round(vR * 0.5))),
                     err(kput(KS, 'v1', dict(RI, id='h9', st=[{'id': 'h9', 'kf': 1.9, 'from': 2026, 'until': 2046}]), vR, round(vR * 0.5))),
                     err(kput(KS, 'v1', dict(RI, st=[{'id': 'h14', 'kf': 6, 'from': 2026, 'until': 2046}]), vR, round(vR * 0.5))),
                     err(kput(KS, 'v2/s1', dict(SQ, until=SY, **{'from': SY - 10}), vS, round(vS * 0.5))), err(kput(G2, 'v1', RI, vR, round(vR * 0.5))), err(kput(KS, '', RI, vR, round(vR * 0.5))),
                     err(kput(KS, 'v2/s1', dict(SQ, until=SQ['from'] + 21), vS, round(vS * 0.5))), err(kput(KS, 'v1', dict(RI, y=SY - 3), vR, round(vR * 0.5))),
                     err(kput(KS, 'v2/s1', dict(SQ, kf=KF14), vS, round(vS * 0.5))),
                     err(kput(KS, 'v1', dict(RI, st=[{'id': 'h14', 'kf': 4.70601, 'from': SY, 'until': SY + 20}] * 5), vR, round(vR * 0.5)))]
        LR = json.loads(sql("select public.km_put('v1', %s, %d, %d, %d, 24, 'Kvoterederi')" % (J(dict(RI, owner='Ola Hansen', player='user_01KMS')), vR, round(vR * 0.5), round(vR * 1.5)), KS, 'authenticated'))
        KM['item'] = LR['item']; LR = LR['id']
        KM['dup'] = [err(kput(KS, 'v1/s1', SQ, vS, round(vS * 0.5))), err(put(KS, 'v1', 400000))]
        LS = json.loads(sql("select public.km_put('v2/s1', %s, %d, %d, %d, 6, '')" % (J(SQ), vS, round(vS * 0.6), round(vS * 1.2)), KS, 'authenticated'))['id']
        LB = json.loads(sql("select public.listing_put('v3', %s, 1000000, 0, 400000, 900000, 24, 'p_yard', 800, 300, '')" % VES('Fjordbris'), KS, 'authenticated'))['id']
        KM['four'] = err(kput(KS, 'f1', dict(RI, id='h20', st=[]), round(10.254 * 6.9986 * 260000), round(10.254 * 6.9986 * 260000 * 0.5)))
        gK = json.loads(sql("select public.listings_get(null, null, null, 'km')", KB1, 'authenticated'))
        KM['getKm'] = {'ids': sorted(x['id'] for x in gK['list']), 'vid': any('vid' in x for x in gK['list']), 'who': any(k in json.dumps(x['item']) for x in gK['list'] for k in ('Ola', 'user_01KMS', 'owner')),
                       'mine': [x['mine'] for x in gK['list']], 'kinds': sorted(x['kind'] for x in gK['list'])}
        KM['getBoat'] = [x['id'] for x in json.loads(sql("select public.listings_get(null, null, null)", KB1, 'authenticated'))['list'] if x['id'] in (LR, LS)]
        KM['getRight'] = [x['id'] for x in json.loads(sql("select public.listings_get(null, null, null, 'right')", KB1, 'authenticated'))['list']]
        KM['mineKS'] = sorted((m['vid'], m['kind']) for m in json.loads(sql("select public.listings_get(null, null, null, 'km')", KS, 'authenticated'))['mine'])
        KM['badKind'] = err(sqle("select public.listings_get(null, null, null, 'x')", KB1, 'authenticated'))
        s0, s1 = round(vR * 0.5), -(-round(vR * 0.5) * 102 // 100)
        KM['bids'] = [bid(KS, LR, s0), bid(KB1, LR, s0), bid(KB1, LR, s1), bid(KB2, LR, s1 - 1), bid(KB2, LR, s1, "'p_far'")]
        kled = lambda who, km='true': [(r['kind'], r['kr'], r['lk']) for r in json.loads(sql("select public.broker_pending(%s)" % km, who, 'authenticated'))]
        KM['ledKB1'] = kled(KB1); KM['ledKB2'] = kled(KB2); KM['oldKB1'] = json.loads(sql("select public.broker_pending()", KB1, 'authenticated'))
        # buy-now on the structure quota (no fee for a delivery that has no meaning), and the boat bought too: one boat, one right, one structure quota in one run
        KM['ownBuy'] = err(sqle("select public.listing_buy(%d, null)" % LS, KS, 'authenticated'))
        KM['buyS'] = json.loads(sql("select public.listing_buy(%d, 'p_far')" % LS, KB1, 'authenticated'))
        KM['regS'] = sql("select coalesce(string_agg(player_id || ':' || id, ',' order by player_id), '') from public.reg_held where player_id in ('user_01KMS', 'user_01KB1', 'user_01KB2')")
        KM['buyB'] = json.loads(sql("select public.listing_buy(%d, null)" % LB, KB2, 'authenticated'))
        KM['oldKB2'] = [(r['kind'], r['kr']) for r in json.loads(sql("select public.broker_pending()", KB2, 'authenticated'))]
        sql("update public.listings set until = now() - interval '1 second' where id = %d" % LR); sql("select public.listing_settle()", None, 'service_role')
        KM['regR'] = sql("select coalesce(string_agg(player_id || ':' || id, ',' order by player_id), '') from public.reg_held where player_id in ('user_01KMS', 'user_01KB1', 'user_01KB2')")
        PB1 = json.loads(sql("select public.broker_pending(true)", KB1, 'authenticated')); PB2 = json.loads(sql("select public.broker_pending(true)", KB2, 'authenticated'))
        PS = json.loads(sql("select public.broker_pending(true)", KS, 'authenticated'))
        KM['gotS'] = [(r['data']['item']['kind'], r['data']['item']['kf'], r['data']['item']['until'], r['data']['price']) for r in PB1 if r['kind'] == 'struct']
        KM['gotR'] = [(r['data']['item']['id'], len(r['data']['item']['st']), r['data']['item']['used']['torsk'], r['data']['price']) for r in PB2 if r['kind'] == 'right']
        KM['boatB'] = [r['data']['name'] for r in PB2 if r['kind'] == 'boat']
        KM['paid'] = sorted((r['lk'], r['kr'], r['data']['vid'], 'item' in r['data']) for r in PS if r['kind'] == 'paid')
        KM['states'] = sql("select string_agg(state || ':' || kind, ',' order by id) from public.listings where id in (%d, %d, %d)" % (LR, LS, LB))
        gS = json.loads(sql("select public.listings_get(null, null, null, 'km')", KB1, 'authenticated'))['sold']
        KM['soldKm'] = sorted((s['kind'], s['id'], s['price']) for s in gS); KM['soldWho'] = any(k in s for s in gS for k in ('buyer', 'player', 'seller', 'vid'))
        KM['soldBoat'] = [s['price'] for s in json.loads(sql("select public.listings_get(null, null, null)", KB1, 'authenticated'))['sold'] if s.get('kind') != 'boat']
        # «Ønsket hjemmel»: KB1 with a push subscription wishes for a right 14–14,9 m; one is put out (told), another within twelve hours (not); KB2's wish for 20–20,9 m is not told
        for w, ep in ((KB1, 'kb1'), (KB2, 'kb2')): sql("insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://fcm.googleapis.com/x/%s', '%s', 'k', 'a', 'nb') on conflict do nothing" % (ep, w['sub']))
        KM['wishSet'] = [err(sqle("select public.km_wish_set('h99', null, 1000)", KB1, 'authenticated')), err(sqle("select public.km_wish_set('h14', 'right', 1000)", G2, 'authenticated'))]
        sql("select public.km_wish_set('h14', 'right', 30000000)", KB1, 'authenticated'); sql("select public.km_wish_set('h20', null, 30000000)", KB2, 'authenticated')
        sql("select public.km_put('v1', %s, %d, %d, null, 24, '')" % (J(dict(RI, st=[])), round(own14), round(own14 * 0.9)), KS2, 'authenticated')
        KM['wish1'] = sql("select count(*) || '/' || coalesce(max(body), '') from public.push_queue where player_id = 'user_01KB1' and tag = 'km-wish'")
        sql("select public.km_put('v2', %s, %d, %d, null, 24, '')" % (J(dict(RI, st=[])), round(own14), round(own14 * 0.9)), KS2, 'authenticated')
        sql("select public.km_wish_set('h20', 'right', 30000000)", KB1, 'authenticated')   # (a new wish may be told at once, though the last was told now)
        sql("select public.km_put('f1', %s, %d, %d, null, 24, '')" % (J(dict(RI, id='h20', st=[])), round(10.254 * 6.9986 * 260000), round(10.254 * 6.9986 * 260000 * 0.9)), KS2, 'authenticated')
        KM['wish2'] = [sql("select count(*) from public.push_queue where player_id = '%s' and tag = 'km-wish'" % w) for w in ('user_01KB1', 'user_01KB2')]
        KM['admin'] = [(a['kind'], a['id'], a['sold'], a['vs_takst']) for a in json.loads(sql("select public.admin_km(8)", AD2, 'authenticated')) if a['kind'] != 'boat']
        KM['adminNo'] = sql("select public.admin_km(8)", KS, 'authenticated', expect_err=True)[0]
        KM['priv'] = [sql("select has_function_privilege('authenticated', 'public.%s', 'execute')" % f) for f in ('km_item(jsonb)', 'km_band(jsonb)', 'km_tell(listings)', 'km_num(jsonb, numeric, numeric)', 'broker_ledger_lk()')]
        KM['tabs'] = [sql("select count(*) from public.%s" % tb, KB1, 'authenticated', expect_err=True)[0] for tb in ('quota_ref', 'km_wish')]
        it = KM['item']
        km_lim = KM['lim'] == ['bad value', 'bad value', 'start', 'buynow', 'bad hours', 'bad item', 'bad item', 'bad item', 'bad item', 'short', 'guest', 'bad ref', 'bad item', 'bad item', 'bad item', 'bad item']
        km_item = (it == {'kind': 'right', 'id': 'h14', 'hl': '14–14,9 m', 'flen': 14.5, 'st': [{'id': 'h14', 'kf': 4.70601, 'from': SY, 'until': SY + 20}], 'landY': 2026,
                          'used': {'torsk': 1200, 'hyse': 0, 'sei': 50}, 'y': SY} and KM['ref'] == '7/5.2289:g11:14–14,9 m')
        km_get = (KM['getKm']['ids'] == sorted([LR, LS]) and not KM['getKm']['vid'] and not KM['getKm']['who'] and KM['getKm']['mine'] == [False, False] and KM['getKm']['kinds'] == ['right', 'struct']
                  and KM['getBoat'] == [] and KM['getRight'] == [LR] and KM['mineKS'] == [('v1', 'right'), ('v2/s1', 'struct')] and KM['badKind'] == 'bad kind')
        km_bids = (KM['bids'] == ['own', 'ok', 'top', 'low %d' % s1, 'ok'] and KM['ledKB1'] == [('bid', -s0, 'right'), ('release', s0, 'right')] and KM['ledKB2'] == [('bid', -s1, 'right')]
                   and KM['oldKB1'] == [] and KM['ownBuy'] == 'own' and KM['buyS'].get('fee') == 0 and KM['buyS'].get('price') == round(vS * 1.2))
        km_settle = (KM['regS'] == 'user_01KMS:h14' and KM['regR'] == 'user_01KB2:h14' and KM['gotS'] == [('struct', 4.70601, SY + 6, round(vS * 1.2))]
                     and KM['gotR'] == [('h14', 1, 1200, s1)] and KM['boatB'] == ['Fjordbris'] and KM['oldKB2'] == [('buy', -900000), ('boat', 0)]
                     and KM['paid'] == sorted([('right', round(s1 * 0.95), 'v1', True), ('struct', round(round(vS * 1.2) * 0.95), 'v2/s1', True), ('boat', 855000, 'v3', False)])
                     and KM['states'] == 'sold:right,sold:struct,sold:boat')
        km_sold = KM['soldKm'] == sorted([('right', 'h14', s1), ('struct', 'h14', round(vS * 1.2))]) and not KM['soldWho'] and KM['soldBoat'] == []
        km_wish = (KM['wishSet'] == ['bad right', 'guest'] and KM['wish1'].startswith('1/') and 'hjemmel 14–14,9 m' in KM['wish1'] and KM['wish2'] == ['2', '1'])
        km_adm = (('right', 'h14', 1, round(s1 / vR, 3)) in KM['admin'] and ('struct', 'h14', 1, round(round(vS * 1.2) / vS, 3)) in KM['admin'] and KM['adminNo']
                  and KM['priv'] == ['f'] * 5 and all(KM['tabs']))
        KMP = [km_lim, km_item, km_get, km_bids, km_settle, km_sold, km_wish, km_adm, KM['dup'] == ['listed', 'listed'], KM['four'] == 'too many']
        print(ok(all(KMP)),
              "Kvotemarkedet: a right and a structure quota in the same auction house as the boats, the value in the band around the takst (quota_ref), the item without who, three listings shared with the boats, a boat not out with her right, bids and buy-now with no delivery fee, not on your own, the settlement (the right's place in the register moved, the structure quota's not), the quota rows only for a game that asks (km), listings_get per kind, the wish told once, the admin's line (KM2)",
              '' if all(KMP) else {'parts': KMP, **KM})
        # KM5 (20261112130000_km5.sql): the band rommer the highest kmTakst (4.41 times the 2026 takst: the unit 3.153 times × 1.4), Kystposten's
        # week of quota sales (numbers, never who), the measuring events arriving through tm_batch, and the admin's card
        K5 = {}; KS5 = {'sub': 'user_01KS5', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", KS5, 'authenticated')
        t20 = 10.254 * 6.9986 * 260000; R20 = dict(RI, id='h20', st=[])
        K5['band'] = [err(kput(KS5, 'b1', R20, round(t20 * 4.42), round(t20 * 4.42 * 0.5))), err(kput(KS5, 'b2', R20, round(t20 * 4.6), round(t20 * 4.6 * 0.5))), err(kput(KS5, 'b3', R20, round(t20 * 0.29), round(t20 * 0.29 * 0.5)))]
        wk = int(sql("select floor(public.world_gh() / 168)::int"))
        K5['week'] = json.loads(sql("select public.km_week(%d)" % wk, KB1, 'authenticated'))
        K5['weekOld'] = json.loads(sql("select public.km_week(%d)" % (wk - 3), KB1, 'authenticated'))
        K5['weekBad'] = [err(sqle("select public.km_week(%d)" % (wk + 1), KB1, 'authenticated')), err(sqle("select public.km_week(%d)" % (wk - 61), KB1, 'authenticated'))]
        K5['weekAnon'] = sql("select has_function_privilege('anon', 'public.km_week(int)', 'execute')")
        sql("select public.tm_consent(true, 1990)", KS5, 'authenticated')
        evs = [{'k': 'km_reg', 't': int(time.time() * 1000), 'd': {'kind': 'right', 'id': 'h14'}}, {'k': 'km_reg', 't': int(time.time() * 1000), 'd': {'kind': 'struct', 'id': 'h20'}},
               {'k': 'km_put', 't': int(time.time() * 1000), 'd': {'kind': 'right', 'id': 'h14', 'hours': 24, 'pc': 90, 'bn': 0}}, {'k': 'km_move', 't': int(time.time() * 1000), 'd': {'id': 'h9', 'to': 'free', 'from': 'boat'}},
               {'k': 'mb_put', 't': int(time.time() * 1000), 'd': {'type': 'sjark', 'hours': 24, 'pc': 80, 'bn': 0, 'lic': 'moved'}}]
        sql("select public.tm_batch('55555555-5555-4555-8555-555555555555', '{}', 10, %s, false, null)" % J(evs), KS5, 'authenticated')
        A5 = json.loads(sql("select public.admin_km5(8)", AD2, 'authenticated'))
        K5['ev'] = sorted((e['k'], e['sub'], e['n']) for e in A5['ev']); K5['grp'] = {g['grp']: (g['players'], g['register']) for g in A5['grp']}
        K5['bid'] = [(b['kind'], b['n'], b['none'], b['h'] is not None) for b in A5['bid']]
        K5['adminNo'] = sql("select public.admin_km5(8)", KS5, 'authenticated', expect_err=True)[0]
        K5['who'] = any(k in json.dumps(A5) + json.dumps(K5['week']) for k in ('user_01', 'seller', 'player_id', 'Kvoterederi'))
        k5 = [K5['band'] == ['ok', 'bad value', 'bad value'], K5['week'].get('n', 0) >= 2 and K5['week'].get('right', 0) >= 1 and K5['week'].get('struct', 0) >= 1 and K5['week'].get('med') is not None,
              K5['weekOld'] == {'wk': wk - 3, 'n': 0, 'right': 0, 'struct': 0, 'med': None}, K5['weekBad'] == ['bad week', 'bad week'], K5['weekAnon'] == 'f',
              ('km_reg', 'right', 1) in K5['ev'] and ('km_reg', 'struct', 1) in K5['ev'] and ('km_put', 'right', 1) in K5['ev'] and ('km_move', 'free', 1) in K5['ev'] and ('mb_put', 'moved', 1) in K5['ev'],
              K5['grp'].get('g11', (0, 0))[1] >= 1 and K5['grp'].get('g15', (0, 0))[1] >= 1 and K5['grp'].get('g11', (0, 0))[0] >= 1, any(b[0] == 'right' and b[3] for b in K5['bid']), K5['adminNo'], not K5['who']]
        print(ok(all(k5)), 'KM5: the band holds 4.42 × the 2026 takst and not 4.6 or 0.29, km_week gives the week\'s quota sales and the median against the takst (numbers, never who), the events km_reg, km_put, km_move and mb_put arrive and admin_km5 counts them per week and group, the hours to the first bid',
              '' if all(k5) else {'parts': k5, **K5})
        # the right itself, not only that the call fails (the functions refuse anon by themselves too); and the player's rights stay
        RY['anonNo'] = [sql("select has_function_privilege('anon', 'public.%s', 'execute')" % f) == 'f' for f in ('guest_claim()', 'guest_merge(text)', 'push_plan(jsonb)', 'admin_cash_flags(int)', 'admin_tur_share(int)', 'saves_cash_check()')]
        RY['authYes'] = [sql("select has_function_privilege('authenticated', 'public.%s', 'execute')" % f) == 't' for f in ('guest_claim()', 'guest_merge(text)', 'push_plan(jsonb)', 'admin_cash_flags(int)', 'admin_tur_share(int)')]
        RY['anonList'] = sql("select string_agg(p.proname, ',' order by p.proname) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prosecdef and has_function_privilege('anon', p.oid, 'execute')")
        RY['anonTab'] = [sql("select count(*) from public.%s" % tb, {}, 'anon', expect_err=True)[0] for tb in ('berths', 'cash_flags', 'sponsors', 'sponsor_placements')]
        RY['anonYes'] = sql("select jsonb_typeof(public.sp_now())", {}, 'anon')
        print(ok(RY['err'][0] == RY['err'][1] and RY['err'][0] < 400 and RY['perf'][0] == RY['perf'][1] and RY['perf'][0] < NP and RY['ev'] == 'big={} small={"x": 1}'
                 and RY['bSeen'] == [1, 0] and RY['bTake'] == 'ok' and RY['bBack'] == 'taken' and all(RY['anonNo']) and all(RY['authYes']) and RY['anonList'] in ('brems_tall,brems_tall2,brems_tall3,sp_now,sp_paint,tm_error,tm_perf', 'brems_tall,brems_tall2,brems_tall3,sp_now,sp_paint,tm_error,tm_perf,vhf_stats_put') and all(RY['anonTab']) and RY['anonYes'] == 'array'),
              "without a sign-in the errors and the frame rate stop at a ceiling that grows with the active players; an event's data has a size; a guest's berth gives way to an account and is not shown to it; anon runs only tm_error, tm_perf, sp_now, sp_paint (a paint design's colours, steg 44), brems_tall, brems_tall2 and brems_tall3 (the emergency brake's counts, live-drift fase 4) and vhf_stats_put (the VHF relay's counts, signed, steg 210) (Ø6 funn 9, 10, 12)", RY)
        # Ø16 (20261105160000_rt_ticket.sql): the real-time relay's ticket. Without the secret in Vault it refuses; with it, a ticket of
        # «1.<id>.<guest>.<expiry>.<nonce>.<hmac>» signed with the secret (checked here as the relay checks it), the public id pos_world
        # gives, the guest flag for a guest, 60 s, a new nonce each time; anon cannot ask, nor a player who is not there
        import hashlib, hmac as _hmac
        RT = {'off': sql("select public.rt_ticket()", A, 'authenticated', expect_err=True)}
        RKEY = '5a' * 32
        sql("insert into vault.decrypted_secrets (name, decrypted_secret) values ('rt_secret', '%s')" % RKEY)
        def rtk(t):
            pay, _, sig = t.rpartition('.'); f = pay.split('.')
            return {'ok': _hmac.compare_digest(_hmac.new(RKEY.encode(), pay.encode(), hashlib.sha256).hexdigest(), sig), 'f': f, 'n': len(t)}
        now_s = int(time.time()); tA, tA2, tG = [rtk(sql("select public.rt_ticket()", w, 'authenticated')) for w in (A, A, G2)]
        RT['a'] = tA; RT['g'] = tG['f'][2]; RT['nonce'] = tA['f'][4] != tA2['f'][4]
        RT['id'] = tA['f'][1] == hashlib.md5(('dsb' + A['sub']).encode()).hexdigest()[:10] == sql("select left(md5('dsb' || '%s'), 10)" % A['sub'])
        RT['exp'] = int(tA['f'][3]) - now_s
        RT['anon'] = sql("select public.rt_ticket()", {}, 'anon', expect_err=True)[0]
        RT['nobody'] = sql("select public.rt_ticket()", {'sub': 'user_01NOPE', 'role': 'authenticated'}, 'authenticated', expect_err=True)[0]
        RT['priv'] = [sql("select has_function_privilege('%s', 'public.rt_ticket()', 'execute')" % r) for r in ('anon', 'authenticated')]
        sql("update vault.decrypted_secrets set decrypted_secret = 'short' where name = 'rt_secret'")
        RT['bad'] = sql("select public.rt_ticket()", A, 'authenticated', expect_err=True)
        print(ok(RT['off'][0] and 'rt off' in RT['off'][1] and tA['ok'] and tA2['ok'] and tG['ok'] and tA['f'][0] == '1' and tA['f'][2] == '0' and RT['g'] == '1' and RT['id'] and RT['nonce']
                 and 58 <= RT['exp'] <= 62 and len(tA['f'][4]) == 16 and tA['n'] < 160 and RT['anon'] and RT['nobody'] and RT['priv'] == ['f', 't'] and RT['bad'][0] and 'rt off' in RT['bad'][1]),
              "the relay's ticket: refused without the secret, signed with it, the public id, the guest flag, 60 s, once; not for anon or a player who is not there (Ø16)", RT)
        # HS5 (20261110160000_cheat_flags.sql, docs/planer/haill-saldo.md): the kroner and the landings checked, a mark per account and
        # kind, and with the switch on the marked account out of every leaderboard, the fiskarlag's goal, the week's push and the open
        # group's sum, while it still sees itself; «Fjern merket» takes it in again; only the admin with aal2 reads and clears
        import hashlib
        HS = {}; H = {k: {'sub': 'user_01HS' + k, 'role': 'authenticated'} for k in ('1', '2', '3', '4', '5', '6', '7', '8')}
        hid = lambda k: 'user_01HS' + k
        for k in H: sql("select public.tm_hello('{}')", H[k], 'authenticated')
        # (HS5b, 27.11.2026: the summary as the game sends it now, with the accounts, the loans, every vessel's type and the rights' value)
        def hsave(k, cash, typ='trebat', fleet=1, bank=0, debt=0, types=None, licv=0, old=False):
            m = {'cash': cash, 'type': typ, 'fleet': fleet}
            if not old: m.update({'bank': bank, 'debt': debt, 'types': types or [typ] * fleet, 'licv': licv})
            return json.loads(sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devH', 'H', false)" % json.dumps(m), H[k], 'authenticated'))
        hland = lambda k, gh, port, kg, boat, acc='open', ev='', reg='nord': sql("""select public.land_put(%s, 2025, '%s', '%s', '[{"sp":"torsk","kg":%s,"kgq":%s}]', '%s', '', '%s', '%s')""" % (gh, port, acc, kg, kg, boat, ev, reg), H[k], 'authenticated')
        flags = lambda k, kind=None: json.loads(sql("select coalesce(jsonb_agg(jsonb_build_object('kind', kind, 'over', over, 'n', n, 'why', data ->> 'why', 'open', cleared_at is null) order by id), '[]'::jsonb)::text from public.cheat_flags where player_id = '%s'%s" % (hid(k), " and kind = '%s'" % kind if kind else '')))
        # the kroner: a million too much between two saves is marked, and the save is taken
        hsave('1', 15000); HS['cashPut'] = hsave('1', 1400000).get('ok'); HS['cash'] = flags('1')
        HS['cashKept'] = sql("select summary ->> 'cash' from public.saves where player_id = '%s'" % hid('1'))
        # a real save after three days away with the boats on a plan: the landings came up, the kroner rose by 900 000, no mark
        hsave('2', 15000); sql("update public.players set created_at = now() - interval '5 days' where id = '%s'" % hid('2'))
        sql("update public.saves set updated_at = now() - interval '3 days' where player_id = '%s'" % hid('2'))
        for i in range(10): hland('2', 3200 + i, 'hs5ekte', 400, 'Plan')
        hsave('2', 915000); HS['away'] = flags('2')
        # … and the same rise without the days is marked (the limit is the time, not the account)
        hsave('2', 2400000); HS['awayThen'] = [f['kind'] for f in flags('2')]
        sql("delete from public.cheat_flags where player_id = '%s'" % hid('2'))
        # (08.12.2026, 20261208130000_lagring_side_sjekk.sql) a save the player kept herself (save_keep_cloud, 'conflict', 30 days) is no
        # save to measure the kroner from: written back up to it, they are marked; a rolling save ('auto') still is one
        for k, kind in (('K1', 'conflict'), ('K2', 'auto')):
            H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated'); hsave(k, 15000)
            sql("insert into public.save_hist (player_id, saved_at, game_t, summary, data, kind) values ('%s', now(), 100, '%s', 'x', '%s')"
                % (hid(k), json.dumps({'cash': 2000000, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), kind))
            hsave(k, 2000000); HS['keep_' + kind] = [f['kind'] for f in flags(k)]
        # the landings: 27 t in three landings from a boat that holds 500 kg is marked; all three are taken
        for i in range(3): hland('3', 3370 + i, 'hs5juks', 9000, 'JuksA', 'open', 'hs5ev')
        HS['land'] = flags('3'); HS['landRows'] = sql("select count(*) || '/' || round(sum(kg)) from public.landings where player_id = '%s'" % hid('3'))
        # a landing after days away that the fleet could have taken: 20 holds after three days is not marked
        hland('4', 3200, 'hs5ekte', 200, 'Ekte'); sql("update public.cheat_bucket set at = now() - interval '3 days' where player_id = '%s'" % hid('4'))
        for i in range(4): hland('4', 3210 + i, 'hs5ekte', 2500, 'Ekte')
        hland('4', 3371, 'hs5ekte', 1000, 'Ekte', 'open', 'hs5ev'); HS['landAway'] = flags('4')
        # the landings of the last days against the catch that was reported: 3 500 kg and no catch is marked, with 1 500 kg reported it is not
        for k in ('6', '7'):
            for i in range(7): hland(k, 3000 + i, 'hs5ekte', 500, 'Fangst' + k, 'none', '', '')
            sql("update public.landings set at = now() - interval '2 hours' where player_id = '%s'" % hid(k))
            sql("update public.cheat_bucket set at = now() - interval '2 hours' where player_id = '%s'" % hid(k))
        sql("select public.catch_put(3000, '[[101, 1500]]')", H['7'], 'authenticated')
        hland('6', 3010, 'hs5ekte', 100, 'Fangst6', 'none', '', ''); hland('7', 3010, 'hs5ekte', 100, 'Fangst7', 'none', '', '')
        HS['catch'] = flags('6'); HS['catchOk'] = flags('7')
        # a guest's mark goes with the landings to the account
        # a guest's marks go to the account that takes the guest over (guest_merge deletes the guest's row as the account), also a mark
        # for the kroner with no landing, and one the account has already does not stop the other
        sql("insert into public.players (id, guest) values ('hs5_g', true), ('hs5_acc', false) on conflict do nothing; select public.cheat_flag('hs5_g', 'land', 5, '{}'); select public.cheat_flag('hs5_g', 'cash', 7, '{}'); select public.cheat_flag('hs5_acc', 'land', 1, '{}')")
        sql("delete from public.players where id = 'hs5_g'", {'sub': 'hs5_acc', 'role': 'authenticated'}); HS['follow'] = sql("select string_agg(kind || ':' || over, ',' order by kind) from public.cheat_flags where player_id = 'hs5_acc'")
        sql("delete from public.players where id = 'hs5_acc'")
        # the slack is per day, not per save: three saves of 250 000 kr more each are marked at the second; an account's first save
        # with a thousand million is marked; a save without a cash between two does not hide the rise
        hsave('8', 15000); hsave('8', 265000); HS['step1'] = flags('8'); hsave('8', 515000); hsave('8', 765000); HS['step'] = flags('8')
        sql("select public.tm_hello('{}')", {'sub': 'user_01HS9', 'role': 'authenticated'}, 'authenticated'); H['9'] = {'sub': 'user_01HS9', 'role': 'authenticated'}
        hsave('9', 1000000000); HS['first'] = [f['kind'] for f in flags('9')]
        hsave('5', 15000); sql("select public.save_put4('x', now(), 100, null, true, '{\"day\":5}', 'devH', 'H', false)", H['5'], 'authenticated'); hsave('5', 2000000); HS['nocash'] = [f['kind'] for f in flags('5')]
        sql("delete from public.cheat_flags where player_id = '%s'" % hid('5'))
        # HS5b (20261127120000_cheat_worth.sql): the twelve marks in production 27.11.2026 were all false. The numbers below are the real
        # ones: money from the savings and the tax account (a), a vessel bought with loans and a trade-in (b), the boat stood in changing
        # in a fleet of two (c), two rights sold to the register (d), a mission paid in one piece to a 21 m vessel (e) and a save taken
        # back from the kept ones (f) are no marks; a million written in and paid on the loan (g) or spent on a boat (h) before the save
        # is one, a boat bought from another player is not (i), a summary from a game not yet updated marks nothing and hides nothing
        # (j), and a correction from the admin is no rise (k)
        # (the checks of HS5b are from before the games not yet updated went out of the lists, cheat_old_from() 06.12.2026: on the real
        # clock, every summary from such a game got the mark 'old' beside what is checked here, so the clock is set the day before it,
        # and set back after; steg 159 below checks the mark itself)
        OLD_FROM = sql("select to_regprocedure('public.cheat_old_from()') is not null") == 't'
        if OLD_FROM: sql("create or replace function public.cheat_old_from() returns timestamptz language sql immutable set search_path = '' as $f$ select now() + interval '1 day' $f$")
        for k in 'abcdefghijklmnopq':
            H['W' + k] = {'sub': hid('W' + k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H['W' + k], 'authenticated')
        kinds = lambda k: [f['kind'] for f in flags('W' + k)]; HW = {}
        hsave('Wa', 132073, 'sjark', bank=620000, debt=700000); hsave('Wa', 551832, 'sjark', bank=200241, debt=700000); HW['a'] = kinds('a')   # (the loan keeps the account's first save near a new game's 15 000 kr)
        hsave('Wb', 70180, 'sjark', bank=21280); hsave('Wb', 0, 'breisjark', debt=13036016, licv=4000000); HW['b'] = kinds('b')
        two = ['sjark', 'hurtigsjark']
        hsave('Wc', 719985, 'sjark', 2, bank=1500000, debt=10800000, types=two, licv=9000000); hsave('Wc', 704542, 'hurtigsjark', 2, bank=1500000, debt=10800000, types=two, licv=9000000); HW['c'] = kinds('c')
        hsave('Wd', 35401, 'kyst21', licv=8695780); hsave('Wd', 7861603, 'kyst21', licv=0); HW['d'] = kinds('d')
        hsave('We', 1504, 'kyst21', debt=7000000); hsave('We', 910104, 'kyst21', debt=7000000); HW['e'] = kinds('e')
        hsave('Wf', 2000000, 'sjark'); sql("delete from public.cheat_flags where player_id = '%s'; delete from public.cheat_cash where player_id = '%s'" % (hid('Wf'), hid('Wf')))   # (two million from the start is a mark of its own: taken away, the kept save stays)
        hsave('Wf', 100000, 'sjark'); hsave('Wf', 2000000, 'sjark'); HW['f'] = kinds('f')
        hsave('Wg', 50000, 'sjark', debt=5000000, licv=4800000); hsave('Wg', 50000, 'sjark', debt=4000000, licv=4800000); HW['g'] = flags('Wg')   # (a sjark with the right 9–9,9 m, bought on loans)
        hsave('Wh', 20000, 'trebat'); hsave('Wh', 20000, 'trebat', 2, types=['trebat', 'plastsjark']); HW['h'] = flags('Wh')
        hsave('Wi', 20000, 'trebat'); sql("insert into public.broker_ledger (player_id, kind, kr, data) values ('%s', 'boat', 0, '{\"type\":\"plastsjark\"}')" % hid('Wi'))
        hsave('Wi', 20000, 'trebat', 2, types=['trebat', 'plastsjark']); HW['i'] = kinds('i')
        hsave('Wj', 15000); hsave('Wj', 2000000, old=True); HW['jOld'] = kinds('j'); hsave('Wj', 2000000); HW['j'] = kinds('j')
        HW['jData'] = sql("select (data ->> 'base') || ':' || (data ->> 'v') from public.cheat_flags where player_id = '%s'" % hid('Wj'))
        # (the game saves first and answers fix_done after, ui/10w-fix.js: the row is still open when the save with the refund comes)
        hsave('Wk', 15000); sql("insert into public.fixes (player_id, kind) values ('%s', 'undo_buy')" % hid('Wk')); hsave('Wk', 900000); HW['k'] = kinds('k')
        sql("update public.fixes set done_at = now() where player_id = '%s'" % hid('Wk')); hsave('Wk', 1800000); HW['k'] += kinds('k')
        # found by the independent check of the step: «Start på nytt» from a company with more debt than its boat is worth is no rise (m),
        # but the same debt gone with the boat still there is (n); a game not yet updated on a second device, six hours of fishing
        # there, and back (o); and a purchase at the broker's lets that type in, not another one written in beside it (p)
        hsave('Wm', 20000, 'kyst21', debt=13036016); hsave('Wm', 2000, 'trebat'); HW['m'] = kinds('m')
        hsave('Wn', 20000, 'kyst21', debt=13036016); hsave('Wn', 20000, 'kyst21', debt=0); HW['n'] = kinds('n')
        hsave('Wo', 100000, 'sjark', debt=90000); sql("update public.saves set updated_at = now() - interval '6 hours' where player_id = '%s'" % hid('Wo'))
        hsave('Wo', 400000, 'sjark', old=True); hsave('Wo', 700000, 'sjark', debt=90000); HW['o'] = kinds('o')
        hsave('Wp', 20000, 'trebat'); sql("insert into public.broker_ledger (player_id, kind, kr, data) values ('%s', 'boat', 0, '{\"type\":\"plastsjark\"}')" % hid('Wp'))
        hsave('Wp', 20000, 'trebat', 3, types=['trebat', 'plastsjark', 'sjark']); HW['p'] = flags('Wp')
        HW['pIn'] = sql("select data ->> 'in' from public.cheat_flags where player_id = '%s'" % hid('Wp'))
        # an account that has saved before with a game not updated: its first save that can be read stands against nothing (q)
        hsave('Wq', 15000, 'sjark', old=True); hsave('Wq', 900000, 'sjark'); HW['q'] = kinds('q')
        # … and the older list under Økonomi (cash_flags, for accounts with consent) reads the same sum: 500 000 kr from the savings is no jump, 1.5 million more is
        sql("update public.players set consent = true where id = '%s'" % hid('Wl')); nfl = lambda: int(sql("select count(*) from public.cash_flags where player_id = '%s'" % hid('Wl')))
        hsave('Wl', 20000, 'sjark', bank=600000, debt=600000); hsave('Wl', 520000, 'sjark', bank=100000, debt=600000); HW['lMove'] = nfl()
        hsave('Wl', 2020000, 'sjark', bank=100000, debt=600000); HW['lRise'] = nfl()
        if OLD_FROM: sql("create or replace function public.cheat_old_from() returns timestamptz language sql immutable set search_path = '' as $f$ select timestamptz '2026-12-06 00:00:00+01' $f$")
        # Steg 176 (20261130150000_bokrevisjon.sql): the server reads the books of every save (the Edge Function save-audit; here its
        # answers are given as it gives them). A whole save is noted with its drift; a break in the chain or a drift that has risen is a
        # mark of the kind 'bok', once per breach; with the switch on the save is set back to the newest kept one from before a whole
        # save was last read, the game is told (fixes 'tilbake'), and the mark goes when a whole save is read again
        BK = {}
        try:
            for k in ('Ba', 'Bb', 'Bc'):
                H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated')
            srv = lambda q: sql(q, None, 'service_role')
            nxt = lambda: {r['p']: r for r in json.loads(srv("select public.audit_next(40)"))}
            # (an account read before waits 30 minutes, 5 with an open bok mark, 20261215200000_egress_ned.sql: here the time has passed)
            ago = lambda k, m: srv("update public.save_audit set at = now() - interval '%d minutes' where player_id = '%s'" % (m, hid(k)))
            def done(k, res):
                ago(k, 31); r = nxt().get(hid(k)); return json.loads(srv("select public.audit_done('%s', %d, '%s', '%s')" % (hid(k), r['rev'], r['at'], json.dumps(res)))) if r else None
            whole = lambda drift=2000, books=True: {'ok': True, 'books': books, 'cash': 50000, 'drift': drift, 'breaks': [], 'up': 0, 'n': 40}
            broke = lambda jump, drift: {'ok': True, 'books': True, 'cash': 50000 + jump, 'drift': drift, 'breaks': [{'i': 7, 't': 100, 'jump': jump, 'bal': 50000 + jump}], 'up': jump, 'n': 41}
            rose = lambda drift: {'ok': True, 'books': True, 'cash': 815500, 'drift': drift, 'breaks': [], 'up': 0, 'n': 40}
            bflags = lambda k: json.loads(sql("select coalesce(jsonb_agg(jsonb_build_object('over', over, 'n', n, 'open', cleared_at is null, 'restore', data ->> 'restore') order by id), '[]'::jsonb)::text from public.cheat_flags where player_id = '%s' and kind = 'bok'" % hid(k)))
            cashOf = lambda k: sql("select summary ->> 'cash' from public.saves where player_id = '%s'" % hid(k))
            hist = lambda k: sql("select coalesce(string_agg(summary ->> 'cash', ',' order by created_at, id), '') from public.save_hist where player_id = '%s'" % hid(k))
            hsave('Ba', 15000, 'sjark', debt=20000); hsave('Ba', 16000, 'sjark', debt=20000)
            BK['next'] = hid('Ba') in nxt(); BK['whole'] = done('Ba', whole(5000)); BK['after'] = hid('Ba') in nxt()
            BK['row'] = sql("select drift || ':' || (clean_at is not null) from public.save_audit where player_id = '%s'" % hid('Ba'))
            # 15.12.2026 (20261215200000_egress_ned.sql, the egress): a new save of an account read before waits 30 minutes, 5 with an open bok mark
            H['Bt'] = {'sub': hid('Bt'), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H['Bt'], 'authenticated')
            hsave('Bt', 15000, 'sjark'); BK['tFirst'] = hid('Bt') in nxt(); done('Bt', whole(2000))
            hsave('Bt', 15001, 'sjark'); BK['tNow'] = hid('Bt') in nxt(); ago('Bt', 29); BK['t29'] = hid('Bt') in nxt(); ago('Bt', 31); BK['t31'] = hid('Bt') in nxt()
            done('Bt', broke(3722, 5722)); BK['tF'] = [f['open'] for f in bflags('Bt')]
            hsave('Bt', 15002, 'sjark'); ago('Bt', 4); BK['tBok4'] = hid('Bt') in nxt(); ago('Bt', 6); BK['tBok6'] = hid('Bt') in nxt()
            srv("update public.save_audit set rev = (select rev from public.saves where player_id = '%s') where player_id = '%s'" % (hid('Bt'), hid('Bt')))
            # the switch off: 3 722 kr written in is marked, the save stands, and the same breach read once more is not a second one
            hsave('Ba', 19722, 'sjark', debt=20000); BK['small'] = done('Ba', broke(3722, 8722)); BK['smallF'] = bflags('Ba'); BK['smallCash'] = cashOf('Ba')
            sql("update public.saves set rev = rev + 1 where player_id = '%s'" % hid('Ba')); done('Ba', dict(broke(3722, 8722), breaks=[{'i': 9, 't': 160, 'jump': 3722, 'bal': 53722}])); BK['again'] = bflags('Ba')
            fid = lambda k: sql("select id from public.cheat_flags where player_id = '%s' and kind = 'bok' and cleared_at is null" % hid(k))
            BK['manual'] = [sql("select public.admin_bok_restore(%s)" % fid('Ba'), H['Ba'], 'authenticated', expect_err=True)[0], sql("select public.admin_bok_restore(%s)" % fid('Ba'), AD2, 'authenticated')]
            BK['manualCash'] = cashOf('Ba'); BK['fix'] = sql("select count(*) from public.fixes where player_id = '%s' and kind = 'tilbake' and done_at is null" % hid('Ba'))
            BK['pend'] = json.loads(sql("select public.fix_pending()", H['Ba'], 'authenticated')); BK['hist'] = hist('Ba')
            BK['prev'] = sql("select prev_summary ->> 'cash' from public.save_clean where player_id = '%s'" % hid('Ba'))
            # the save the server put back, read whole, takes no mark away; the first whole save the game makes from it does, and closes the row
            BK['backSelf'] = done('Ba', whole(5000)); BK['backSelfF'] = [f['open'] for f in bflags('Ba')]
            hsave('Ba', 15100, 'sjark', debt=20000); BK['backWhole'] = done('Ba', whole(5000)); BK['backF'] = [f['open'] for f in bflags('Ba')]
            BK['clean'] = sql("select (done_at is not null)::text from public.save_clean where player_id = '%s'" % hid('Ba')) + '/' + sql("select count(*) from public.fixes where player_id = '%s' and kind = 'tilbake' and done_at is null" % hid('Ba'))
            # the switch on: set back by itself; a drift that has risen with no break in the chain is a breach too. The written-in save
            # the game kept meanwhile is not the one put back the second time, and the mark stands while the game writes it back
            BK['setPl'] = sql("select public.admin_bok_set(true)", H['Ba'], 'authenticated', expect_err=True)[0]; sql("select public.admin_bok_set(true)", AD2, 'authenticated')
            hsave('Bb', 15000, 'sjark', debt=20000); hsave('Bb', 15500, 'sjark', debt=20000); done('Bb', whole(5000)); hsave('Bb', 815500, 'sjark', debt=20000); hsave('Bb', 815600, 'sjark', debt=20000)
            BK['histB'] = hist('Bb'); BK['auto'] = done('Bb', rose(805000)); BK['autoCash'] = cashOf('Bb'); BK['autoF'] = bflags('Bb'); BK['histB2'] = hist('Bb')
            done('Bb', whole(5000)); hsave('Bb', 815500, 'sjark', debt=20000); BK['loop'] = done('Bb', rose(805000)); BK['loopCash'] = cashOf('Bb'); BK['loopF'] = [(f['n'], f['open']) for f in bflags('Bb')]
            # what is no breach: a lower drift, a new game's drift from any drift, a save from before the books that gets them, and
            # the two kroner of slack only once
            for k in ('Bd', 'Be', 'Bf'):
                H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated'); hsave(k, 15000, 'sjark', debt=20000)
            done('Bd', whole(15000)); hsave('Bd', 15001, 'sjark', debt=20000); BK['lower'] = [done('Bd', whole(9000))['whole']]; hsave('Bd', 15002, 'sjark', debt=20000); BK['lower'].append(done('Bd', whole(-19500))['whole'])
            hsave('Bd', 2000, 'trebat'); BK['lower'].append(done('Bd', whole(2000))['whole']); BK['lowerF'] = bflags('Bd')
            done('Be', whole(50000, books=False)); hsave('Be', 15001, 'sjark', debt=20000); BK['mig'] = done('Be', whole(80000))['whole']; hsave('Be', 15002, 'sjark', debt=20000); BK['migThen'] = done('Be', whole(80500))['whole']
            done('Bf', whole(5000)); BK['slack'] = []
            for i in range(3): hsave('Bf', 15010 + i, 'sjark', debt=20000); BK['slack'].append(done('Bf', whole(5002 + 2 * i))['whole'])
            # no kept save from before: the mark stays and says so; «Fjern merket» takes the break and the drift as they are, also when
            # the break has moved in the chain; a save that cannot be read, or with a number no account holds, is noted and marks nothing
            hsave('Bc', 900000, 'sjark', debt=890000); BK['none'] = done('Bc', broke(880000, 882000)); BK['noneF'] = bflags('Bc')
            sql("select public.admin_cheat_clear(%s)" % fid('Bc'), AD2, 'authenticated')
            BK['cleared'] = done('Bc', dict(broke(880000, 882000), breaks=[{'i': 3, 't': 100, 'jump': 880000, 'bal': 1}])); BK['clearedF'] = [f['open'] for f in bflags('Bc')]
            hsave('Bc', 900001, 'sjark', debt=890000); BK['unread'] = [done('Bc', {'ok': False, 'why': 'unreadable'}).get('read')]
            hsave('Bc', 900002, 'sjark', debt=890000); BK['unread'].append(done('Bc', {'ok': True, 'books': True, 'cash': 1, 'drift': '10000000000000000000000', 'breaks': []}).get('read'))
            hsave('Bc', 900003, 'sjark', debt=890000); BK['unread'].append(done('Bc', {'ok': True, 'books': True, 'cash': 1, 'breaks': []}).get('read')); BK['unreadF'] = [f['open'] for f in bflags('Bc')]
            # 01.12.2026 (20261201150000_nullstill_ren.sql): an account set back by the admin ('nullstill') is clean from then on. The
            # breaks from before it stay in the ledger and are taken as seen; the first whole save after it is kept and the marks go;
            # a break after it is set back to that save (the switch is on here)
            H['Bg'] = {'sub': hid('Bg'), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H['Bg'], 'authenticated')
            old = {'i': 5, 't': 100, 'jump': 777000000, 'bal': 777050000}
            hsave('Bg', 777050000, 'sjark'); done('Bg', dict(broke(777000000, 777002000), breaks=[old]))
            sql("insert into public.fixes (player_id, kind, data, done_at, result) values ('%s', 'nullstill', '{\"type\":\"sjark\",\"cash\":118200}', now(), '{\"ok\":true,\"t\":200}')" % hid('Bg'))
            hsave('Bg', 118200, 'sjark'); BK['ngWhole'] = done('Bg', {'ok': True, 'books': True, 'cash': 118200, 'drift': 777002000, 'breaks': [old], 'up': 777000000, 'n': 60})
            BK['ngF'] = sql("select string_agg(kind || ':' || (cleared_at is not null), ',' order by kind) from public.cheat_flags where player_id = '%s'" % hid('Bg'))
            BK['ngKept'] = sql("select (summary ->> 'cash') || ':' || (created_at <= (select clean_at from public.save_audit where player_id = '%s')) from public.save_hist where player_id = '%s' order by created_at desc, id desc limit 1" % (hid('Bg'), hid('Bg')))
            hsave('Bg', 999999999, 'sjark'); BK['ngAgain'] = done('Bg', {'ok': True, 'books': True, 'cash': 999999999, 'drift': 1776883799, 'breaks': [old, {'i': 70, 't': 300, 'jump': 999881799, 'bal': 999999999}], 'up': 1776881799, 'n': 61})
            BK['ngCash'] = cashOf('Bg'); BK['ngOpen'] = [f['open'] for f in bflags('Bg')]
            BK['adm'] = json.loads(sql("select public.admin_bok()", AD2, 'authenticated'))
            BK['priv'] = [sql(q, H['Ba'], 'authenticated', expect_err=True)[0] for q in ("select public.audit_next(5)", "select public.audit_done('%s', 1, now(), '{}')" % hid('Ba'), "select public.bok_restore('%s')" % hid('Ba'),
                          "select public.admin_bok()", "select count(*) from public.save_audit", "select count(*) from public.save_clean", "select public.bok_on()")]
            BK['kind'] = sql("insert into public.fixes (player_id, kind, data) values ('%s', 'nullstill', '{\"type\":\"sjark\",\"cash\":118200}') returning kind" % hid('Bc'))
            BK['privAal1'] = sql("select public.admin_bok()", AD1, 'authenticated', expect_err=True)[0]
            sql("select public.admin_bok_set(false)", AD2, 'authenticated')
        except Exception as e: BK['err'] = str(e)[:300]
        # 15.12.2026 (20261215180000_juks_raffinert.sql): the savings and the tax account in the audit (bdrift), the first hour of an
        # account that sends a game played before it, the kilos per day kept 30 days, the stricter catch rule in the shadow, and the
        # admin's list of what waits for a person
        RJ = {}
        try:
            for k in ('Ra', 'Rb', 'Rc', 'Rd', 'Re', 'Rg', 'Rh', 'Ri'):
                H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated')
            wb = lambda drift=2000, bdrift=0, books=True: {'ok': True, 'books': books, 'cash': 50000, 'drift': drift, 'bank': 100000 + bdrift, 'bdrift': bdrift, 'breaks': [], 'up': 0, 'n': 40}
            bk = lambda k: json.loads(sql("select coalesce(jsonb_agg(jsonb_build_object('over', over, 'open', cleared_at is null, 'b0', data -> 'bdrift0', 'b1', data -> 'bdrift1') order by id), '[]'::jsonb)::text from public.cheat_flags where player_id = '%s' and kind = 'bok'" % hid(k)))
            sh = lambda k: sql("select coalesce(string_agg(kind || ':' || over, ',' order by kind), '') from public.cheat_shadow where player_id = '%s'" % hid(k))
            bdOf = lambda k: sql("select coalesce(bdrift::text, 'null') from public.save_audit where player_id = '%s'" % hid(k))
            # a whole save with the savings booked; then 4 476 506 kr written into the savings with the cash and its chain untouched
            hsave('Ra', 15000, 'sjark'); RJ['w0'] = done('Ra', wb(5000, 0)).get('whole'); RJ['bd0'] = bdOf('Ra')
            hsave('Ra', 15001, 'sjark'); RJ['w1'] = done('Ra', wb(5000, 999)).get('whole')   # (the øre bankMove moves and books as whole kroner: inside the slack of 1 000 kr)
            hsave('Ra', 15002, 'sjark'); RJ['bank'] = done('Ra', wb(5000, 4476506)); RJ['bankF'] = bk('Ra')
            # «Fjern merket» takes the bank as it is: the same bank read again is whole, and no shadow is written for it
            sql("select public.admin_cheat_clear(%s)" % sql("select id from public.cheat_flags where player_id = '%s' and kind = 'bok' and cleared_at is null" % hid('Ra')), AD2, 'authenticated')
            RJ['clrBd'] = bdOf('Ra'); hsave('Ra', 15003, 'sjark'); RJ['clrAgain'] = done('Ra', wb(5000, 4476506)).get('whole'); RJ['clrF'] = [f['open'] for f in bk('Ra')]; RJ['clrSh'] = sh('Ra')
            # a function from before the bank (no bdrift in its answer) changes nothing about the bank
            hsave('Ra', 15004, 'sjark'); r = wb(5000, 0); del r['bdrift']; RJ['oldFn'] = done('Ra', r).get('whole'); RJ['oldBd'] = bdOf('Ra')
            # the first read: books whole from the start and money in the savings never booked there goes to the shadow, no mark;
            # a save whose books began later (its cash drift is not a new game's) has nothing to stand against and goes nowhere
            hsave('Rb', 15000, 'sjark'); RJ['first'] = done('Rb', wb(2000, 4476506)).get('whole'); RJ['firstF'] = bk('Rb'); RJ['firstSh'] = sh('Rb')
            hsave('Rc', 15000, 'sjark'); RJ['firstOld'] = done('Rc', wb(5000, 300)).get('whole'); RJ['firstOldSh'] = sh('Rc'); RJ['firstOldBd'] = bdOf('Rc')
            # the first hour: 14 landings of up to a hold (1 000 kg in a snekke) eight seconds after the account was made are taken;
            # the same from an account two hours old is marked; one landing bigger than the hold in the first hour is marked
            hsave('Rd', 15000, 'snekke'); hsave('Re', 15000, 'snekke')
            sql("update public.players set created_at = now() - interval '2 hours' where id = '%s'" % hid('Re'))
            for k in ('Rd', 'Re'):
                for i in range(14): hland(k, 3100 + i, 'rjfirst', 999.9, 'Forut', 'none', '', '')
            RJ['young'] = [f['kind'] for f in flags('Rd')]; RJ['old2h'] = [(f['kind'], f['why']) for f in flags('Re')][:1]
            hland('Rd', 3200, 'rjfirst', 9000, 'Forut', 'none', '', ''); RJ['youngBig'] = [(f['kind'], f['why']) for f in flags('Rd')]
            # the first hour holds up to 30 holds in all: 30 of 999.9 kg are taken, the 31st is marked
            hsave('Ri', 15000, 'snekke')
            for i in range(30): hland('Ri', 3400 + i, 'rjcap', 999.9, 'Forut', 'none', '', '')
            RJ['cap30'] = [f['kind'] for f in flags('Ri')]; hland('Ri', 3430, 'rjcap', 999.9, 'Forut', 'none', '', ''); RJ['cap31'] = [(f['kind'], f['why']) for f in flags('Ri')]
            # the shadow's catch rule: 5 055 kg landed from a sjark (6 500 kg) with 466 kg reported is no mark (39 t of slack), but a
            # hit in the shadow; 5 055 kg with 2 000 kg reported is neither. The shadow keeps nobody out
            for k, cg in (('Rg', 466), ('Rh', 2000)):
                hsave(k, 15000, 'sjark'); sql("update public.players set created_at = now() - interval '5 days' where id = '%s'" % hid(k))
                for i in range(5): hland(k, 3300 + i, 'rjshadow', 1011, 'Skygge', 'none', '', '')
                sql("update public.landings set at = now() - interval '2 hours' where player_id = '%s'" % hid(k))
                sql("update public.cheat_bucket set at = now() - interval '2 hours' where player_id = '%s'" % hid(k))
                sql("select public.catch_put(3300, '[[101, %d]]')" % cg, H[k], 'authenticated')
                hland(k, 3310, 'rjshadow', 10, 'Skygge', 'none', '', '')
            RJ['shG'] = sh('Rg'); RJ['shGF'] = flags('Rg'); RJ['shH'] = sh('Rh')
            sql("select public.admin_cfg_set('cheat_on', 'true')", AD2, 'authenticated'); RJ['out'] = sql("select public.cheat_out('%s')" % hid('Rg')); sql("select public.admin_cfg_set('cheat_on', 'false')", AD2, 'authenticated')
            # the kilos per day: what was landed and reported today, kept when the rows are gone
            RJ['tick'] = int(sql("select public.catch_day_tick()")) > 0
            RJ['day'] = sql("select round(sum(land_kg)) || '/' || round(sum(catch_kg)) from public.catch_day where player_id = '%s' and d >= (now() at time zone 'Europe/Oslo')::date - 1" % hid('Rg'))
            # (a day older than yesterday is not worked out again: it stands when the rows behind it are gone)
            sql("insert into public.catch_day (player_id, d, land_kg, catch_kg) values ('%s', (now() at time zone 'Europe/Oslo')::date - 3, 4000, 1200)" % hid('Rg')); sql("select public.catch_day_tick()")
            RJ['dayKept'] = sql("select round(land_kg) || '/' || round(catch_kg) from public.catch_day where player_id = '%s' and d = (now() at time zone 'Europe/Oslo')::date - 3" % hid('Rg'))
            sql("insert into public.catch_day (player_id, d, land_kg, catch_kg) values ('%s', (now() at time zone 'Europe/Oslo')::date - 40, 1, 1)" % hid('Rg')); sql("select public.catch_day_tick()")
            RJ['dayOld'] = sql("select count(*) from public.catch_day where player_id = '%s' and d < (now() at time zone 'Europe/Oslo')::date - 30" % hid('Rg'))
            # the admin's list: the marks with the evidence, and the shadow; «Sett» on a shadow's hit; nobody else reaches it
            td = json.loads(sql("select public.admin_juks_todo()", AD2, 'authenticated')); whoOf = lambda k: hashlib.md5(('dsb' + hid(k)).encode()).hexdigest()[:10]
            mk = [m for m in td['marks'] if m['who'] == whoOf('Re')]
            RJ['tdMark'] = bool(mk) and sorted(k for k in ('audit', 'created', 'first_land', 'days', 'others', 'shadow') if k in mk[0]) == ['audit', 'created', 'days', 'first_land', 'others', 'shadow']
            RJ['tdShadow'] = sorted(s['kind'] for s in td['shadow'] if s['who'] in (whoOf('Rb'), whoOf('Rg')))
            RJ['tdRaw'] = 'user_01HS' in json.dumps(td)
            RJ['seen'] = [sql("select public.admin_shadow_seen('%s', 'land3t')" % whoOf('Rg'), AD2, 'authenticated'), sql("select (seen_at is not null)::text from public.cheat_shadow where player_id = '%s' and kind = 'land3t'" % hid('Rg'))]
            hland('Rg', 3320, 'rjshadow', 10, 'Skygge', 'none', '', ''); RJ['seen'].append(sql("select (seen_at is null)::text from public.cheat_shadow where player_id = '%s' and kind = 'land3t'" % hid('Rg')))
            RJ['priv'] = [sql(q, c, 'authenticated', expect_err=True)[0] for q, c in (("select public.admin_juks_todo()", H['Ra']), ("select public.admin_juks_todo()", AD1),
                          ("select public.admin_shadow_seen('x', 'bank0')", H['Ra']), ("select count(*) from public.cheat_shadow", H['Ra']), ("select count(*) from public.catch_day", H['Ra']), ("select public.catch_day_tick()", H['Ra']))]
        except Exception as e: RJ['err'] = str(e)[:300]
        # (the accounts above as read, so they do not fill the audit's queue the next blocks take 40 from)
        sql("insert into public.save_audit (player_id, rev) select player_id, rev from public.saves where player_id in (%s) on conflict (player_id) do update set rev = excluded.rev"
            % ','.join("'%s'" % hid(k) for k in ('Ra', 'Rb', 'Rc', 'Rd', 'Re', 'Rg', 'Rh', 'Ri')))
        # Steg 180 U1 (20261201170000_utestenging.sql): two warnings, then closing. Each new mark 'bok' is one warning, and the row
        # 'tilbake' the game reads carries its number; the third proof proposes closing, and a person closes it in /admin (or the
        # switch auto); a closed account's own writes are refused, the appeal and the player row are not; «Fjern merket» takes a
        # warning back and ends a closing; ban_tidy ends a closing after keep_days
        UB = {}
        try:
            for k in ('Ua', 'Ub', 'Uc', 'Ud'):
                H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated')
            sql("select public.admin_bok_set(true)", AD2, 'authenticated')
            # (nothing counts until the admin sets from when, the day the terms say it: Jonas 01.12.2026)
            UB['dormant'] = sql("select (from_at = 'infinity')::text || ':' || (select count(*) from public.strikes) || ':' || (select count(*) from public.cheat_flags where kind = 'bok') from public.ban_cfg"); sql("select public.admin_ban_cfg(null, null, now() - interval '1 hour')", AD2, 'authenticated')
            nst = lambda k: int(sql("select count(*) from public.strikes where player_id = '%s' and revoked_at is null" % hid(k)))
            told = lambda k: sql("update public.fixes set done_at = now() where player_id = '%s' and kind = 'tilbake' and done_at is null" % hid(k))   # (the game loaded the save put back)
            shut = lambda k: sql("update public.cheat_flags set cleared_at = now() where player_id = '%s' and kind = 'bok' and cleared_at is null" % hid(k))   # (the account came back whole)
            st = lambda k: json.loads(sql("select public.ban_state()", H[k], 'authenticated'))
            hsave('Ua', 15000, 'sjark', debt=20000); hsave('Ua', 15500, 'sjark', debt=20000); done('Ua', whole(5000)); hsave('Ua', 815500, 'sjark', debt=20000)
            done('Ua', broke(800000, 805000)); UB['s1'] = nst('Ua')
            UB['fix1'] = json.loads(sql("select data::text from public.fixes where player_id = '%s' and kind = 'tilbake' order by id desc limit 1" % hid('Ua')) or 'null')
            sql("update public.saves set rev = rev + 1 where player_id = '%s'" % hid('Ua')); done('Ua', broke(800000, 805000)); UB['s1again'] = nst('Ua')
            # written in again before the game was told: the same case; after it was told, another breach on the open mark is the next warning
            hsave('Ua', 915500, 'sjark', debt=20000); done('Ua', broke(900000, 905000)); UB['s1told'] = nst('Ua')
            told('Ua'); hsave('Ua', 1015500, 'sjark', debt=20000); done('Ua', broke(1000000, 1005000)); UB['s2'] = nst('Ua')
            UB['fix2'] = json.loads(sql("select data::text from public.fixes where player_id = '%s' and kind = 'tilbake' order by id desc limit 1" % hid('Ua')) or 'null')
            told('Ua'); hsave('Ua', 1115500, 'sjark', debt=20000); done('Ua', broke(1100000, 1105000)); UB['s3'] = nst('Ua')
            UB['prop'] = sql("select string_agg(status, ',') from public.bans where player_id = '%s'" % hid('Ua')); UB['stProp'] = st('Ua')
            UB['saveProp'] = hsave('Ua', 1015600, 'sjark', debt=20000).get('ok')
            # the markets: Ua's listing with Ub's bid held, and Ub's listing with Ua's bid on top over Uc's
            lst = lambda who, nm: sql("insert into public.listings (seller, seller_name, vid, type, name, vessel, value, start_kr, hours, port, x, y, until) values ('%s', 'S', '%s', 'sjark', '%s', '{}', 1000000, 500000, 24, 'P', 1, 1, now() + interval '1 day') returning id" % (hid(who), nm, nm))
            la, lb = lst('Ua', 'ua1'), lst('Ub', 'ub1')
            sql("insert into public.bids (listing, player_id, kr, fee, state) values (%s, '%s', 600000, 6000, 'held'); update public.listings set top_kr = 600000, top_player = '%s', bids_n = 1 where id = %s" % (la, hid('Ub'), hid('Ub'), la))
            sql("insert into public.bids (listing, player_id, kr, fee, state) values (%s, '%s', 550000, 0, 'held'), (%s, '%s', 700000, 0, 'held'); update public.listings set top_kr = 700000, top_player = '%s', bids_n = 2 where id = %s" % (lb, hid('Uc'), lb, hid('Ua'), hid('Ua'), lb))
            bid = sql("select id from public.bans where player_id = '%s' and status = 'forslag'" % hid('Ua'))
            UB['setPriv'] = [sql("select public.admin_ban_set(%s, true)" % bid, H['Ua'], 'authenticated', expect_err=True)[0], sql("select public.admin_ban_set(%s, true)" % bid, AD1, 'authenticated', expect_err=True)[0]]
            UB['set'] = sql("select public.admin_ban_set(%s, true, 'tre brudd')" % bid, AD2, 'authenticated'); UB['stBan'] = st('Ua')
            UB['banFlag'] = sql("select count(*) from public.cheat_flags where player_id = '%s' and kind = 'ban' and cleared_at is null" % hid('Ua'))
            e = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-qAt', '-c', "set role authenticated; set request.jwt.claims = '%s'; select public.save_put4('x', now(), 100, null, true, '{}', 'devH', 'H', false)" % json.dumps(H['Ua']))
            UB['saveBan'] = [e.returncode != 0, 'ERROR:  banned' in e.stderr]
            UB['newsBan'] = sql("select public.news_put('boat', 3000, 1, 1, 'B', 'C', '{}')", H['Ua'], 'authenticated', expect_err=True)[0]
            UB['helloBan'] = sql("select public.tm_hello('{}') is not null", H['Ua'], 'authenticated')
            UB['fbBan'] = sql("select public.fb_send2('bug', 'Jeg har ikke jukset', 0, '[]', '{}') is not null", H['Ua'], 'authenticated')
            UB['srvWrite'] = srv("update public.saves set game_t = game_t where player_id = '%s' returning 'ok'" % hid('Ua'))
            UB['mkt'] = [sql("select state from public.listings where id = %s" % la), sql("select string_agg(state, ',') from public.bids where listing = %s" % la),
                         sql("select kr from public.broker_ledger where player_id = '%s' and listing = %s and kind = 'release'" % (hid('Ub'), la)),
                         sql("select state || ':' || top_kr || ':' || (top_player = '%s') from public.listings where id = %s" % (hid('Uc'), lb)),
                         sql("select state from public.bids where listing = %s and player_id = '%s'" % (lb, hid('Ua')))]
            cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            UB['outTop'] = sql("select public.cheat_out_world('%s')" % hid('Ua')); sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false'))
            UB['list'] = [b['status'] for b in json.loads(sql("select public.admin_ban_list()", AD2, 'authenticated'))['bans'] if b['player'] == hid('Ua')]
            # «Fjern merket» on the mark 'ban' ends the closing; on a mark 'bok' it takes that warning back
            sql("select public.admin_cheat_clear(%s)" % sql("select id from public.cheat_flags where player_id = '%s' and kind = 'ban' and cleared_at is null" % hid('Ua')), AD2, 'authenticated')
            UB['lifted'] = [sql("select string_agg(status, ',' order by id) from public.bans where player_id = '%s'" % hid('Ua')), st('Ua')['banned'], hsave('Ua', 15000, 'sjark', debt=20000).get('ok')]
            hsave('Ub', 15000, 'sjark', debt=20000); hsave('Ub', 15500, 'sjark', debt=20000); done('Ub', whole(5000)); hsave('Ub', 415500, 'sjark', debt=20000); done('Ub', broke(400000, 405000))
            sql("update public.strikes set at = now() - interval '400 days' where id = (select min(id) from public.strikes where player_id = '%s')" % hid('Ua')); UB['old'] = st('Ua')['strikes']
            UB['ubBefore'] = nst('Ub'); shut('Ub'); sql("update public.cheat_flags set cleared_at = null where player_id = '%s' and kind = 'bok'" % hid('Ub'))
            UB['ubAudit'] = nst('Ub')
            sql("select public.admin_cheat_clear(%s)" % sql("select id from public.cheat_flags where player_id = '%s' and kind = 'bok' and cleared_at is null" % hid('Ub')), AD2, 'authenticated')
            UB['ubAfter'] = [nst('Ub'), st('Ub')['strikes']]
            # no warnings (max 0): the first proof proposes; the switch auto cannot be turned on from /admin (20261201220000_utestenging_kjop.sql:
            # a person closes, the terms § 10), so the proposal closes nothing until the admin sets it; ban_tidy ends a closing after keep_days
            UB['cfg'] = json.loads(sql("select public.admin_ban_cfg(true, 0)", AD2, 'authenticated'))['auto']
            hsave('Uc', 15000, 'sjark', debt=20000); hsave('Uc', 15500, 'sjark', debt=20000); done('Uc', whole(5000)); hsave('Uc', 515500, 'sjark', debt=20000); done('Uc', broke(500000, 505000))
            UB['auto'] = [sql("select status from public.bans where player_id = '%s'" % hid('Uc')), st('Uc')['banned']]
            sql("select public.admin_ban_set(%s, true, 'regnskapet')" % sql("select id from public.bans where player_id = '%s' and status = 'forslag'" % hid('Uc')), AD2, 'authenticated')
            UB['why'] = [st('Uc').get('why'), st('Uc').get('note')]
            # a closed account cannot buy, also when the purchase is written with the service role (shop-checkout)
            UB['buy'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-qAt', '-c', "set role service_role; insert into public.purchases (id, player_id, product_id, amount_nok, status) values ('cs_uc1', '%s', 'haill', 39, 'open')" % hid('Uc')).stderr.count('banned')
            # a closed account may still be deleted (GDPR art. 17): its listing keeps no seller, its row in bans stays
            hsave('Ud', 15000, 'sjark', debt=20000); hsave('Ud', 15500, 'sjark', debt=20000); done('Ud', whole(5000)); hsave('Ud', 515500, 'sjark', debt=20000); done('Ud', broke(500000, 505000))
            sql("select public.admin_ban_set(%s, true, 'regnskapet')" % sql("select id from public.bans where player_id = '%s' and status = 'forslag'" % hid('Ud')), AD2, 'authenticated')
            lst('Ud', 'ud1'); UB['del'] = [st('Ud')['banned'], sql("select public.delete_me2()", H['Ud'], 'authenticated') == hid('Ud'),
                         sql("select count(*) from public.players where id = '%s'" % hid('Ud')), sql("select count(*) from public.bans where player_id = '%s' and status = 'aktiv'" % hid('Ud'))]
            sql("select public.admin_ban_cfg(false, 2)", AD2, 'authenticated')
            sql("update public.bans set set_at = now() - interval '800 days', email_hmac = 'x' where player_id = '%s'" % hid('Uc')); srv("select public.ban_tidy()")
            UB['tidy'] = [sql("select status || ':' || (email_hmac is null) from public.bans where player_id = '%s'" % hid('Uc')), st('Uc')['banned'],
                          sql("select count(*) from public.cheat_flags where player_id = '%s' and kind = 'ban' and cleared_at is null" % hid('Uc'))]
            UB['buyAfter'] = srv("insert into public.purchases (id, player_id, product_id, amount_nok, status) values ('cs_uc2', '%s', 'haill', 39, 'open') returning 'ok'" % hid('Uc'))
            # U5 (20261201200000_utestenging_admin.sql): the admin closes an account at once, and sees what is to be paid back: a haill × 3 with
            # one used (two thirds), a tune of two hours started an hour ago (half), a design (kept for good)
            sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, paid_at, payment_intent) values ('cs_ub1', '%s', 'haill_3', 99, 'paid', now(), 'pi_ub1'), ('cs_ub2', '%s', 'trim_2', 29, 'paid', now(), 'pi_ub2'), ('cs_ub3', '%s', 'des_totone', 29, 'paid', now(), 'pi_ub3')" % (hid('Ub'), hid('Ub'), hid('Ub')))
            sql("insert into public.grants (player_id, product_id, purchase_id, n, data, used_at) values ('%s', 'haill_3', 'cs_ub1', 0, '{\"give\":\"haill\"}', now()), ('%s', 'haill_3', 'cs_ub1', 1, '{\"give\":\"haill\"}', null), ('%s', 'haill_3', 'cs_ub1', 2, '{\"give\":\"haill\"}', null)" % (hid('Ub'), hid('Ub'), hid('Ub')))
            sql("insert into public.grants (player_id, product_id, purchase_id, n, data, done_at) values ('%s', 'trim_2', 'cs_ub2', 0, '{\"give\":\"trim\",\"k\":\"t2\"}', now() - interval '1 hour'), ('%s', 'des_totone', 'cs_ub3', 0, '{\"give\":\"cos\",\"k\":\"totone\"}', now())" % (hid('Ub'), hid('Ub')))
            pubUb = sql("select left(md5('dsb' || '%s'), 10)" % hid('Ub'))
            UB['newPriv'] = [sql("select public.admin_ban_new('%s', 'x')" % pubUb, H['Ub'], 'authenticated', expect_err=True)[0], sql("select public.admin_ban_new('%s', ' ')" % pubUb, AD2, 'authenticated', expect_err=True)[0]]
            UB['new'] = json.loads(sql("select public.admin_ban_new('%s', 'Jonas: skrevet inn tre ganger')" % pubUb, AD2, 'authenticated')).get('ok')
            UB['newAgain'] = json.loads(sql("select public.admin_ban_new('%s', 'igjen')" % pubUb, AD2, 'authenticated')).get('why')
            bl = [b for b in json.loads(sql("select public.admin_ban_list()", AD2, 'authenticated'))['bans'] if b['who'] == pubUb]
            UB['refund'] = [(r['product'], r['what'], r['back']) for r in (bl[0]['refund'] if bl else [])];
            UB['refunded'] = [sql("select public.admin_ban_refunded('cs_ub1', 66)", H['Ub'], 'authenticated', expect_err=True)[0], sql("select public.admin_ban_refunded('cs_ub1', 66)", AD2, 'authenticated'), sql("select public.admin_ban_refunded('cs_ub1', 66)", AD2, 'authenticated'),
                              [(r['what'], r['back']) for b in json.loads(sql("select public.admin_ban_list()", AD2, 'authenticated'))['bans'] if b['who'] == pubUb for r in b['refund'] if r['product'] == 'haill_3']]
            UB['refundPriv'] = [sql(q, H['Ub'], 'authenticated', expect_err=True)[0] for q in ("select public.ban_refund('%s', now())" % hid('Ub'), "select public.ban_grant_hours('{}')")]
            UB['newSt'] = [bl[0]['status'] if bl else None, bl[0]['note'] if bl else None, st('Ub')['banned']]
            # U2 (20261201210000_utestenging_epost.sql): the e-mail of a closing as a keyed hash; a new account with the same is a proposal for a
            # person, one with another address leaves nothing; the hashes are only asked for while a closing has one
            bidUb = sql("select id from public.bans where player_id = '%s' and status = 'aktiv'" % hid('Ub'))
            n0 = json.loads(srv("select public.ban_mail_next(10)")); UB['mailOpen'] = [int(bidUb) in [b['id'] for b in n0['bans']], srv("select public.ban_mail_open('%s')" % hid('Ub')) == bidUb]
            hh = 'ab' * 32; srv("select public.ban_mail_set(%s, '%s')" % (bidUb, hh)); srv("select public.ban_mail_set(%s, 'ikke-hex')" % bidUb)
            sql("update public.ban_cfg set mail_at = now()")
            for k in ('Ue', 'Uf'):
                H[k] = {'sub': hid(k), 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H[k], 'authenticated')
            n1 = json.loads(srv("select public.ban_mail_next(10)")); news = {r['p']: r['at'] for r in n1['new']}
            UB['mailNew'] = [sorted(news) == sorted([hid('Ue'), hid('Uf')]), srv("select email_hmac from public.bans where id = %s" % bidUb) == hh, srv("select coalesce(public.ban_mail_open('%s')::text, '-')" % hid('Ub'))]
            UB['mailCheck'] = [json.loads(srv("select public.ban_mail_check('%s', '%s', '%s')" % (hid('Ue'), hh, news.get(hid('Ue'))))).get('match'),
                               json.loads(srv("select public.ban_mail_check('%s', '%s', '%s')" % (hid('Uf'), 'cd' * 32, news.get(hid('Uf'))))).get('match'),
                               sql("select string_agg(status || ':' || (reason ->> 'why'), ',') from public.bans where player_id = '%s'" % hid('Ue')),
                               sql("select count(*) from public.bans where player_id = '%s'" % hid('Uf')), json.loads(srv("select public.ban_mail_next(10)"))['new'], st('Ue')['banned'],
                               srv("select (public.ban_mail_open('%s') is not null)::text" % hid('Ue'))]
            # a proposal nobody decides is turned down after 90 days, and its hash goes
            sql("update public.bans set at = now() - interval '100 days', email_hmac = '%s' where player_id = '%s' and status = 'forslag'" % ('ef' * 32, hid('Ue'))); srv("select public.ban_tidy()")
            UB['stale'] = sql("select status || ':' || (email_hmac is null) || ':' || coalesce(note, '') from public.bans where player_id = '%s' order by id desc limit 1" % hid('Ue'))
            UB['mailPriv'] = [sql(q, H['Uf'], 'authenticated', expect_err=True)[0] for q in ("select public.ban_mail_next(5)", "select public.ban_mail_set(1, null)", "select public.ban_mail_check('x', null, now())", "select public.ban_mail_open('x')")]
            UB['priv'] = [sql(q, H['Ub'], 'authenticated', expect_err=True)[0] for q in ("select count(*) from public.bans", "select count(*) from public.strikes", "select count(*) from public.ban_cfg",
                          "select public.banned('%s')" % hid('Ua'), "select public.ban_activate(1, 'x')", "select public.ban_tidy()", "select public.admin_ban_list()", "select public.admin_ban_lift(1)", "select public.admin_ban_cfg(true)")]
            sql("select public.admin_bok_set(false)", AD2, 'authenticated')
        except Exception as e: UB['err'] = str(e)[:300]
        sql("delete from public.cheat_flags where kind in ('bok', 'ban')")   # (the race's file is run once more further down, with the kinds it knew)
        HW['priv'] = [sql(q, H['Wa'], 'authenticated', expect_err=True)[0] for q in ("select public.cheat_w('{}')", "select public.cheat_sum_ok('{}')", "select public.cheat_num('{}', 'cash')", "select * from public.cheat_step('{}', '{}', '[]', false)")]
        # crab is never reported as catch, so crab landed is not held against the catch
        for i in range(7): sql("""select public.land_put(%d, 2025, 'hs5ekte', 'none', '[{"sp":"krabbe","kg":500,"kgq":0}]', 'Krabbe')""" % (3000 + i), H['8'], 'authenticated')
        sql("update public.landings set at = now() - interval '2 hours' where player_id = '%s'; update public.cheat_bucket set at = now() - interval '2 hours' where player_id = '%s'" % (hid('8'), hid('8')))
        sql("""select public.land_put(3010, 2025, 'hs5ekte', 'none', '[{"sp":"krabbe","kg":100,"kgq":0}]', 'Krabbe')""", H['8'], 'authenticated'); HS['crab'] = flags('8', 'land')
        # the switch off: the mark is only written, the marked account is in every list
        sql("select public.lag_join('hs5lag')", H['3'], 'authenticated'); sql("select public.lag_join('hs5lag')", H['4'], 'authenticated')
        sql("select public.push_sub('https://fcm.googleapis.com/fcm/send/hs5', 'BPkeyH', 'authkeyH', 'no')", H['5'], 'authenticated')
        sql("select public.push_sub('https://fcm.googleapis.com/fcm/send/hs3', 'BPkeyH3', 'authkeyH3', 'no')", H['3'], 'authenticated')
        def lists(who):
            wt = json.loads(sql("select public.world_top(20, 'open')", H[who], 'authenticated')); bt = json.loads(sql("select public.bygde_top(20)", H[who], 'authenticated')).get('nord') or {}
            et = json.loads(sql("select public.ev_top('hs5ev', 2025)", H[who], 'authenticated'))
            sql("update public.world_agg set at = now() - interval '2 minutes'"); ag = json.loads(sql("select public.world_agg_get(2025)"))
            sql("delete from public.push_queue where tag = 'top-week'"); sql("select public.push_week(true)", None, 'service_role')
            pw = sql("select coalesce(string_agg(body, ' | '), '') from public.push_queue where tag = 'top-week' and player_id = '%s'" % hid(who))
            return {'top': 'JuksA' in [r['boat'] for r in wt['rows']], 'topMine': (wt.get('mine') or {}).get('kg'), 'bygd': 'hs5juks' in [r['port'] for r in bt.get('rows') or []],
                    'bygdMine': (bt.get('mine') or {}).get('port'), 'ev': 'JuksA' in [r['boat'] for r in et['rows']], 'evMine': (et.get('mine') or {}).get('kg'), 'evKg': et['kg'],
                    'open': ag['open'], 'push': 'JuksA' in pw, 'pushMe': 'Du leverte 27,0 t, plass 1' in pw and 'er «JuksA»' in pw}
        def lag(who):
            g = json.loads(sql("select public.lag_get(20)", H[who], 'authenticated')); return {'kg': g['kg'], 'hit': g['hit'], 'm': sorted(m['kg'] for m in g['members'])}
        HS['off'] = lists('5'); HS['cfgPl'] = sql("select public.admin_cfg_set('cheat_on', 'true')", H['1'], 'authenticated', expect_err=True)[0]
        HS['cfgBad'] = sql("select public.admin_cfg_set('cheat_on', '1')", AD2, 'authenticated', expect_err=True)[0]
        sql("select public.admin_cfg_set('cheat_on', 'true')", AD2, 'authenticated')
        # on: out for the others (and the goal is not reached on the marked kilos), in for itself
        HS['on'] = lists('5'); HS['onSelf'] = lists('3'); HS['lagOn'] = lag('4'); HS['lagSelf'] = lag('3')
        HS['lagHit'] = sql("select count(*) from public.lag_hits where port = 'hs5lag'")
        # the admin: the list with the public id, «La stå» keeps it out, «Fjern merket» takes it in again; nobody else reads or clears
        al = json.loads(sql("select public.admin_cheat_list(500)", AD2, 'authenticated')); who3 = hashlib.md5(('dsb' + hid('3')).encode()).hexdigest()[:10]
        mine = [r for r in al['rows'] if r['who'] == who3 and not r['cleared']]
        HS['adm'] = {'on': al['on'], 'n': len(mine), 'kind': [r['kind'] for r in mine], 'raw': 'user_01HS3' in json.dumps(al), 'keys': sorted(mine[0].keys()) if mine else None}
        HS['admPl'] = [sql(q, H['3'], 'authenticated', expect_err=True)[0] for q in ("select public.admin_cheat_list(10)", "select public.admin_cheat_clear(%d)" % (mine[0]['id'] if mine else 0),
                       "select public.admin_cheat_keep(%d)" % (mine[0]['id'] if mine else 0), "select count(*) from public.cheat_flags", "select count(*) from public.cheat_bucket", "select public.cheat_out('x')",
                       "select public.cheat_flag('user_01HS4', 'cash', 1, '{}')", "select public.cheat_land('user_01HS4', 1e9)")]
        HS['admAal1'] = sql("select public.admin_cheat_list(10)", AD1, 'authenticated', expect_err=True)[0]
        HS['admAnon'] = sql("select public.admin_cheat_list(10)", {}, 'anon', expect_err=True)[0]
        HS['keep'] = sql("select public.admin_cheat_keep(%d)" % mine[0]['id'], AD2, 'authenticated') if mine else None; HS['kept'] = lists('5')['top']
        HS['clear'] = sql("select public.admin_cheat_clear(%d)" % mine[0]['id'], AD2, 'authenticated') if mine else None
        HS['cleared'] = lists('5'); HS['lagCleared'] = lag('4')
        hland('3', 3373, 'hs5juks', 10, 'JuksA', 'none', '', ''); HS['again'] = [f['open'] for f in flags('3')]
        sql("select public.admin_cfg_set('cheat_on', 'false')", AD2, 'authenticated')
        w3 = 27000; ex = {'top': False, 'bygd': False, 'ev': False, 'push': False}
        print(ok(HS['cashPut'] is True and HS['cashKept'] == '1400000' and [(f['kind'], f['open']) for f in HS['cash']] == [('cash', True)] and 1000000 <= HS['cash'][0]['over'] <= 1100000),
              'HS5: a save with a million kroner too much gets a mark, and the save is taken as it is', {k: HS[k] for k in ('cashPut', 'cashKept', 'cash')})
        print(ok(HS['away'] == [] and HS['awayThen'] == ['cash']), 'HS5: a real save after three days away with the boats on a plan gets no mark (the same rise right after does)', {k: HS[k] for k in ('away', 'awayThen')})
        print(ok(HS['keep_conflict'] == ['cash'] and HS['keep_auto'] == []), '08.12.2026: a save the player kept herself is no save to measure the kroner from (written back up to it: marked); a rolling one still is', {k: HS[k] for k in ('keep_conflict', 'keep_auto')})
        print(ok([(f['kind'], f['why']) for f in HS['land']] == [('land', 'fleet')] and HS['land'][0]['n'] == 3 and HS['landRows'] == '3/27000'),
              'HS5: landings above what the fleet can have taken get one mark, and the landings are taken', {k: HS[k] for k in ('land', 'landRows')})
        print(ok(HS['landAway'] == []), 'HS5: a landing after days away that the fleet could have taken gets no mark', HS['landAway'])
        print(ok([(f['kind'], f['why'], f['over']) for f in HS['catch']] == [('land', 'catch', 500)] and HS['catchOk'] == [] and HS['crab'] == [] and HS['follow'] == 'cash:7,land:1'),
              "HS5: landings above the reported catch get a mark, with the catch reported they do not; a guest's mark follows the landings to the account", {k: HS[k] for k in ('catch', 'catchOk', 'crab', 'follow')})
        # (the bucket of HS5b takes a wooden boat's 15 000 kr off the first of the three: 235 000 + 250 000 + 250 000 − 300 000)
        print(ok(HS['step1'] == [] and [f['kind'] for f in HS['step']] == ['cash'] and 434000 <= HS['step'][0]['over'] <= 435100 and HS['step'][0]['n'] == 2 and HS['first'] == ['cash'] and HS['nocash'] == ['cash']),
              "HS5: the slack is per day and not per save, an account's first save is checked, and a save without a cash between two does not hide the rise", {k: HS[k] for k in ('step1', 'step', 'first', 'nocash')})
        print(ok(all(HW[k] == [] for k in 'abcde')), 'HS5b: money from the savings and the tax account, a vessel bought with loans and a trade-in, the boat stood in changing in a fleet of two, '
              'rights sold to the register and a mission paid in one piece give no mark (the real cases of 27.11.2026)', {k: HW[k] for k in 'abcde'})
        print(ok(HW['f'] == [] and HW['i'] == [] and HW['k'] == []), 'HS5b: a save taken back from the kept ones, a boat bought from another player and a correction from the admin give no mark', {k: HW[k] for k in 'fik'})
        print(ok([(f['kind'], f['n']) for f in HW['g']] == [('cash', 1)] and 500000 <= HW['g'][0]['over'] <= 510000 and [(f['kind'], f['n']) for f in HW['h']] == [('cash', 1)] and 530000 <= HW['h'][0]['over'] <= 540000),
              'HS5b: a million written in and paid on the loan, or spent on a boat, before the save is marked (the loans and the vessels are in the summary)', {k: HW[k] for k in 'gh'})
        print(ok(HW['jOld'] == [] and HW['j'] == ['cash'] and HW['jData'] == 'kept:2'), 'HS5b: a summary from a game not yet updated marks nothing, and the next that can be read stands against the last that could', {k: HW[k] for k in ('jOld', 'j', 'jData')})
        print(ok(HW['m'] == [] and HW['n'] == ['cash'] and HW['o'] == [] and HW['q'] == []), 'HS5b: a new game from a company in debt is no rise (the debt gone with the boat still there is), nor is a second device with a game '
              'not yet updated and six hours of fishing, nor the first save that can be read of an account that has saved before', {k: HW[k] for k in 'mnoq'})
        print(ok([f['kind'] for f in HW['p']] == ['cash'] and HW['pIn'] == '1150000'), "HS5b: a purchase at the broker's lets the type bought in, and another boat written in beside it counts", {k: HW[k] for k in ('p', 'pIn')})
        print(ok(all(HW['priv'])), 'HS5b: a player cannot call the new helpers', HW['priv'])
        # Puben 2 P3 (20261204100000_poker_ledger.sql; Jonas 04.12.2026 «Ingen tak, endre sjekken»): the card table's sittings explain a rise
        # in the cash, at most what the two at one pub can have lost (poker_port, 24 000 kr a harbour in two hours); a sitting reported
        # with more than that is still unexplained; the game's report is the only way in, and no one reads the rows but the check
        PK = {}; HP = {k: {'sub': hid('P' + k), 'role': 'authenticated'} for k in ('1', '2', '3')}
        for k in HP: sql("select public.tm_hello('{}')", HP[k], 'authenticated'); H['P' + k] = HP[k]
        acc = lambda k: float(sql("select coalesce(max(kr), 0) from public.cheat_cash where player_id = '%s'" % hid('P' + k)) or 0)
        hsave('P1', 15000); sql("select public.poker_put(20000, 12, 'finnsnes')", HP['1'], 'authenticated', expect_err=True); sql("select public.poker_put(20000, 9, 'tromso')", HP['1'], 'authenticated', expect_err=True)
        hsave('P1', 55000); PK['won'] = [acc('1'), [f['kind'] for f in flags('P1')]]
        hsave('P2', 15000); hsave('P2', 55000); PK['none'] = acc('2')
        hsave('P3', 15000); sql("select public.poker_put(1000000, 5, 'finnsnes')", HP['3'], 'authenticated', expect_err=True); hsave('P3', 1015000); PK['forged'] = [acc('3'), [f['kind'] for f in flags('P3')]]
        PK['anon'] = sql("select public.poker_put(1, 1, 'x')", None, 'anon', expect_err=True)[0]
        PK['read'] = sql("select count(*) from public.poker_ledger", HP['1'], 'authenticated', expect_err=True)[0]
        PK['bad'] = sql("select public.poker_put(5, -1, 'x')", HP['1'], 'authenticated', expect_err=True)[0]
        PK['rows'] = sql("select count(*) || ':' || sum(kr) || ':' || string_agg(port, ',' order by id) from public.poker_ledger where player_id = '%s'" % hid('P1'), expect_err=True) if os.environ.get('SQL_POKER') == '0' else sql("select count(*) || ':' || sum(kr) || ':' || string_agg(port, ',' order by id) from public.poker_ledger where player_id = '%s'" % hid('P1'))
        print(ok(PK['won'][0] == 0 and PK['won'][1] == [] and PK['none'] > 20000 and PK['rows'] == '2:40000:finnsnes,tromso'),
              'Puben 2 P3: 40 000 kr won at two pubs explains the rise (nothing unexplained); the same rise without the sittings is unexplained', PK)
        print(ok(PK['forged'][0] > 900000 and PK['forged'][1] == ['cash']), 'Puben 2 P3: a sitting reported with a million at one pub explains no more than the 36 000 the three there can lose (poker_port since P4): marked', PK['forged'])
        print(ok(PK['anon'] and PK['read'] and PK['bad']), 'Puben 2 P3: anon cannot report a sitting, a player cannot read the rows, a sitting with negative hands is refused', [PK['anon'], PK['read'], PK['bad']])
        g = BK.get
        print(ok(not g('err') and g('next') is True and (g('whole') or {}).get('whole') is True and g('after') is False and g('row') == '5000:true'),
              'Steg 176: a save not read yet is handed to the audit once, and a whole one is noted with its drift', {k: g(k) for k in ('err', 'next', 'whole', 'after', 'row')})
        print(ok(not g('err') and g('tFirst') is True and g('tNow') is False and g('t29') is False and g('t31') is True and g('tF') == [True] and g('tBok4') is False and g('tBok6') is True),
              '15.12.2026 (the egress): an account never read goes at once; a new save of one read before waits 30 minutes, and 5 with an open bok mark', {k: g(k) for k in ('err', 'tFirst', 'tNow', 't29', 't31', 'tF', 'tBok4', 'tBok6')})
        print(ok((g('small') or {}).get('whole') is False and (g('small') or {}).get('restore') is None and [(f['over'], f['n'], f['open']) for f in g('smallF') or []] == [(3722, 1, True)] and g('smallCash') == '19722' and [f['n'] for f in g('again') or []] == [1]),
              'Steg 176: 3 722 kr written in is a mark of the kind bok; with the switch off the save stands, and the same breach read again is not a second one', {k: g(k) for k in ('small', 'smallF', 'smallCash', 'again')})
        print(ok(g('manual') == [True, 'ok'] and g('manualCash') == '15000' and g('fix') == '1' and [f['kind'] for f in g('pend') or []] == ['tilbake'] and g('hist') == '15000,15000' and g('prev') == '19722'),
              'Steg 176: «Sett tilbake» (the admin only) puts the newest kept save from before the last whole one in its place, tells the game, takes the kept saves from after it away and keeps the one it took out', {k: g(k) for k in ('manual', 'manualCash', 'fix', 'pend', 'hist', 'prev')})
        print(ok((g('backSelf') or {}).get('whole') is True and g('backSelfF') == [True] and (g('backWhole') or {}).get('whole') is True and g('backF') == [False] and g('clean') == 'true/0'),
              "Steg 176: the save the server put back takes no mark away when it is read; the first whole save the game makes from it does, and closes the row the game was told with", {k: g(k) for k in ('backSelf', 'backSelfF', 'backWhole', 'backF', 'clean')})
        print(ok(g('setPl') is True and g('histB') == '15000,15000,15500,815500' and (g('auto') or {}).get('restore') == 'ok' and g('autoCash') == '15000' and [(f['over'], f['open'], f['restore']) for f in g('autoF') or []] == [(800000, True, 'ok')] and g('histB2') == '15000,15000'
                 and (g('loop') or {}).get('restore') == 'ok' and g('loopCash') == '15000' and g('loopF') == [(2, True)]),
              'Steg 176: with the switch on (the admin only) a drift that has risen sets the save back by itself; the written-in save the game had kept goes, a game that writes it back is set back to the same whole save again (counted on the same mark), and the mark stands meanwhile', {k: g(k) for k in ('setPl', 'histB', 'auto', 'autoCash', 'autoF', 'histB2', 'loop', 'loopCash', 'loopF')})
        print(ok(g('lower') == [True, True, True] and g('lowerF') == [] and g('mig') is True and g('migThen') is False and g('slack') == [True, False, False]),
              "Steg 176: a lower drift, a new game's drift and a save from before the books that gets them are no breach (a rise after that is); the two kroner of slack are given once, not with every save", {k: g(k) for k in ('lower', 'lowerF', 'mig', 'migThen', 'slack')})
        print(ok((g('none') or {}).get('restore') == 'none' and [(f['open'], f['restore']) for f in g('noneF') or []] == [(True, 'none')] and (g('cleared') or {}).get('whole') is True and g('clearedF') == [False]
                 and g('unread') == [False, False, False] and g('unreadF') == [False]),
              'Steg 176: with no kept save from before the mark stays and says so; «Fjern merket» takes the break and the drift as they are, also when the break has moved in the chain; a save that cannot be read, or with a number no account holds, is noted and marks nothing', {k: g(k) for k in ('none', 'noneF', 'cleared', 'clearedF', 'unread', 'unreadF')})
        print(ok((g('ngWhole') or {}).get('whole') is True and g('ngF') == 'bok:true,cash:true' and g('ngKept') == '118200:true' and (g('ngAgain') or {}).get('restore') == 'ok' and g('ngCash') == '118200' and g('ngOpen') == [False, True]),
              "01.12.2026: an account set back by the admin is clean from then on: the breaks from before are seen, the first whole save after is kept and the marks go, and a new break is set back to it", {k: g(k) for k in ('ngWhole', 'ngF', 'ngKept', 'ngAgain', 'ngCash', 'ngOpen')})
        print(ok(all(g('priv') or [False]) and g('privAal1') is True and g('kind') == 'nullstill' and (g('adm') or {}).get('on') is True and (g('adm') or {}).get('back', 0) >= 2), 'Steg 176: a player and an admin without the second factor reach none of it', {k: g(k) for k in ('priv', 'privAal1', 'adm', 'kind')})
        j = RJ.get
        print(ok(not j('err') and j('w0') is True and j('bd0') == '0' and j('w1') is True and (j('bank') or {}).get('whole') is False and [(f['over'], f['open'], f['b0'], f['b1']) for f in j('bankF') or []] == [(4476506, True, 0, 4476506)]),
              '15.12.2026: 4 476 506 kr written into the savings, the cash and its chain untouched, is a mark of the kind bok on the bank drift (999 kr of øre creeping is inside the slack of 1 000 kr)', {k: j(k) for k in ('err', 'w0', 'bd0', 'w1', 'bank', 'bankF')})
        print(ok(j('clrBd') == '4476506' and j('clrAgain') is True and j('clrF') == [False] and j('clrSh') == '' and j('oldFn') is True and j('oldBd') == '4476506'),
              '15.12.2026: «Fjern merket» takes the bank as it is (read again: whole, no shadow), and an audit from before the bank changes nothing about it', {k: j(k) for k in ('clrBd', 'clrAgain', 'clrF', 'clrSh', 'oldFn', 'oldBd')})
        print(ok(j('first') is True and j('firstF') == [] and j('firstSh') == 'bank0:4476506' and j('firstOld') is True and j('firstOldSh') == '' and j('firstOldBd') == '300'),
              "15.12.2026: an account's first read with money in the savings never booked there, books whole from the start, is a hit in the shadow and no mark; books that began later stand against nothing", {k: j(k) for k in ('first', 'firstF', 'firstSh', 'firstOld', 'firstOldSh', 'firstOldBd')})
        print(ok(j('young') == [] and j('old2h') == [('land', 'fleet')] and j('youngBig') == [('land', 'fleet')] and j('cap30') == [] and j('cap31') == [('land', 'fleet')]),
              "15.12.2026: a game played before the account, sent in its first hour as 14 landings of up to a hold, is taken; the same from an account two hours old is marked, one landing bigger than the hold is marked, and the first hour takes 30 holds and marks the 31st", {k: j(k) for k in ('young', 'old2h', 'youngBig', 'cap30', 'cap31')})
        print(ok(j('shG') == 'land3t:657' and j('shGF') == [] and j('shH') == '' and j('out') == 'f'),
              '15.12.2026: 5 055 kg landed from a sjark with 466 kg reported is no mark but a hit in the shadow (3 × 466 + 3 000 = 4 398); with 2 000 kg reported it is neither; the shadow keeps nobody out', {k: j(k) for k in ('shG', 'shGF', 'shH', 'out')})
        print(ok(j('tick') is True and j('day') == '5065/466' and j('dayKept') == '4000/1200' and j('dayOld') == '0'),
              '15.12.2026: the kilos landed and reported per account and day are kept (yesterday and today worked out again every hour), and nothing older than 30 days', {k: j(k) for k in ('tick', 'day', 'dayKept', 'dayOld')})
        print(ok(j('tdMark') is True and j('tdShadow') == ['bank0', 'land3t'] and j('tdRaw') is False and j('seen') == ['t', 'true', 'true'] and all(j('priv') or [False])),
              "15.12.2026: the admin's list has each mark with its evidence and the shadow's hits with the public id; a hit seen asks again when it is hit again; a player and an admin without the second factor reach none of it", {k: j(k) for k in ('tdMark', 'tdShadow', 'tdRaw', 'seen', 'priv')})
        u = lambda k: UB.get(k)
        print(ok(not u('err') and u('s1') == 1 and (u('fix1') or {}).get('strike') == 1 and (u('fix1') or {}).get('max') == 2 and (u('fix1') or {}).get('ban') is False and u('s1again') == 1 and u('s1told') == 1
                 and u('s2') == 2 and (u('fix2') or {}).get('strike') == 2 and u('s3') == 3 and u('old') == 2 and (u('dormant') or '').startswith('true:0:') and (u('dormant') or '') != 'true:0:0'),
              'Steg 180: a new breach is one warning once the game has been told of the one before (also on the open mark), the row tilbake carries its number, the same breach read again is not a second one, and a warning over a year old does not count', {k: u(k) for k in ('err', 'dormant', 's1', 'fix1', 's1again', 's1told', 's2', 'fix2', 's3', 'old')})
        print(ok(u('prop') == 'forslag' and (u('stProp') or {}).get('proposed') is True and (u('stProp') or {}).get('banned') is False and u('saveProp') is True and u('setPriv') == [True, True] and u('set') == 't'),
              'Steg 180: the third proof proposes closing and closes nothing; only the admin with aal2 closes it', {k: u(k) for k in ('prop', 'stProp', 'saveProp', 'setPriv', 'set')})
        print(ok((u('stBan') or {}).get('banned') is True and u('banFlag') == '1' and u('saveBan') == [True, True] and u('newsBan') is True and u('helloBan') == 't' and u('fbBan') == 't' and u('srvWrite') == 'ok' and u('list') == ['aktiv']
                 and u('mkt') == ['cancelled', 'released', '606000', 'open:550000:true', 'released'] and u('outTop') == 't' and u('del') == [True, True, '0', '1']),
              "Steg 180: a closed account's own saves and shared writes are refused with banned; the player row, the appeal, deleting the account and the server's own work are not; its listings and bids go back so nothing reaches another account, and it is out of the lists", {k: u(k) for k in ('stBan', 'banFlag', 'saveBan', 'newsBan', 'helloBan', 'fbBan', 'srvWrite', 'list', 'mkt', 'outTop', 'del')})
        print(ok(u('lifted') == ['opphevet', False, True] and u('ubBefore') == 1 and u('ubAudit') == 1 and u('ubAfter') == [0, 0]),
              'Steg 180: «Fjern merket» on the mark ban ends the closing; on a mark bok it takes that warning back (a mark the audit takes away does not)', {k: u(k) for k in ('lifted', 'ubBefore', 'ubAudit', 'ubAfter')})
        print(ok(u('newPriv') == [True, True] and u('new') is True and u('newAgain') == 'already' and u('newSt') == ['aktiv', 'Jonas: skrevet inn tre ganger', True]
                 and sorted((p, w) for p, w, _ in (u('refund') or [])) == [('des_totone', 'varig'), ('haill_3', 'delvis'), ('trim_2', 'delvis')]
                 and {p: b for p, _, b in (u('refund') or [])}.get('haill_3') == 66 and {p: b for p, _, b in (u('refund') or [])}.get('trim_2') in (14, 15) and {p: b for p, _, b in (u('refund') or [])}.get('des_totone') == 0
                 and u('refunded') == [True, 't', 'f', [('refundert', 0)]] and u('refundPriv') == [True, True]),
              'Steg 180 U5: the admin closes an account at once with a reason (the player cannot, nor without a reason), and sees what is to be paid back: what is not used, what is left of a tune, and a design kept', {k: u(k) for k in ('newPriv', 'new', 'newAgain', 'newSt', 'refund', 'refunded', 'refundPriv')})
        print(ok(u('mailOpen') == [True, True] and u('mailNew') == [True, True, '-'] and u('mailCheck') == [True, False, 'forslag:epost', '0', [], False, 'true'] and all(u('mailPriv') or [False]) and u('stale') == 'avvist:true:Ikke avgjort på 90 dager'),
              'Steg 180 U2: a closing gets the hash of its e-mail; a new account with the same address is a proposal for a person (not closed), one with another leaves nothing, and only the server reaches it', {k: u(k) for k in ('mailOpen', 'mailNew', 'mailCheck', 'mailPriv', 'stale')})
        print(ok(u('cfg') is False and u('auto') == ['forslag', False] and u('why') == ['bok', 'regnskapet'] and u('buy') == 1 and u('buyAfter') == 'ok' and u('tidy') == ['utlopt:true', False, '0'] and all(u('priv') or [False])),
              'Steg 180: the switch auto cannot be turned on from /admin, so a proof only proposes; the game is told why with the admin\'s words; a closed account cannot buy, also through the service role; ban_tidy ends a closing after keep_days with its hash; a player reaches none of the tables or functions', {k: u(k) for k in ('cfg', 'auto', 'why', 'buy', 'buyAfter', 'tidy', 'priv')})
        print(ok(HW['lMove'] == 0 and HW['lRise'] == 1), 'HS5b: the older list of jumps in the cash (cash_flags) does not count money moved from the savings, and still has a real jump', {k: HW[k] for k in ('lMove', 'lRise')})
        print(ok(all(HS['off'][k] for k in ex) and not any(HS['on'][k] for k in ex) and HS['off']['open'] - HS['on']['open'] >= w3 and HS['off']['evKg'] - HS['on']['evKg'] == w3
                 and HS['cfgPl'] and HS['cfgBad']),
              'HS5: with the switch on a marked account is out of world_top, bygde_top, ev_top, the week\'s push and the open group\'s sum; off, it is in (only the admin turns it)', {k: HS[k] for k in ('off', 'on', 'cfgPl', 'cfgBad')})
        print(ok(HS['onSelf']['topMine'] == 27000 and HS['onSelf']['top'] and HS['onSelf']['bygdMine'] == 'hs5juks' and HS['onSelf']['evMine'] == 27000 and HS['onSelf']['pushMe']
                 and HS['lagOn'] == {'kg': 1000, 'hit': False, 'm': [0, 1000]} and HS['lagSelf'] == {'kg': 28000, 'hit': False, 'm': [1000, 27000]} and HS['lagHit'] == '0'),
              "HS5: the marked account sees itself as before, and the fiskarlag's goal is not reached on its kilos", {k: HS[k] for k in ('onSelf', 'lagOn', 'lagSelf', 'lagHit')})
        print(ok(HS['adm']['on'] is True and HS['adm']['n'] == 1 and HS['adm']['kind'] == ['land'] and not HS['adm']['raw'] and all(HS['admPl']) and HS['admAal1'] and HS['admAnon']
                 and HS['keep'] == 't' and HS['kept'] is False and HS['clear'] == 't' and all(HS['cleared'][k] for k in ex) and HS['again'] == [False] and HS['lagCleared'] == {'kg': 28000, 'hit': True, 'm': [1000, 27000]}),
              'HS5: the admin (aal2) sees the marks by the public id, «La stå» keeps the account out, «Fjern merket» takes it in again; a player, aal1 and anon get nothing', {k: HS[k] for k in ('adm', 'admPl', 'admAal1', 'admAnon', 'keep', 'kept', 'clear', 'cleared', 'again', 'lagCleared')})
        # P5 (20261110170000_shop_gate.sql): the shop closed for the accounts made after the admin turned the switch; those that were
        # there buy as before, only the admin (aal2) turns it, and open again the new account buys too
        # (the welcome gift's check above ran 20261110150000_reg_gift.sql again, with its older tm_hello: this file again, as in the real order)
        sgRun = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261110170000_shop_gate.sql'))
        SG = {'rerun': sgRun.returncode}; OLD = {'sub': 'user_01SGO', 'role': 'authenticated'}; NEW = {'sub': 'user_01SGN', 'role': 'authenticated'}
        hello = lambda who: json.loads(sql("select public.tm_hello('{}')", who, 'authenticated')).get('shop')
        quote = lambda who: sql("select public.shop_quote('trim_24')", who, 'authenticated', expect_err=True)
        SG['open0'] = hello(OLD); SG['get0'] = json.loads(sql("select public.admin_shop_gate()", AD2, 'authenticated'))
        SG['deny'] = [sql(q, c, r, expect_err=True)[0] for q in ("select public.admin_shop_gate_set(true)", "select public.admin_shop_gate()", "select public.shop_closed('user_01SGO')", "select * from public.world_cfg")
                      for c, r in ((OLD, 'authenticated'), (AD1, 'authenticated'), ({}, 'anon'))]
        SG['set'] = json.loads(sql("select public.admin_shop_gate_set(true)", AD2, 'authenticated'))
        SG['new'] = hello(NEW); SG['newQ'] = quote(NEW); SG['old'] = hello(OLD); SG['oldQ'] = quote(OLD)[0]
        SG['gift'] = sql("select count(*) from public.grants where player_id = 'user_01SGN' and product_id = 'reg_luksus'")
        SG['n'] = json.loads(sql("select public.admin_shop_gate()", AD2, 'authenticated'))['n']
        sql("update public.players set game_admin = true where id = 'user_01SGN'"); SG['adm'] = hello(NEW); sql("update public.players set game_admin = false where id = 'user_01SGN'")
        SG['unset'] = json.loads(sql("select public.admin_shop_gate_set(false)", AD2, 'authenticated')); SG['again'] = hello(NEW); SG['againQ'] = quote(NEW)[0]
        print(ok(SG['rerun'] == 0 and SG['open0'] is True and SG['get0'] == {'from': None, 'n': 0} and all(SG['deny']) and SG['set']['from'] and SG['new'] is False and SG['newQ'][0] and 'closed' in SG['newQ'][1]
                 and SG['old'] is True and SG['oldQ'] is False and SG['gift'] == '1' and SG['n'] == 1 and SG['adm'] is True and SG['unset'] == {'from': None, 'n': 0} and SG['again'] is True and SG['againQ'] is False),
              'P5: with the switch on an account made after it gets shop:false and no quote, an older one buys as before, the welcome gift is still given; only the admin (aal2) turns it, and off, all buy', SG)
        # HO3 (20261112200000_hopp.sql): the hop over the rest of a route, bought for the whole real minutes it saves at the ladder's price
        # (core/06j-hopp.js hopPrice; the same numbers in tests/unit/hopp.test.mjs); the grant has the minutes, the stop and the price (the
        # purchase's data, as shop-checkout keeps it), shop_state delivers it and answers it while unused, and hop_use takes the player's own
        # once. (HS4's file ran again above, with its own shop_state: this file again, as in the real order)
        hoRun = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261112200000_hopp.sql'))
        HO = {'run': hoRun.returncode}; P1 = {'sub': 'user_01HO3', 'role': 'authenticated'}; P2 = {'sub': 'user_01HO3b', 'role': 'authenticated'}
        GH = {'sub': '9a1c2a3e-0000-4000-8000-0000000000cc', 'role': 'authenticated', 'is_anonymous': True}
        for w in (P1, P2, GH): sql("select public.tm_hello('{}')", w, 'authenticated')
        HO['price'] = sql("select string_agg(public.hop_price(m)::text, ',' order by m) from unnest(array[1,6,7,10,59,60,61,80,239,241,286,520,1857,3360]) m")
        hq = json.loads(sql("select public.shop_quote_hop(27)", P1, 'authenticated')); HO['quote'] = [hq.get('id'), hq.get('price_nok'), hq.get('data')]
        HO['bad'] = [sql("select public.shop_quote_hop(%s)" % m, P1, 'authenticated', expect_err=True)[0] for m in ('0', '3361', 'null')]
        hg = sql("select public.shop_quote_hop(27)", GH, 'authenticated', expect_err=True); HO['guest'] = [hg[0], 'guest' in str(hg[1])]
        HO['anon'] = sql("select public.shop_quote_hop(27)", {}, 'anon', expect_err=True)[0]
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_h1', 'user_01HO3', 'hopp', 20, 'open', '{\"boat\":\"v1\",\"min\":27,\"to\":{\"x\":867.8,\"y\":366.1,\"port\":\"vangshamn\"},\"kr\":20}')")
        sql("select public.shop_paid('cs_h1', 'pi_h1')"); hid = int(sql("select id from public.grants where purchase_id = 'cs_h1'"))
        hst = lambda who=P1: [g for g in json.loads(sql("select public.shop_state()", who, 'authenticated'))['list'] if g['id'] == hid]
        h1 = hst(); h2 = hst(); HO['st'] = [len(h1), h1 and h1[0].get('new'), h1 and h1[0]['data'], len(h2), h2 and h2[0].get('new'), h2 and h2[0].get('held'), hst(P2)]
        HO['use'] = [sql("select public.hop_use(%d)" % hid, P2, 'authenticated'), sql("select public.hop_use(%d)" % hid, P1, 'authenticated'), sql("select public.hop_use(%d)" % hid, P1, 'authenticated')]
        HO['after'] = hst(); HO['anonUse'] = sql("select public.hop_use(%d)" % hid, {}, 'anon', expect_err=True)[0]
        # (the kontroll of HO3: a refund takes back a hop and a «Ferdig nå» delivered and not used, as it does a haill; one used stays)
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_h2', 'user_01HO3', 'hopp', 8, 'open', '{\"boat\":\"v1\",\"min\":10,\"to\":{\"x\":1,\"y\":1,\"port\":\"hs:ab12\"},\"kr\":8}'), ('cs_h3', 'user_01HO3', 'verft_na', 19, 'open', '{\"boat\":\"v1\"}')")
        sql("select public.shop_paid('cs_h2', 'pi_h2')"); sql("select public.shop_paid('cs_h3', 'pi_h3')")
        rid = {k: int(sql("select id from public.grants where purchase_id = '%s'" % k)) for k in ('cs_h2', 'cs_h3')}
        # (a hop the game could not make: marked void by the player alone, once; never used after it; listed for the admin only)
        hv = rid['cs_h2']
        HO['void'] = [sql("select public.hop_void(%d, 'held no more')" % hv, P2, 'authenticated'), sql("select public.hop_void(%d, 'held no more')" % hv, P1, 'authenticated'),
                      sql("select public.hop_void(%d, 'again')" % hv, P1, 'authenticated'), sql("select public.hop_use(%d)" % hv, P1, 'authenticated'),
                      sql("select data ->> 'void' from public.grants where id = %d" % hv)]
        HO['voidAdm'] = [g.get('session') for g in json.loads(sql("select public.admin_hop_void()", AD2, 'authenticated'))], sql("select public.admin_hop_void()", P1, 'authenticated', expect_err=True)[0]
        HO['refundHad'] = sorted(g['id'] for g in json.loads(sql("select public.shop_state()", P1, 'authenticated'))['list'] if g['id'] in rid.values() and g.get('held'))
        for pi in ('pi_h1', 'pi_h2', 'pi_h3'): sql("select public.shop_refund('%s')" % pi)
        HO['refund'] = [sorted(g['id'] for g in json.loads(sql("select public.shop_state()", P1, 'authenticated'))['list'] if g['id'] in rid.values()),
                        sql("select count(*) from public.grants where id in (%d, %d) and revoked_at is not null" % (rid['cs_h2'], rid['cs_h3'])),
                        sql("select (used_at is not null)::text || ',' || (revoked_at is null)::text from public.grants where id = %d" % hid)]
        for t_ in ('grants', 'purchases', 'players'): sql("delete from public.%s where %s in ('user_01HO3', 'user_01HO3b', '9a1c2a3e-0000-4000-8000-0000000000cc')" % (t_, 'id' if t_ == 'players' else 'player_id'))
        print(ok(HO['run'] == 0 and HO['price'] == '5,5,5,8,44,45,46,55,135,135,147,205,539,915' and HO['quote'] == ['hopp', 20, {'give': 'hopp', 'min': 27}] and all(HO['bad'])
                 and HO['guest'] == [True, True] and HO['anon'] and HO['st'][:2] == [1, True] and HO['st'][2] == {'give': 'hopp', 'boat': 'v1', 'min': 27, 'to': {'x': 867.8, 'y': 366.1, 'port': 'vangshamn'}, 'kr': 20}
                 and HO['st'][3:] == [1, None, True, []] and HO['use'] == ['f', 't', 'f'] and HO['after'] == [] and HO['anonUse']
                 and HO['refundHad'] == sorted(rid.values()) and HO['refund'] == [[], '2', 'true,true']
                 and HO['void'] == ['f', 't', 'f', 'f', 'held no more'] and HO['voidAdm'][0] == ['cs_h2'] and HO['voidAdm'][1]),
              'HO3: hop_price is the ladder (5 kr at least, 75/50/25 øre a minute), shop_quote_hop prices 27 min at 20 kr and refuses 0, 3 361 and no minutes, a guest and anon; the paid grant has the minutes, the stop and the price, shop_state delivers it (new the first time) and answers it while unused, never to another player; hop_use takes the player\'s own once; a refund takes back a hop and a «Ferdig nå» delivered and not used, and leaves a hop used; hop_void marks the player\'s own unused hop once, hop_use refuses it after, and admin_hop_void lists it for the admin only', HO)
        # the launch (20261116120000_lansering.sql, Jonas 16.11.2026): the founders counted from the admin's switch (an account made before it
        # never counts, the number is kept), the value of a landing (capped at twice the species' highest price from 29.11.2026,
        # 20261129220000_cheat_top.sql: cod 133 kr a kilo; before it 1 000 kr), top_list in kg, kr and in total, the profile's
        # own figures, and the picture shown to others only when the admin has approved it
        LA = {}; L1 = {'sub': 'user_01LA1', 'role': 'authenticated'}; L2 = {'sub': 'user_01LA2', 'role': 'authenticated'}; L3 = {'sub': 'user_01LA3', 'role': 'authenticated'}
        sql("select public.tm_hello('{}')", L1, 'authenticated')
        LA['denyP'] = sql("select public.admin_founders_set(true)", L1, 'authenticated', expect_err=True)[0]; LA['deny1'] = sql("select public.admin_founders_set(true)", AD1, 'authenticated', expect_err=True)[0]
        LA['on'] = json.loads(sql("select public.admin_founders_set(true)", AD2, 'authenticated'))
        sql("select pg_sleep(0.05)"); sql("select public.tm_hello('{}')", L2, 'authenticated'); sql("select public.tm_hello('{}')", L3, 'authenticated')
        land = lambda who, kg, kr: sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":%s,"kgq":0,"kr":%s}]')""" % (kg, kr), who, 'authenticated')
        land(L1, 100, 3000); land(L2, 100, 3000); land(L3, 50, 5000); land(L2, 1, 1e9)
        # (from 29.11.2026 L2's one kilo sent as a billion counts 133 kr, not 1 000)
        # (one group list for both, Jonas 16.11.2026: L1's closed-group landing counts on the same list, with the company)
        sql("""select public.land_put(1000, 2025, 'finnsnes', 'lukket', '[{"sp":"sei","kg":5,"kgq":0,"kr":100}]', 'Kvitbjørn', 'Kvitbjørn AS')""", L1, 'authenticated')
        LA['f'] = sql("select string_agg(player_id || ':' || no, ',' order by no) from public.founders where player_id like 'user_01LA%'")
        LA['cap'] = sql("select kr from public.landings where player_id = 'user_01LA2' and kg = 1")
        hid = lambda who: sql("select left(md5('dsb' || '%s'), 10)" % who['sub'])
        mine = lambda kind, who: json.loads(sql("select public.top_list('%s', 5)" % kind, who, 'authenticated'))
        rows = lambda T: [(r['hid'], r['f']) for r in T['rows'] if r['hid'] in (hid(L1), hid(L2), hid(L3))]
        TK, TR, TT = mine('kg', L1), mine('kr', L1), mine('tot', L1)
        LA['co'] = [r['company'] for r in TK['rows'] if r['hid'] == hid(L1)][0]
        LA['kg'] = rows(TK)[:3]; LA['kr'] = rows(TR)[:3]; LA['krMine'] = TR['mine']
        sql("""select public.prof_put('{"fleet":2,"value":850000,"worth":900000,"company":"Havbris <b>AS","form":"AS","ach":7,"boats":[{"n":"Havbris","t":"sjark"}],"recs":[{"sp":"torsk","kg":31.5}],"sk":{"juksa":3.24,"is":9,"bad":2,"garn":"x"}}')""", L2, 'authenticated')
        P0 = json.loads(sql("select public.profile_get('%s')" % hid(L2), L1, 'authenticated'))
        # the skills on the profile (20261116210000_profil_ferdigheter.sql): only the known keys, a number, one decimal, at most 5
        print(ok(P0['prof'].get('sk') == {'juksa': 3.2, 'is': 5}), 'the profile\'s skills: another player sees them, only the known keys, one decimal, at most 5', json.dumps(P0['prof'].get('sk')))
        LA['prof'] = [P0['f'], P0['me'], P0['prof']['fleet'], P0['prof']['company'], P0['prof']['form'], P0['img'], P0['kg']]
        LA['badAv'] = sql("select public.av_put('javascript:alert(1)')", L2, 'authenticated', expect_err=True)[0]
        sql("select public.av_put('data:image/png;base64,iVBORw0KGgo=')", L2, 'authenticated')
        LA['wait'] = [json.loads(sql("select public.av_mine()", L2, 'authenticated'))['state'], json.loads(sql("select public.profile_get('%s')" % hid(L2), L1, 'authenticated'))['img']]
        LA['avDeny'] = sql("select public.admin_av_list()", L1, 'authenticated', expect_err=True)[0]
        LA['avList'] = [a['who'] == hid(L2) for a in json.loads(sql("select public.admin_av_list()", AD2, 'authenticated'))]
        sql("select public.admin_av_set('%s', true)" % hid(L2), AD2, 'authenticated')
        LA['ok'] = json.loads(sql("select public.profile_get('%s')" % hid(L2), L1, 'authenticated'))['img']
        LA['tables'] = [sql("select count(*) from public.%s" % t_, L1, 'authenticated', expect_err=True)[0] for t_ in ('founders', 'founders_cfg', 'profiles', 'avatars')]
        LA['off'] = json.loads(sql("select public.admin_founders_set(false)", AD2, 'authenticated'))['n']
        # the grounding report (ag_put): a feedback of topic bug with meta.ag, not counted in the player's 20 a day; one without ag is refused
        LA['ag'] = [bool(sql("""select public.ag_put('[Grunnstøting] Spillerens svar: Ja', null, '{"ag":{"v":6.5,"how":"leia"},"pos":[69.3,17.5]}')""", L2, 'authenticated')),
                    sql("select public.ag_put('x', null, '{}')", L2, 'authenticated', expect_err=True)[0],
                    sql("select topic || ':' || (meta -> 'ag' ->> 'how') || ':' || (meta ? 'pos')::text from public.feedback where player_id = 'user_01LA2' order by id desc limit 1")]
        # a founder who deletes the account does not stop the count (the next number from the highest), and off is a pause: the accounts
        # made while it was on still count when it is on again
        L4 = {'sub': 'user_01LA4', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", L4, 'authenticated')
        land(L4, 10, 100); LA['paused'] = sql("select count(*) from public.founders where player_id = 'user_01LA4'")
        sql("delete from public.players where id = 'user_01LA2'")
        LA['on2'] = json.loads(sql("select public.admin_founders_set(true)", AD2, 'authenticated'))
        land(L4, 10, 100); LA['after'] = sql("select no from public.founders where player_id = 'user_01LA4'")
        LA['tot'] = [(r['hid'], r['kg'], r['kr']) for r in mine('tot', L1)['rows'] if r['hid'] in (hid(L1), hid(L3), hid(L4))]
        LA['pp'] = [sql("""select public.prof_put('{"fleet":1}')""", L3, 'authenticated') for _ in (0, 1)]
        print(ok(LA['denyP'] and LA['deny1'] and LA['on']['from'] and LA['f'] == 'user_01LA2:1,user_01LA3:2' and float(LA['cap']) == 133
                 and LA['kg'] == [(hid(L1), None), (hid(L2), 1), (hid(L3), 2)] and LA['kr'] == [(hid(L3), 2), (hid(L2), 1), (hid(L1), None)] and LA['krMine'] == {'kg': 105, 'kr': 3100, 'rank': 3} and LA['co'] == 'Kvitbjørn AS'
                 and LA['prof'] == [1, False, 2, 'Havbris bAS', 'AS', None, 101] and LA['badAv'] and LA['wait'] == ['wait', None]
                 and LA['avDeny'] and LA['avList'] == [True] and (LA['ok'] or '').startswith('data:image/png') and all(LA['tables']) and LA['off'] == 2 and LA['ag'] == [True, True, 'bug:leia:true'] and LA['paused'] == '0' and LA['on2']['from'] == LA['on']['from'] and LA['after'] == '3'
                 and LA['tot'] == [(hid(L3), 50, 5000), (hid(L1), 105, 3100), (hid(L4), 20, 200)] and LA['pp'] == ['t', 'f']),
              'the launch: founders from the admin\'s switch (an older account never, the number kept), the value capped at twice the highest price of the species, top_list by kg and kr with the founder\'s number, the profile, and the picture only once approved; the tables closed to players', json.dumps(LA))
        # the leaderboard holds what the server can stand for (20261129220000_cheat_top.sql, 29.11.2026): a player stood first with 110 kr
        # a kilo and a company worth 1.18 billion after editing his save in the console. (a) a row's kr is the share for the kilos the
        # list counts and at most twice the species' highest price: cod 66.5, so 100 kg sent as 100 000 kr is 13 300; a species the
        # table does not have counts as the cheapest in it; an honest row is as sent; one row of 100 t in the open group
        # at 40 kr a kilo is 10 t and 400 000 kr on the list (before: 10 t and 4 000 000, 400 kr a kilo), and the same row sent with
        # 90 million is 10 t at 133 kr; (b) the worth and the fleet's value are read under the ceiling the save gives: a readable
        # summary (cash 50 000, accounts 10 000, loans 20 000, a sjark at 1 150 000, rights 100 000) gives 2 250 000 and 2 290 000
        # for a profile sent with 90 billion, on the list for the others, for the account itself and on the profile; an honest
        # profile is as sent; rights written up to 90 billion count for 30 million and three times the fleet; a summary from before
        # HS5b gives three vessels of at most ten million and twice ten million, an account without a save ten million; (c)
        # cheat_alert: the first look starts the cursor, two new marks give the admin one push with the kinds and the largest, a mark
        # written again and a mark taken away give none, with no admin to tell the cursor waits, the first mark ever is told of,
        # and no player runs it or the ceilings
        TP = {}; T = {k: {'sub': 'user_01TP' + k, 'role': 'authenticated'} for k in 'ABCDEFG'}; tid = lambda k: 'user_01TP' + k
        for k in T: sql("select public.tm_hello('{}')", T[k], 'authenticated')
        thid = lambda k: sql("select left(md5('dsb' || '%s'), 10)" % tid(k))
        sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":100,"kgq":0,"kr":100000},{"sp":"sei","kg":10,"kgq":0,"kr":100},{"sp":"zz","kg":1,"kgq":0,"kr":1000000000}]')""", T['A'], 'authenticated')
        TP['kr'] = sql("select string_agg(sp || ':' || round(kr::numeric, 1), ',' order by sp) from public.landings where player_id = '%s'" % tid('A'))
        TP['tot'] = sql("select round(kr::numeric, 1) from public.player_tot where player_id = '%s'" % tid('A'))
        # (more kilos in a row than the list counts: F at 40 kr a kilo, G the same row with 90 million; an honest 12 t row in the closed group is whole)
        for k_, kr_, acc_, kg_ in (('F', 4000000, 'open', 100000), ('G', 90000000, 'open', 100000), ('E', 480000, 'lukket', 12000)):
            sql("""select public.land_put(1000, 2025, 'finnsnes', '%s', '[{"sp":"torsk","kg":%d,"kgq":0,"kr":%d}]')""" % (acc_, kg_, kr_), T[k_], 'authenticated')
        TP['over'] = [sql("select round(kg::numeric) || '/' || round(kr::numeric) from public.player_tot where player_id = '%s'" % tid(k_)) for k_ in 'FGE']
        TP['overWeek'] = [(r['kg'], r['kr']) for r in json.loads(sql("select public.top_list('kr', 5, 'all', 0, 100)", T['F'], 'authenticated'))['rows'] if r['hid'] in (thid('F'), thid('G'))]
        tsave = lambda k, m: sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devT', 'T', false)" % json.dumps(m), T[k], 'authenticated')
        tprof = lambda k, value, worth: sql("""select public.prof_put('{"fleet":1,"value":%d,"worth":%d,"company":"","form":"ENK","boats":[{"n":"T","t":"sjark"}]}')""" % (value, worth), T[k], 'authenticated')
        tsave('A', {'cash': 50000, 'bank': 10000, 'debt': 20000, 'type': 'sjark', 'fleet': 1, 'types': ['sjark'], 'licv': 100000}); tprof('A', 90000000000, 90000000000)
        tsave('B', {'cash': 300000, 'bank': 0, 'debt': 100000, 'type': 'sjark', 'fleet': 1, 'types': ['sjark'], 'licv': 0}); tprof('B', 805000, 1005000)
        tsave('C', {'cash': 99999999999, 'type': 'pelagisk', 'fleet': 40}); tprof('C', 90000000000, 90000000000)
        tprof('D', 90000000000, 90000000000)
        tsave('F', {'cash': 0, 'bank': 0, 'debt': 0, 'type': 'sjark', 'fleet': 1, 'types': ['sjark'], 'licv': 90000000000}); tprof('F', 90000000000, 90000000000)
        sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":1,"kgq":0,"kr":10}]')""", T['B'], 'authenticated')
        tl = lambda who: json.loads(sql("select public.top_list('tot', 0, 'all', 0, 100)", T[who], 'authenticated'))
        TP['list'] = [r['worth'] for r in tl('B')['rows'] if r['hid'] == thid('A')]; TP['mine'] = tl('A')['mine'].get('worth'); TP['honest'] = tl('A')['rows'] and [r['worth'] for r in tl('A')['rows'] if r['hid'] == thid('B')]
        pg1 = lambda k, who: (lambda P: [P['prof']['value'], P['prof']['worth']])(json.loads(sql("select public.profile_get('%s')" % thid(k), T[who], 'authenticated')))
        TP['prof'] = [pg1('A', 'B'), pg1('A', 'A'), pg1('B', 'A'), pg1('C', 'A'), pg1('D', 'A'), pg1('F', 'A')]
        TP['stored'] = sql("select worth from public.profiles where player_id = '%s'" % tid('A'))
        sub = "insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.test/tp', '%s', 'k', 'a', 'no') on conflict do nothing" % tid('E')
        others = sql("select coalesce(string_agg(id, ','), '') from public.players where game_admin")   # (an admin from the checks above would be told too)
        sql("update public.players set game_admin = (id = '%s') where game_admin or id = '%s'; %s" % (tid('E'), tid('E'), sub))
        sql("delete from public.push_state where k = 'cheat_alert_id'")
        try:
            al = lambda: sql("select public.cheat_alert()"); TP['first'] = al()
            sql("select public.cheat_flag('%s', 'cash', 1234567, '{}'); select public.cheat_flag('%s', 'land', 40000, '{}')" % (tid('A'), tid('C')))
            TP['two'] = al(); TP['body'] = sql("select title || ' | ' || replace(body, E'\\n', ' | ') from public.push_queue where tag = 'dsb-juks' and player_id = '%s' order by id desc limit 1" % tid('E'))
            sql("select public.cheat_flag('%s', 'cash', 2000000, '{}')" % tid('A')); TP['again'] = al()
            sql("select public.cheat_flag('%s', 'cash', 500000, '{}'); update public.cheat_flags set cleared_at = now() where player_id = '%s'" % (tid('D'), tid('D'))); TP['gone'] = al()
            # (nobody to tell: the cursor waits, and the mark is told of when the admin has a subscription again)
            sql("delete from public.push_subs where player_id = '%s'; select public.cheat_flag('%s', 'cash', 700000, '{}')" % (tid('E'), tid('B'))); TP['nobody'] = al()
            sql(sub); TP['then'] = al()
            TP['n'] = sql("select count(*) from public.push_queue where tag = 'dsb-juks'")
            # (a database with no mark yet: the first look puts the cursor at 0, and the first mark ever gives a push; rolled back)
            TP['empty'] = sql("begin; delete from public.cheat_flags; delete from public.push_state where k = 'cheat_alert_id'; select public.cheat_alert(); "
                              "select public.cheat_flag('%s', 'cash', 5, '{}'); select 'first-ever:' || public.cheat_alert(); rollback" % tid('G'))
            TP['priv'] = [sql(q, T['A'], 'authenticated', expect_err=True)[0] for q in ("select public.cheat_alert()", "select public.cheat_worth_cap('%s')" % tid('A'), "select public.cheat_value_cap('%s')" % tid('A'), "select public.land_krcap('torsk')")]
        except Exception as e_: TP['err'] = str(e_)[:160]
        sql("update public.players set game_admin = false where id = '%s'; delete from public.push_subs where player_id = '%s'; delete from public.cheat_flags where player_id like 'user_01TP%%'; delete from public.cheat_cash where player_id like 'user_01TP%%'" % (tid('E'), tid('E')))
        if others: sql("update public.players set game_admin = true where id in (%s)" % ','.join("'%s'" % o for o in others.split(',')))
        lowest = float(sql("select round((2 * min(kr))::numeric, 1) from public.cheat_sp"))   # (the cheapest species in the table, twice: what a species it does not have counts for)
        print(ok(TP['kr'] == 'sei:100.0,torsk:13300.0,zz:%.1f' % lowest and float(TP['tot']) == 13400 + lowest and 0 < lowest < 100), 'the value of a landing: at most twice the species\' highest price counts (cod 100 kg sent as 100 000 kr is 13 300, an unknown species as the cheapest in the table), an honest row as sent', TP['kr'], TP['tot'])
        print(ok(TP['over'] == ['10000/400000', '10000/1330000', '12000/480000'] and TP['overWeek'] == [(10000, 1330000), (10000, 400000)]),
              'a row with more kilos than the list counts: its kr is the share for the kilos that count (100 t at 40 kr a kilo in the open group is 10 t and 400 000 kr, not 4 000 000), on the week\'s list and in the total; a row within the cap is whole', TP['over'], TP['overWeek'])
        print(ok(TP['list'] == [2290000] and TP['mine'] == 2290000 and TP['honest'] == [1005000]
                 and TP['prof'] == [[2250000, 2290000], [2250000, 2290000], [805000, 1005000], [40000000, 50000000], [10000000, 10000000], [35600000, 35600000]] and TP['stored'] == '90000000000'),
              'the company\'s worth: a profile sent with 90 billion is read under the ceiling the save gives, on the list, for the account itself and on the profile; an honest one as sent; rights written up to 90 billion, a summary from before HS5b and no save have their own ceilings; what is stored is as sent',
              json.dumps({k: TP[k] for k in ('list', 'mine', 'honest', 'prof', 'stored')}))
        print(ok(TP.get('first') == '0' and TP.get('two') == '1' and TP.get('body') == 'Nytt juksemerke | 1 konto på kronene, størst 1 234 567 kr over | 1 konto på landingene, størst 40 000 kg over | Se fanen Juks i admin.'
                 and TP.get('again') == '0' and TP.get('gone') == '0' and TP.get('nobody') == '0' and TP.get('then') == '1' and TP.get('n') == '2' and TP.get('empty') == 'first-ever:1' and all(TP.get('priv') or [False])),
              'the admin told of a new mark: the first look starts the cursor, two new marks give one push with the kinds and the largest, a mark written again and one taken away give none, with nobody to tell the cursor waits, the first mark ever is told of, no player runs it or the ceilings',
              json.dumps({k: TP.get(k) for k in ('first', 'two', 'body', 'again', 'gone', 'nobody', 'then', 'n', 'empty', 'priv', 'err')}, ensure_ascii=False))
        # the marks' reach in what is shared (20261130120000_cheat_shared.sql, steg 159; Jonas 29.11.2026): (a) «Taket følger båten nå»:
        # a row counts up to twice the hold of the account's largest vessel the server knows, never under 10 t (open) and 60 t: an
        # autoliner (400 t hold) landing 400 t of one species stands with 400 t and its kr, a 21 m vessel with a 100 t row with 100 t,
        # an account with a wooden boat with 60 t as before; the row stored for the prices and the quota is as before (at most 100 t);
        # (b) «Merkede kontoer ute av prisene»: with the switch on, a marked account's landings and catch are not in the prices and
        # the cells the others see, and are in again when the mark is taken away; (c) «Ute av listene til oppdatert, fra 6.12»: before
        # the date a save from a game before HS5b gives nothing; from it, a mark of the kind 'old', the account out of the list for
        # the others and in for itself, the admin not told, and the first save that can be read takes it away
        SH = {}; U = {k: {'sub': 'user_01SH' + k, 'role': 'authenticated'} for k in 'ABCDEFG'}; uid = lambda k: 'user_01SH' + k
        try:
            for k in U: sql("select public.tm_hello('{}')", U[k], 'authenticated')
            uh = lambda k: sql("select left(md5('dsb' || '%s'), 10)" % uid(k))
            usave = lambda k, m: sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devS', 'S', false)" % json.dumps(m), U[k], 'authenticated')
            full = lambda types: {'cash': 1000, 'bank': 0, 'debt': 0, 'type': types[0], 'fleet': len(types), 'types': types, 'licv': 0}
            usave('A', full(['autoliner'])); usave('B', full(['kyst21'])); usave('C', full(['trebat']))
            for k_, kg_, kr_ in (('A', 400000, 4000000), ('B', 100000, 1000000), ('C', 100000, 1000000)):
                sql("""select public.land_put(1010, 2025, 'shport', 'lukket', '[{"sp":"sei","kg":%d,"kgq":0,"kr":%d}]')""" % (kg_, kr_), U[k_], 'authenticated')
            wk = lambda who: json.loads(sql("select public.top_list('kg', 6, 'all', 0, 100)", U[who], 'authenticated'))
            SH['capWeek'] = sorted((r['kg'], r['kr']) for r in wk('D')['rows'] if r['hid'] in (uh('A'), uh('B'), uh('C')))
            SH['cap'] = [sql("select round(pt.kg::numeric) || '/' || round(pt.kr::numeric) || '/' || (select round(l.kg::numeric) from public.landings l where l.player_id = pt.player_id) from public.player_tot pt where pt.player_id = '%s'" % uid(k_)) for k_ in 'ABC']
            SH['capPriv'] = sql("select public.land_capp('%s', 'open')" % uid('A'), U['A'], 'authenticated', expect_err=True)[0]
            # (the type the game reports with its position is a free word and raises nothing; nor does a row whose kilos are no number count)
            sql("insert into public.players (id) values ('user_01SHP') on conflict do nothing; insert into public.presence (player_id, boat, vtype, x, y, hd, v, st) values ('user_01SHP', 'P', 'pelagisk', 0, 0, 0, 0, 'port') on conflict (player_id) do update set vtype = excluded.vtype")
            UP = {'sub': 'user_01SHP', 'role': 'authenticated'}
            sql("""select public.land_put(1010, 2025, 'shport', 'lukket', '[{"sp":"sei","kg":2000000,"kgq":0,"kr":20000000},{"sp":"hyse","kg":"NaN","kgq":0,"kr":5},{"sp":"lyr","kg":"Infinity","kgq":0,"kr":5}]')""", UP, 'authenticated')
            SH['free'] = sql("select round(pt.kg::numeric) || '/' || round(pt.kr::numeric) || '/' || (select count(*) from public.landings l where l.player_id = pt.player_id) from public.player_tot pt where pt.player_id = 'user_01SHP'")
            # (the bucket of the landings is told of the kilos the list counts: A's 400 t took 400 t of it, not 100 t)
            SH['bucket'] = sql("select round(((8 - holds) * 400000)::numeric, -3) from public.cheat_bucket where player_id = '%s'" % uid('A'))
            # (a guest's landings moved to the account: the total is counted again and keeps the 400 t)
            GS = {'sub': '9a1c2a3e-0000-4000-8000-00000000015a', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", GS, 'authenticated')
            code = sql("select public.guest_claim()", GS, 'authenticated'); sql("select public.guest_merge('%s')" % code, U['A'], 'authenticated')
            SH['merge'] = sql("select round(kg::numeric) || '/' || round(kr::numeric) from public.player_tot where player_id = '%s'" % uid('A'))
        except Exception as e_: SH['err'] = str(e_)[:300]
        try:
            # (b) D lands and reports a catch; E sees them in the prices and the cells until D is marked with the switch on
            sql("""select public.land_put(1010, 2025, 'shpris', 'open', '[{"sp":"torsk","kg":5000,"kgq":0,"kr":100000}]')""", U['D'], 'authenticated')
            sql("select public.catch_put(1010, '[[987654321, 50]]')", U['D'], 'authenticated')
            seen = lambda who: (lambda W: [any(m[0] == 'shpris' for m in W['mkt']), any(c[0] == 987654321 for c in W['cells'])])(json.loads(sql("select public.world_get(0, 2025, 1010)", U[who], 'authenticated')))
            SH['in'] = seen('E')
            sql("select public.cheat_flag('%s', 'land', 9000, '{}')" % uid('D')); SH['offMarked'] = seen('E')
            sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'"); SH['onMarked'] = seen('E')
            sql("update public.cheat_flags set cleared_at = now() where player_id = '%s'" % uid('D')); SH['cleared'] = seen('E')
        except Exception as e_: SH['errB'] = str(e_)[:300]
        sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
        try:
            # (c) F plays a game from before HS5b (a summary with a cash and no accounts, loans or types); G is the admin with a subscription
            old = {'cash': 1000, 'type': 'trebat', 'fleet': 1}
            sql("""select public.land_put(1010, 2025, 'shold', 'open', '[{"sp":"sei","kg":10,"kgq":0,"kr":100}]')""", U['F'], 'authenticated')
            onlist = lambda who: any(r['hid'] == uh('F') for r in wk(who)['rows'])
            kinds = lambda: sql("select coalesce(string_agg(kind || ':' || (cleared_at is null), ',' order by id), '') from public.cheat_flags where player_id = '%s'" % uid('F'))
            sql("create or replace function public.cheat_old_from() returns timestamptz language sql immutable set search_path = '' as $f$ select now() + interval '1 day' $f$")
            usave('F', old); SH['before'] = [kinds(), onlist('E')]
            sql("create or replace function public.cheat_old_from() returns timestamptz language sql immutable set search_path = '' as $f$ select now() - interval '1 day' $f$")
            SH['others'] = sql("select coalesce(string_agg(id, ','), '') from public.players where game_admin")
            sql("update public.players set game_admin = (id = '%s') where game_admin or id = '%s'; insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.test/sh', '%s', 'k', 'a', 'no') on conflict do nothing" % (uid('G'), uid('G'), uid('G')))
            sql("select public.cheat_alert()"); usave('F', old)
            SH['from'] = [kinds(), onlist('E'), onlist('F'), sql("select public.cheat_alert()")]
            # (the lists only: what is shared and is no list keeps the account, its landings are in the prices, and the admin's count of marked accounts is without it)
            SH['world'] = [sql("select public.cheat_out('%s') || '/' || public.cheat_out_world('%s')" % (uid('F'), uid('F'))),
                           any(m[0] == 'shold' for m in json.loads(sql("select public.world_get(0, 2025, 1010)", U['E'], 'authenticated'))['mkt']),
                           json.loads(sql("select public.admin_cheat_list(500)", AD2, 'authenticated'))['open'] == int(sql("select count(distinct player_id) from public.cheat_flags where cleared_at is null and kind <> 'old'"))
                           and int(sql("select count(distinct player_id) from public.cheat_flags where cleared_at is null and kind = 'old'")) >= 1]
            usave('F', old); SH['again'] = kinds()
            usave('F', full(['trebat'])); SH['updated'] = [kinds(), onlist('E')]
        except Exception as e_: SH['errC'] = str(e_)[:300]
        sql("update public.players set game_admin = false where id = '%s'; delete from public.push_subs where player_id = '%s'" % (uid('G'), uid('G')))
        if SH.get('others'): sql("update public.players set game_admin = true where id in (%s)" % ','.join("'%s'" % o for o in SH['others'].split(',')))
        sql("update public.world_cfg set v = 'false'::jsonb where k = 'cheat_on'; delete from public.cheat_flags where player_id like 'user_01SH%'; delete from public.cheat_cash where player_id like 'user_01SH%'; delete from public.cheat_bucket where player_id like 'user_01SH%'")
        if os.environ.get('SQL_SHARED') == '0': sql("drop function if exists public.cheat_old_from()")   # (the check's own stand-in, where the file did not make it)
        if os.environ.get('SQL_SHARED') != '0':   # (the date back as the file has it)
            run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261130120000_cheat_shared.sql'))
            # (that file puts its own top_list back, the one that counts at every call: the kept leaderboard's file after it again, as in
            # the real order, so the checks of the list below go through the body the game gets; ttl_s stays 0, the file changes no row)
            if topc: SH['topc'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261206150000_top_cache.sql')).returncode
            # (and CB4's file after that, which carries the body of top_list with the flag on the rows, steg 236)
            if topc and os.environ.get('SQL_CB4') != '0': SH['cb4'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261214200000_cb4_felles.sql')).returncode
            # (and it puts its own saves_cheat_check back, the one from before the card table and the fiskarlag's agreements: the later files
            # that carry the check after it again, in the real order, so the checks of the kroner below stand against the check the game
            # gets. Before 07.12.2026 everything below ran against the check of 30.11.2026)
            SH['later'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', f)).returncode
                           for f, env in (('20261204100000_poker_ledger.sql', ('SQL_POKER',)), ('20261205100000_poker_bord.sql', ('SQL_PKB',)), ('20261210010000_poker_bordstakk.sql', ('SQL_STAKK', 'SQL_PKB')), ('20261207230000_lag2_avtale.sql', ('SQL_AVT', 'SQL_LAG2')), ('20261207235000_lag2_uke.sql', ('SQL_UKE', 'SQL_AVT', 'SQL_LAG2')), ('20261208010000_lag2_coop.sql', ('SQL_COOP', 'SQL_AVT', 'SQL_LAG2')), ('20261208030000_lag2_liga.sql', ('SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')), ('20261208060000_lag2_rep.sql', ('SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')), ('20261208070000_lag2_help.sql', ('SQL_HELP', 'SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')), ('20261208080000_lag2_fadder.sql', ('SQL_FAD', 'SQL_HELP', 'SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2')))   # (the channel's file, 20261208000000_lag2_kanal.sql, carries nothing the earlier ones do)
                           if not any(os.environ.get(e) == '0' for e in env)]
            # (and CB5's file after them all, which carries the bodies of top_list and the lag's functions with the boat washed, steg 250)
            if os.environ.get('SQL_CB5') != '0': SH['later'].append(run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261215120000_cb5_batnavn.sql')).returncode)
            SH['date'] = sql("select public.cheat_old_from() = timestamptz '2026-12-06 00:00:00+01'")
            print(ok(not any(SH['later'])), 'the files that carry the check of the kroner after 20261130120000_cheat_shared.sql run again in their order, so the checks below stand against the check the game gets', SH['later'])
        print(ok(SH.get('cap') == ['400000/4000000/100000', '100000/1000000/100000', '60000/600000/100000'] and SH.get('capWeek') == [(60000, 600000), (100000, 1000000), (400000, 4000000)] and SH.get('capPriv')
                 and SH.get('free') == '60000/600000/1' and SH.get('bucket') == '400000' and SH.get('merge') == '400000/4000000'),
              'the cap of a row follows the vessel: an autoliner\'s 400 t of one species stands with 400 t and its kr, a 21 m vessel\'s 100 t with 100 t, a wooden boat\'s with 60 t as before, in the total and on the week\'s list; the row for the prices is at most 100 t as before; a type reported with the position raises nothing, a row that is no number is left out, the bucket is told of what the list counts, and a guest merged keeps the total', json.dumps({k: SH.get(k) for k in ('cap', 'capWeek', 'capPriv', 'free', 'bucket', 'merge', 'err')}))
        print(ok(SH.get('in') == [True, True] and SH.get('offMarked') == [True, True] and SH.get('onMarked') == [False, False] and SH.get('cleared') == [True, True]),
              'a marked account out of the prices and the cells the others see: in with the switch off, out with it on, in again when the mark is taken away', json.dumps({k: SH.get(k) for k in ('in', 'offMarked', 'onMarked', 'cleared', 'errB')}))
        print(ok(SH.get('before') == ['', True] and SH.get('from') == ['old:true', False, True, '0'] and SH.get('world') == ['true/false', True, True] and SH.get('again') == 'old:true' and SH.get('updated') == ['old:false', True] and SH.get('date') == 't'),
              'a game from before HS5b: nothing before the date; from it a mark of the kind old, out of the list for the others and in for itself, the admin not told, the lists only (what is shared keeps the account), one mark however many saves, and the first save that can be read takes it away', json.dumps({k: SH.get(k) for k in ('before', 'from', 'world', 'again', 'updated', 'date', 'errC')}))
        # the price ladder (20261116180000_prisstige.sql): a pack of 3 haill gives 3 grants, the season pack 6 (4 haill, the trim with the
        # boat, Skippertak), paid twice gives nothing more, and a refund takes back the haill not used
        sql("insert into public.players (id) values ('user_01PS') on conflict do nothing")
        sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, data) values ('cs_p4', 'user_01PS', 'haill_3', 99, 'open', '{}'), ('cs_pk', 'user_01PS', 'pakke_sesong', 249, 'open', '{\"boat\":\"v2\"}')")
        PS = {'paid': [sql("select public.shop_paid('cs_p4', 'pi_p4')"), sql("select public.shop_paid('cs_pk', 'pi_pk')"), sql("select public.shop_paid('cs_pk', 'pi_pk')")]}
        PS['h4'] = sql("select count(*) || ':' || count(distinct n) from public.grants where purchase_id = 'cs_p4' and data ->> 'give' = 'haill' and data ->> 'type' = 'haill' and not data ? 'n'")
        PS['pk'] = sql("select string_agg(data ->> 'give' || coalesce('/' || (data ->> 'k'), '') || coalesce('@' || (data ->> 'boat'), ''), ',' order by n) from public.grants where purchase_id = 'cs_pk'")
        PS['price'] = sql("select string_agg(id || '=' || price_nok || ':' || active, ',' order by id) from public.products where id in ('haill', 'haill_3', 'luksus', 'pakke_sesong', 'trim_8', 'trim_24', 'skip_72', 'trim_turbo')")
        sql("select public.shop_refund('pi_p4')")
        PS['ref'] = sql("select count(*) from public.grants where purchase_id = 'cs_p4' and revoked_at is not null")
        print(ok(PS['paid'] == ['t', 't', 'f'] and PS['h4'] == '3:3' and PS['pk'] == 'haill@v2,haill@v2,haill@v2,haill@v2,trim/t24@v2,skip/s24@v2'
                 and PS['price'] == 'haill=39:true,haill_3=99:true,luksus=79:true,pakke_sesong=249:true,skip_72=299:true,trim_24=149:true,trim_8=79:true,trim_turbo=49:false' and PS['ref'] == '3'),
              'the price ladder (raised the same evening): a pack of 3 haill gives 3 grants, the season pack 4 haill, the 24 h trim on the boat and Skippertak; paid twice gives nothing more; the old trims no longer sold; a refund takes back the unused haill', json.dumps(PS))
        # KL3 (20261113200000_kapplop.sql, steg 118): the race in the cloud. A time that cannot have been sailed is never on the board: a leg
        # faster than the way at the type's vmax with the trim the server delivered, less 10 % (fast), a point of the track farther from the
        # one before than that speed reaches (trk), a hop bought and made in the race (hopp); each kept with its flag and a mark 'lop' in
        # cheat_flags. A turbo bought makes the fast time possible (trim is allowed). The board is the week's top 20 per class and your place,
        # a guest sees only themselves and is on no one else's board, cheat_on keeps a marked account out for the others; «Fjern merket» puts
        # the attempts back. The admin's tab has the sums. SQL_LOP=0 leaves the file out, to see the checks red without it.
        LP = {}
        try:
            LW = [(0, 194, (287.15, 1590.02), (217.83, 1315.37)), (1, 157, (217.83, 1315.37), (294.69, 1091.97)), (2, 210, (294.69, 1091.97), (571.86, 851.63)),
                  (3, 175, (571.86, 851.63), (723.28, 586.94)), (4, 192, (723.28, 586.94), (903.6, 318.18)), (5, 181, (903.6, 318.18), (1136.68, 119.25))]
            NOWM = float(sql("select floor(public.world_gh() * 60)"))
            def lopRun(who, rid, vtype, kn, boat='Havbris', jump=None, hop_leg=None, end=True, legs=6, vid='v1', hop_boat=None, hole=None, hop_before=None):
                # an attempt sailed at kn knots over each leg's measured way, the track a straight line with a point each whole game hour, ending
                # 30 game minutes ago; jump: the leg whose middle point lies 60 km off the line; hop_leg: a hop made in the middle of that leg
                mins = [round(nm / kn * 60) for _, nm, _, _ in LW]; t = NOWM - 30 - sum(mins); t0 = t
                sql("select public.lop_start('%s', '%s', '%s', %r, '%s')" % (rid, vtype, boat, t0, vid), who, 'authenticated')
                if hop_before is not None:   # a hop to the start, made hop_before real seconds before casting off
                    sql("insert into public.grants (player_id, product_id, data, used_at) values ('%s', 'hopp', '{\"give\":\"hopp\",\"boat\":\"%s\"}', public.lop_real(%r) - make_interval(secs => %d))" % (who['sub'], vid, t0, hop_before))
                for (j, nm, a, b), m in zip(LW[:legs], mins):
                    s, e = t, t + m; pts = [[s, a[0], a[1]]] if j == 0 else []
                    hs = [h * 60 for h in range(int(s // 60) + 1, int(e // 60) + 1)]
                    for k, ht in enumerate(hs):
                        f = (ht - s) / m; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                        if jump == j and k == len(hs) // 2: x += 60
                        pts.append([ht, round(x, 2), round(y, 2)])
                    if hole == j: pts = pts[:1]   # the game closed longer than catchUp plays: no points in this leg
                    if hop_leg == j:
                        sql("insert into public.grants (player_id, product_id, data, used_at) values ('%s', 'hopp', '{\"give\":\"hopp\",\"min\":30,\"boat\":\"%s\"}', public.lop_real(%r))" % (who['sub'], hop_boat or vid, (s + e) / 2))
                    sql("select public.lop_leg('%s', %d, %r, %r, '%s'::jsonb, '%s'::jsonb, '{\"tr\":%d}'::jsonb)" % (rid, j, s, e, json.dumps(list(b)), json.dumps(pts), 1 if kn > 9 else 0), who, 'authenticated')
                    t = e
                if end: sql("select public.lop_end('%s', 'done', 'maal', %r, %r)" % (rid, t, t - t0), who, 'authenticated')
                return t
            LA = {'sub': 'user_01LOPA', 'role': 'authenticated'}; LB = {'sub': 'user_01LOPB', 'role': 'authenticated'}; LC = {'sub': 'user_01LOPC', 'role': 'authenticated'}
            LD = {'sub': 'user_01LOPD', 'role': 'authenticated'}; LE = {'sub': 'user_01LOPE', 'role': 'authenticated'}; LF = {'sub': 'user_01LOPF', 'role': 'authenticated'}
            LS = {'sub': 'user_01LOPS', 'role': 'authenticated'}; LG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000dd', 'role': 'authenticated', 'is_anonymous': True}
            LH = {'sub': 'user_01LOPH', 'role': 'authenticated'}
            for w in (LA, LB, LC, LD, LE, LF, LS, LG, LH): sql("select public.tm_hello('{}')", w, 'authenticated')
            sql("update public.players set guest = true where id = '%s'" % LG['sub'])
            sql("insert into public.names (player_id, name) values ('user_01LOPA', 'Kystkaren') on conflict do nothing")
            T1 = lopRun(LA, 'lnk-1', 'trebat', 7)                          # honest: 7 kn in a trebåt (vmax 8.5)
            lopRun(LB, 'lnk-1', 'trebat', 12)                               # 12 kn in a trebåt without trim: too fast
            lopRun(LC, 'lnk-1', 'trebat', 6.5, jump=1)                      # a point 60 km off in leg 2
            lopRun(LD, 'lnk-1', 'trebat', 6.8, hop_leg=2)                   # a hop made in leg 3
            sql("insert into public.grants (player_id, product_id, data) values ('user_01LOPE', 'trim_turbo', '{\"give\":\"trim\",\"k\":\"turbo\"}')")
            lopRun(LE, 'lnk-1', 'trebat', 15)                               # 15 kn with a turbo delivered (vmax 8.5 × 2): allowed
            lopRun(LF, 'lnk-1', 'trebat', 6.9)                              # honest, then marked for cash with cheat_on
            lopRun(LS, 'lnk-1', 'skiff', 25)                                # another class
            lopRun(LG, 'lnk-1', 'trebat', 7.2)                              # a guest
            # honest, with a hop by another boat of the fleet in leg 4, a hop to the start 20 s before casting off, and leg 2 with no points
            # (the game closed longer than catchUp plays): no flag (after the independent check, 13.11.2026)
            lopRun(LH, 'lnk-1', 'trebat', 6.6, hop_leg=3, hop_boat='v2', hop_before=20, hole=1)
            WK = sql("select public.lop_wk(public.lop_real(%r))" % T1)
            FL = lambda pid: json.loads(sql("select coalesce(flag, 'null'::jsonb)::text from public.lop_runs where player_id = '%s' and rid = 'lnk-1'" % pid) or 'null')
            LP['flags'] = {k: (FL(w['sub']) or {}).get('k') for k, w in (('A', LA), ('B', LB), ('C', LC), ('D', LD), ('E', LE), ('F', LF), ('S', LS), ('G', LG), ('H', LH))}
            LP['marks'] = sql("select string_agg(player_id || ':' || kind, ',' order by player_id) from public.cheat_flags where kind = 'lop' and cleared_at is null")
            top = lambda who, wk=WK: json.loads(sql("select public.lop_top('%s')" % wk, who, 'authenticated'))
            ta = top(LA); sak = ta['cls'].get('sakte', {})
            LP['boardA'] = [(r['boat'], r['user'], r['rank'], r['me']) for r in sak.get('rows', [])]
            LP['who'] = sorted(r['id'] for r in sak.get('rows', [])) == sorted(sql("select left(md5('dsb' || '%s'), 10)" % w['sub']) for w in (LA, LE, LF, LH))
            LP['mineA'] = sak.get('mine'); LP['nA'] = sak.get('n'); LP['rask'] = [r['type'] for r in ta['cls'].get('rask', {}).get('rows', [])]
            LP['guest'] = [(r['me'], r['type']) for c in top(LG)['cls'].values() for r in c['rows']]
            # (after the review: the flagged player sees the own time where it would stand, and is told nothing; the others never see it)
            LP['selfFlag'] = [r['me'] for r in top(LB)['cls']['sakte']['rows'] if r['me']]
            LP['week'] = [sql("select public.lop_wk('2026-11-15 22:59+00')"), sql("select public.lop_wk('2026-11-15 23:00+00')"), sql("select public.lop_wk('2026-06-14 22:00+00')")]
            # cheat_on: F with an open cash mark is out for A, and sees himself
            sql("insert into public.cheat_flags (player_id, kind, over) values ('user_01LOPF', 'cash', 400000)")
            sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            LP['cheatOn'] = [len(top(LA)['cls']['sakte']['rows']), [r['me'] for r in top(LF)['cls']['sakte']['rows'] if r['me']]]
            sql("update public.world_cfg set v = 'false'::jsonb where k = 'cheat_on'"); sql("delete from public.cheat_flags where player_id = 'user_01LOPF'")
            # the top 20: 25 more finished attempts in the week
            sql("insert into public.players (id) select 'lopx_' || g from generate_series(1, 25) g on conflict do nothing")
            sql("insert into public.lop_runs (player_id, rid, cls, vtype, t0, st, t1, min, week, at) select 'lopx_' || g, 'lnk-1', 'sakte', 'trebat', 0, 'done', 1, 9000 + g, '%s', now() - interval '60 days' from generate_series(1, 25) g" % WK)
            t20 = top(LA)['cls']['sakte']; LP['top20'] = [len(t20['rows']), t20['n'], t20['mine']['rank']]
            # the server's own refusals: ahead of the clock, out of order, a leg sent twice, the tables closed, anon
            sql("select public.lop_start('lnk-2', 'trebat', 'Havbris', %r)" % (NOWM - 600), LA, 'authenticated')
            LP['ahead'] = sql("select public.lop_leg('lnk-2', 0, %r, %r, '[1,1]'::jsonb, '[]'::jsonb)" % (NOWM - 600, NOWM + 3000), LA, 'authenticated', expect_err=True)[0]
            LP['order'] = sql("select public.lop_leg('lnk-2', 2, %r, %r, '[1,1]'::jsonb, '[]'::jsonb)" % (NOWM - 600, NOWM - 10), LA, 'authenticated', expect_err=True)[0]
            # (after the review) a leg sent again with another end, from an older save: it takes the place of the one stored
            lg2 = lambda t1: sql("select public.lop_leg('lnk-2', 0, %r, %r, '[1,1]'::jsonb, '[]'::jsonb)" % (NOWM - 600, t1), LA, 'authenticated')
            lg2(NOWM - 400); lg2(NOWM - 400); lg2(NOWM - 300)
            LP['redo'] = sql("select jsonb_array_length(legs) || '/' || ((legs -> 0 ->> 't1')::double precision = %r)::text from public.lop_runs where player_id = 'user_01LOPA' and rid = 'lnk-2'" % (NOWM - 300))
            LP['oneOpen'] = sql("select string_agg(rid || ':' || st, ',' order by rid) from public.lop_runs where player_id = 'user_01LOPA'")
            LP['twice'] = [sql("select public.lop_leg('lnk-1', 0, 0, 1, '[1,1]'::jsonb, '[]'::jsonb)", LA, 'authenticated'), sql("select jsonb_array_length(legs) from public.lop_runs where player_id = 'user_01LOPA' and rid = 'lnk-1'")]
            LP['closed'] = [sql("select count(*) from public.lop_runs", LA, 'authenticated', expect_err=True)[0], sql("select public.lop_top(null)", {}, 'anon', expect_err=True)[0]]
            # five legs and «done»: not finished
            lopRun(LA, 'lnk-3', 'trebat', 7, end=False, legs=5); sql("select public.lop_end('lnk-3', 'done', 'maal', %r, 9000)" % (NOWM - 30), LA, 'authenticated')
            LP['legs5'] = (FL('user_01LOPA') or {}).get('k'), sql("select flag ->> 'k' from public.lop_runs where player_id = 'user_01LOPA' and rid = 'lnk-3'")
            # the admin: the sums, and refused to a player and without the second factor; «Fjern merket» puts B's attempt back on the board
            ad = json.loads(sql("select public.admin_lop(28)", AD2, 'authenticated'))
            LP['admin'] = {k: ad.get(k) for k in ('started', 'done', 'dnf', 'flag', 'flags', 'trim')}
            LP['adminNo'] = [sql("select public.admin_lop(28)", LA, 'authenticated', expect_err=True)[0], sql("select public.admin_lop(28)", AD1, 'authenticated', expect_err=True)[0]]
            LP['adminNames'] = 'Kystkaren' in json.dumps(ad) or 'user_01' in json.dumps(ad)
            fb = sql("select id from public.cheat_flags where player_id = 'user_01LOPB' and kind = 'lop'")
            sql("select public.admin_cheat_clear(%s)" % fb, AD2, 'authenticated')
            LP['cleared'] = [FL('user_01LOPB'), any(r['boat'] == 'Havbris' and r['id'] == sql("select left(md5('dsb' || 'user_01LOPB'), 10)") for r in top(LA)['cls']['sakte']['rows'])]
            sql("select public.news_put('lop', 1000, 900, 300, 'Havbris', '', '{\"k\":\"done\",\"cls\":\"sakte\",\"min\":9500,\"wk\":\"2026-W47\",\"trim\":1}'::jsonb)", LA, 'authenticated')
            LP['news'] = json.loads(sql("select d::text from public.news where kind = 'lop' order by at desc limit 1") or 'null')
            # the file again, as the real order may run it twice: nothing lost, nothing doubled
            n0 = sql("select count(*) || '/' || (select count(*) from public.lop_legs) || '/' || (select count(*) from public.cheat_vt where vmax is not null) from public.lop_runs")
            # (in a transaction that is rolled back: the file's functions as written on 13.11 would replace the newer ones, and the checks
            # after this one read those; and with the list of the marks' kinds as it stands, since the kinds added later are in cheat_flags)
            kl = open(os.path.join(ROOT, 'supabase', 'migrations', '20261113200000_kapplop.sql')).read(); kc = "check (kind in ('cash', 'land', 'lop'))"
            assert kl.count(kc) == 1
            kq = "select count(*) || '/' || (select count(*) from public.lop_legs) || '/' || (select count(*) from public.cheat_vt where vmax is not null) from public.lop_runs"
            kf = tempfile.NamedTemporaryFile('w', suffix='.sql', delete=False)
            kf.write('begin;\n' + kl.replace(kc, sql("select pg_get_constraintdef(oid) from pg_constraint where conname = 'cheat_flags_kind_check'")) + '\n' + kq + ';\nrollback;\n'); kf.close()
            kr = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-t', '-A', '-f', kf.name); os.unlink(kf.name)
            LP['rerun'] = [kr.returncode, n0 == ([x.strip() for x in kr.stdout.split('\n') if x.strip()] or [''])[-1], n0]
        except Exception as e:
            LP['err'] = str(e)[:300]
        print(ok(not LP.get('err') and LP.get('flags') == {'A': None, 'B': 'fast', 'C': 'trk', 'D': 'hopp', 'E': None, 'F': None, 'S': None, 'G': None, 'H': None}
                 and LP.get('marks') == 'user_01LOPB:lop,user_01LOPC:lop,user_01LOPD:lop'),
              'KL3: a leg faster than lopMinH (12 kn in a trebåt), a point 60 km off the track and a hop made with the race boat in the race are flagged and marked lop; 15 kn with a turbo delivered, the guest, the honest, a hop with another boat or to the start and a leg without points are not', LP.get('flags'), LP.get('marks'), LP.get('err', ''))
        print(ok(not LP.get('err') and LP.get('who') and LP.get('boardA', [None])[0][3] is False and ('Havbris', 'Kystkaren', 2, True) in LP.get('boardA', []) and LP.get('mineA') and LP['mineA']['rank'] == 2 and LP['mineA'].get('boat') == 'Havbris'
                 and LP.get('nA') == 4 and LP.get('rask') == ['skiff'] and LP.get('guest') == [(True, 'trebat')] and LP.get('top20') == [20, 29, 27]
                 and LP.get('cheatOn') == [3, [True]] and LP.get('selfFlag') == [True] and LP.get('week') == ['2026-W46', '2026-W47', '2026-W25']),
              'KL3: the week\'s board per class has the honest and the turbo (never the flagged or the guest), your place, at most 20 rows of 29; a guest sees only themselves; cheat_on keeps a marked account out for the others; lop_wk is lopWeek', LP.get('boardA'), LP.get('mineA'), LP.get('nA'), LP.get('top20'), LP.get('guest'), LP.get('cheatOn'), LP.get('week'))
        print(ok(not LP.get('err') and LP.get('ahead') and LP.get('order') and LP.get('oneOpen') == 'lnk-1:done,lnk-2:run' and LP.get('twice') == ['{"ok": true}', '6'] and LP.get('closed') == [True, True]
                 and LP.get('legs5') == (None, 'legs') and LP.get('redo') == '1/true'),
              'KL3: no leg ahead of the world\'s clock, legs in order and once, one open attempt, the tables closed and anon refused; «done» after five legs is flagged', LP.get('ahead'), LP.get('order'), LP.get('oneOpen'), LP.get('twice'), LP.get('closed'), LP.get('legs5'), LP.get('redo'))
        print(ok(not LP.get('err') and (LP.get('admin') or {}).get('started') == 11 and LP['admin'].get('done') == 10 and LP['admin'].get('dnf') == 1 and LP['admin'].get('flag') == 5
                 and LP['admin'].get('flags') == {'fast': 2, 'trk': 1, 'hopp': 1, 'legs': 1} and LP['admin'].get('trim') is not None and LP.get('adminNo') == [True, True] and LP.get('adminNames') is False
                 and LP.get('cleared') == [None, True] and LP.get('news') == {'k': 'done', 'cls': 'sakte', 'min': 9500, 'wk': '2026-W47'} and (LP.get('rerun') or [1])[:2] == [0, True]),
              'KL3: admin_lop gives the sums without names, only to the admin with aal2; «Fjern merket» puts the attempt back on the board; Kystposten keeps a race story without trim; the file runs twice with nothing lost or doubled', LP.get('admin'), LP.get('adminNo'), LP.get('cleared'), LP.get('news'), LP.get('rerun'))
        # the admin's correction (20261126120000_fixes.sql, 26.11.2026): only the admin with aal2 finds an account (by the WorkOS id or the
        # public id) and adds one; one open per account; the player's game gets its own and no one else's, and closes it with what it did;
        # a wait keeps it open; a player cannot add one, read the table or close another's. SQL_FIX=0 leaves the file out (seen red)
        FX = {}; FP = {'sub': 'user_01FIX1', 'role': 'authenticated'}; FQ = {'sub': 'user_01FIX2', 'role': 'authenticated'}
        for c in (FP, FQ): sql("select public.tm_hello('{}')", c, 'authenticated')
        pub = hashlib.md5(('dsb' + FP['sub']).encode()).hexdigest()[:10]
        try:
            FX['find'] = json.loads(sql("select public.admin_fix_find('%s')::text" % pub, AD2, 'authenticated'))
            FX['findAal1'] = sql("select public.admin_fix_find('%s')" % pub, AD1, 'authenticated', expect_err=True)[0]
            FX['findPl'] = sql("select public.admin_fix_find('%s')" % pub, FQ, 'authenticated', expect_err=True)[0]
            FX['addPl'] = sql("""select public.admin_fix_add('%s', 'undo_buy', '{"from":"plastsjark","to":"kyst21"}', '')""" % FP['sub'], FP, 'authenticated', expect_err=True)[0]
            FX['id'] = int(sql("""select public.admin_fix_add('%s', 'undo_buy', '{"from":"plastsjark","to":"kyst21"}', ' ')""" % pub, AD2, 'authenticated'))
            FX['second'] = sql("""select public.admin_fix_add('%s', 'undo_buy', '{"from":"a","to":"b"}', '')""" % FP['sub'], AD2, 'authenticated', expect_err=True)[0]
            FX['badKind'] = sql("""select public.admin_fix_add('%s', 'cash', '{}', '')""" % FQ['sub'], AD2, 'authenticated', expect_err=True)[0]
            FX['mine'] = json.loads(sql("select public.fix_pending()::text", FP, 'authenticated'))
            FX['other'] = json.loads(sql("select public.fix_pending()::text", FQ, 'authenticated'))
            FX['table'] = sql("select count(*) from public.fixes", FP, 'authenticated', expect_err=True)[0]
            sql("""select public.fix_done(%d, '{"ok":true,"kr":1}', true)""" % FX['id'], FQ, 'authenticated')
            FX['otherClose'] = len(json.loads(sql("select public.fix_pending()::text", FP, 'authenticated')))
            sql("""select public.fix_done(%d, '{"ok":false,"why":"port"}', false)""" % FX['id'], FP, 'authenticated')
            FX['wait'] = len(json.loads(sql("select public.fix_pending()::text", FP, 'authenticated')))
            sql("""select public.fix_done(%d, '{"ok":true,"kr":8405000}', true)""" % FX['id'], FP, 'authenticated')
            FX['after'] = len(json.loads(sql("select public.fix_pending()::text", FP, 'authenticated')))
            FX['list'] = json.loads(sql("select public.admin_fix_find('%s')::text" % FP['sub'], AD2, 'authenticated'))['fixes']
            FX['id2'] = int(sql("""select public.admin_fix_add('%s', 'undo_buy', '{"from":"sjark","to":"kyst15"}', 'Hei')""" % FQ['sub'], AD2, 'authenticated'))
            sql("select public.admin_fix_revoke(%d)" % FX['id2'], AD2, 'authenticated')
            FX['revoked'] = len(json.loads(sql("select public.fix_pending()::text", FQ, 'authenticated')))
            FX['nobody'] = json.loads(sql("select public.admin_fix_find('nobody')::text", AD2, 'authenticated'))
            FX['undo'] = int(sql("""select public.admin_fix_add('%s', 'undo', '{"inn":true}', '')""" % FQ['sub'], AD2, 'authenticated'))
        except RuntimeError as e: FX['err'] = str(e)[:300]
        m = FX.get('mine') or [{}]
        print(ok(not FX.get('err') and FX['find'].get('found') and FX['find'].get('id') == FP['sub'] and FX['findAal1'] and FX['findPl'] and FX['addPl'] and FX['second'] and FX['badKind']
                 and len(FX['mine']) == 1 and m[0].get('data', {}).get('to') == 'kyst21' and m[0].get('note') is None and FX['other'] == [] and FX['table']
                 and FX['otherClose'] == 1 and FX['wait'] == 1 and FX['after'] == 0 and FX['list'][0].get('result', {}).get('kr') == 8405000 and FX['list'][0].get('done')
                 and FX['revoked'] == 0 and FX['nobody'] == {'found': False} and FX.get('undo', 0) > 0),
              "fixes: the admin with aal2 finds an account by either id and adds one correction at a time; the game gets its own only, a wait keeps it open, done closes it with what it did; a player adds none, reads no table, closes no other's; a revoked one is gone", {k: FX.get(k) for k in ('err', 'mine', 'other', 'otherClose', 'wait', 'after', 'revoked')})
        # steg 197 (20261206120000_lagring_side.sql): the version a player did not choose is kept 30 days whatever comes after (save_hist
        # kind 'conflict' outlives the ten 'auto'); a device's own game goes to save_side, never into save_hist (the check of the kroner
        # reads that as a baseline); the list shows both with when they go; no one else reads them, guests and anon cannot write them;
        # only the admin with aal2 lists them and puts one back, as a row 'tilbake' with why 'admin', keeping what it replaced; one at a
        # time. SQL_SIDE=0 leaves the file out (seen red)
        SD = {}; SP = {'sub': 'user_01SIDE1', 'role': 'authenticated'}; SQ = {'sub': 'user_01SIDE2', 'role': 'authenticated'}
        SG = {'sub': '9a1c2a3e-0000-4000-8000-0000000001a7', 'role': 'authenticated', 'is_anonymous': True}
        try:
            for c in (SP, SQ, SG): sql("select public.tm_hello('{}')", c, 'authenticated')
            sql("update public.players set guest = true where id = '%s'" % SG['sub'])
            sql("""select public.save_put4('d0', now() - interval '1 hour', 1, null, false, '{"cash":1}', 'devA', 'PC', false)""", SP, 'authenticated')
            SD['keep'] = json.loads(sql("select public.save_keep_cloud()::text", SP, 'authenticated')).get('ok')
            for i in range(1, 13): sql("select public.save_keep('%s', 'd%d', now(), %d, '{}', true)" % (SP['sub'], i, i))
            SD['kinds'] = sql("select string_agg(kind || ':' || n, ',' order by kind) from (select kind, count(*) n from public.save_hist where player_id = '%s' group by kind) x" % SP['sub'])
            SD['side'] = json.loads(sql("""select public.save_side_put('dl', now(), 5, '{"cash":2}', 'local', 'Android')::text""", SP, 'authenticated'))
            SD['badKind'] = sql("select public.save_side_put('dl', now(), 5, '{}', 'auto', 'x')", SP, 'authenticated', expect_err=True)[0]
            SD['guest'] = sql("select public.save_side_put('x', now(), 1, '{}', 'local', 'x')", SG, 'authenticated', expect_err=True)[0]
            SD['anon'] = sql("select public.save_list2()", None, 'anon', expect_err=True)[0]
            L = json.loads(sql("select public.save_list2()::text", SP, 'authenticated'))
            SD['list'] = len(L) == 12 and any(x['src'] == 'side' and x['kind'] == 'local' and x['gone'] for x in L) and any(x['kind'] == 'conflict' and x['gone'] for x in L) and all(x['gone'] is None for x in L if x['kind'] == 'auto')
            SD['get'] = json.loads(sql("select public.save_side_get(%d)::text" % SD['side']['id'], SP, 'authenticated')).get('data')
            SD['other'] = sql("select public.save_side_get(%d)::text" % SD['side']['id'], SQ, 'authenticated')
            SD['tab'] = sql("select count(*) from public.save_side", SP, 'authenticated', expect_err=True)[0]
            SD['admPl'] = sql("select public.admin_save_list('%s')" % SP['sub'], SQ, 'authenticated', expect_err=True)[0]
            SD['admAal1'] = sql("select public.admin_save_list('%s')" % SP['sub'], AD1, 'authenticated', expect_err=True)[0]
            AL = json.loads(sql("select public.admin_save_list('%s')::text" % hashlib.md5(('dsb' + SP['sub']).encode()).hexdigest()[:10], AD2, 'authenticated'))
            SD['admList'] = AL.get('id') == SP['sub'] and bool(AL.get('cur')) and len(AL.get('list') or []) >= 12
            kept0 = int(sql("select count(*) from public.save_hist where player_id = '%s' and kind = 'conflict' and data = 'd0'" % SP['sub']))   # (the game save_keep_cloud kept above is d0 too)
            SD['restore'] = json.loads(sql("select public.admin_save_restore('%s', 'side', %d, 'test')::text" % (SP['sub'], SD['side']['id']), AD2, 'authenticated')).get('ok')
            SD['after'] = sql("select data || '|' || coalesce(device, '-') from public.saves where player_id = '%s'" % SP['sub'])
            SD['fix'] = sql("select kind || '|' || (data ->> 'why') from public.fixes where player_id = '%s' and done_at is null" % SP['sub'])
            SD['kept'] = int(sql("select count(*) from public.save_hist where player_id = '%s' and kind = 'conflict' and data = 'd0'" % SP['sub'])) - kept0
            SD['twice'] = sql("select public.admin_save_restore('%s', 'side', %d, null)" % (SP['sub'], SD['side']['id']), AD2, 'authenticated', expect_err=True)[0]
            sql("update public.save_hist set created_at = now() - interval '31 days' where player_id = '%s' and kind = 'conflict'" % SP['sub'])
            sql("select public.save_keep('%s', 'd13', now(), 13, '{}', true)" % SP['sub'])
            SD['old'] = sql("select count(*) from public.save_hist where player_id = '%s' and kind = 'conflict'" % SP['sub'])
            # (a game put back by support far richer than the account's is not flagged by the check of the kroner: the open correction is
            # written before the update its AFTER trigger reads; seen red with the insert after the update, 06.12.2026)
            SR = {'sub': 'user_01SIDE3', 'role': 'authenticated'}; sm = lambda c: json.dumps({'cash': c, 'bank': 0, 'debt': 0, 'types': ['sjark'], 'day': 9})
            sql("select public.tm_hello('{}')", SR, 'authenticated'); sql("update public.players set created_at = now() - interval '30 days' where id = '%s'" % SR['sub'])
            sql("select public.save_put4('q0', now() - interval '2 hours', 1, null, false, '%s', 'devQ', 'PC', false)" % sm(1000), SR, 'authenticated')
            sql("update public.saves set updated_at = now() - interval '1 hour' where player_id = '%s'" % SR['sub'])
            rid = json.loads(sql("select public.save_side_put('q1', now(), 5, '%s', 'local', 'Android')::text" % sm(50000000), SR, 'authenticated'))['id']
            sql("select public.admin_save_restore('%s', 'side', %d, null)" % (SR['sub'], rid), AD2, 'authenticated')
            SD['flag'] = sql("select count(*) from public.cheat_flags where player_id = '%s' and cleared_at is null" % SR['sub'])
        except RuntimeError as e: SD['err'] = str(e)[:300]
        print(ok(not SD.get('err') and SD.get('keep') is True and SD.get('kinds') == 'auto:10,conflict:1' and SD.get('side', {}).get('ok') and SD.get('badKind') and SD.get('guest') and SD.get('anon')
                 and SD.get('list') and SD.get('get') == 'dl' and SD.get('other') == 'null' and SD.get('tab') and SD.get('admPl') and SD.get('admAal1') and SD.get('admList')
                 and SD.get('restore') is True and SD.get('after') == 'dl|-' and SD.get('fix') == 'tilbake|admin' and SD.get('kept') == 1 and SD.get('twice') and SD.get('old') == '0' and SD.get('flag') == '0'),
              "steg 197: the unchosen version outlives the ten for 30 days; a device's own game goes to save_side, listed with when it goes, read by no one else, written by no guest or anon; only the admin with aal2 lists and puts one back, as 'tilbake' with why 'admin', keeping what it replaced, one at a time, and never flagged as cheating", SD)
        # RANK1-c (20261116200000_rank_fs.sql, steg 134; Jonas 16.11.2026, V4 A): top_list kind 'fs', the tab Fartstid. The registered
        # players by players.fs, highest first, with the level in years as fsOf counts it; guests and the marked accounts (cheat_on) out,
        # a guest sees only themselves; no field about haill or the skills. SQL_RANK=0 leaves the file out, to see the checks red without it.
        RK = {}
        try:
            def fsNeed(n): return 0 if n <= 0 else 1e6 * (n / 40) ** 2.8 if n <= 40 else 1e6 + (n - 40) * (1e6 - fsNeed(39))
            def fsY(p):
                y = 0
                while y < 400 and p >= fsNeed(y + 1): y += 1
                return y
            R = {k: {'sub': 'user_01RK' + k, 'role': 'authenticated'} for k in ('A', 'B', 'C', 'G', 'M', 'Z')}
            R['G'] = {'sub': '9a1c2a3e-0000-4000-8000-0000000000ee', 'role': 'authenticated', 'is_anonymous': True}
            for w in R.values(): sql("select public.tm_hello('{}')", w, 'authenticated')
            sql("update public.players set guest = true where id = '%s'" % R['G']['sub'])
            # (far above anyone the tests before gave sea time, so these five are the top of the list)
            FS = {'A': 9.0e5, 'B': 5.0e5, 'C': 2.0e5, 'G': 9.9e5, 'M': 9.8e5, 'Z': 0}
            for k, v in FS.items(): sql("update public.players set fs = %r where id = '%s'" % (v, R[k]['sub']))
            sql("insert into public.names (player_id, name) values ('user_01RKA', 'Fartstidsfar') on conflict do nothing")
            sql("insert into public.cheat_flags (player_id, kind, over) values ('user_01RKM', 'cash', 400000)")
            sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            fsT = lambda who: json.loads(sql("select public.top_list('fs', 0)", who, 'authenticated'))
            hid = lambda who: sql("select left(md5('dsb' || '%s'), 10)" % who['sub'])
            TA = fsT(R['A'])
            RK['kind'] = TA.get('kind')
            RK['top'] = [r['hid'] for r in TA.get('rows', [])[:3]] == [hid(R['A']), hid(R['B']), hid(R['C'])]
            RK['y'] = [r.get('y') for r in TA.get('rows', [])[:3]] == [fsY(FS['A']), fsY(FS['B']), fsY(FS['C'])]
            RK['user'] = (TA.get('rows') or [{}])[0].get('user')
            RK['out'] = [h for h in (hid(R['G']), hid(R['M']), hid(R['Z'])) if h in [r['hid'] for r in TA.get('rows', [])]]
            RK['keys'] = sorted({k for r in TA.get('rows', []) for k in r})
            RK['mineA'] = TA.get('mine')
            TG = fsT(R['G']); RK['guest'] = [(r['me'], r['rank']) for r in TG.get('rows', []) if r['me']], (TG.get('mine') or {}).get('rank')
            RK['mineZ'] = fsT(R['Z']).get('mine')
            # the level as fsOf counts it, at the edges of a year and past forty (the stars)
            pts = [0, 1, fsNeed(1), fsNeed(1) - 1, fsNeed(10), fsNeed(10) - 0.5, fsNeed(40) - 1, fsNeed(40), fsNeed(41), fsNeed(55) + 3, 1e12]
            RK['yrs'] = [int(sql("select public.fs_years(%r)" % p)) for p in pts] == [fsY(p) for p in pts]
            RK['other'] = json.loads(sql("select public.top_list('kg', 0)", R['A'], 'authenticated')).get('kind')
            RK['anon'] = sql("select public.top_list('fs', 0)", {}, 'anon', expect_err=True)[0]
            sql("update public.world_cfg set v = 'false'::jsonb where k = 'cheat_on'"); sql("delete from public.cheat_flags where player_id = 'user_01RKM'")
            RK['back'] = hid(R['M']) == fsT(R['A'])['rows'][0]['hid']
        except Exception as e:
            RK['err'] = str(e)[:300]
        print(ok(not RK.get('err') and RK.get('kind') == 'fs' and RK.get('top') and RK.get('y') and RK.get('user') == 'Fartstidsfar' and RK.get('out') == []
                 and RK.get('mineA') == {'rank': 1, 'y': fsY(9.0e5)} and RK.get('mineZ') is None and RK.get('yrs') and RK.get('other') == 'kg' and RK.get('anon') and RK.get('back')),
              'RANK1-c: top_list fs by the server\'s sea time, highest first, the level as fsOf, the user name; the guest, the marked account and the one without sea time out; your place', RK)
        print(ok(not RK.get('err') and RK.get('keys') == ['boat', 'f', 'hid', 'me', 'rank', 'user', 'y'] and RK.get('guest') == ([(True, 1)], 1)),
              'RANK1-c: the rows have no field about haill, the skills or the points (only the level), and a guest sees only themselves', RK.get('keys'), RK.get('guest'))
        # the long list (20261116220000_toplist_lang.sql; Jonas 16.11.2026: «scrolle nedover laaaaangt»): top_list takes off and n (1–100);
        # pages follow on without a gap or a repeat, n is capped at 100, a call with only kind, w and grp gives the 20 as before
        TL = {}
        try:
            sql("insert into public.players (id, fs) select 'tl_' || lpad(g::text, 4, '0'), 1000 + g from generate_series(1, 230) g on conflict do nothing")
            pg_ = lambda off, n: json.loads(sql("select public.top_list('fs', 0, 'all', %d, %d)" % (off, n), R['Z'], 'authenticated'))
            P0, P1, P2 = pg_(0, 100), pg_(100, 100), pg_(200, 100)
            allr = P0['rows'] + P1['rows'] + P2['rows']
            TL['pages'] = [len(P0['rows']), len(P1['rows']), P1.get('off')]
            TL['nodup'] = len({r['hid'] for r in allr}) == len(allr) and len(allr) == min(P0['n'], 300) and P0['n'] >= 230
            TL['order'] = all(allr[i]['rank'] <= allr[i + 1]['rank'] for i in range(len(allr) - 1))
            TL['cap'] = len(pg_(0, 1000)['rows'])
            TL['def'] = len(json.loads(sql("select public.top_list('fs', 0)", R['Z'], 'authenticated'))['rows'])
            TL['neg'] = len(pg_(-5, 3)['rows'])
            TL['kg'] = len(json.loads(sql("select public.top_list('tot', 0, 'all', 1, 2)", R['Z'], 'authenticated'))['rows'])
            sql("delete from public.players where id like 'tl\\_%'")
            # the periods (Jonas 16.11.2026: «ukentlig, månedlig, og all-time»; «selskapsverdi MÅ vises på total»): a game month as h0..h1,
            # all time by kilos ('tkg'), and the company's worth on the all time lists only
            sql("insert into public.players (id) values ('tm_a'), ('tm_b'), ('tm_c') on conflict do nothing")
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq, kr) values ('tm_a', 905100, 2025, 'finnsnes', 'torsk', 'open', 50, 0, 100), ('tm_b', 905100, 2025, 'finnsnes', 'torsk', 'open', 10, 0, 900), ('tm_c', 904000, 2025, 'finnsnes', 'torsk', 'open', 99, 0, 9999)")
            sql("insert into public.player_tot (player_id, kg, kr, ports) values ('tm_a', 9e8, 1, 1), ('tm_b', 1, 9e10, 1) on conflict (player_id) do update set kg = excluded.kg, kr = excluded.kr")
            sql("insert into public.profiles (player_id, worth) values ('tm_a', 123456) on conflict (player_id) do update set worth = excluded.worth")
            hd = {sql("select left(md5('dsb' || '%s'), 10)" % x): x for x in ('tm_a', 'tm_b', 'tm_c')}
            mine3 = lambda T: [hd[r['hid']] for r in T['rows'] if r['hid'] in hd]
            tq = lambda q: json.loads(sql("select public.top_list(%s)" % q, R['Z'], 'authenticated'))
            MO = "905000, %d" % (905000 + 31 * 24)
            TL['mkg'] = mine3(tq("'kg', 0, 'all', 0, 100, " + MO)); TL['mkr'] = mine3(tq("'kr', 0, 'all', 0, 100, " + MO))
            TL['badm'] = sql("select public.top_list('kg', 0, 'all', 0, 20, 905000, %d)" % (905000 + 40 * 24), R['Z'], 'authenticated', expect_err=True)[0]
            TK, TT = tq("'tkg', 0, 'all', 0, 3"), tq("'tot', 0, 'all', 0, 3")
            TL['tkg'] = [TK.get('kind'), [hd.get(r['hid']) for r in TK['rows'][:1]], [hd.get(r['hid']) for r in TT['rows'][:1]]]
            TL['worth'] = [r.get('worth') for r in tq("'tkg', 0, 'all', 0, 100")['rows'] if hd.get(r['hid']) == 'tm_a'] + [any('worth' in r for r in tq("'kg', 0, 'all', 0, 100, " + MO)['rows'])]
            sql("delete from public.players where id in ('tm_a', 'tm_b', 'tm_c')")
        except Exception as e:
            TL['err'] = str(e)[:300]
        print(ok(not TL.get('err') and TL.get('pages') == [100, 100, 100] and TL.get('nodup') and TL.get('order') and TL.get('cap') == 100 and TL.get('def') == 20 and TL.get('neg') == 3 and TL.get('kg') == 2),
              'the long list: top_list pages with off and n follow on without a gap or a repeat, n capped at 100, the old call gives 20, the other kinds page too', TL)
        print(ok(not TL.get('err') and TL.get('mkg') == ['tm_a', 'tm_b'] and TL.get('mkr') == ['tm_b', 'tm_a'] and TL.get('badm') and TL.get('tkg') == ['tkg', ['tm_a'], ['tm_b']] and TL.get('worth') == [123456, False]),
              'the periods: a game month by kg and by kr (a landing outside it not counted, more than 32 days refused), all time by kilos (tkg) and by kroner, the company\'s worth on the all time lists only', {k: TL.get(k) for k in ('mkg', 'mkr', 'badm', 'tkg', 'worth', 'err')})
        # The kept leaderboard (K2 in docs/planer/database-last.md, 20261206150000_top_cache.sql; Jonas 06.12.2026, V3 A: the list the
        # others see may be a minute old). With 60 s: another player's landing does not show until the list is counted again, one's own
        # shows at once (and a guest sees itself, the others never the guest), kg and kr of a week are one kept list, the rows counted
        # for one player alone are the rows counted for all, 0 counts at every call, and no player reads the tables or top_base.
        TC = {}
        try:
            C = {k: {'sub': 'user_01TC' + k, 'role': 'authenticated'} for k in 'ABCD'}; cid = lambda k: 'user_01TC' + k
            CG = {'sub': '9a1c2a3e-0000-4000-8000-0000000007c0', 'role': 'authenticated', 'is_anonymous': True}
            for k in C: sql("select public.tm_hello('{}')", C[k], 'authenticated')
            sql("select public.tm_hello('{}')", CG, 'authenticated')
            ch = {sql("select left(md5('dsb' || '%s'), 10)" % cid(k)): k for k in C}; ch[sql("select left(md5('dsb' || '%s'), 10)" % CG['sub'])] = 'G'
            cland = lambda who, kg: sql("""select public.land_put(5000, 2025, 'tcport', 'lukket', '[{"sp":"sei","kg":%d,"kgq":0,"kr":%d}]', 'TC')""" % (kg, kg * 5), who, 'authenticated')
            wk = lambda who, kind='kg': [(ch.get(r['hid']), r['rank'], r['kg']) for r in json.loads(sql("select public.top_list('%s', 29, 'all', 0, 100)" % kind, who, 'authenticated'))['rows'] if r['hid'] in ch]
            old = lambda: sql("update public.top_keys set at = at - interval '2 minutes' where key like 'kg|%'") if topc else None
            if topc: sql("update public.top_cfg set ttl_s = 60 where one")
            cland(C['A'], 100); TC['first'] = wk(C['B'])
            cland(C['C'], 300); TC['kept'] = wk(C['B'])                 # (C's landing came after the list was counted)
            TC['own'] = wk(C['C'])                                       # (C sees it at once, and the place it gives)
            cland(C['B'], 200); TC['own2'] = wk(C['B'])                  # (B's own on top of the kept rows)
            TC['kr'] = wk(C['B'], 'kr')                                  # (the same kept list, ranked by the kroner)
            TC['keys'] = sql("select count(*) from public.top_keys where key like 'kg|all|w29'") if topc else None
            cland(CG, 500); TC['guest'] = wk(CG)                         # (the guest sees itself on top of the kept rows)
            old(); TC['fresh'] = wk(C['B'])                              # (a minute on: all three, and never the guest)
            TC['mine'] = json.loads(sql("select public.top_list('kg', 29, 'all', 0, 100)", C['A'], 'authenticated'))['mine']
            # (the rows counted for one player alone against the rows counted for all, for every kind)
            if topc:
                sql("update public.players set fs = 100 + length(id) where id like 'user_01TC%'")
                one = lambda kind, k: sql("select coalesce(jsonb_agg(to_jsonb(b)), '[]') from public.top_base('%s', 'all', 29, null, null, '%s') b" % (kind, cid(k)))
                alle = lambda kind, k: sql("select coalesce(jsonb_agg(to_jsonb(b)), '[]') from public.top_base('%s', 'all', 29, null, null) b where b.player_id = '%s'" % (kind, cid(k)))
                TC['same'] = [kind + k for kind in ('kg', 'tot', 'fs') for k in 'ABC' if one(kind, k) != alle(kind, k) or one(kind, k) == '[]']
                TC['guestOut'] = [sql("select count(*) from public.top_base('%s', 'all', 29, null, null) b where b.player_id = '%s'" % (kind, CG['sub'])) for kind in ('kg', 'tot')]
                sql("update public.top_cfg set ttl_s = 0 where one")
            cland(C['D'], 50); TC['zero'] = wk(C['B'])                   # (0: counted at every call, D is there at once)
            # (twelve calls at once for a list never counted, and again when it is old: one counts, the others wait or read what stands,
            # every one gets the whole list and nothing fails. A guard: the body before the file passes it too)
            if topc: sql("update public.top_cfg set ttl_s = 60 where one")
            def many():
                pre = "set role authenticated; set request.jwt.claims = '%s'; " % json.dumps(C['B'])
                ps = [subprocess.Popen(['psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-qAt', '-c', pre + "select public.top_list('kg', 29, 'lukket', 0, 100) ->> 'n'"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(12)]
                return sorted(set((q.communicate()[0].strip(), q.returncode) for q in ps))
            TC['many'] = [many()]
            if topc: sql("update public.top_keys set at = at - interval '2 minutes' where key like 'kg|lukket|%'")
            TC['many'].append(many())
            if topc: sql("update public.top_cfg set ttl_s = 0 where one")
            TC['priv'] = [sql(q, C['A'], 'authenticated', expect_err=True)[0] for q in ("select count(*) from public.top_cache", "select count(*) from public.top_keys", "update public.top_cfg set ttl_s = 0 where one",
                                                                                    "select count(*) from public.top_base('kg', 'all', 29, null, null)")]
        except Exception as e:
            TC['err'] = str(e)[:300]
        finally:
            try:
                if topc: sql("update public.top_cfg set ttl_s = 0 where one")
            except Exception: pass
        print(ok(not TC.get('err') and TC.get('first') == [('A', 1, 100)] and TC.get('kept') == [('A', 1, 100)] and TC.get('own') == [('C', 1, 300), ('A', 2, 100)]
                 and TC.get('own2') == [('B', 1, 200), ('A', 2, 100)] and TC.get('kr') == [('B', 1, 200), ('A', 2, 100)] and TC.get('keys') == '1'
                 and TC.get('guest') == [('G', 1, 500), ('A', 2, 100)] and TC.get('fresh') == [('C', 1, 300), ('B', 2, 200), ('A', 3, 100)] and TC.get('mine') == {'rank': 3, 'kg': 100, 'kr': 500}),
              'the kept leaderboard: another\'s landing shows when the list is a minute old, one\'s own at once with its place, the guest sees itself and no one else sees the guest, kg and kr are one kept list', TC)
        TC['rerun'] = SH.get('topc')
        print(ok(not TC.get('err') and TC.get('rerun') == 0 and TC.get('same') == [] and TC.get('guestOut') == ['0', '0'] and TC.get('many') == [[('4', 0)], [('4', 0)]] and TC.get('zero') == [('C', 1, 300), ('B', 2, 200), ('A', 3, 100), ('D', 4, 50)] and TC.get('priv') == [True] * 4),
              'the kept leaderboard: the rows counted for one player are the rows counted for all (kg, in total, sea time), 0 seconds counts at every call, no player reads the tables or top_base, twelve calls at once all get the list, the file runs twice', {k: TC.get(k) for k in ('same', 'guestOut', 'zero', 'priv', 'many', 'rerun', 'err')})
        # the invite link (#132, 20261117180000_verv.sql): a code per registered player, handed in once by a new account, the takk-haill
        # to the one who invited when the friend has landed fish (also landings brought over from a guest), at most five a month
        VR = {}
        try:
            U = lambda n: {'sub': 'user_01V' + n, 'role': 'authenticated'}
            land = lambda who: sql("""select public.land_put(3000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":40,"kgq":40}]')""", who, 'authenticated')
            refs = lambda who: int(sql("select count(*) from public.grants where product_id = 'ref_haill' and player_id = 'user_01V%s'" % who))
            for n in ['REF', 'REF2', 'F1', 'F2', 'OLD', 'C3', 'C4', 'C5', 'C6', 'C7']: sql("select public.tm_hello('{}')", U(n), 'authenticated')
            M = json.loads(sql("select public.ref_mine()", U('REF'), 'authenticated')); code = M['code']
            VR['mine'] = [bool(re.match(r'^[0-9a-f]{8}$', code)), M['month'], M['max'], json.loads(sql("select public.ref_mine()", U('REF'), 'authenticated'))['code'] == code]
            VR['guest'] = bool(sql("select public.ref_mine()", {'sub': '9a1c2a3e-0000-4000-8000-0000000000dd', 'role': 'authenticated', 'is_anonymous': True}, 'authenticated', expect_err=True))
            VR['claim'] = [sql("select public.ref_claim('%s')" % code.upper(), U('F1'), 'authenticated'), refs('REF')]
            VR['again'] = [sql("select public.ref_claim('%s')" % code, U('F1'), 'authenticated'), sql("select public.ref_claim('%s')" % code, U('REF'), 'authenticated'), sql("select public.ref_claim('ffffffff')", U('F2'), 'authenticated')]
            sql("update public.players set created_at = now() - interval '20 days' where id = 'user_01VOLD'"); VR['old'] = sql("select public.ref_claim('%s')" % code, U('OLD'), 'authenticated')
            land(U('F1')); VR['landed'] = refs('REF'); land(U('F1')); VR['twice'] = refs('REF')
            land(U('F2')); VR['before'] = [sql("select public.ref_claim('%s')" % code, U('F2'), 'authenticated'), refs('REF')]
            for n in ['C3', 'C4', 'C5', 'C6']: sql("select public.ref_claim('%s')" % code, U(n), 'authenticated'); land(U(n))
            VR['cap'] = [refs('REF'), sql("select count(*) from public.referrals where referrer_id = 'user_01VREF' and over_at is not null")]
            M = json.loads(sql("select public.ref_mine()", U('REF'), 'authenticated')); VR['mine5'] = [M['month'], M['total'], M['waiting']]
            VR['pend'] = [g['product'] for g in json.loads(sql("select public.shop_pending()", U('REF'), 'authenticated')) if g['product'] == 'ref_haill']
            # a guest who landed, then registered: guest_merge moves the landings to the account, and the reward follows
            c2 = json.loads(sql("select public.ref_mine()", U('REF2'), 'authenticated'))['code']; sql("select public.ref_claim('%s')" % c2, U('C7'), 'authenticated'); VR['c7'] = refs('REF2')
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq) values ('9a1c2a3e-0000-4000-8000-0000000000ee', 3000, 2025, 'finnsnes', 'torsk', 'open', 30, 30)")
            sql("update public.landings set player_id = 'user_01VC7' where player_id = '9a1c2a3e-0000-4000-8000-0000000000ee'"); VR['merged'] = refs('REF2')
            VR['read'] = bool(sql("select count(*) from public.referrals", U('REF'), 'authenticated', expect_err=True)) and bool(sql("select public.ref_check('user_01VF1')", U('REF'), 'authenticated', expect_err=True))
            VR['buy'] = bool(sql("select public.shop_quote('ref_haill')", U('REF'), 'authenticated', expect_err=True))
        except Exception as e:
            VR['err'] = str(e)[:300]
        print(ok(not VR.get('err') and VR.get('mine') == [True, 0, 5, True] and VR.get('guest') and VR.get('claim') == ['ok', 0] and VR.get('again') == ['had', 'self', 'unknown'] and VR.get('old') == 'old'),
              'the invite link: a code of 8 for a registered player and the same each time, none for a guest; a new account hands it in once (upper case too), not its own, not an unknown, not an account older than 14 days; nothing before a landing', VR)
        print(ok(not VR.get('err') and VR.get('landed') == 1 and VR.get('twice') == 1 and VR.get('before') == ['ok', 2] and VR.get('cap') == [5, '1'] and VR.get('mine5') == [5, 5, 0] and VR.get('pend') == ['ref_haill'] * 5 and VR.get('c7') == 0 and VR.get('merged') == 1 and VR.get('read') and VR.get('buy')),
              'the invite link: the takk-haill when the friend lands (once), at once for a friend who had landed, five a month and the sixth marked over, a guest\'s landings brought over count, nothing to read or call or buy for a player', VR)
        # the opening's funnel from the saves (20261201230000_apning.sql, core/05-vessels.js openSum; Jonas 01.12.2026 «Tell fra lagringene»):
        # the accounts of the last days, those that never saved, the games with «op» step by step and per link; a game begun before is «old»;
        # the first trip done stands for its steps; a bad landing count or link does not break it; only the admin with aal2 reads it
        OP = {}
        try:
            sql("update public.players set created_at = now() - interval '60 days'")   # (the players made by the checks above are out of the window)
            sql("insert into public.players (id) values ('user_01OP1'), ('user_01OP2'), ('user_01OP3'), ('user_01OP4'), ('user_01OP5'), ('user_01OP6')")
            # (an account from before the first game with «op», inside the 14 days, that never saved: not a new one)
            sql("insert into public.players (id, created_at) values ('user_01OP7', now() - interval '3 days')")
            rows = [('user_01OP1', {'cash': 2000, 'op': {'tk': 0, 'pk': 0, 'mp': 0, 'ns': 0, 'n3': 0, 'st': [], 'f1': 0, 'ln': 0, 'dn': 0, 'fra': 'tt-a'}}),
                    ('user_01OP2', {'cash': 2000, 'op': {'tk': 1, 'pk': 1, 'mp': 1, 'ns': 1, 'n3': 0, 'st': ['n1', 'nout'], 'f1': 0, 'ln': 0, 'dn': 0, 'fra': 'tt-a'}}),
                    ('user_01OP3', {'cash': 9000, 'op': {'tk': 1, 'pk': 1, 'mp': 1, 'ns': 0, 'n3': 1, 'st': ['n1', 'nout', 'fish'], 'f1': 1, 'ln': 'x', 'dn': 0, 'fra': 'BAD LINK'}}),
                    ('user_01OP4', {'cash': 50000, 'op': {'tk': 1, 'pk': 1, 'mp': 1, 'ns': 0, 'n3': 0, 'st': [], 'f1': 0, 'ln': 4, 'dn': 1}}),
                    ('user_01OP5', {'cash': 7000})]
            for pid, sm in rows:
                sql("insert into public.saves (player_id, data, saved_at, summary) values ('%s', 'x', now(), '%s') on conflict (player_id) do update set summary = excluded.summary" % (pid, json.dumps(sm)))
            R = json.loads(sql("select public.admin_opening(14)", AD2, 'authenticated'))
            OP['r'] = {k: R.get(k) for k in ('accounts', 'nosave', 'old', 'saved', 'tk', 'pk', 'mp', 'naust', 'no3d', 'f1', 'ln1', 'ln3', 'dn')}
            OP['st'] = [R['st'].get(k) for k in ('n1', 'nout', 'fish', 'goal')]
            OP['fra'] = R.get('fra')
            OP['no'] = [sql("select public.admin_opening(14)", A, 'authenticated', expect_err=True)[0], sql("select public.admin_opening(14)", AD1, 'authenticated', expect_err=True)[0],
                        sql("select public.admin_opening(14)", {}, 'anon', expect_err=True)[0]]
        except Exception as e:
            OP['err'] = str(e)[:300]
        print(ok(not OP.get('err') and OP.get('r') == {'accounts': 5, 'nosave': 1, 'old': 1, 'saved': 4, 'tk': 3, 'pk': 3, 'mp': 3, 'naust': 3, 'no3d': 1, 'f1': 2, 'ln1': 1, 'ln3': 1, 'dn': 1}
                 and OP.get('st') == [3, 3, 2, 1] and OP.get('fra') == [{'fra': 'tt-a', 'n': 2, 'tk': 1, 'pk': 1, 'mp': 1, 'naust': 1, 'f1': 0, 'ln1': 0, 'dn': 0}] and all(OP.get('no') or [False])),
              'the opening\'s funnel from the saves: the accounts of the last days (from the first game with «op»: an account from before that never saved is not new) and those that never saved, the games with «op» step by step and per link, a game begun before left out as «old», the first trip done stands for its steps, a bad count or link breaks nothing, only the admin with aal2 reads it', OP)
        # steg 254 (20261210120000_apning2.sql; docs/planer/forste-uka.md): the letter's steps among the games whose edition has the marks
        # (lm), «Ta over» or the first trip done standing for all of them; the second landing; and the landings among the games begun 36
        # hours ago or more. Seen red before the migration: admin_opening had none of lm, lt, le, lr, ltk, ln2 or o36*
        O2 = {}
        try:
            sql("update public.players set created_at = now() - interval '60 days'")
            sql("insert into public.players (id, created_at) values ('user_01OQ1', now() - interval '3 days'), ('user_01OQ2', now() - interval '3 days'), ('user_01OQ3', now() - interval '3 days'), ('user_01OQ4', now() - interval '2 hours'), ('user_01OQ5', now() - interval '3 days')")
            sql("insert into public.players (id, created_at) values ('user_01OQ6', now() - interval '3 hours')")   # (registered 3 hours ago, begun as a guest 3 days ago: b)
            base = {'tk': 0, 'pk': 0, 'mp': 0, 'ns': 0, 'n3': 0, 'st': [], 'f1': 0, 'ln': 0, 'dn': 0}
            rows = [('user_01OQ1', dict(base, lm=1, lt=1, le=0, lr=0)),
                    ('user_01OQ2', dict(base, lm=1, lt=1, le=1, lr=1)),
                    ('user_01OQ3', dict(base, lm=1, lt=1, le=1, lr=1, tk=1, pk=1, ln=2)),
                    ('user_01OQ4', dict(base, lm=1, lt=1, le=1, lr=1, tk=1, pk=1, ln=1)),
                    ('user_01OQ5', dict(base, tk=1, ln=3, dn=1)),   # (a game from before the marks: not among lm)
                    ('user_01OQ6', dict(base, lm=1, lt=1, le=1, lr=1, tk=1, pk=1, ln=3, b=int(time.time()) - 3 * 86400))]
            for pid, op in rows:
                sql("insert into public.saves (player_id, data, saved_at, summary) values ('%s', 'x', now(), '%s') on conflict (player_id) do update set summary = excluded.summary" % (pid, json.dumps({'cash': 2000, 'op': op})))
            R = json.loads(sql("select public.admin_opening(14)", AD2, 'authenticated'))
            O2['r'] = {k: R.get(k) for k in ('saved', 'lm', 'lt', 'le', 'lr', 'ltk', 'tk', 'ln1', 'ln2', 'ln3', 'o36', 'o36_ln1', 'o36_ln2', 'o36_ln3')}
        except Exception as e:
            O2['err'] = str(e)[:300]
        print(ok(not O2.get('err') and O2.get('r') == {'saved': 6, 'lm': 5, 'lt': 5, 'le': 4, 'lr': 4, 'ltk': 3, 'tk': 4, 'ln1': 4, 'ln2': 3, 'ln3': 2, 'o36': 5, 'o36_ln1': 3, 'o36_ln2': 3, 'o36_ln3': 2}),
              'the opening\'s funnel, steg 254: the letter shown, the envelope tapped, «Ta over» up and pressed among the games with the marks (a game from before them is left out of those), the second landing, and the landings among the games begun 36 hours ago or more (from the letter\'s own second, b, so a guest who registered lately still counts)', O2)
        # who is a player, not a bot (20261224140000_spillere.sql, issue #1006; Magnus 24.12.2026 «Account or 'Ta over'»): a row per start
        # (a link preview, a crawler) is not one; a player signed in or pressed «Ta over» (op.tk, or op.dn), or landed in a game saved
        # before the letter had its marks; a save alone is not enough, and an old save with nothing in it is «unsure»; the admins' own
        # rows are out; «new» only the rows of the period; only the admin with aal2 reads it. Counted as the change from before the rows
        PB = {}
        try:
            cnt = lambda: json.loads(sql("select public.admin_players(30)", AD2, 'authenticated'))
            b0 = cnt()
            g = lambda n: '7b0c%04d-0000-4000-8000-%012d' % (n, n)
            ids = {k: g(i) for i, k in enumerate(['bot', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7'], 1)}
            for k, v in ids.items(): sql("insert into public.players (id%s) values ('%s'%s)" % ((', created_at', v, ", now() - interval '60 days'") if k == 'g7' else ('', v, '')))
            sql("insert into public.players (id) values ('user_01PB1'), ('user_01PB2')")
            sql("insert into public.players (id, game_admin) values ('user_01PB3', true)")
            saves = [(ids['g2'], {'cash': 2000, 'op': {'tk': 0, 'dn': 0}}), (ids['g3'], {'op': {'tk': 1}}), (ids['g4'], {'op': {'tk': 0, 'dn': 1}}),
                     (ids['g5'], {'cash': 9000}), (ids['g6'], {'cash': 2000}), ('user_01PB2', {'op': {'tk': 0}}), (ids['g7'], {'op': {'tk': 1}}), ('user_01PB3', {'op': {'tk': 1}})]
            for pid, sm in saves: sql("insert into public.saves (player_id, data, saved_at, summary) values ('%s', 'x', now(), '%s')" % (pid, json.dumps(sm)))
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq) values ('%s', 3000, 2025, 'finnsnes', 'torsk', 'open', 30, 30)" % ids['g5'])
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq) values ('%s', 3000, 2025, 'finnsnes', 'torsk', 'open', 30, 30)" % ids['g2'])   # (a game with op: tk decides, not the landing)
            b1 = cnt()
            PB['all'] = {k: b1['all'][k] - b0['all'][k] for k in b1['all']}; PB['new'] = {k: b1['new'][k] - b0['new'][k] for k in b1['new']}
            PB['no'] = [sql("select public.admin_players(30)", A, 'authenticated', expect_err=True)[0], sql("select public.admin_players(30)", AD1, 'authenticated', expect_err=True)[0],
                        sql("select public.admin_players(30)", {}, 'anon', expect_err=True)[0]]
        except Exception as e:
            PB['err'] = str(e)[:300]
        print(ok(not PB.get('err') and PB.get('all') == {'rows': 9, 'accounts': 2, 'saved': 7, 'started': 4, 'players': 6, 'guest_players': 4, 'unsure': 1}
                 and PB.get('new') == {'rows': 8, 'accounts': 2, 'saved': 6, 'started': 3, 'players': 5, 'guest_players': 3, 'unsure': 1} and all(PB.get('no') or [False])),
              'who is a player: an account, or «Ta over» (or the first trip) in the save, or a landing in a game from before the marks; a row with no save, a save without «Ta over», and the admins are not; «new» only the period; only the admin with aal2 reads it', PB)
        # who the revenue comes from (20261225120000_hvaler.sql, issue #1010 B): per paying player over the last 7 whole dates (today
        # out; the other blocks' purchases are paid today) and the 7 before; only 'paid' counts (a refunded and an open one do not),
        # a deleted player is one payer per purchase and shown as «slettet»; the mean against the median, the top 1, top 5 and top 10 %,
        # the kroner steps and the largest first; with whole days off the period ends today; only the admin with aal2 reads it
        HV = {}
        try:
            for k in ('W1', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8'): sql("insert into public.players (id) values ('user_01HV%s') on conflict do nothing" % k)
            buy = lambda sid, who, kr, ago, st='paid': sql("insert into public.purchases (id, player_id, product_id, amount_nok, status, paid_at) values ('%s', %s, 'haill', %d, '%s', %s)"
                                                           % (sid, "'user_01HV%s'" % who if who else 'null', kr, st, "now() - interval '%d days'" % ago if st in ('paid', 'refunded') else 'null'))
            for row in (('cs_hv1', 'W1', 1000, 2), ('cs_hv2', 'W1', 500, 3), ('cs_hv3', 'P1', 49, 1), ('cs_hv4', 'P2', 99, 4), ('cs_hv5', 'P3', 249, 5), ('cs_hv6', 'P4', 49, 6),
                        ('cs_hv7', 'P5', 199, 2, 'refunded'), ('cs_hv8', 'P5', 49, 2), ('cs_hv9', None, 79, 3), ('cs_hv10', 'P1', 499, 1, 'open'),
                        ('cs_hv11', 'W1', 300, 9), ('cs_hv12', 'P1', 49, 10), ('cs_hv13', 'P6', 600, 12), ('cs_hv14', 'P7', 999, 20), ('cs_hv15', 'P8', 5000, 0)): buy(*row)
            R = json.loads(sql("select public.admin_payer_spread(7, true)", AD2, 'authenticated'))
            HV['cur'] = R['cur']; HV['prev'] = R['prev']; HV['top'] = [(t['player'], t['kr'], t['buys']) for t in R['top']]
            HV['to'] = sql("select (public.admin_payer_spread(7, true) ->> 'to') = ((now() at time zone 'Europe/Oslo')::date - 1)::text and (public.admin_payer_spread(7, false) ->> 'to') = (now() at time zone 'Europe/Oslo')::date::text", AD2, 'authenticated')
            HV['today'] = sql("select (public.admin_payer_spread(7, false) -> 'top' -> 0 ->> 'kr')::int >= 5000", AD2, 'authenticated')
            HV['no'] = [sql("select public.admin_payer_spread(7, true)", A, 'authenticated', expect_err=True)[0], sql("select public.admin_payer_spread(7, true)", AD1, 'authenticated', expect_err=True)[0],
                        sql("select public.admin_payer_spread(7, true)", {}, 'anon', expect_err=True)[0]]
        except Exception as e:
            HV['err'] = str(e)[:300]
        steps = [{'t': 0, 'payers': 3, 'kr': 147}, {'t': 1, 'payers': 2, 'kr': 178}, {'t': 2, 'payers': 1, 'kr': 249}, {'t': 4, 'payers': 1, 'kr': 1500}]
        print(ok(not HV.get('err') and HV.get('cur') == {'payers': 7, 'revenue': 2074, 'mean': 296.29, 'median': 79, 'top1': 1500, 'top5': 1976, 'top10p': 1500, 'top10n': 1, 'steps': steps}
                 and HV.get('prev') == {'payers': 3, 'revenue': 949, 'mean': 316.33, 'median': 300, 'top1': 600, 'top5': 949, 'top10p': 600, 'top10n': 1, 'steps': [{'t': 0, 'payers': 1, 'kr': 49}, {'t': 2, 'payers': 1, 'kr': 300}, {'t': 3, 'payers': 1, 'kr': 600}]}
                 and (HV.get('top') or [None])[0] == ('user_01HVW1', 1500, 2) and ('slettet', 79, 1) in (HV.get('top') or []) and len(HV.get('top') or []) == 7
                 and HV.get('to') == 't' and HV.get('today') == 't' and all(HV.get('no') or [False])),
              'who the revenue comes from: per paying player, only paid (a refund and an open purchase do not count), the 7 whole dates and the 7 before, mean and median, top 1, top 5 and top 10 %, the kroner steps, the largest first and a deleted player as «slettet»; with whole days off today counts; only the admin with aal2', HV)
        # Fiskarlag 2 FL1 (20261207200000_lag2.sql, steg 198; docs/planer/fiskarlag-2.md): a player founds a lag with a name and a colour
        # and is its formann; a name with a real organisation in it, a barred word or the wrong form is refused, and a guest cannot; an open
        # lag is joined at once, one that asks waits for the formann or the board, a closed one takes an invitation; the board (three)
        # invites and takes a member out, a member does neither; a formann away 14 days hands over to the one of the board longest in the
        # lag, and when he leaves the lag goes on; the last one out ends it and frees the name; 30 who have been in the game the last 30
        # days, and one away longer does not count; the tables and the helpers are closed; the admin reads the numbers and gives a new
        # name; the old harbour club answers as before. SQL_LAG2=0 leaves the file out, to see the checks red without it.
        L2 = {}
        try:
            U = {k: {'sub': 'user_01L2' + k, 'role': 'authenticated'} for k in 'ABCDEFG'}
            UG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000d1', 'role': 'authenticated', 'is_anonymous': True}
            for k, nm in (('A', 'Lag_Anna'), ('B', 'Lag_Bjorn'), ('C', 'Lag_Cato'), ('D', 'Lag_Dina'), ('E', None), ('F', 'Lag_Frode'), ('G', 'Lag_Gro')):
                sql("select public.tm_hello('{}')", U[k], 'authenticated')
                if nm: sql("select public.name_claim('%s')" % nm, U[k], 'authenticated')
            sql("select public.tm_hello('{}')", UG, 'authenticated')
            h2 = lambda k: sql("select left(md5('dsb' || 'user_01L2%s'), 10)" % k)
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null')
            t2 = lambda q, u: sql(q, u, 'authenticated')
            mk = lambda n, u, col=0: j2("select public.lag2_create($t$%s$t$, %d)" % (n, col), u)
            L2['names'] = [mk(n, U['A']).get('why') for n in ('ab', 'Hav--bris', 'Vardø Fiskarlag', 'Norges Beste', 'Nord', 'Sjømat Vest', 'Fiskebåt Vest', 'Kystens forbund', 'Hore')]
            # a place on the coast would read as a real local fiskarlag: the municipalities, the counties, the regions and the harbours' places, also with «kommune» after
            L2['places'] = [mk(n, U['A']).get('why') for n in ('Vardø', 'FINNMARK', 'Sunnmøre', 'Norge', 'Sør-Norge', 'Nord Troms', 'Båtsfjord kommune', 'Lofoten og omegn', 'Henningsvær', 'Senja')]
            L2['guest'] = mk('Gjestelaget', UG).get('why')
            mA = mk('Nordavind', U['A'], 3); L2['make'] = mA.get('ok'); lid = mA.get('id') or 0
            L2['again'] = mk('Sunnavind', U['A']).get('why'); L2['taken'] = mk('NORDAVIND', U['B']).get('why')
            L2['join'] = t2("select public.lag2_join(%d)" % lid, U['B']) + '/' + t2("select public.lag2_join(%d)" % lid, U['B']) + '/' + t2("select public.lag2_join(%d)" % lid, UG)
            L2['ask'] = t2("select public.lag2_set(null, 'ask')", U['A']) + '/' + t2("select public.lag2_set(null, 'open')", U['B']) + '/' + t2("select public.lag2_join(%d)" % lid, U['C'])
            gA = j2("select public.lag2_get()", U['A']); L2['asks'] = [r['id'] for r in gA['asks']] == [h2('C')] and gA['rank'] == 2 and gA['lag']['name'] == 'Nordavind' and gA['lag']['col'] == 3 and gA['lag']['mode'] == 'ask'
            L2['asksB'] = j2("select public.lag2_get()", U['B'])['asks'] == []
            L2['answer'] = t2("select public.lag2_answer('%s', true)" % h2('C'), U['B']) + '/' + t2("select public.lag2_answer('%s', true)" % h2('C'), U['A'])
            L2['board'] = t2("select public.lag2_rank('%s', 1)" % h2('B'), U['B']) + '/' + t2("select public.lag2_rank('%s', 1)" % h2('B'), U['A'])
            L2['inv'] = t2("select public.lag2_invite('%s')" % h2('D'), U['C']) + '/' + t2("select public.lag2_invite('%s')" % h2('D'), U['B']) + '/' + t2("select public.lag2_invite('%s')" % h2('C'), U['B'])
            gD = j2("select public.lag2_get()", U['D']); L2['invD'] = gD['lag'] is None and [(r['name'], r['by'], r['n']) for r in gD['inv']] == [('Nordavind', 'Lag_Bjorn', 3)]
            L2['invJoin'] = t2("select public.lag2_join(%d)" % lid, U['D'])
            L2['closed'] = t2("select public.lag2_set(null, 'closed')", U['A']) + '/' + t2("select public.lag2_join(%d)" % lid, U['E']) + '/' + str(len(j2("select public.lag2_find()", U['F'])))
            t2("select public.lag2_set(7, 'open', 'en')", U['A'])
            fF = j2("select public.lag2_find('ordav')", U['F']); L2['find'] = [(r['name'], r['n'], r['act'], r['col'], r['lang'], r['mode']) for r in fF] == [('Nordavind', 4, 4, 7, 'en', 'open')] and j2("select public.lag2_find('finnes ikke')", U['F']) == []
            oF = j2("select public.lag2_of(array['%s', '%s'])" % (h2('B'), h2('F')), U['F']); L2['of'] = list(oF.keys()) == [h2('B')] and oF[h2('B')]['name'] == 'Nordavind'
            L2['kick'] = t2("select public.lag2_kick('%s')" % h2('A'), U['B']) + '/' + t2("select public.lag2_kick('%s')" % h2('B'), U['C']) + '/' + t2("select public.lag2_kick('%s')" % h2('D'), U['B'])
            # the board has three: D, E and G come in (the lag is A, B on the board, C, D, E, G), D and E go on the board, G is the fourth; a request can be
            # taken back, and an invitation too; an invitation to one who has asked lets her in
            for k in 'DEG': t2("select public.lag2_join(%d)" % lid, U[k])
            L2['board3'] = '/'.join(t2("select public.lag2_rank('%s', 1)" % h2(k), U['A']) for k in 'DEG') + '/' + sql("select count(*) from public.lag2_members where lag = %d and rank = 1" % lid)
            t2("select public.lag2_leave()", U['G']); t2("select public.lag2_set(null, 'ask')", U['A'])
            L2['undo'] = t2("select public.lag2_join(%d)" % lid, U['G']) + '/' + t2("select public.lag2_decline(%d)" % lid, U['G']) + '/' + str(len(j2("select public.lag2_get()", U['A'])['asks']))
            L2['invUndo'] = t2("select public.lag2_invite('%s')" % h2('G'), U['A']) + '/' + t2("select public.lag2_invite('%s', true)" % h2('G'), U['A']) + '/' + str(len(j2("select public.lag2_get()", U['G'])['inv']))
            L2['invAsked'] = t2("select public.lag2_join(%d)" % lid, U['G']) + '/' + t2("select public.lag2_invite('%s')" % h2('G'), U['A']) + '/' + str(j2("select public.lag2_get()", U['G'])['rank'])
            t2("select public.lag2_leave()", U['G']); t2("select public.lag2_set(null, 'open')", U['A'])
            # the name: the formann only, refused as when founding, and taken when another lag has it; a lag everyone has left gives its name back
            mk('Sunnavind', U['F']); L2['rename'] = t2("select public.lag2_set(null, null, null, 'Havørn')", U['B']) + '/' + t2("select public.lag2_set(null, null, null, 'Vardø')", U['A']) + '/' + t2("select public.lag2_set(null, null, null, 'SUNNAVIND')", U['A'])
            t2("select public.lag2_leave()", U['F']); L2['rename'] += '/' + t2("select public.lag2_set(null, null, null, 'Sunnavind')", U['A']) + '/' + t2("select public.lag2_set(null, null, null, 'Nordavind')", U['A'])
            # what the members see of each other: in the game now or the whole days since, never the hour
            sql("insert into public.presence (player_id, x, y, st, at) values ('user_01L2B', 500, 500, 'fishing', now()) on conflict (player_id) do update set st = 'fishing', at = now()")
            sql("update public.players set last_seen = now() - interval '50 hours' where id = 'user_01L2D'")
            mm = {m['user']: m for m in j2("select public.lag2_get()", U['A'])['members']}
            L2['seen'] = [mm['Lag_Bjorn']['on'], mm['Lag_Bjorn']['st'], mm['Lag_Dina']['on'], mm['Lag_Dina']['days'], 'age' in mm['Lag_Dina'], mm['Lag_Cato']['days']]
            sql("update public.players set last_seen = now() where id = 'user_01L2D'")
            # the formann hands the lag over to a member (C): C is the formann, A joins the members (the board is full: B, D, E), and there is one formann
            L2['give'] = t2("select public.lag2_rank('%s', 2)" % h2('C'), U['A']) + '/' + sql("select string_agg(right(player_id, 1) || rank, ',' order by player_id) from public.lag2_members where lag = %d" % lid)
            t2("select public.lag2_rank('%s', 2)" % h2('A'), U['C']); t2("select public.lag2_rank('%s', 0)" % h2('D'), U['A']); t2("select public.lag2_rank('%s', 0)" % h2('E'), U['A'])
            L2['two'] = sql("update public.lag2_members set rank = 2 where player_id = 'user_01L2B'", expect_err=True)[0]
            # the formann away 14 days: the board before a member who has been in the lag longer (E on the board takes over, not B or C who came before
            # her), and of two on the board the one longest in the lag (B before E). A joins the board
            t2("select public.lag2_rank('%s', 0)" % h2('B'), U['A']); t2("select public.lag2_rank('%s', 1)" % h2('E'), U['A'])
            sql("update public.players set last_seen = now() - interval '15 days' where id = 'user_01L2A'")
            gC = j2("select public.lag2_get()", U['C']); L2['heirBoard'] = [(m['user'] or 'E', m['rank']) for m in gC['members']][:2] == [('E', 2), ('Lag_Anna', 1)]
            sql("update public.players set last_seen = now() where id = 'user_01L2A'"); t2("select public.lag2_rank('%s', 2)" % h2('A'), U['E']); t2("select public.lag2_rank('%s', 1)" % h2('B'), U['A'])
            sql("update public.players set last_seen = now() - interval '15 days' where id = 'user_01L2A'")
            gC = j2("select public.lag2_get()", U['C']); L2['heir'] = [(m['user'] or 'E', m['rank']) for m in gC['members']][:3] == [('Lag_Bjorn', 2), ('Lag_Anna', 1), ('E', 1)]
            # a game left open for weeks counts as being in the game: the boat's reports (presence.at) are as good as a start
            t2("select public.lag2_rank('%s', 2)" % h2('A'), U['B'])
            sql("insert into public.presence (player_id, x, y, st, at) values ('user_01L2A', 500, 500, 'port', now()) on conflict (player_id) do update set at = now()")
            L2['open'] = j2("select public.lag2_get()", U['C'])['members'][0]['user'] == 'Lag_Anna'
            sql("delete from public.presence where player_id = 'user_01L2A'"); j2("select public.lag2_get()", U['C'])
            t2("select public.lag2_leave()", U['D']); t2("select public.lag2_leave()", U['E'])
            L2['leave'] = t2("select public.lag2_leave()", U['B']); gC = j2("select public.lag2_get()", U['C'])
            L2['heir2'] = [(m['user'], m['rank']) for m in gC['members']] == [('Lag_Cato', 2), ('Lag_Anna', 1)] and gC['rank'] == 2 and [m['me'] for m in gC['members']] == [True, False]
            # 30 in the game the last 30 days: the 31st is 'full', and one away longer gives the place
            sql("insert into public.players (id, guest, last_seen) select 'user_01L2x' || g, false, now() from generate_series(1, 28) g on conflict do nothing")
            sql("insert into public.lag2_members (player_id, lag) select 'user_01L2x' || g, %d from generate_series(1, 28) g" % lid)
            sql("update public.players set last_seen = now() where id = 'user_01L2A'")
            L2['full'] = t2("select public.lag2_join(%d)" % lid, U['G'])
            sql("update public.players set last_seen = now() - interval '31 days' where id = 'user_01L2x1'")
            L2['land'] = t2("select public.lag2_join(%d)" % lid, U['G']) + '/' + str(j2("select public.lag2_get()", U['G'])['lag']['n'])
            sql("delete from public.lag2_members where player_id like 'user_01L2x%'"); t2("select public.lag2_leave()", U['G'])
            # the last one out ends the lag and frees the name
            L2['end'] = t2("select public.lag2_leave()", U['C']) + '/' + t2("select public.lag2_leave()", U['A']) + '/' + sql("select count(*) from public.lag2 where id = %d" % lid) + '/' + str(mk('Nordavind', U['F']).get('ok'))
            L2['shut'] = [sql("select * from public.lag2", U['A'], 'authenticated', expect_err=True)[0], sql("select * from public.lag2_members", U['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_name_bad('x')", U['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_fix(1)", U['A'], 'authenticated', expect_err=True)[0]]
            aL = json.loads(sql("select public.admin_lag2()", AD2, 'authenticated')); fid = [g['id'] for g in aL['lags'] if g['name'] == 'Nordavind'][0]
            L2['admin'] = [sql("select public.admin_lag2()", U['A'], 'authenticated', expect_err=True)[0], aL['stat']['members'] >= 1 and aL['stat']['lags'] >= 1 and len(aL['stat']['d7_in']) == 2,
                           sql("select public.admin_lag2_name(%d, 'Havsula')" % fid, AD2, 'authenticated'), j2("select public.lag2_get()", U['F'])['lag']['name']]
            # the old harbour club is as it was, and the new lag knows of it
            L2['old'] = t2("select public.lag_join('l2havn')", U['E']) + '/' + str(j2("select public.lag2_get()", U['E']).get('old'))
            # how often: founding and leaving does not start the count again (three lags a day), nor does inviting and taking it back (twenty an hour)
            w = [mk('Tellelag %d' % i, U['G']).get('why') or t2("select public.lag2_leave()", U['G']) for i in range(1, 5)]; L2['waitMake'] = w
            ws = [t2("select public.lag2_invite('%s')" % h2('B'), U['F']) + t2("select public.lag2_invite('%s', true)" % h2('B'), U['F']) for i in range(21)]; L2['waitInv'] = [ws[19], ws[20]]
            # a banned account founds nothing and is not let in; an account deleted takes its membership and its count with it, the lag forgets who founded it and gets a new formann
            sql("insert into public.bans (player_id, status, reason) values ('user_01L2G', 'aktiv', '{}')")
            L2['ban'] = [mk('Utestengt', U['G']).get('why'), t2("select public.lag2_join(%d)" % fid, U['G']), t2("select public.lag2_invite('%s')" % h2('G'), U['F'])]
            sql("delete from public.bans where player_id = 'user_01L2G'")
            t2("select public.lag2_join(%d)" % fid, U['B']); sql("delete from public.players where id = 'user_01L2F'")
            gB = j2("select public.lag2_get()", U['B']); L2['gone'] = [gB['rank'], len(gB['members']), sql("select coalesce(made_by, 'null') || ':' || (select count(*) from public.lag2_log where player_id = 'user_01L2F') from public.lag2 where id = %d" % fid)]
        except Exception as e: L2['err'] = str(e)[:300]
        print(ok(L2.get('names') == ['bad', 'bad', 'org', 'org', 'org', 'org', 'org', 'org', 'word'] and L2.get('places') == ['place'] * 10 and L2.get('guest') == 'guest' and L2.get('make') is True and L2.get('again') == 'in' and L2.get('taken') == 'taken'),
              'fiskarlag 2: a lag is founded with a name and a colour; a name of the wrong form, with a real organisation in it or a barred word is refused, a guest cannot, one lag at a time, a name once', {k: L2.get(k) for k in ('names', 'places', 'guest', 'make', 'again', 'taken', 'err')})
        print(ok(L2.get('join') == 'ok/in/guest' and L2.get('ask') == 'ok/no/asked' and L2.get('asks') and L2.get('asksB') and L2.get('answer') == 'no/ok' and L2.get('board') == 'no/ok'
                 and L2.get('inv') == 'no/ok/in' and L2.get('invD') and L2.get('invJoin') == 'ok' and L2.get('closed') == 'ok/closed/0' and L2.get('find') and L2.get('of') and L2.get('kick') == 'no/no/ok'),
              'fiskarlag 2: open is joined at once, ask waits for the formann or the board, closed takes an invitation; the board invites and takes a member out, a member cannot; the list of lags and the lag of a boat', {k: L2.get(k) for k in ('join', 'ask', 'asks', 'asksB', 'answer', 'board', 'inv', 'invD', 'invJoin', 'closed', 'find', 'of', 'kick')})
        print(ok(L2.get('board3') == 'ok/ok/full/3' and L2.get('undo') == 'asked/ok/0' and L2.get('invUndo') == 'ok/ok/0' and L2.get('invAsked') == 'asked/joined/0'
                 and L2.get('rename') == 'no/place/taken/ok/ok' and L2.get('seen') == [True, 'fishing', False, 2, False, 0] and L2.get('give') == 'ok/A0,B1,C2,D1,E1' and L2.get('two') is True),
              'fiskarlag 2: three on the board; a request and an invitation can be taken back, and an invitation to one who has asked lets her in; the formann renames (a place and a taken name refused, a name of a lag everyone left is free); the members see who is in the game now and else whole days; the lag is handed over, and there is one formann', {k: L2.get(k) for k in ('board3', 'undo', 'invUndo', 'invAsked', 'rename', 'seen', 'give', 'two')})
        print(ok(L2.get('heirBoard') and L2.get('heir') and L2.get('open') and L2.get('leave') == 'ok' and L2.get('heir2') and L2.get('full') == 'full' and L2.get('land') == 'ok/30' and L2.get('end') == 'ok/ok/0/True'),
              'fiskarlag 2: a formann away 14 days hands over to the board before a member who has been in the lag longer, and to the one of the board longest in the lag; a boat that reports counts as in the game; when he leaves the lag goes on; 30 in the game the last 30 days and one away longer gives the place; the last one out ends the lag and frees the name', {k: L2.get(k) for k in ('heirBoard', 'heir', 'open', 'leave', 'heir2', 'full', 'land', 'end')})
        print(ok(L2.get('waitMake') == ['ok', 'ok', 'ok', 'wait'] and L2.get('waitInv') == ['okok', 'waitok'] and L2.get('ban') == ['banned', 'banned', 'no'] and L2.get('gone') == [2, 1, 'null:0']),
              'fiskarlag 2: three lags a day and twenty invitations an hour, also when they are left and taken back; a banned account founds nothing and is not let in or invited; a deleted account leaves the lag with a new formann and no trace of who founded it', {k: L2.get(k) for k in ('waitMake', 'waitInv', 'ban', 'gone')})
        print(ok(L2.get('shut') == [True] * 4 and L2.get('admin') == [True, True, 'ok', 'Havsula'] and L2.get('old') == 'ok/l2havn'),
              'fiskarlag 2: the tables and the helpers are closed, only the admin reads the numbers and gives a new name, and the old harbour club answers as before', {k: L2.get(k) for k in ('shut', 'admin', 'old')})
        # The two fiskarlag lookups made lighter (20261226120000_lag2_hid.sql, issue #1086), counted rather than timed: on 20 000 made-up
        # members in 1 000 lag, lag2_of finds the boats through the index on their public hash, and lag2_find works out when a member was
        # last seen in the query itself, with no call of lag2_seen (before: two a member). One transaction, rolled back, so nothing stays.
        # SQL_LAGHID=0 leaves the file out, to see it red.
        LH = {}
        try:
            uF = json.dumps({'sub': 'user_01L2F', 'role': 'authenticated'})
            hs = "array(select left(md5('dsb' || 'lhperf' || g), 10) from generate_series(1, 20000, 400) g)"
            r = sql("begin; insert into players (id, last_seen) select 'lhperf' || g, now() - (g %% 40) * interval '1 day' from generate_series(1, 20000) g;"
                    " insert into presence (player_id, at, x, y) select 'lhperf' || g, now(), 0, 0 from generate_series(1, 20000, 2) g on conflict do nothing;"
                    " insert into lag2 (id, name) select 900000 + g, 'Lhperf ' || g from generate_series(1, 1000) g;"
                    " insert into lag2_members (player_id, lag) select 'lhperf' || g, 900001 + (g %% 1000) from generate_series(1, 20000) g;"
                    " analyze players; analyze presence; analyze lag2_members;"
                    " set local track_functions = 'all'; set local role authenticated; set local request.jwt.claims = '%s';"
                    " select public.lag2_of(%s) is not null; select public.lag2_find() is not null;"
                    " select json_build_object('hid', coalesce(pg_stat_get_xact_numscans(to_regclass('public.lag2_members_hid')), 0),"
                    " 'seen', coalesce(pg_stat_get_xact_function_calls('public.lag2_seen(text)'::regprocedure), 0)); rollback;" % (uF, hs))
            LH = json.loads(r) if r.startswith('{') else {'out': r}
            LH['left'] = sql("select count(*) from players where id like 'lhperf%'")
        except Exception as e: LH['err'] = str(e)[:300]
        print(ok(LH.get('hid', 0) >= 1 and LH.get('seen') == 0 and LH.get('left') == '0'),
              'fiskarlag 2: on 20 000 members lag2_of finds the boats through the index on their hash, and lag2_find calls lag2_seen for no member (#1086)', LH)
        # Fiskarlag 2 FL3 (20261207230000_lag2_avtale.sql, steg 200): the week is Monday 06:00 to Sunday 20:00 Norwegian time, summer and
        # winter; the sizes, the per cent and a member's share by species; what the members landed of the species at the plant inside the
        # week and after they joined fills an agreement (not another species, another plant, after Sunday 20:00, before she joined, or a
        # marked account), in the kilos the leaderboards count; three members who each landed their share fill it, two alone or a third
        # with next to nothing do not; the bonus is for the agreed kilos, in the order the landings came; 60 % gives half; once seen
        # filled it stays filled; when the week is over each member's bonus is written down, fetched with the same answer until the game
        # says it is booked, and hers also after she has left the lag or the lag has ended, with no time limit; a large one filled is a
        # story in Kystposten, once; the formann or the board signs three a week, a member wishes; a lag with none a day into the week
        # gets the middle one where it landed most (not a lag just founded); the plant's board is the lags by kilos, for anyone; the
        # check of the kroner counts the bonus as explained; only the admin reads the sums. SQL_AVT=0 leaves the file out, to see the
        # checks red without it. (The times that matter are given to the functions, so the checks stand whatever day the test runs.)
        # (FL6, 20261208060000_lag2_rep.sql: with the standing the fourth size is 60 tonnes, and it is refused under level 3 ('lvl'). The lag
        # filled three agreements at l3havn last week, but two a week count, so it is still on level 1 there and signs on the plain terms;
        # the standing's own checks are further down. SQL_REP=0 leaves the file out, and then these are as before it)
        REPON = not any(os.environ.get(e) == '0' for e in ('SQL_REP', 'SQL_LIGA', 'SQL_UKE', 'SQL_AVT', 'SQL_LAG2'))
        HELPON = REPON and os.environ.get('SQL_HELP') != '0'
        FADON = HELPON and os.environ.get('SQL_FAD') != '0'
        AV = {}
        try:
            V = {k: {'sub': 'user_01AV' + k, 'role': 'authenticated'} for k in 'ABCDEFGH'}
            for k, nm in (('A', 'Avt_Anna'), ('B', 'Avt_Bjorn'), ('C', 'Avt_Cato'), ('D', 'Avt_Dina'), ('E', 'Avt_Even'), ('F', 'Avt_Frode'), ('G', 'Avt_Gro'), ('H', 'Avt_Hans')):
                sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, V[k], 'authenticated')
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            AV['week'] = [sql("select public.lag2_w(timestamptz '2026-01-05 06:00 Europe/Oslo') || '/' || public.lag2_w(timestamptz '2026-01-05 05:59 Europe/Oslo') || '/' || public.lag2_w(timestamptz '2026-01-11 23:00 Europe/Oslo')"),
                          sql("select (public.lag2_w_from(0) at time zone 'UTC')::text || '/' || (public.lag2_w_to(0) at time zone 'UTC')::text || '/' || (public.lag2_w_from(26) at time zone 'UTC')::text || '/' || (public.lag2_w_to(26) at time zone 'UTC')::text")]
            AV['size'] = sql("select concat_ws('/', public.lag2_avt_kg('torsk', 1), public.lag2_avt_kg('sei', 2), public.lag2_avt_kg('kveite', 3), coalesce(public.lag2_avt_kg('sild', 2)::text, 'null'), coalesce(public.lag2_avt_kg('torsk', 4)::text, 'null'), public.lag2_avt_pct(1), public.lag2_avt_pct(3), public.lag2_avt_min(3000), public.lag2_avt_min(30000))")
            l1 = j2("select public.lag2_create('Avtalelaget')", V['A'])['id']
            for k in 'BCDG': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Autolaget')", V['F'])['id']; t2("select public.lag2_join(%d)" % l2, V['H'])
            w = int(sql("select public.lag2_w()")); lw = w - 1
            sql("update public.lag2_members set at = now() - interval '30 days' where lag in (%d, %d); update public.lag2 set at = now() - interval '30 days' where id in (%d, %d)" % (l1, l2, l1, l2))
            sql("update public.lag2_members set at = public.lag2_w_from(%d) + interval '3 days' where player_id = 'user_01AVD'" % lw)   # D joined in the middle of last week
            mka = lambda sp, size, wk=lw, port='l3havn', xy='300, 400': int(sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, x, y, by) values (%d, %d, '%s', '%s', %d, public.lag2_avt_kg('%s', %d), public.lag2_avt_pct(%d), %s, 'user_01AVA') returning id" % (l1, wk, port, sp, size, sp, size, size, xy)))
            land = lambda k, sp, kg, kr, off, port='l3havn', wk=lw: sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('user_01AV%s', public.lag2_w_from(%d) + interval '%s', 0, 2026, '%s', '%s', %s, %s)" % (k, wk, off, port, sp, kg, kr))
            aSei = mka('sei', 2); aHyse = mka('hyse', 1); aLyr = mka('lyr', 1); aUer = mka('uer', 1); aBros = mka('brosme', 3); aBrei = mka('breiflabb', 1); aMak = mka('makrell', 1); aOld = mka('lange', 1, wk=w - 6)
            # saithe, 20 tonnes at 7 %: A 9, B 7 and C 5 tonnes fill it, in that order: the last tonne of C's five is over the agreement and gives
            # her no bonus, nor does D's tonne after it (D's 4 tonnes before she joined do not count at all); nor cod, saithe at another plant, or
            # saithe after Sunday 20:00
            land('A', 'sei', 9000, 180000, '1 day'); land('B', 'sei', 7000, 140000, '2 days'); land('C', 'sei', 5000, 100000, '2 days 1 hour')
            land('D', 'sei', 4000, 80000, '2 days'); land('D', 'sei', 1000, 20000, '4 days')
            land('A', 'torsk', 5000, 250000, '1 day'); land('A', 'sei', 6000, 120000, '1 day', port='l3annet'); land('A', 'sei', 3000, 60000, '6 days 15 hours')
            # haddock, 4.5 tonnes: two members fill it alone. Pollack, 6 tonnes: three land two thirds. Redfish, 6 tonnes: the third who would fill it
            # is a marked account. Monkfish, 3 tonnes: the kilos are there, but the third landed 100 kg, under her share (150 kg)
            land('A', 'hyse', 4000, 100000, '1 day'); land('B', 'hyse', 1000, 25000, '1 day')
            land('A', 'lyr', 2000, 40000, '1 day'); land('B', 'lyr', 1000, 20000, '1 day'); land('C', 'lyr', 1000, 20000, '1 day')
            land('A', 'uer', 3000, 45000, '1 day'); land('B', 'uer', 2000, 30000, '1 day'); land('G', 'uer', 2000, 30000, '1 day')
            land('A', 'breiflabb', 2000, 80000, '1 day'); land('B', 'breiflabb', 1000, 40000, '1 day'); land('C', 'breiflabb', 100, 4000, '1 day')
            sql("insert into public.cheat_flags (player_id, kind, over, data) values ('user_01AVG', 'land', 1, '{}')"); cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            # tusk, 75 tonnes (large): three fill it: Kystposten. Mackerel, 6 tonnes: seen filled in the week, and then a member left with her
            # kilos: it stays filled
            land('A', 'brosme', 30000, 300000, '1 day'); land('B', 'brosme', 30000, 300000, '2 days'); land('C', 'brosme', 20000, 200000, '3 days')
            land('A', 'makrell', 1000, 20000, '1 day'); land('B', 'makrell', 1000, 20000, '1 day'); sql("update public.lag2_avtale set hit_at = now() where id = %d" % aMak)
            gA = j2("select public.lag2_avtale_get()", V['A']); pv = {x['sp']: x for x in gA['prev']}
            AV['prev'] = {sp: [pv[sp]['got'], pv[sp]['n'], float(pv[sp]['f'])] for sp in ('sei', 'hyse', 'lyr', 'uer', 'brosme', 'breiflabb', 'makrell') if sp in pv}
            due = lambda k: sorted((x['sp'], x['kr']) for x in j2("select public.lag2_avtale_get()", V[k])['due'] if not x.get('step'))   # (not the prize of the lag's week, FL4: its own checks below)
            AV['due'] = [due('A'), due('B'), due('C'), due('D'), due('E')]
            sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false')); sql("delete from public.cheat_flags where player_id = 'user_01AVG'")
            pid_ = lambda k, sp: int(sql("select coalesce((select y.id from public.lag2_pay y where y.player_id = 'user_01AV%s' and y.sp = '%s'), 0)" % (k, sp)))
            pA = pid_('A', 'sei'); cl = lambda k, i: j2("select public.lag2_avtale_claim(%d)" % i, V[k])
            # the same answer until the game says it is booked: an answer lost on the way loses nothing. Then it is fetched, and off the list
            AV['claim'] = [cl('A', pA), cl('A', pA), t2("select public.lag2_avtale_done(%d)" % pA, V['A']), cl('A', pA).get('why'), t2("select public.lag2_avtale_done(%d)" % pA, V['A']),
                           cl('E', pA).get('why'), t2("select public.lag2_avtale_done(%d)" % pA, V['E']), cl('A', 0).get('why'), ('sei', 12600) in due('A')]
            # no time limit: a bonus written down two months ago is still hers. One who leaves after the week is over keeps hers; when the
            # last one leaves and the lag ends, the bonus stands
            sql("update public.lag2_pay set at = now() - interval '60 days' where id = %d" % pid_('A', 'lyr')); AV['old'] = cl('A', pid_('A', 'lyr'))
            AV['none'] = [sql("select count(*) from public.lag2_pay y where y.avtale = %d" % aOld), j2("select public.lag2_avtale_get()", V['E']).get('lag')]
            j2("select public.lag2_avtale_get()", V['B']); AV['news'] = sql("select count(*) || ':' || max(d ->> 'lag') || ':' || max(d ->> 'sp') || ':' || max(d ->> 'n') || ':' || max(x)::int from public.news where kind = 'avt'")
            # this week: who signs, three at the most, a member wishes
            opn = sql("select (now() < public.lag2_w_to(public.lag2_w()))::text") == 'true'
            sg = lambda u, port, sp, size: t2("select public.lag2_avtale_sign('%s', '%s', %d, 300, 400)" % (port, sp, size), u)
            # (from Tuesday 06:00 the lag has got the middle agreement by itself, where it landed most last week, when a member looked above:
            # taken away, so the three it signs here are the same whatever day the test runs; found red on a Tuesday, 08.12.2026)
            sql("delete from public.lag2_avtale where lag = %d and w = %d and auto" % (l1, w))
            AV['sign'] = [sg(V['C'], 'l3havn', 'torsk', 2), sg(V['A'], 'l3havn', 'sild', 2), sg(V['A'], 'l3havn', 'torsk', 4), sg(V['A'], 'l3 havn', 'torsk', 2),
                          sg(V['A'], 'l3havn', 'torsk', 2), sg(V['A'], 'l3havn', 'torsk', 1), sg(V['A'], 'l3havn', 'sei', 1), sg(V['A'], 'l3vest', 'hyse', 3), sg(V['A'], 'l3nord', 'lyr', 1)]
            AV['signWant'] = ['no', 'bad', 'lvl' if REPON else 'bad', 'bad'] + (['ok', 'have', 'ok', 'ok', 'full'] if opn else ['late'] * 5)
            AV['wish'] = [t2("select public.lag2_avtale_wish('l3nord', 'sei', 1)", V['C']), t2("select public.lag2_avtale_wish('l3nord', 'kveite', 2)", V['C']), t2("select public.lag2_avtale_wish('l3nord', 'sild', 2)", V['C']), t2("select public.lag2_avtale_wish('l3nord', 'sei', 1)", V['E'])]
            gC = j2("select public.lag2_avtale_get()", V['C']); AV['wishes'] = [(x['port'], x['sp'], x['size'], x['n'], x['mine']) for x in gC['wishes']]
            AV['wishA'] = [(x['n'], x['mine']) for x in j2("select public.lag2_avtale_get()", V['A'])['wishes']]; t2("select public.lag2_avtale_wish(null)", V['C']); AV['wishGone'] = j2("select public.lag2_avtale_get()", V['C'])['wishes']
            AV['cur'] = [gC['left'], gC['open'], sorted((x['port'], x['sp'], x['size'], x['kg'], float(x['pct']), x['min']) for x in gC['cur']), gC['rank'], gC['w'] == w, abs(gC['to'] - gC['from'] - 568800) <= 3600]
            AV['curWant'] = [0, True, [('l3havn', 'sei', 1, 6000, 4.0, 300), ('l3havn', 'torsk', 2, 10000, 7.0, 500), ('l3vest', 'hyse', 3, 45000, 10.0, 500)], 0, True, True] if opn else [3, False, [], 0, True, True]
            # the other lag has no agreement: a day into the week it gets the middle one where its members landed most last week (cod at l3auto, not
            # the herring), once; not two hours into the week, not after Sunday 20:00, and not a lag founded an hour before. After Sunday 20:00
            # nothing can be signed either
            land('F', 'torsk', 3000, 150000, '1 day', port='l3auto'); land('H', 'torsk', 2000, 100000, '2 days', port='l3auto'); land('F', 'sei', 4000, 80000, '1 day', port='l3annet'); land('H', 'sild', 9000, 90000, '1 day', port='l3auto')
            au = lambda off: (sql("select public.lag2_avtale_auto(%d, public.lag2_w_from(%d) + interval '%s')" % (l2, w, off)), sql("select count(*) from public.lag2_avtale where lag = %d and w = %d" % (l2, w)))[1]
            sql("delete from public.lag2_avtale where lag = %d and w = %d" % (l2, w)); AV['autoNo'] = [au('2 hours'), au('6 days 15 hours')]
            sql("update public.lag2 set at = public.lag2_w_from(%d) + interval '47 hours' where id = %d" % (w, l2)); AV['autoNo'].append(au('2 days')); sql("update public.lag2 set at = now() - interval '30 days' where id = %d" % l2)
            AV['autoYes'] = [au('2 days'), au('3 days')]
            gF = j2("select public.lag2_avtale_get()", V['F']); AV['auto'] = [(x['port'], x['sp'], x['size'], x['kg'], x['auto']) for x in gF['cur']]
            AV['signLate'] = [sql("select public.lag2_avtale_sign_as('user_01AVF', 'l3sent', 'torsk', 1, null, null, public.lag2_w_to(%d) + interval '1 hour')" % w), sql("select public.lag2_avtale_sign_as('user_01AVF', 'l3sent', 'torsk', 1, null, null, public.lag2_w_to(%d) - interval '1 hour')" % w),
                              sql("select public.lag2_avtale_sign_as('user_01AVH', 'l3sent', 'sei', 1, null, null, public.lag2_w_to(%d) - interval '1 hour')" % w)]
            # the plant's board this week: the lags by the kilos the leaderboards count (kgc: 500 of H's 50 tonnes), for a player in no lag too
            sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr, kgc) values ('user_01AVA', now(), 0, 2026, 'l3top', 'sei', 5000, 100000, null), ('user_01AVB', now(), 0, 2026, 'l3top', 'torsk', 1000, 50000, null), ('user_01AVF', now(), 0, 2026, 'l3top', 'sei', 2000, 40000, null), ('user_01AVH', now(), 0, 2026, 'l3top', 'sei', 50000, 40000, 500), ('user_01AVE', now(), 0, 2026, 'l3top', 'sei', 9000, 180000, null)")
            AV['top'] = [[(x['name'], x['kg'], x['n'], x['mine']) for x in j2("select public.lag2_mottak_top('l3top')", V[k])] for k in 'AE']
            AV['topEmpty'] = j2("select public.lag2_mottak_top('ingenher')", V['E'])
            # the check of the kroner: C has 21 000 kr of bonus to fetch, D has none (and neither has landed since last week); the same rise of
            # 421 000 kr leaves 21 000 kr less unexplained for C
            if sql("select count(*) from information_schema.columns where table_schema = 'public' and table_name = 'lag2_pay' and column_name = 'step'") == '1':
                sql("delete from public.lag2_pay where step > 0 and player_id like 'user_01AV%'")   # (a prize of the lag's week would be explained too: this check is the agreements')
            for k in 'CD':
                for cash in (20000, 441000): sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devV', 'V', false)" % json.dumps({'cash': cash, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), V[k], 'authenticated')
            # (the mark's own numbers: «lag» is the bonus counted, and the rise less what is left unexplained and what the bucket took is what
            # was explained. Not the sums in cheat_cash against each other: D's first save took 5 000 kr of her bucket, C's was explained)
            fl = lambda k: [int(float(x)) for x in sql("select coalesce((select (f.data ->> 'lag') || ',' || ((f.data ->> 'rise')::numeric - (f.data ->> 'unexplained')::numeric - (f.data ->> 'bucket')::numeric) from public.cheat_flags f where f.player_id = 'user_01AV%s' and f.kind = 'cash' order by f.id desc limit 1), '-1,-1')" % k).split(',')]
            AV['cash'] = [due('C'), fl('C'), fl('D')]
            sql("delete from public.cheat_flags where player_id like 'user_01AV%'; delete from public.cheat_cash where player_id like 'user_01AV%'")
            # one who leaves after the week is over keeps her bonus (her lag's answer is then only what she has to fetch); the tables are closed;
            # the admin reads the weeks; the last one out ends the lag, and the bonus stands
            t2("select public.lag2_leave()", V['B']); gB = j2("select public.lag2_avtale_get()", V['B']); AV['left'] = [gB.get('lag'), sorted((x['sp'], x['kr']) for x in gB['due'] if not x.get('step')), cl('B', pid_('B', 'sei'))]
            AV['shut'] = [sql("select * from public.lag2_avtale", V['A'], 'authenticated', expect_err=True)[0], sql("select * from public.lag2_pay", V['A'], 'authenticated', expect_err=True)[0],
                          sql("select * from public.lag2_avtale_sum(%d)" % aSei, V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_avtale_tick(%d)" % aSei, V['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.admin_lag2_avtale()", V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_avtale_close(%d)" % l1, V['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_avtale_sign_as('user_01AVA', 'l3x', 'torsk', 1, null, null, now())", V['C'], 'authenticated', expect_err=True)[0], sql("select public.lag2_avtale_auto(%d)" % l1, V['C'], 'authenticated', expect_err=True)[0]]
            ad = {x['w']: x for x in json.loads(sql("select public.admin_lag2_avtale(8)", AD2, 'authenticated'))}
            AV['admin'] = [ad[lw]['signed'], ad[lw]['size'], ad[lw]['filled'], ad[lw]['half'], ad[lw]['paid'], ad[lw]['fetched'], ad[lw]['landed'] > 0, len(ad)]
            for k in 'ACDG': t2("select public.lag2_leave()", V[k])
            AV['ended'] = [sql("select count(*) from public.lag2 where id = %d" % l1), sql("select count(*) from public.lag2_avtale where lag = %d" % l1), due('A'), cl('A', pid_('A', 'brosme'))]
        except Exception as e: AV['err'] = str(e)[:400]
        print(ok(AV.get('week') == ['0/-1/0', '2026-01-05 05:00:00/2026-01-11 19:00:00/2026-07-06 04:00:00/2026-07-12 18:00:00'] and AV.get('size') == '3000/20000/15000/null/%s/4.0/10.0/150/500' % ('60000' if REPON else 'null')),
              'fiskarlag 2 avtaler: the week is Monday 06:00 to Sunday 20:00 Norwegian time, winter and summer; the kilos by species and size, the per cent and a member\'s share', {k: AV.get(k) for k in ('week', 'size', 'err')})
        print(ok(AV.get('prev') == {'sei': [22000, 4, 1.0], 'hyse': [5000, 2, 0.0], 'lyr': [4000, 3, 0.5], 'uer': [5000, 2, 0.0], 'brosme': [80000, 3, 1.0], 'breiflabb': [3100, 2, 0.0], 'makrell': [6000, 3, 1.0]}),
              'fiskarlag 2 avtaler: what fills an agreement is the species at the plant inside the week, after she joined, without the marked account; three who each landed their share fill it, two alone or a third with 100 kg do not; two thirds is half; once seen filled it stays filled', AV.get('prev'))
        print(ok(AV.get('due') == [[('brosme', 30000), ('lyr', 800), ('makrell', 800), ('sei', 12600)], [('brosme', 30000), ('lyr', 400), ('makrell', 800), ('sei', 9800)], [('brosme', 15000), ('lyr', 400), ('sei', 5600)], [], []]),
              'fiskarlag 2 avtaler: when the week is over each member\'s bonus is written down: the per cent of the value of her kilos that counted, in the order the landings came until the agreement was full (C\'s last tonne of saithe and D\'s after it give none)', AV.get('due'))
        print(ok(AV.get('claim') == [{'ok': True, 'kr': 12600}, {'ok': True, 'kr': 12600}, 'ok', 'paid', 'ok', 'no', 'no', 'no', False] and AV.get('old') == {'ok': True, 'kr': 800} and AV.get('none') == ['0', False]
                 and AV.get('left') == [False, [('brosme', 30000), ('lyr', 400), ('makrell', 800), ('sei', 9800)], {'ok': True, 'kr': 9800}] and AV.get('ended') == ['0', '0', [('brosme', 30000), ('lyr', 800), ('makrell', 800)], {'ok': True, 'kr': 30000}]),
              'fiskarlag 2 avtaler: the bonus is fetched with the same answer until the game says it is booked, then it is off the list; nobody fetches another\'s; it does not run out, and it is hers after she has left the lag and after the lag has ended', {k: AV.get(k) for k in ('claim', 'old', 'none', 'left', 'ended')})
        print(ok(AV.get('news') == '1:Avtalelaget:brosme:3:300'), 'fiskarlag 2 avtaler: a large agreement filled is one story in Kystposten, with the lag\'s name at the plant\'s place', AV.get('news'))
        print(ok(AV.get('sign') == AV.get('signWant') and AV.get('wish') == ['ok', 'ok', 'bad', 'no'] and AV.get('wishes') == [('l3nord', 'kveite', 2, 1, True)] and AV.get('wishA') == [(1, False)] and AV.get('wishGone') == [] and AV.get('cur') == AV.get('curWant')),
              'fiskarlag 2 avtaler: the formann signs, a member cannot; a species or a size without an agreement is refused (the fourth size under level 3 at the plant); three a week and one of each; a member has one wish the board sees', {k: AV.get(k) for k in ('sign', 'signWant', 'wish', 'wishes', 'wishA', 'cur', 'curWant')})
        print(ok(AV.get('autoNo') == ['0', '0', '0'] and AV.get('autoYes') == ['1', '1'] and AV.get('auto') == [('l3auto', 'torsk', 2, 10000, True)] and AV.get('signLate') == ['late', 'ok', 'no']),
              'fiskarlag 2 avtaler: a lag with no agreement a day into the week gets the middle one where its members landed most last week, once; not in the first day, not after Sunday 20:00 (when nothing can be signed either), and not a lag just founded', {k: AV.get(k) for k in ('autoNo', 'autoYes', 'auto', 'signLate')})
        print(ok(AV.get('top') == [[('Avtalelaget', 6000, 2, True), ('Autolaget', 2500, 2, False)], [('Avtalelaget', 6000, 2, False), ('Autolaget', 2500, 2, False)]] and AV.get('topEmpty') == []),
              'fiskarlag 2 avtaler: the plant\'s board is the lags by the kilos the leaderboards count this week, also for a player in no lag (whose own landing is not on it)', {k: AV.get(k) for k in ('top', 'topEmpty')})
        print(ok((lambda c: bool(c) and c[0] == [('brosme', 15000), ('lyr', 400), ('sei', 5600)] and c[1][0] == 21000 and 21000 <= c[1][1] < 21100 and c[2][0] == 0 and 0 <= c[2][1] < 100)(AV.get('cash'))),
              'fiskarlag 2 avtaler: the check of the kroner counts a bonus to fetch as explained: of the same rise of 421 000 kr, 21 000 kr is explained for the member who has it, and nothing for the one who has none (but the few kroner the seconds between the two saves allow)', AV.get('cash'))
        print(ok(AV.get('shut') == [True] * 8 and AV.get('admin') == [7, [5, 1, 1], 3, 1, 106200, 12600, True, 8]),
              'fiskarlag 2 avtaler: the tables and the helpers are closed, and only the admin reads the weeks: signed by size, filled, half, the bonus written down and fetched, and what was landed', {k: AV.get(k) for k in ('shut', 'admin')})
        # Fiskarlag 2 FL4 (steg 201, 20261207235000_lag2_uke.sql; docs/planer/fiskarlag-2.md): the lag's week. Each member gives points
        # for her kilos in the week against her own boat's hold (five holds are 100, and no more), from when she joined, a marked account
        # none; the lag's steps are 300, 800 and 1 500; when the week is over the result is fixed and each member with 20 points or more
        # gets the step's prize by her boat and her points, once, fetched in two steps like the bonus of an agreement, also by one who
        # leaves after the week is over; the best lag of a part of the coast is a story in Kystposten; the leaderboard is the lags by
        # points, for anyone signed in; only the admin reads the weeks. SQL_UKE=0 leaves the file out, to see the checks red without it.
        UK = {}
        try:
            V = {k: {'sub': 'user_01UK' + k, 'role': 'authenticated'} for k in 'ABCDEFGH'}
            for k, nm in (('A', 'Uke_Anna'), ('B', 'Uke_Bjorn'), ('C', 'Uke_Cato'), ('D', 'Uke_Dina'), ('E', 'Uke_Even'), ('F', 'Uke_Frode'), ('G', 'Uke_Gro'), ('H', 'Uke_Hans')):
                sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, V[k], 'authenticated')
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            UK['rule'] = sql("select concat_ws('/', public.lag2_uke_pts(2500, 500), public.lag2_uke_pts(1249, 500), public.lag2_uke_pts(99999, 500), public.lag2_uke_pts(6500, 6500), public.lag2_uke_pts(100, 0), public.lag2_uke_step(299), public.lag2_uke_step(300), public.lag2_uke_step(800), public.lag2_uke_step(1500), public.lag2_uke_kr(500, 1, 100), public.lag2_uke_kr(500, 3, 100), public.lag2_uke_kr(500, 3, 19), public.lag2_uke_kr(6500, 2, 50))")
            l1 = j2("select public.lag2_create('Ukelaget')", V['A'])['id']
            for k in 'BCDG': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Vestlaget')", V['E'])['id']; t2("select public.lag2_join(%d)" % l2, V['F'])
            w = int(sql("select public.lag2_w()")); lw = w - 1; UK['lw'] = lw
            sql("update public.lag2_members set at = now() - interval '30 days' where lag in (%d, %d); update public.lag2 set at = now() - interval '30 days', reg_at = now(), reg = case when id = %d then 'nord' else 'vest' end where id in (%d, %d)" % (l1, l2, l1, l1, l2))
            sql("update public.lag2_members set at = public.lag2_w_from(%d) + interval '3 days' where player_id = 'user_01UKD'" % lw)   # D joined in the middle of last week
            # B has a sjark (a hold of 6.5 tonnes); the others have no boat the server knows, and are measured against 500 kg
            sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devU', 'U', false)" % json.dumps({'cash': 20000, 'type': 'sjark', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['sjark'], 'licv': 0}), V['B'], 'authenticated')
            UK['hold'] = sql("select public.lag2_uke_hold('user_01UKA') || '/' || public.lag2_uke_hold('user_01UKB')")
            land = lambda k, kg, off, wk=lw, kgc='null': sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr, kgc) values ('user_01UK%s', public.lag2_w_from(%d) + interval '%s', 0, 2026, 'u1', 'sei', %s, %s, %s)" % (k, wk, off, kg, kg * 20, kgc))
            # last week. A: five holds of 500 kg and fifty tonnes more (100 points, no more). B: five holds of her sjark (100). C: 2 tonnes
            # and a landing of 60 tonnes of which the leaderboards count 250 kg (90). D: 2.5 tonnes before she joined (nothing) and 300 kg
            # after (12, under the 20 a prize takes). G: 2.5 tonnes, a marked account (not in it). In the other lag E has 6.5 tonnes in a
            # small boat (100) and F 100 kg (4). H is in no lag
            land('A', 2500, '1 day'); land('A', 50000, '2 days'); land('B', 32500, '1 day'); land('C', 2000, '1 day'); land('C', 60000, '2 days', kgc=250)
            land('D', 2500, '1 day'); land('D', 300, '4 days'); land('G', 2500, '1 day'); land('E', 6500, '1 day'); land('F', 100, '1 day'); land('H', 2500, '1 day')
            sql("insert into public.cheat_flags (player_id, kind, over, data) values ('user_01UKG', 'land', 1, '{}')"); cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            UK['sum'] = sql("select string_agg(right(s.player_id, 1) || ':' || round(s.kg) || ':' || s.hold || ':' || s.pts || case when s.ut then ':ut' else '' end, ',' order by s.player_id) from public.lag2_uke_sum(%d, %d) s" % (l1, lw))
            # the plant of the lag's agreement is where Kystposten puts the story
            sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, x, y, by) values (%d, %d, 'u1', 'sei', 1, 6000, 4, 300, 400, 'user_01UKA')" % (l1, lw))
            # the week is over and nobody has looked (whatever the checks above did to it): C leaves, and the week is closed first
            reset = "delete from public.lag2_uke_w where w = %d; delete from public.lag2_uke where w = %d; delete from public.lag2_pay where step > 0 and player_id like 'user_01UK%%'; delete from public.news where kind = 'lagu'" % (lw, lw)
            sql(reset); UK['leave'] = t2("select public.lag2_leave()", V['C'])
            sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false')); sql("delete from public.cheat_flags where player_id = 'user_01UKG'")
            UK['uke'] = sql("select string_agg(g.name || ':' || u.pts || ':' || u.n || ':' || u.act || ':' || u.step || ':' || (u.done_at is not null), ',' order by g.name) from public.lag2_uke u join public.lag2 g on g.id = u.lag where u.w = %d and u.lag in (%d, %d)" % (lw, l1, l2))
            pay = lambda: sql("select coalesce(string_agg(right(y.player_id, 1) || ':' || y.kr || ':' || y.step || ':' || y.name || ':' || y.w, ',' order by y.player_id), '') from public.lag2_pay y where y.step > 0 and y.player_id like 'user_01UK%'")
            UK['pay'] = pay(); sql("select public.lag2_uke_close()"); UK['payAgain'] = pay() == UK['pay']
            UK['news'] = sql("select count(*) || ':' || coalesce(max(d ->> 'lag'), '') || ':' || coalesce(max(d ->> 'reg'), '') || ':' || coalesce(max(d ->> 'pts'), '') || ':' || coalesce(max(d ->> 'n'), '') || ':' || coalesce(max(x)::text, '') from public.news where kind = 'lagu'")
            gC = j2("select public.lag2_avtale_get()", V['C']); UK['left'] = [gC.get('lag'), [(x['step'], x['kr'], x['name'], x['sp']) for x in gC['due'] if x.get('liga') is None]]
            # the prize is fetched in two steps, as the bonus of an agreement: the same answer until the game says it is booked
            gA = j2("select public.lag2_avtale_get()", V['A']); dA = [x for x in gA['due'] if x.get('step')]; cl = lambda k, i: j2("select public.lag2_avtale_claim(%d)" % i, V[k])
            UK['claim'] = [[(x['step'], x['kr']) for x in dA], cl('A', dA[0]['id']), cl('A', dA[0]['id']), t2("select public.lag2_avtale_done(%d)" % dA[0]['id'], V['A']), cl('A', dA[0]['id']).get('why'), cl('B', dA[0]['id']).get('why'),
                           [x for x in j2("select public.lag2_avtale_get()", V['A'])['due'] if x.get('step')], [x.get('step') for x in j2("select public.lag2_avtale_get()", V['D'])['due']]]
            # the check of the kroner counts a prize to fetch as explained, as it does the bonus of an agreement: B has 13 000 kr to fetch (and
            # 2 800 kr of bonus from the agreement above: 4 % of the 3.5 tonnes of hers that filled it after A's 2.5), H
            # is in no lag; both save a rise of 921 000 kr, enough for a mark whatever the boat (the mark's own numbers: «lag» is what was counted)
            sql("delete from public.lag2_pay where liga is not null", expect_err=True)   # (FL5: when last week is the last of a season, the calls above closed the season too; the league's prizes have their own checks, LG below)
            sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devU', 'U', false)" % json.dumps({'cash': 941000, 'type': 'sjark', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['sjark'], 'licv': 0}), V['B'], 'authenticated')
            for cash in (20000, 941000): sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devU', 'U', false)" % json.dumps({'cash': cash, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), V['H'], 'authenticated')
            UK['cash'] = [int(float(sql("select coalesce((select f.data ->> 'lag' from public.cheat_flags f where f.player_id = 'user_01UK%s' and f.kind = 'cash' order by f.id desc limit 1), '-1')" % k))) for k in 'BH']
            sql("delete from public.cheat_flags where player_id like 'user_01UK%'; delete from public.cheat_cash where player_id like 'user_01UK%'")
            # this week: A lands half of five holds, B one hold of her sjark, E five holds, and G five holds from a marked account: she
            # counts in no sum and shows 0 points to the others, as one who has not landed, but sees her own
            land('A', 1250, '1 minute', wk=w); land('E', 2500, '1 minute', wk=w); land('B', 6500, '1 minute', wk=w); land('G', 2500, '1 minute', wk=w)
            sql("insert into public.cheat_flags (player_id, kind, over, data) values ('user_01UKG', 'land', 1, '{}')"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            sql("select public.lag2_uke_all(%d, true)" % w)   # (every lag is counted each fifth minute at the most, and the calls above counted them before these landings: counted now)
            gA = j2("select public.lag2_avtale_get()", V['A']); U = gA['uke']; gG = j2("select public.lag2_avtale_get()", V['G'])['uke']; hG = sql("select left(md5('dsb' || 'user_01UKG'), 10)")
            UK['get'] = [U['pts'], U['step'], U['done'], U['steps'], U['min'], U['loads'], U['prev'], U['me']['pts'], U['me']['kg'], U['me']['hold'], U['me']['kr'], sorted(x['pts'] for x in U['members']), len(U['members'][0]['id']), U['place'] >= 1, U['of'] >= 2]
            UK['mark'] = [[x['pts'] for x in U['members'] if x['id'] == hG], gG['pts'], gG['me']['pts'], [x['pts'] for x in gG['members'] if x['id'] == hG]]
            # the leaderboard: for a player in no lag, this week, one part of the coast, and last week (other lags of this test run may be on it)
            mine = lambda rows: [(x['name'], x['pts'], x['m'], x['step'], x['mine'], x['reg']) for x in rows if x['name'] in ('Ukelaget', 'Vestlaget')]
            tH = j2("select public.lag2_top(0, '')", V['H']); tN = j2("select public.lag2_top(0, 'nord')", V['A']); tL = j2("select public.lag2_top(-1, '')", V['A']); tX = j2("select public.lag2_top(0, 'utland')", V['H'])
            pl = [x['place'] for x in tH['rows']]
            UK['top'] = [mine(tH['rows']), mine(tN['rows']), mine(tL['rows']), tX['reg'], tH['w'] == w and tL['w'] == lw, pl == sorted(pl) and pl[0] == 1, all(x['reg'] == 'nord' for x in tN['rows'])]
            # two lags with the same points share a place, on the list as on the lag's own card
            sql("update public.lag2_uke set pts = 70 where w = %d and lag = %d" % (w, l2)); tT = {x['name']: x['place'] for x in j2("select public.lag2_top(0, '')", V['H'])['rows']}; UK['tie'] = tT.get('Ukelaget') == tT.get('Vestlaget') and j2("select public.lag2_avtale_get()", V['A'])['uke']['place'] == tT.get('Ukelaget')
            # B buys a larger boat in the middle of the week: the points she has given stand (her hold is fixed for the week the first time she is counted)
            sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devU', 'U', false)" % json.dumps({'cash': 941000, 'type': 'kyst15', 'fleet': 2, 'bank': 0, 'debt': 0, 'types': ['sjark', 'kyst15'], 'licv': 0}), V['B'], 'authenticated')
            sql("delete from public.cheat_flags where player_id = 'user_01UKB'")   # (the save above is a rise the check of the kroner marks: not what this check is about)
            sql("select public.lag2_uke_all(%d, true)" % w); UK['fix'] = sql("select public.lag2_uke_hold('user_01UKB') || '/' || (select hold from public.lag2_uke_m where player_id = 'user_01UKB' and w = %d) || '/' || (select pts from public.lag2_uke where lag = %d and w = %d)" % (w, l1, w))
            sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false')); sql("delete from public.cheat_flags where player_id like 'user_01UK%'; delete from public.cheat_cash where player_id like 'user_01UK%'")
            UK['anon'] = sql("select public.lag2_top(0, '')", {}, 'anon', expect_err=True)[0] or sql("select coalesce(public.lag2_top(0, '')::text, 'null')", {'role': 'anon'}, 'anon') == 'null'
            oB = j2("select public.lag2_of(array[left(md5('dsb' || 'user_01UKB'), 10), left(md5('dsb' || 'user_01UKH'), 10)])", V['H']); UK['of'] = [len(oB), [(o['name'], o['place'] >= 1) for o in oB.values()]]
            # closed, and the admin's weeks
            UK['shut'] = [sql("select * from public.lag2_uke", V['A'], 'authenticated', expect_err=True)[0], sql("select * from public.lag2_uke_w", V['A'], 'authenticated', expect_err=True)[0],
                          sql("select * from public.lag2_uke_sum(%d, %d)" % (l1, lw), V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_uke_close()", V['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_uke_count(%d, %d)" % (l1, w), V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_uke_all(%d, true)" % w, V['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_uke_hold('user_01UKB')", V['A'], 'authenticated', expect_err=True)[0], sql("select public.admin_lag2_uke()", V['A'], 'authenticated', expect_err=True)[0],
                          sql("select * from public.lag2_uke_m", V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_uke_close(false)", V['A'], 'authenticated', expect_err=True)[0]]
            sql("delete from public.lag2_pay where liga is not null", expect_err=True)
            ad = {x['w']: x for x in json.loads(sql("select public.admin_lag2_uke(8)", AD2, 'authenticated'))}; own = sql("select coalesce(sum(kr), 0) || '/' || coalesce(sum(kr) filter (where got_at is not null), 0) from public.lag2_pay where step > 0 and w = %d and player_id like 'user_01UK%%'" % lw)
            UK['admin'] = [ad[lw]['done'], ad[lw]['lags'] >= 2, ad[lw]['steps'][0] >= 1, ad[lw]['act'] >= 6, ad[lw]['n20'] >= 4, own, ad[lw]['paid'] >= 18300, ad[lw]['fetched'] >= 2800, len(ad)]
            av = {x['w']: x for x in json.loads(sql("select public.admin_lag2_avtale(8)", AD2, 'authenticated'))}; UK['adminAvt'] = av[lw]['paid'] == int(sql("select coalesce(sum(kr), 0) from public.lag2_pay where step = 0 and w = %d" % lw))
            # the file runs again with nothing lost or doubled
            sql("delete from public.news where kind = 'ligs'; delete from public.lag2_pay where liga is not null", expect_err=True)   # (FL5: this older file puts back the list of news kinds from before the league)
            n0 = sql("select (select count(*) from public.lag2_uke) || '/' || (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.lag2_uke_w)")
            UK['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261207235000_lag2_uke.sql')).returncode,
                           n0 == sql("select (select count(*) from public.lag2_uke) || '/' || (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.lag2_uke_w)")]
        except Exception as e: UK['err'] = str(e)[:400]
        print(ok(UK.get('rule') == '100/49/100/20/4/0/1/2/3/2800/11100/0/13000' and UK.get('hold') == '500/6500'), 'fiskarlag 2 uka: five holds are 100 points and no more, one hold 20, rounded down; the steps at 300, 800 and 1 500; the prize by the boat and the points, nothing under 20; a member is measured against the largest hold of her boats, 500 kg at the least', UK.get('rule'), UK.get('hold'), UK.get('err'))
        print(ok(UK.get('sum') == 'A:52500:500:100,B:32500:6500:100,C:2250:500:90,D:300:500:12,G:2500:500:100:ut'), 'fiskarlag 2 uka: a member\'s points are her kilos in the week (as the leaderboards count them) from when she joined, against her own hold; a marked account is marked as out of the sums', UK.get('sum'))
        print(ok(UK.get('leave') == 'ok' and UK.get('uke') == 'Ukelaget:302:3:4:1:true,Vestlaget:104:1:2:0:true' and UK.get('pay') == 'A:2800:1:Ukelaget:%d,B:13000:1:Ukelaget:%d,C:2500:1:Ukelaget:%d' % ((UK.get('lw'),) * 3) and UK.get('payAgain') is True),
              'fiskarlag 2 uka: when the week is over the result is fixed and each member with 20 points or more of a lag that reached a step has her prize written down, by her boat and her points, once; a lag under the first step gets none; one who leaves after the week is over has hers written first', UK.get('uke'), UK.get('pay'), UK.get('payAgain'))
        print(ok(UK.get('left') == [False, [(1, 2500, 'Ukelaget', '')]] and UK.get('claim') == [[(1, 2800)], {'ok': True, 'kr': 2800}, {'ok': True, 'kr': 2800}, 'ok', 'paid', 'no', [], []] and UK.get('cash') == [15800, 0]),   # (B's prize of 13 000 kr, and 2 800 kr from the lag's agreement, which her saithe helped fill)
              'fiskarlag 2 uka: the prize is fetched with the same answer until the game says it is booked, then it is off the list; nobody fetches another\'s; one under 20 points has none; one who has left the lag still has hers; the check of the kroner counts a prize to fetch as explained', UK.get('left'), UK.get('claim'), UK.get('cash'))
        print(ok(UK.get('news') == '1:Ukelaget:nord:302:4:300'), 'fiskarlag 2 uka: the best lag of a part of the coast that reached a step is one story in Kystposten, at the plant of its agreement; a lag under the first step is none', UK.get('news'))
        print(ok(UK.get('get') == [70, 0, False, [300, 800, 1500], 20, 5, dict({'pts': 302, 'step': 1}, **({'gp': 0} if HELPON else {})), 50, 1250, 500, [1400, 2800, 5600], [0, 0, 20, 50], 10, True, True] and UK.get('mark') == [[0], 70, 100, [100]]),
              'fiskarlag 2 uka: the answer to the app has the lag\'s points and step, the three steps, last week\'s result, the member\'s own kilos, hold, points and prize at each step, and each member\'s points under her public id; a marked account counts in no sum and shows 0 points to the others, and sees her own', UK.get('get'), UK.get('mark'))
        print(ok(UK.get('top') == [[('Vestlaget', 100, 1, 0, False, 'vest'), ('Ukelaget', 70, 2, 0, False, 'nord')], [('Ukelaget', 70, 2, 0, True, 'nord')], [('Ukelaget', 302, 4, 1, True, 'nord'), ('Vestlaget', 104, 2, 0, False, 'vest')], '', True, True, True] and UK.get('anon') is True
                 and UK.get('of') == [1, [('Ukelaget', True)]] and UK.get('tie') is True and UK.get('fix') == '28000/6500/70'),
              'fiskarlag 2 uka: the leaderboard is the lags by points, this week, one part of the coast or last week, for a player in no lag too (not for one not signed in); lags with the same points share a place, on the list and on the card; the AIS card\'s answer has the lag\'s place; a larger boat bought in the week does not lower the points given', UK.get('top'), UK.get('anon'), UK.get('of'), UK.get('tie'), UK.get('fix'))
        print(ok(UK.get('shut') == [True] * 10 and UK.get('admin') == [True, True, True, True, True, '18300/2800', True, True, 8] and UK.get('adminAvt') is True and UK.get('rerun') == [0, True]),
              'fiskarlag 2 uka: the tables and the helpers are closed; only the admin reads the weeks (the lags on each step, the members who landed and who had 20 points, the prizes written down and fetched), and the agreements\' sums are the agreements\' own; the file runs twice with nothing lost or doubled', UK.get('shut'), UK.get('admin'), UK.get('adminAvt'), UK.get('rerun'))
        # Fiskarlag 2 FL5 (steg 203, 20261208030000_lag2_liga.sql; docs/planer/fiskarlag-2-liga.md): the league. A lag's league points of
        # a week are its ten best members' points and 100, 200 or 300 for each agreement filled, so a lag of twelve and one of thirty
        # whose ten best are alike get the same; a lag enters the lowest division, a new one when that has twenty; the season (four
        # weeks) is closed once with nobody signed in, the three best of a division up and the three last down, a hole filled from
        # below; the members of the three best lags get the prize once, fetched in two steps, known to the check of the kroner.
        # SQL_LIGA=0 leaves the file out, to see the checks red without it. (The season used lies three seasons back, so nothing else
        # in this test has landed in it. The week's file was run again above and put its own bodies back: this file after it again.)
        LG = {}
        try:
            if os.environ.get('SQL_LIGA') != '0': LG['again'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208030000_lag2_liga.sql')).returncode
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            LG['rule'] = sql("select concat_ws('/', public.lag2_liga_pts(1000, 0, 0, 0), public.lag2_liga_pts(1200, 1, 1, 1), public.lag2_liga_pts(0, 0, 0, 3), public.lag2_liga_s(48), public.lag2_liga_s(47), public.lag2_liga_s(-1), public.lag2_liga_kr(500, 1, 400), public.lag2_liga_kr(500, 2, 400), public.lag2_liga_kr(500, 3, 400), public.lag2_liga_kr(500, 1, 200), public.lag2_liga_kr(500, 1, 19), public.lag2_liga_kr(500, 4, 400), public.lag2_liga_kr(500, 1, 4000), public.lag2_liga_prizes(1), public.lag2_liga_prizes(2), public.lag2_liga_prizes(3), public.lag2_liga_prizes(8), public.lag2_liga_prizes(9), public.lag2_liga_prizes(20))")
            sn = int(sql("select public.lag2_liga_s(public.lag2_w())")); S0 = sn - 3; w0 = 4 * S0
            sql("delete from public.lag2_liga where true; delete from public.lag2_liga_s where true")
            mk = lambda nm: int(sql("insert into public.lag2 (name, reg, reg_at, at) values ('%s', 'nord', now(), now() - interval '200 days') returning id" % nm))
            # twenty lags in division 1 with 10 … 200 league points in the season's first week, and four that enter after them: a new division
            F = [mk('Fyll %02d' % i) for i in range(1, 21)]
            for i, l in enumerate(F): sql("insert into public.lag2_liga (lag, s, div) values (%d, %d, 1); insert into public.lag2_uke (lag, w, pts, lp) values (%d, %d, 0, %d)" % (l, S0, l, w0, (i + 1) * 10))
            Gs = [mk('Gro %d' % i) for i in range(1, 5)]
            for l in Gs: sql("select public.lag2_liga_enter(%d, %d)" % (l, S0))
            sql("insert into public.lag2_uke (lag, w, pts, lp) values (%d, %d, 0, 50)" % (Gs[3], w0))
            # a lag of twelve and a lag of thirty: in both the ten best land two and a half holds (50 points each); the others 500 kg (20
            # points) in the small lag and 1 000 kg (40) in the large one. All the members' points are 540 and 1 300: a rule with the ceiling of
            # 1 000 alone, without «the ten best», would give 540 and 1 000 (the independent control 07.12.2026)
            T12 = mk('Tolvlaget'); T30 = mk('Trettilaget'); ids = {T12: ['user_01LGa%02d' % i for i in range(12)], T30: ['user_01LGb%02d' % i for i in range(30)]}
            for l, us in ids.items():
                for u in us: sql("select public.tm_hello('{}')", {'sub': u, 'role': 'authenticated'}, 'authenticated')
                sql("insert into public.lag2_members (player_id, lag, rank, at) select unnest(array[%s]), %d, 0, now() - interval '200 days'; update public.lag2_members set rank = 2 where player_id = '%s'" % (','.join("'%s'" % u for u in us), l, us[0]))
                sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) select u, public.lag2_w_from(%d) + interval '1 day' + n * interval '1 minute', 0, 2026, 'u1', 'sei', case when n <= 10 then 1250 else %d end, 50000 from unnest(array[%s]) with ordinality as t(u, n)" % (w0, 500 if l == T12 else 1000, ','.join("'%s'" % u for u in us)))
            # the large lag has an agreement that its landings fill, and nobody has looked at it; the small one has a middle one seen filled in the second week
            sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, x, y) values (%d, %d, 'u1', 'sei', 1, 6000, 4, 300, 400)" % (T30, w0))
            sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, x, y, hit_at) values (%d, %d, 'u1', 'hyse', 2, 15000, 7, 300, 400, now())" % (T12, w0 + 1))
            sql("select public.lag2_uke_count(null, %d)" % w0)
            LG['ten'] = sql("select string_agg(g.name || ':' || u.pts || ':' || u.lp, ',' order by g.name) from public.lag2_uke u join public.lag2 g on g.id = u.lag where u.w = %d and u.lag in (%d, %d)" % (w0, T12, T30))
            LG['enter'] = sql("select string_agg(g.name || ':' || q.div, ',' order by g.name) from public.lag2_liga q join public.lag2 g on g.id = q.lag where q.s = %d and q.div > 1" % S0)
            # the first week is closed, and then a member of the small lag with 20 points leaves it: her points of that week are kept, and the
            # season's prize finds her
            sql("select public.lag2_uke_close_w(%d, true)" % w0); sql("delete from public.lag2_members where player_id = '%s'" % ids[T12][11])
            LG['kept'] = sql("select count(*) || '/' || coalesce(sum(pts), 0) from public.lag2_uke_p where w = %d and lag in (%d, %d)" % (w0, T12, T30))
            # the best lag of division 1 is gone before the season is closed: a hole
            sql("delete from public.lag2 where id = %d" % F[19])
            tab = lambda: sql("select string_agg(g.name || ':' || q.div || ':' || q.pts || ':' || q.place || ':' || q.mv, ',' order by q.div, q.place) from public.lag2_liga q join public.lag2 g on g.id = q.lag where q.s = %d" % S0) + ' | ' + \
                          sql("select string_agg(g.name || ':' || q.div, ',' order by q.div, g.name) from public.lag2_liga q join public.lag2 g on g.id = q.lag where q.s = %d" % (S0 + 1))
            pay = lambda: sql("select count(*) || '/' || coalesce(sum(kr), 0) || '/' || count(distinct player_id) || '/' || coalesce(string_agg(distinct name || ':' || div || ':' || plass || ':' || kr, ',' order by name || ':' || div || ':' || plass || ':' || kr), '') from public.lag2_pay where liga = %d" % S0)
            # closed as the job does it, with nobody signed in; and again
            sql("select public.lag2_liga_close(false)"); LG['tab'] = tab(); LG['pay'] = pay(); LG['done'] = sql("select count(*) from public.lag2_liga_s where s = %d and done_at is not null" % S0)
            sql("select public.lag2_liga_close(false); select public.lag2_liga_close(true); select public.lag2_liga_close_s(%d, true)" % S0); LG['twice'] = [tab() == LG['tab'], pay() == LG['pay']]
            LG['avt'] = sql("select (select count(*) from public.lag2_avtale where lag = %d and w = %d and hit_at is not null and done_at is not null) || '/' || (select count(*) from public.lag2_pay y where y.liga is null and y.step = 0 and y.w = %d and y.player_id like 'user_01LGb%%')" % (T30, w0, w0))   # (the first five landings fill the 6 tonnes: five bonuses)
            LG['left'] = sql("select coalesce(sum(kr), 0) from public.lag2_pay where liga = %d and player_id = '%s'" % (S0, ids[T12][11]))
            LG['news'] = sql("select count(*) || ':' || coalesce(string_agg((d ->> 'lag') || ':' || (d ->> 'div') || ':' || (d ->> 'pts'), ','), '') from public.news where kind = 'ligs' and (d ->> 's')::int = %d" % S0)
            # the prize is fetched in two steps; the check of the kroner knows one that is not fetched (B has the league's 2 800 kr and the
            # prize of the lag's first week, step 1 with 50 points, 1 400 kr; H is in no lag)
            A = {'sub': ids[T12][0], 'role': 'authenticated'}; B = {'sub': ids[T12][1], 'role': 'authenticated'}; H = {'sub': 'user_01LGh', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H, 'authenticated')
            gA = j2("select public.lag2_avtale_get()", A); dA = [x for x in gA['due'] if x.get('liga') is not None]; cl = lambda u, i: j2("select public.lag2_avtale_claim(%d)" % i, u)
            LG['claim'] = [[(x['liga'] == S0, x['div'], x['place'], x['kr'], x['step'], x['name']) for x in dA], cl(A, dA[0]['id']), cl(A, dA[0]['id']), t2("select public.lag2_avtale_done(%d)" % dA[0]['id'], A), cl(A, dA[0]['id']).get('why'), cl(B, dA[0]['id']).get('why'),
                           [x for x in j2("select public.lag2_avtale_get()", A)['due'] if x.get('liga') is not None]]
            for u in (B, H):
                for cash in (20000, 941000): sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devL', 'L', false)" % json.dumps({'cash': cash, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), u, 'authenticated')
            LG['cash'] = [int(float(sql("select coalesce((select f.data ->> 'lag' from public.cheat_flags f where f.player_id = '%s' and f.kind = 'cash' order by f.id desc limit 1), '-1')" % u['sub']))) for u in (B, H)]
            sql("delete from public.cheat_flags where player_id like 'user_01LG%'; delete from public.cheat_cash where player_id like 'user_01LG%'")
            # the app's answers: the league (the season that runs now: the lag went up and has been carried on), the AIS card and the plant's board
            sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', now(), 0, 2026, 'u9lg', 'sei', 700, 9000)" % ids[T12][0])
            sql("select public.lag2_uke_all(public.lag2_w(), true)")
            g = j2("select public.lag2_liga_get()", A); gH = j2("select public.lag2_liga_get(1)", H); mine = [x for x in g['rows'] if x['mine']]
            LG['get'] = [g['s'] == sn, g['div'], g['my']['div'], 1 <= g['wn'] <= 4, g['size'], g['up'], g['down'], g['hours'], g['min'], g['full'], len(mine), mine[0]['name'] if mine else '', len(mine[0]['wk']) if mine else 0, g['prev']['div'] if g.get('prev') else None,
                         sorted(g['me'].keys()), gH['my'], gH['me'], gH['div'], len(gH['rows']) == g['n'], [x['place'] for x in g['rows']] == list(range(1, len(g['rows']) + 1))]
            hA = sql("select left(md5('dsb' || '%s'), 10)" % ids[T12][0]); oA = j2("select public.lag2_of(array['%s'])" % hA, H)
            mt = j2("select public.lag2_mottak_top('u9lg')", H); tp = [x for x in j2("select public.lag2_top(0, '')", H)['rows'] if x['name'] == 'Tolvlaget']
            LG['shown'] = [[(o['name'], o['liga']['div'], o['liga']['place'] >= 1) for o in oA.values()], [(x['name'], x['liga']['div']) for x in mt], [x.get('div') for x in tp], (gA.get('liga') or {}).get('div')]
            LG['anon'] = sql("select public.lag2_liga_get()", {}, 'anon', expect_err=True)[0] or sql("select coalesce(public.lag2_liga_get()::text, 'null')", {'role': 'anon'}, 'anon') == 'null'
            LG['shut'] = [sql(q, A, 'authenticated', expect_err=True)[0] for q in ("select * from public.lag2_liga", "select * from public.lag2_liga_s", "select public.lag2_liga_close()", "select public.lag2_liga_close_s(%d, true)" % S0,
                          "select public.lag2_liga_enter(%d, %d)" % (T12, sn), "select * from public.lag2_liga_tab(%d)" % S0, "select * from public.lag2_liga_m(%d, %d)" % (T12, S0), "select public.lag2_liga_place(%d)" % T12, "select public.lag2_uke_close_w(%d, true)" % w0, "select public.admin_lag2_liga()", "select * from public.lag2_uke_p", "select public.lag2_liga_prizes(3)")]
            ad = {x['s']: x for x in json.loads(sql("select public.admin_lag2_liga(6)", AD2, 'authenticated'))}
            LG['admin'] = [ad[S0]['done'], ad[S0]['lags'], ad[S0]['divs'], ad[S0]['up'], ad[S0]['down'], ad[S0]['paid'], ad[S0]['fetched'], ad[S0]['all4'], len(ad)]
            n0 = lambda: sql("select (select count(*) from public.lag2_liga) || '/' || (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.lag2_liga_s) || '/' || (select coalesce(sum(lp), 0) from public.lag2_uke)")
            n1 = n0(); LG['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208030000_lag2_liga.sql')).returncode, n0() == n1]
        except Exception as e: LG['err'] = str(e)[:400]
        fy = lambda a, b: ','.join('Fyll %02d' % i for i in range(a, b - 1, -1))
        LGTAB = ','.join('Fyll %02d:1:%d:%d:0' % (i, i * 10, 20 - i) for i in range(19, 3, -1)) + ',Fyll 03:1:30:17:0,Fyll 02:1:20:18:-1,Fyll 01:1:10:19:-1,Tolvlaget:2:700:1:1,Trettilaget:2:600:2:1,Gro 4:2:50:3:1,Gro 1:2:0:4:0,Gro 2:2:0:5:0,Gro 3:2:0:6:0' + \
                ' | ' + ','.join(sorted(['Fyll %02d:1' % i for i in range(3, 20)] + ['Gro 4:1', 'Tolvlaget:1', 'Trettilaget:1'])) + ',Fyll 01:2,Fyll 02:2,Gro 1:2,Gro 2:2,Gro 3:2'
        print(ok(LG.get('rule') == '1000/1600/900/12/11/-1/22300/11100/5600/11100/0/0/22300/0/0/1/2/3/3' and LG.get('ten') == 'Tolvlaget:540:500,Trettilaget:1300:500'),
              'fiskarlag 2 ligaen: the league points of a week are the ten best members\' points (1 000 at the most) and 100, 200 or 300 for each agreement filled; a lag of twelve and one of thirty whose ten best are alike get the same; the prize is 2, 1 and 0.5 hours of the boat\'s curve by the member\'s points in the season, nothing under 20', LG.get('rule'), LG.get('ten'), LG.get('err'))
        print(ok(LG.get('enter') == 'Gro 1:2,Gro 2:2,Gro 3:2,Gro 4:2,Tolvlaget:2,Trettilaget:2'), 'fiskarlag 2 ligaen: a lag enters the lowest division the first week it has points, a new division when the lowest has twenty', LG.get('enter'))
        print(ok(LG.get('tab') == LGTAB and LG.get('done') == '1' and LG.get('twice') == [True, True] and LG.get('avt') == '1/5' and LG.get('kept') == '42/1840'),
              'fiskarlag 2 ligaen: the season is closed once with nobody signed in: every lag\'s agreements of the week settled first, the three best of a division up and the three last down, a hole after a lag that is gone filled from below; closed again the table and the prizes are the same', LG.get('tab'), LG.get('done'), LG.get('twice'), LG.get('avt'))
        print(ok(LG.get('pay') == '42/66200/42/Tolvlaget:2:1:1100,Tolvlaget:2:1:2800,Trettilaget:2:2:1100,Trettilaget:2:2:1400' and LG.get('claim') == [[(True, 2, 1, 2800, 0, 'Tolvlaget')], {'ok': True, 'kr': 2800}, {'ok': True, 'kr': 2800}, 'ok', 'paid', 'no', []] and LG.get('cash') == [4200, 0] and LG.get('news') == '1:Tolvlaget:2:700' and LG.get('left') == '1100'),
              'fiskarlag 2 ligaen: each member of the three best lags of a division has her prize written down once, by her boat and her points, also one who left the lag after the week she gave them in; it is fetched with the same answer until the game says it is booked; the check of the kroner counts a prize to fetch as explained; the winner of a division is a story in Kystposten', LG.get('pay'), LG.get('claim'), LG.get('cash'), LG.get('news'))
        print(ok(LG.get('get') == [True, 1, 1, True, 20, 3, 3, [2, 1, 0.5], 20, 400, 1, 'Tolvlaget', 4, 1, ['hold', 'kr', 'pts'], None, None, 1, True, True] and LG.get('shown') == [[('Tolvlaget', 1, True)], [('Tolvlaget', 1)], [1], 1] and LG.get('anon') is True),
              'fiskarlag 2 ligaen: the app\'s answer has the division\'s table with my lag marked and each week\'s points, my own points and prize at each place, and last season\'s result, for a player in no lag too (not for one not signed in); the AIS card, the plant\'s board, the leaderboard and the lag\'s own answer have the division', LG.get('get'), LG.get('shown'), LG.get('anon'))
        print(ok(LG.get('shut') == [True] * 12 and LG.get('admin') == [True, 25, 2, 3, 2, 66200, 2800, 0, 6] and LG.get('rerun') == [0, True] and LG.get('again', 0) == 0),
              'fiskarlag 2 ligaen: the tables and the helpers are closed; only the admin reads the seasons (lags, divisions, up and down, prizes written down and fetched); the file runs twice with nothing lost or doubled', LG.get('shut'), LG.get('admin'), LG.get('rerun'), LG.get('again'))
        # Fiskarlag 2 FL5 (steg 203): the season events' board for the lags (20261208040000_lag2_liga_ev.sql) and the lag's records
        # (20261208050000_lag2_rec.sql): the lags by what their members landed in the event since they joined; a player's records are
        # kept, a larger fish takes the place of a smaller, a weight over the species' ceiling or of an unknown species is not taken,
        # and the lag's record is the largest among the members now. SQL_REC=0 and SQL_LIGA=0 leave the files out.
        RC = {}
        try:
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            R = {k: {'sub': 'user_01RC' + k, 'role': 'authenticated'} for k in 'ABCD'}
            for k, nm in (('A', 'Rek_Anna'), ('B', 'Rek_Bjorn'), ('C', 'Rek_Cato'), ('D', 'Rek_Dina')): sql("select public.tm_hello('{}')", R[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, R[k], 'authenticated')
            l1 = j2("select public.lag2_create('Rekordlaget')", R['A'])['id']; t2("select public.lag2_join(%d)" % l1, R['B']); l2 = j2("select public.lag2_create('Naboen')", R['C'])['id']
            sql("update public.lag2_members set at = now() - interval '3 days' where lag in (%d, %d)" % (l1, l2))
            put = lambda k, recs: t2("select public.lag2_rec_put('%s'::jsonb)" % json.dumps(recs), R[k])
            RC['put'] = [put('A', [{'sp': 'torsk', 'kg': 21.4}, {'sp': 'sei', 'kg': 9}, {'sp': 'kveite', 'kg': 100.5}, {'sp': 'drage', 'kg': 5}, {'sp': 'hyse', 'kg': 0}, {'sp': 'uer', 'kg': '1e3'}]),
                         put('B', [{'sp': 'torsk', 'kg': 30.1}, {'sp': 'kveite', 'kg': 100}]), put('A', [{'sp': 'torsk', 'kg': 19}, {'sp': 'sei', 'kg': 11.5}]), put('C', [{'sp': 'torsk', 'kg': 36.9}]), put('D', [{'sp': 'lyr', 'kg': 4}]),
                         sql("select public.lag2_rec_put('[{\"sp\":\"torsk\",\"kg\":5}]'::jsonb)", {}, 'anon', expect_err=True)[0], t2("select public.lag2_rec_put('{}'::jsonb)", R['A'])]
            RC['rows'] = sql("select string_agg(right(player_id, 1) || ':' || sp || ':' || kg, ',' order by player_id, sp) from public.lag2_rec where player_id like 'user_01RC%'")
            show = lambda k: [(x['sp'], x['kg'], x['user'], x['me'], len(x['id'])) for x in (j2("select public.lag2_rec_get()", R[k]) or [])]
            RC['get'] = [show('A'), show('C'), j2("select public.lag2_rec_get()", R['D'])]
            # B leaves: her records go with her; a marked account is not on the list
            t2("select public.lag2_leave()", R['B']); RC['left'] = show('A')
            cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("insert into public.cheat_flags (player_id, kind, over, data) values ('user_01RCA', 'land', 1, '{}'); update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            RC['mark'] = show('A'); sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false')); sql("delete from public.cheat_flags where player_id = 'user_01RCA'")
            RC['shut'] = [sql("select * from public.lag2_rec", R['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_rec_cap('torsk')", R['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_rec_cap('torsk') || '/' || coalesce(public.lag2_rec_cap('drage')::text, 'null')")]
            # the event's board: A and C land cod in an event; D is in no lag; a landing before A joined is not the lag's
            ev = lambda k, kg, off: sql("insert into public.landings (player_id, at, gh, y, port, sp, acc, kg, kr, ev) values ('user_01RC%s', now() - interval '%s', 0, 2031, 'u1', 'torsk', 'open', %s, 1, 'lofot')" % (k, off, kg))
            ev('A', 4000, '1 hour'); ev('A', 90000, '2 hours'); ev('A', 7000, '5 days'); ev('C', 5000, '1 hour'); ev('D', 9000, '1 hour')
            eb = lambda k: [(x['rank'], x['name'], x['kg'], x['n'], x['mine']) for x in j2("select public.lag2_ev_top('lofot', 2031)", R[k])]
            RC['ev'] = [eb('A'), eb('D'), j2("select public.lag2_ev_top('finnmark', 2031)", R['A']), sql("select public.lag2_ev_top('lofot', 2031)", {}, 'anon', expect_err=True)[0]]
        except Exception as e: RC['err'] = str(e)[:400]
        print(ok(RC.get('put') == ['2', '2', '1', '1', '1', True, 'no'] and RC.get('rows') == 'A:sei:11.5,A:torsk:21.4,B:kveite:100,B:torsk:30.1,C:torsk:36.9,D:lyr:4'),
              'fiskarlag 2 rekordene: a player\'s largest fish of each species is kept; a larger takes the place of a smaller and a smaller changes nothing; a weight over the species\' ceiling, of nothing, not a plain number or of an unknown species is not taken; not for one not signed in', RC.get('put'), RC.get('rows'), RC.get('err'))
        print(ok(RC.get('get') == [[('kveite', 100, 'Rek_Bjorn', False, 10), ('torsk', 30.1, 'Rek_Bjorn', False, 10), ('sei', 11.5, 'Rek_Anna', True, 10)], [('torsk', 36.9, 'Rek_Cato', True, 10)], None]
                 and RC.get('left') == [('torsk', 21.4, 'Rek_Anna', True, 10), ('sei', 11.5, 'Rek_Anna', True, 10)] and RC.get('mark') == [] and RC.get('shut') == [True, True, '37/null']),
              'fiskarlag 2 rekordene: the lag\'s record of a species is the largest among the members now, with who; another lag has its own and one in no lag none; one who leaves takes hers with her; a marked account is not on the list; the table and the ceilings are closed', RC.get('get'), RC.get('left'), RC.get('mark'), RC.get('shut'))
        print(ok(RC.get('ev') == [[(1, 'Rekordlaget', 64000, 1, True), (2, 'Naboen', 5000, 1, False)], [(1, 'Rekordlaget', 64000, 1, False), (2, 'Naboen', 5000, 1, False)], [], True]),
              'fiskarlag 2 ligaen: the season event\'s board for the lags is what the members landed in the event since they joined (60 tonnes a landing at the most), for a player in no lag too, not for one not signed in', RC.get('ev'))
        # Fiskarlag 2 FL6 (steg 204, 20261208060000_lag2_rep.sql; docs/planer/fiskarlag-2.md): the lag's standing with a plant and «Fast
        # leverandør». A lag's level with a plant is by the agreements it has filled there, ever (3, 8, 15 and 25 give level 2 to 5); each
        # level from level 2 gives one percentage point more on an agreement signed there, +4 at the most, written on the agreement, so
        # one signed before is not changed; a lag of three and one of thirty get the same; an agreement not filled and a long time away
        # take nothing; the fourth size takes level 3; the lag that filled most agreements at a plant in a season, in three weeks or
        # more, is its fast leverandør the next season, written once by the job that closes the seasons, and stands first on the plant's
        # board for a player in no lag. SQL_REP=0 leaves the file out, to see the checks red without it. (The older files' own checks
        # above ran them again and put their bodies back: this file again first.)
        RP = {}
        try:
            if REPON: RP['again'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208060000_lag2_rep.sql')).returncode
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null')
            RP['rule'] = sql("select concat_ws('/', public.lag2_rep_lvl(0), public.lag2_rep_lvl(2), public.lag2_rep_lvl(3), public.lag2_rep_lvl(7), public.lag2_rep_lvl(8), public.lag2_rep_lvl(15), public.lag2_rep_lvl(24), public.lag2_rep_lvl(25), public.lag2_rep_lvl(999), "
                             "public.lag2_rep_add(1), public.lag2_rep_add(2), public.lag2_rep_add(5), public.lag2_rep_add(9), coalesce(public.lag2_rep_next(25)::text, 'null'), public.lag2_rep_next(3), public.lag2_avt_kg('torsk', 4), public.lag2_avt_pct(4), public.lag2_liga_pts4(1200, 1, 1, 1, 2))")
            w = int(sql("select public.lag2_w()")); sn = int(sql("select public.lag2_liga_s(public.lag2_w())")); P0 = 4 * (sn - 1)
            mk = lambda nm: int(sql("insert into public.lag2 (name, reg, reg_at, at) values ('%s', 'nord', now(), now() - interval '2000 days') returning id" % nm))
            def crew(l, pre, n):
                us = ['user_01RP%s%02d' % (pre, i) for i in range(n)]
                for u in us: sql("select public.tm_hello('{}')", {'sub': u, 'role': 'authenticated'}, 'authenticated')
                sql("insert into public.lag2_members (player_id, lag, rank, at) select unnest(array[%s]), %d, 0, now() - interval '2000 days'; update public.lag2_members set rank = 2 where player_id = '%s'" % (','.join("'%s'" % u for u in us), l, us[0]))
                return us
            L3 = mk('Trelaget'); L30 = mk('Trettimannslaget'); LZ = mk('Zetalaget'); LY = mk('Ypsilonlaget')
            u3 = crew(L3, 'a', 3); u30 = crew(L30, 'b', 30); uz = crew(LZ, 'z', 1); uy = crew(LY, 'y', 1)
            hit = lambda l, wk, port, sp='torsk', done=3000: sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, hit_at, done_kg, done_n, done_at) values (%d, %d, '%s', '%s', 1, 3000, 4, now(), %d, 3, now())" % (l, wk, port, sp, done))
            sg = lambda u, port, sp, size, wk: sql("select public.lag2_avtale_sign_as('%s', '%s', '%s', %d, null, null, public.lag2_w_from(%d) + interval '1 day')" % (u, port, sp, size, wk))
            pc = lambda l, wk, port, sp: sql("select coalesce((select pct::text || ':' || kg from public.lag2_avtale where lag = %d and w = %d and port = '%s' and sp = '%s'), '')" % (l, wk, port, sp))
            # two agreements filled at the plant: level 1, the plain 7 %
            for l in (L3, L30): hit(l, w - 200, 'r6havn'); hit(l, w - 199, 'r6havn')
            RP['two'] = [sg(u3[0], 'r6havn', 'torsk', 2, w - 150), pc(L3, w - 150, 'r6havn', 'torsk')]
            # the third: level 2. Then an agreement that was not filled, and a long time with nothing: the level stands. The lag of three
            # and the lag of thirty get the same; the one signed before is not changed; another plant has the plain terms; the fourth size is refused
            for l in (L3, L30): hit(l, w - 198, 'r6havn')
            sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, done_kg, done_n, done_at) values (%d, %d, 'r6havn', 'torsk', 3, 30000, 10, 100, 1, now())" % (L3, w - 140))
            RP['three'] = [sg(u3[0], 'r6havn', 'sei', 2, w - 100), pc(L3, w - 100, 'r6havn', 'sei'), sg(u30[0], 'r6havn', 'sei', 2, w - 100), pc(L30, w - 100, 'r6havn', 'sei'), pc(L3, w - 150, 'r6havn', 'torsk'),
                           sg(u3[0], 'r6annet', 'sei', 2, w - 100), pc(L3, w - 100, 'r6annet', 'sei'), sg(u3[0], 'r6havn', 'torsk', 4, w - 100), sg(u3[1], 'r6havn', 'hyse', 1, w - 100)]
            # five more filled in one week at the plant count as two (what a plant offers a week): the lag of thirty has 3 + 2
            for sp in ('sei', 'hyse', 'lyr', 'uer', 'lange'): hit(L30, w - 190, 'r6havn', sp=sp)
            RP['week'] = sql("select public.lag2_rep_n(%d, 'r6havn') || '/' || public.lag2_rep_n(%d, 'r6havn') || '/' || public.lag2_rep_n(%d, 'ingenher')" % (L30, L3, L3))
            # eight filled: level 3, and the fourth size, 60 tonnes with 12 + 2 %. Twenty-five: level 5, +4 and no more with thirty
            for i in range(5): hit(L3, w - 197 + i, 'r6havn')
            RP['hoved'] = [sg(u3[0], 'r6havn', 'torsk', 4, w - 90), pc(L3, w - 90, 'r6havn', 'torsk')]
            for i in range(17): hit(L3, w - 192 + i, 'r6havn')
            RP['top'] = [sg(u3[0], 'r6havn', 'torsk', 3, w - 80), pc(L3, w - 80, 'r6havn', 'torsk'), sg(u3[0], 'r6havn', 'hyse', 4, w - 80), pc(L3, w - 80, 'r6havn', 'hyse')]
            for i in range(5): hit(L3, w - 175 + i, 'r6havn')
            RP['top'] += [sg(u3[0], 'r6havn', 'lyr', 1, w - 70), pc(L3, w - 70, 'r6havn', 'lyr')]
            # the agreement a lag gets by itself is on the same terms: the middle one, 7 + 4 %
            sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', public.lag2_w_from(%d) + interval '1 day', 0, 2026, 'r6havn', 'torsk', 4000, 200000)" % (u3[1], w - 61))
            sql("select public.lag2_avtale_auto(%d, public.lag2_w_from(%d) + interval '2 days')" % (L3, w - 60)); RP['auto'] = pc(L3, w - 60, 'r6havn', 'torsk')
            # the fourth size filled (king crab: 6 tonnes) is a story in Kystposten and gives 400 league points
            ak = int(sql("insert into public.lag2_avtale (lag, w, port, sp, size, kg, pct, x, y) values (%d, %d, 'r6k', 'krabbe', 4, public.lag2_avt_kg('krabbe', 4), 14, 310, 410) returning id" % (L3, P0 + 3)))
            for u in u3: sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', public.lag2_w_from(%d) + interval '1 day', 0, 2026, 'r6k', 'krabbe', 2000, 100000)" % (u, P0 + 3))
            sql("select public.lag2_avtale_tick(%d)" % ak); sql("select public.lag2_uke_count(%d, %d)" % (L3, P0 + 3))
            RP['four'] = [sql("select count(*) || ':' || coalesce(max(d ->> 'kg'), '') from public.news where kind = 'avt' and d ->> 'port' = 'r6k'"), sql("select count(*) || '/' || coalesce(sum(kr), 0) from public.lag2_pay where avtale = %d" % ak),
                          sql("select coalesce((select (u.lp - least(1000, u.pts)) || '/' || u.fyl from public.lag2_uke u where u.lag = %d and u.w = %d), '')" % (L3, P0 + 3))]
            # the fast leverandør of last season at r6fast: Trelaget and Zetalaget both filled three in three weeks (Trelaget more kilos);
            # Ypsilonlaget filled five, but in two weeks. At r6to only two weeks: none. Written by the job's own call, once
            for i in range(3): hit(L3, P0 + i, 'r6fast', done=5000); hit(LZ, P0 + i, 'r6fast')
            for wk, sp in ((P0, 'torsk'), (P0, 'sei'), (P0, 'hyse'), (P0 + 1, 'torsk'), (P0 + 1, 'sei')): hit(LY, wk, 'r6fast', sp=sp, done=9000)
            hit(LY, P0, 'r6to'); hit(LY, P0 + 1, 'r6to'); hit(LY, P0 + 1, 'r6to', sp='sei')
            sql("insert into public.lag2_liga_s (s, done_at) values (%d, now()) on conflict (s) do update set fast_at = null, done_at = coalesce(public.lag2_liga_s.done_at, now())" % (sn - 1))
            if REPON: sql("delete from public.lag2_fast where s = %d" % (sn - 1))
            fast = lambda: sql("select coalesce(string_agg(f.port || ':' || g.name || ':' || f.n || ':' || f.weeks || ':' || f.kg, ',' order by f.port), '') || '/' || (select (fast_at is not null)::text from public.lag2_liga_s where s = %d) from public.lag2_fast f join public.lag2 g on g.id = f.lag where f.s = %d and f.port like 'r6%%'" % (sn - 1, sn - 1))
            sql("select public.lag2_liga_close(false)"); RP['fast'] = fast()
            hit(LY, P0 + 2, 'r6fast'); sql("select public.lag2_liga_close(false); select public.lag2_fast_close(%d)" % (sn - 1)); RP['once'] = fast()
            # the plant's board: the fast leverandør first, also with nothing landed this week, for a player in no lag; not one of the season before last
            H = {'sub': 'user_01RPh', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", H, 'authenticated'); A = {'sub': u3[0], 'role': 'authenticated'}
            sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', now(), 0, 2026, 'r6fast', 'sei', 2000, 30000)" % uz[0])
            tp = lambda port, u: [(x['name'], x.get('fast'), x['kg'], x['n'], x['mine']) for x in j2("select public.lag2_mottak_top('%s')" % port, u)]
            sql("insert into public.lag2_fast (port, s, lag, n, weeks, kg) values ('r6gammel', %d, %d, 3, 3, 0) on conflict do nothing" % (sn - 2, LZ))
            RP['board'] = [tp('r6fast', H), tp('r6fast', A), tp('r6gammel', H), tp('r6to', H)]
            RP['anon'] = sql("select public.lag2_mottak_top('r6fast')", {}, 'anon', expect_err=True)[0] or sql("select coalesce(public.lag2_mottak_top('r6fast')::text, 'null')", {'role': 'anon'}, 'anon') in ('null', '[]')
            g = j2("select public.lag2_avtale_get()", A); rp = {x['port']: (x['n'], x['lvl'], float(x['add']), x['next'], x['fast']) for x in g.get('rep') or []}
            RP['get'] = [rp.get('r6havn'), rp.get('r6annet'), rp.get('r6fast'), g.get('rep_at'), g.get('rep_max'), g.get('rep_hoved'), j2("select public.lag2_avtale_get()", H).get('rep')]
            RP['shut'] = [sql(q, A, 'authenticated', expect_err=True)[0] for q in ("select * from public.lag2_fast", "select public.lag2_rep_n(%d, 'r6havn')" % L3, "select public.lag2_rep_of(%d)" % L3, "select public.lag2_fast_close(%d)" % (sn - 1),
                          "select public.lag2_rep_lvl(3)", "select public.lag2_liga_pts4(0, 0, 0, 0, 1)", "select public.admin_lag2_rep()")]
            ad = json.loads(sql("select public.admin_lag2_rep()", AD2, 'authenticated'))
            RP['admin'] = [ad['lvl'][3] >= 1, ad['lag3'] >= 1, ad['fast'] >= 1, ad['hoved'], len(ad['weeks']), [x['add'] for x in ad['weeks'] if x['w'] == P0 + 3]]
            n0 = lambda: sql("select (select count(*) from public.lag2_fast) || '/' || (select count(*) from public.lag2_avtale) || '/' || (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.lag2_liga_s where fast_at is not null)")
            n1 = n0(); RP['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208060000_lag2_rep.sql')).returncode, n0() == n1] if REPON else None
            # a lag that is gone is no fast leverandør
            sql("delete from public.lag2 where id = %d" % L3); RP['gone'] = tp('r6fast', H)
            sql("delete from public.lag2 where id in (%d, %d, %d)" % (L30, LZ, LY))
        except Exception as e: RP['err'] = str(e)[:400]
        print(ok(RP.get('rule') == '1/1/2/2/3/4/4/5/5/0/1/4/4/null/8/60000/12.0/2400'),
              'fiskarlag 2 omdømmet: 3, 8, 15 and 25 agreements filled give level 2 to 5; one percentage point for each level from level 2, +4 at the most; the fourth size is 60 tonnes of cod with 12 % and gives 400 league points', RP.get('rule'), RP.get('err'))
        print(ok(RP.get('two') == ['ok', '7.0:10000'] and RP.get('three') == ['ok', '8.0:20000', 'ok', '8.0:20000', '7.0:10000', 'ok', '7.0:20000', 'lvl', 'no'] and RP.get('week') == '5/3/0'),
              'fiskarlag 2 omdømmet: three agreements filled at the same plant lift the lag one level there, and an agreement signed after it has one percentage point more (8 % for 7 %); a lag of three and a lag of thirty get the same; an agreement not filled and a long time away take nothing; the one signed before is not changed, another plant has the plain terms, and a member cannot sign; five filled in one week count as two', RP.get('two'), RP.get('three'), RP.get('week'))
        print(ok(RP.get('hoved') == ['ok', '14.0:60000'] and RP.get('top') == ['ok', '14.0:30000', 'ok', '16.0:90000', 'ok', '8.0:6000'] and RP.get('auto') == '11.0:10000' and RP.get('four') == ['1:6000', '3/42000', '400/1']),
              'fiskarlag 2 omdømmet: the fourth size is refused under level 3 and signed from it (60 tonnes, 12 % and the level\'s points); level 5 gives +4 and thirty filled no more; the agreement a lag gets by itself is on the same terms; a fourth size filled is a story in Kystposten, gives each her per cent (12 and the two points of level 3) and the lag 400 league points', RP.get('hoved'), RP.get('top'), RP.get('auto'), RP.get('four'))
        print(ok(RP.get('fast') == 'r6fast:Trelaget:3:3:15000/true' and RP.get('once') == RP.get('fast')),
              'fiskarlag 2 omdømmet: the fast leverandør of a plant is the lag with most agreements filled there last season in three of the four weeks or more (five in two weeks do not count; the same number: most kilos), written by the job that closes the seasons, once', RP.get('fast'), RP.get('once'))
        print(ok(RP.get('board') == [[('Trelaget', True, 0, 0, False), ('Zetalaget', False, 2000, 1, False)], [('Trelaget', True, 0, 0, True), ('Zetalaget', False, 2000, 1, False)], [], []] and RP.get('anon') is True and RP.get('gone') == [('Zetalaget', False, 2000, 1, False)]),
              'fiskarlag 2 omdømmet: the fast leverandør stands first on the plant\'s board the whole next season, also with nothing landed this week, for a player in no lag (not for one not signed in); not one of the season before last, and not a lag that is gone', RP.get('board'), RP.get('anon'), RP.get('gone'))
        print(ok(RP.get('get') == [(30, 5, 4.0, None, False), (0, 1, 0.0, 3, False), (3, 2, 1.0, 8, True), [3, 8, 15, 25], 4, 3, None]),
              'fiskarlag 2 omdømmet: the app\'s answer has the lag\'s standing plant by plant: the agreements filled, the level, its points, what the next level takes, and where the lag is the fast leverandør', RP.get('get'))
        print(ok(RP.get('shut') == [True] * 7 and RP.get('admin') == [True, True, True, 0, 8, [6000]] and RP.get('rerun') == [0, True] and RP.get('again', 0) == 0),
              'fiskarlag 2 omdømmet: the table and the helpers are closed; only the admin reads the levels, the fast leverandør and what the standing\'s points gave of the bonus; the file runs twice with nothing lost or doubled', RP.get('shut'), RP.get('admin'), RP.get('rerun'), RP.get('again'))
        # Fiskarlag 2 FL7 (steg 205, 20261208070000_lag2_help.sql; Jonas 08.12.2026: «Det dobbelte», «Bare eget lager», «Bare ukas trinn»):
        # «Be laget». A member asks her lag for ice, bait or mending, and up to three others give one part each; the amounts and the
        # values are the server's. The ceilings hold here: the fourth ask in a day, the fourth part to one ask, the eleventh part from
        # one giver in a day and the part that takes the one who asked over 4 000 kr in a day are refused, whoever calls. Nothing in it
        # takes or moves kroner, gear or a boat. A guest and an account out of what is shared neither ask, give nor get. The parts are
        # fetched in two steps. The giver's points (2 a part, 20 a week) count in the step of the lag's week and not in pts or the
        # league points. A mark shared goes to the new lag, and a member's call for a tow is seen by her lag. SQL_HELP=0 leaves the
        # file out, to see the checks red without it. (The standing's checks above ran their file again: this one again first.)
        HP = {}
        try:
            HF = os.path.join(ROOT, 'supabase', 'migrations', '20261208070000_lag2_help.sql')
            if HELPON: HP['again'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', HF).returncode
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            V = {k: {'sub': 'user_01HP' + k, 'role': 'authenticated'} for k in 'ABCDEFXH'}
            for k in V: sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('Hp_%s%s')" % (k, 'elper'), V[k], 'authenticated')
            GQ = {'sub': '9a1c2a3e-0000-4000-8000-0000000000f7', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", GQ, 'authenticated')
            l1 = j2("select public.lag2_create('Hjelpelaget')", V['A'])['id']
            for k in 'BCDEF': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Naboskapet')", V['X'])['id']
            w = int(sql("select public.lag2_w()"))
            sql("update public.lag2_members set at = public.lag2_w_from(%d) - interval '30 days' where lag in (%d, %d)" % (w, l1, l2))
            HP['rule'] = sql("select concat_ws('/', public.lag2_help_qty('is'), public.lag2_help_qty('agn'), public.lag2_help_qty('bot'), coalesce(public.lag2_help_qty('kr')::text, 'null'), public.lag2_help_kr('is'), public.lag2_help_kr('agn'), public.lag2_help_kr('bot'), "
                             "public.lag2_help_max('cap'), public.lag2_help_max('asks'), public.lag2_help_max('per'), public.lag2_help_max('gifts'), public.lag2_help_pts(0), public.lag2_help_pts(1), public.lag2_help_pts(10), public.lag2_help_pts(40))")
            ask = lambda k, kind: t2("select public.lag2_help_ask('%s')" % kind, V[k]); give = lambda k, hid_, sub='': t2("select public.lag2_help_give(%d, '%s')" % (hid_, sub), V[k])
            hof = lambda k, kind: int(sql("select coalesce(max(id), 0) from public.lag2_help where player_id = '%s' and kind = '%s'" % (V[k]['sub'], kind)))
            mon = lambda: sql("select (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.broker_ledger) || '/' || (select count(*) from public.saves) || '/' || (select count(*) from public.grants) || '/' || (select count(*) from public.landings)")
            m0 = mon()
            # the asks: one of each open, three a day, and only the three things
            HP['ask'] = [ask('A', 'is'), ask('A', 'is'), ask('A', 'kroner'), ask('A', 'agn'), ask('H', 'is'), t2("select public.lag2_help_ask('is')", GQ)]
            hA = hof('A', 'is'); hG = hof('A', 'agn')
            # the parts: one each from three others, never from herself, a member of another lag, or twice from the same
            HP['give'] = [give('B', hA), give('B', hA), give('A', hA), give('X', hA), give('C', hA), give('D', hA), give('E', hA), give('B', 999999999)]
            HP['row'] = sql("select string_agg(kind || ':' || qty || ':' || kr || ':' || sub || ':' || w, ',' order by id) from public.lag2_help_ledger where help = %d" % hA) == ','.join(['is:200:300::%d' % w] * 3)
            HP['bait'] = [give('B', hG, 'gull'), give('B', hG, ''), give('B', hG, 'sild'), sql("select sub || ':' || qty || ':' || kr from public.lag2_help_ledger where help = %d" % hG)]
            # (the ask for ice is filled, so she can ask for ice again: the third ask of the day; the fourth is refused)
            HP['max'] = [ask('A', 'is'), ask('A', 'bot'), sql("select count(*) from public.lag2_help where player_id = '%s'" % V['A']['sub'])]
            # the eleventh part from one giver in a day: B has given two; eight more go through and the next does not (asks written
            # straight in for C, D and E, three each, so no one of them reaches her value of the day)
            ins = lambda k, kind: int(sql("insert into public.lag2_help (lag, player_id, kind) values (%d, '%s', '%s') returning id" % (l1, V[k]['sub'], kind)))
            hs = [ins(k, 'is') for k in 'CDECDECDE']
            HP['ten'] = [give('B', h) for h in hs]
            HP['tenN'] = sql("select count(*) from public.lag2_help_ledger where giver = '%s'" % V['B']['sub'])
            # (a day later she gives again)
            sql("update public.lag2_help_ledger set at = at - interval '25 hours' where giver = '%s' and help = %d" % (V['B']['sub'], hs[0])); HP['tenNext'] = give('B', hs[8])
            # the value of the day for the one who asks: A has 3 x 300 + 400 = 1 300 kr (her fourth ask of the day was refused, so two asks for mending are written straight in); mending is 600 a part, so four more go through (3 700) and the fifth does not
            hb = [ins('A', 'bot'), ins('A', 'bot')]
            HP['cap'] = [give('C', hb[0]), give('D', hb[0]), give('E', hb[0]), give('C', hb[1]), give('D', hb[1]), sql("select sum(kr) from public.lag2_help_ledger where taker = '%s'" % V['A']['sub'])]
            # fetched in two steps: the same rows until the game says it has them; nobody else's
            c1 = j2("select public.lag2_help_claim(0)", V['A']); c2 = j2("select public.lag2_help_claim(0)", V['A'])
            HP['claim'] = [c1.get('ok'), len(c1.get('rows') or []), c1 == c2, sorted({(r['kind'], r['qty'], r['sub']) for r in c1.get('rows') or []}), all(r['user'].startswith('Hp_') for r in c1.get('rows') or []),
                           t2("select public.lag2_help_done(%d)" % c1.get('upto', 0), V['A']), j2("select public.lag2_help_claim(0)", V['A']).get('ok'), t2("select public.lag2_help_done(%d)" % c1.get('upto', 0), V['A']),
                           t2("select public.lag2_help_done(999999999)", V['B']), sql("select count(*) from public.lag2_help_ledger where taker <> '%s' and got_at is not null" % V['A']['sub'])]
            # «Takk»: from the one who got it, once
            gid = int(sql("select min(id) from public.lag2_help_ledger where taker = '%s' and giver = '%s'" % (V['A']['sub'], V['B']['sub'])))
            HP['thank'] = [t2("select public.lag2_help_thank(%d)" % gid, V['C']), t2("select public.lag2_help_thank(%d)" % gid, V['A']), t2("select public.lag2_help_thank(%d)" % gid, V['A']),
                           [(x['user'], x['kind']) for x in j2("select public.lag2_help_get()", V['B'])['thanks']]]
            # an account out of what is shared neither asks, gives nor gets, and her ask is not shown; a guest neither
            hF = ins('F', 'is'); cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            sql("select public.cheat_flag('%s', 'cash', 1, '{}'::jsonb)" % V['F']['sub'])
            HP['out'] = [ask('F', 'agn'), give('F', hb[1]), give('C', hF), hF in [x['id'] for x in j2("select public.lag2_help_get()", V['C'])['asks']], t2("select public.lag2_help_give(%d, '')" % hb[1], GQ)]
            # (and what was given to her before she was marked waits: nothing is fetched while she is out)
            sql("insert into public.lag2_help_ledger (help, lag, giver, taker, kind, qty, kr, w, at) values (null, null, '%s', '%s', 'is', 200, 300, %d, now() - interval '3 days')" % (V['C']['sub'], V['F']['sub'], w - 1))
            HP['outClaim'] = [j2("select public.lag2_help_claim(0)", V['F']).get('ok'), j2("select public.lag2_help_get()", V['F'])['due']['n']]
            sql("delete from public.cheat_flags where player_id = '%s'" % V['F']['sub']); sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false'))
            HP['outClaim'] += [j2("select public.lag2_help_claim(0)", V['F']).get('ok')]
            # one who has left the lag gets no more to her ask
            hE = ins('E', 'agn'); t2("select public.lag2_leave()", V['E']); HP['left'] = give('C', hE, 'sild')
            # the app's answer
            gA = j2("select public.lag2_help_get()", V['A']); gB = j2("select public.lag2_help_get()", V['B']); mb = {x['id']: (x['gitt'], x['fatt']) for x in gB['members']}
            pub = lambda k: sql("select left(md5('dsb' || '%s'), 10)" % V[k]['sub'])
            HP['get'] = [gA['left'], gB['left']['gifts'], gB['gp'], mb.get(pub('A')), mb.get(pub('B')), len(gA['got']), gA['due']['n'], gB['qty'], gB['max']['cap'],
                         sorted(set(gB['gave'])) == sorted(set([hA, hG] + hs[:8] + [hs[8]])), j2("select public.lag2_help_get()", V['H']), sql("select coalesce(public.lag2_help_get()::text, 'null')", {'role': 'anon'}, 'anon') if False else None]
            # nothing of kroner, gear or boats: no function takes an amount, and the tables of the kroner are as they were
            HP['sig'] = sql("select string_agg(p.proname || '(' || pg_get_function_identity_arguments(p.oid) || ')', ' ' order by p.proname) from pg_proc p join pg_namespace n on n.oid = p.pronamespace "
                            "where n.nspname = 'public' and p.proname like 'lag2_help%' and has_function_privilege('authenticated', p.oid, 'execute')")
            HP['kr'] = mon() == m0
            # the givers' points in the step of the week, not in pts and not in the league points: three members land 295 points, and the parts given lift the lag to the first step
            for k, kg in (('A', 2500), ('B', 2500), ('C', 2375)):
                sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', public.lag2_w_from(%d) + interval '1 hour', 0, 2026, 'hpkai', 'sei', %d, 1000)" % (V[k]['sub'], w, kg))
            sql("update public.lag2_help_ledger set w = %d where lag = %d" % (w, l1)); sql("select public.lag2_uke_count(%d, %d)" % (l1, w))
            HP['uke'] = [sql("select pts || '/' || gp || '/' || step || '/' || lp || '/' || public.lag2_uke_step(pts) from public.lag2_uke where lag = %d and w = %d" % (l1, w)),
                         sql("select public.lag2_help_gp_of('%s', %d, %d) || '/' || public.lag2_help_gp_of('%s', %d, %d) || '/' || public.lag2_help_gp(%d, %d)" % (V['B']['sub'], l1, w, V['C']['sub'], l1, w, l1, w))]
            ua = (j2("select public.lag2_avtale_get()", V['B']) or {}).get('uke') or {}; HP['ukeGet'] = [ua.get('pts'), ua.get('gp'), ua.get('gp_me'), ua.get('step')]
            # the ceiling of the week is the giver's, not the lag's: D has given two parts in this lag, and of ten more in another lag only eight count there
            sql("insert into public.lag2_help_ledger (help, lag, giver, taker, kind, qty, kr, w, at) select null, %d, '%s', '%s', 'bot', 600, 600, %d, now() - interval '3 days' from generate_series(1, 10)" % (l2, V['D']['sub'], V['X']['sub'], w))
            HP['ukeLag'] = sql("select public.lag2_help_gp_of('%s', %d, %d) || '/' || public.lag2_help_gp_of('%s', %d, %d)" % (V['D']['sub'], l1, w, V['D']['sub'], l2, w))
            # a mark shared goes to the new lag: her lag sees it, another lag does not, and the old harbour club's list is as it was
            HP['mark'] = [t2("select public.lag2_mark_share(100::real, 200::real, 50, 'garn', null, null, null)", V['A']), t2("select public.lag2_mark_share(100::real, 200::real, 50, 'garn', null, null, null)", V['H']),
                          [(x['scope'], x['from']) for x in j2("select public.lag2_marks_get()", V['B'])], j2("select public.lag2_marks_get()", V['X']), j2("select public.marks_get()", V['B'])]
            # a call for a tow from a member is seen by her lag, wherever she lies; not by another lag
            sql("select public.tow_ask(100::real, 200::real)", V['A'], 'authenticated')
            HP['tow'] = [[(x['user']) for x in j2("select public.lag2_tows()", V['B'])], j2("select public.lag2_tows()", V['X']), j2("select public.lag2_tows()", V['A']), j2("select public.lag2_tows()", V['H'])]
            sql("delete from public.tows where needer = '%s'" % V['A']['sub'])
            HP['shut'] = [sql(q, V['A'], 'authenticated', expect_err=True)[0] for q in ("select * from public.lag2_help", "select * from public.lag2_help_ledger", "select public.lag2_help_gp(%d, %d)" % (l1, w),
                          "select public.lag2_help_ok('x')", "select public.lag2_help_qty('is')", "select public.admin_lag2_help()", "insert into public.lag2_help_ledger (taker, kind, qty, kr, w) values ('%s', 'is', 200, 300, 1)" % V['A']['sub'])]
            HP['anon'] = [sql(q, {'role': 'anon'}, 'anon', expect_err=True)[0] for q in ("select public.lag2_help_ask('is')", "select public.lag2_help_get()", "select public.lag2_help_give(1, '')", "select public.lag2_tows()")]
            ad = json.loads(sql("select public.admin_lag2_help(3)", AD2, 'authenticated')); HP['admin'] = [len(ad), ad[0]['asks'] >= 4, ad[0]['parts'] >= 10, ad[0]['hour'] >= 1]
            n0 = lambda: sql("select (select count(*) from public.lag2_help) || '/' || (select count(*) from public.lag2_help_ledger) || '/' || (select coalesce(sum(gp), 0) from public.lag2_uke)")
            n1 = n0(); HP['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', HF).returncode, n0() == n1] if HELPON else None
            sql("delete from public.landings where port = 'hpkai'"); sql("delete from public.lag2 where id in (%d, %d)" % (l1, l2))
            HP['kept'] = sql("select count(*) from public.lag2_help_ledger where taker = '%s' and lag is null" % V['A']['sub'])
            # (her asks of the day stand when the lag is gone, so ending a lag gives no new asks, and the parts given to them are still known to the givers)
            HP['keptAsk'] = [int(sql("select count(*) from public.lag2_help where player_id = '%s' and lag is null" % V['A']['sub'])) >= 3, hA in (j2("select public.lag2_help_get()", V['B']).get('gave') or [])]
        except Exception as e: HP['err'] = str(e)[:400]
        print(ok(HP.get('rule') == '200/20/600/null/300/400/600/4000/3/3/10/0/2/20/20'),
              'fiskarlag 2 be laget: one part is 200 kg of ice, 20 kg of bait or mending worth 600 kr; a member gets 4 000 kr of value in a day at the most; three asks a day, three parts an ask, ten parts a day from one giver; 2 points a part and 20 a week', HP.get('rule'), HP.get('err'))
        print(ok(HP.get('ask') == ['ok', 'open', 'bad', 'ok', 'lag', 'no'] and HP.get('max') == ['ok', 'max', '3']),
              'fiskarlag 2 be laget: a member asks for ice, bait or mending and nothing else, one ask of each at a time; the fourth ask in a day is refused on the server; one in no lag and a guest cannot ask', json.dumps({k: HP.get(k) for k in ('ask', 'max')}))
        print(ok(HP.get('give') == ['ok', 'again', 'self', 'no', 'ok', 'ok', 'full', 'gone'] and HP.get('row') is True and HP.get('bait') == ['bad', 'bad', 'ok', 'sild:20:400']),
              'fiskarlag 2 be laget: three other members of her lag give one part each, the amount and the value written by the server; not twice from one, not from herself, not from another lag, not a fourth; bait is one of the game\'s baits', json.dumps({k: HP.get(k) for k in ('give', 'row', 'bait')}))
        print(ok(HP.get('ten') == ['ok'] * 8 + ['max'] and HP.get('tenN') == '10' and HP.get('tenNext') == 'ok'),
              'fiskarlag 2 be laget: the eleventh part from one giver in a day is refused on the server, and a day later she gives again', json.dumps({k: HP.get(k) for k in ('ten', 'tenN', 'tenNext')}))
        print(ok(HP.get('cap') == ['ok', 'ok', 'ok', 'ok', 'cap', '3700']),
              'fiskarlag 2 be laget: the part that would take the one who asks over 4 000 kr of value in a day is refused, also when it comes from a new giver to a new ask (two accounts make no more than the ceiling)', HP.get('cap'))
        print(ok(HP.get('claim') == [True, 8, True, [('agn', 20, 'sild'), ('bot', 600, ''), ('is', 200, '')], True, 'ok', False, 'ok', 'ok', '0']),
              'fiskarlag 2 be laget: the parts are fetched in two steps: the same rows until the game says they are in the save, then nothing; said twice is the same; nobody marks another\'s rows', HP.get('claim'))
        print(ok(HP.get('thank') == ['no', 'ok', 'ok', [('Hp_Aelper', 'is')]] and HP.get('out') == ['no', 'no', 'gone', False, 'no'] and HP.get('outClaim') == [False, 0, True] and HP.get('left') == 'gone'),
              'fiskarlag 2 be laget: «Takk» comes from the one who got the part, once; an account out of what is shared neither asks, gives nor gets and her ask is not shown; a guest gives nothing; one who has left the lag gets no more', json.dumps({k: HP.get(k) for k in ('thank', 'out', 'outClaim', 'left')}))
        print(ok((HP.get('get') or [None])[:11] == [{'asks': 0, 'gifts': 10, 'kr': 300}, 0, 20, (0, 8), (11, 0), 8, 0, {'is': 200, 'agn': 20, 'bot': 600}, 4000, True, {'lag': False, 'due': {'n': 0, 'upto': 0}, 'gave': []}]),
              'fiskarlag 2 be laget: the app\'s answer has what she has left of the day (asks, parts to give, value to get), her points, given and got for each member this week, and the asks she has given to', HP.get('get'))
        print(ok(HP.get('sig') == 'lag2_help_ask(p_kind text) lag2_help_claim(p_after bigint) lag2_help_done(p_upto bigint) lag2_help_get() lag2_help_give(p_id bigint, p_sub text) lag2_help_thank(p_id bigint)' and HP.get('kr') is True),
              'fiskarlag 2 be laget: no function a player can call takes an amount, a gear or a boat (a kind, an ask, a bait and a row are all), and the bonus, the broker\'s ledger, the saves, the grants and the landings are untouched by asking, giving and fetching', json.dumps({k: HP.get(k) for k in ('sig', 'kr')}))
        print(ok(HP.get('uke') == ['295/30/1/295/0', '20/6/30'] and HP.get('ukeGet') == [295, 30, 20, 1] and HP.get('ukeLag') == '4/16'),
              'fiskarlag 2 be laget: the giver gets 2 points a part and 20 a week at the most, counted in the step of the lag\'s week (295 landed points and 30 given reach the first step) and not in the lag\'s points or the league points', json.dumps({k: HP.get(k) for k in ('uke', 'ukeGet', 'ukeLag')}))
        print(ok(HP.get('mark') == ['ok', 'nolag', [('l', 'Hp_Aelper')], [], []] and HP.get('tow') == [['Hp_Aelper'], [], [], []]),
              'fiskarlag 2 be laget: a catch mark shared goes to the new lag and no other, and the old harbour club\'s list is as it was; a member\'s call for a tow is seen by her lag, not by another and not by herself', json.dumps({k: HP.get(k) for k in ('mark', 'tow')}))
        print(ok(HP.get('shut') == [True] * 7 and HP.get('anon') == [True] * 4 and HP.get('admin') == [3, True, True, True] and HP.get('rerun') == [0, True] and HP.get('again', 0) == 0 and int(HP.get('kept') or 0) >= 8 and HP.get('keptAsk') == [True, True]),
              'fiskarlag 2 be laget: the tables and the helpers are closed and nobody writes a part in; one not signed in calls nothing; only the admin reads the days; the file runs twice with nothing changed; the parts stay hers when the lag is gone', json.dumps({k: HP.get(k) for k in ('shut', 'anon', 'admin', 'rerun', 'again', 'kept', 'keptAsk')}))
        # Fiskarlag 2 FL8 (steg 206, 20261208080000_lag2_fadder.sql; Jonas 08.12.2026: «Heder og ukepoeng», «Alle deler, modus styrer»,
        # «Bare haker, med beskjed»): the link into a lag and the fadder. Every member has a link; an open lag lets the new one in, a
        # lag by request takes it as a request unless the formann or the board shared it, and a closed lag takes only theirs. A guest
        # and one who is in a lag stay where they are. The gift of a recruitment is 5 points in the step of the lag's week, when the
        # new account (under 14 days) has a landing, five a week per recruiter: the sixth is refused, also after the lag has ended or
        # the new account is deleted. A member with ten years takes apprentices; a new member gets a fadder; a chapter with all seven
        # milestones (and a landing the server sees) gives the fadder one event, once; the ticks are not kept while the apprentice has
        # turned it off. The first ice and bait go through the ledger of «Be laget», fetched in two steps, within its ceilings. No
        # kroner move. SQL_FAD=0 leaves the file out, to see the checks red without it. (Be laget's checks above ran their file
        # again, and with it the old body of lag2_help_gp: this file again first.)
        FD = {}
        try:
            FF = os.path.join(ROOT, 'supabase', 'migrations', '20261208080000_lag2_fadder.sql')
            if FADON: FD['again'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', FF).returncode
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            NEW = ['N%d' % i for i in range(1, 10)] + ['F%d' % i for i in range(1, 8)] + ['L1', 'L2', 'L3', 'L4']
            V = {k: {'sub': 'user_01FD' + k, 'role': 'authenticated'} for k in ['A', 'B', 'C', 'X', 'H', 'O'] + NEW}
            for k in V: sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('Fd_%s%s')" % (k, 'adder'), V[k], 'authenticated')
            GQ = {'sub': '9a1c2a3e-0000-4000-8000-0000000000f8', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", GQ, 'authenticated')
            sid = lambda k: V[k]['sub']; pub = lambda k: sql("select left(md5('dsb' || '%s'), 10)" % sid(k))
            # (the old hands: made long ago, A and B with eleven years of sea time; the new ones were made now)
            sql("update public.players set created_at = now() - interval '90 days' where id in (%s)" % ','.join("'%s'" % sid(k) for k in 'ABCXHO'))
            sql("update public.players set fs = 30000 where id in ('%s', '%s')" % (sid('A'), sid('B')))
            l1 = j2("select public.lag2_create('Fadderlaget')", V['A'])['id']
            for k in 'BC': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Nabofjorden')", V['X'])['id']
            w = int(sql("select public.lag2_w()"))
            sql("update public.lag2_members set at = public.lag2_w_from(%d) - interval '30 days' where lag in (%d, %d)" % (w, l1, l2))
            mon = lambda: sql("select (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.broker_ledger) || '/' || (select count(*) from public.saves) || '/' || (select count(*) from public.grants) || '/' || (select count(*) from public.landings where port <> 'fdkai')")
            m0 = mon()
            FD['rule'] = sql("select concat_ws('/', public.lag2_fad_max('vpts'), public.lag2_fad_max('vweek'), public.lag2_fad_max('fpts'), public.lag2_fad_max('fweek'), public.lag2_fad_max('lag'), public.lag2_fad_max('years'), public.lag2_fad_max('cap'), public.lag2_fad_max('new'), "
                             "public.lag2_ach_ch('land'), public.lag2_ach_ch('storm'), public.lag2_ach_ch('big'), coalesce(public.lag2_ach_ch('kroner')::text, 'null'))")
            lenke = lambda k: j2("select public.lag2_lenke_get()", V[k]); claim = lambda k, c: t2("select public.lag2_lenke_claim('%s')" % c, V[k])
            inlag = lambda k: sql("select coalesce((select lag::text from public.lag2_members where player_id = '%s'), '-')" % sid(k))
            land = lambda k: sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', now(), 0, 2026, 'fdkai', 'sei', 50, 500)" % sid(k))
            # the link: one code per member, the same each time; not for one in no lag or a guest
            cA = lenke('A'); cB = lenke('B')
            FD['lenke'] = [cA.get('ok'), cB.get('ok'), bool(re.match(r'^[0-9a-f]{10}$', cB.get('code') or '')), cA.get('code') != cB.get('code'), lenke('B').get('code') == cB.get('code'), cB.get('direct'), cB.get('max'),
                           lenke('H').get('ok'), (json.loads(sql("select public.lag2_lenke_get()", GQ, 'authenticated') or 'null') or {}).get('ok')]
            cA = cA['code']; cB = cB['code']
            # an open lag: the new one is in; a second time, her own link, a link that is not, a guest, and one in another lag change nothing
            FD['open'] = [claim('N1', cB), inlag('N1') == str(l1), claim('N1', cB), claim('B', cB), claim('N2', '0123456789'), claim('N2', 'DROP TABLE x'), t2("select public.lag2_lenke_claim('%s')" % cB, GQ),
                          sql("select count(*) from public.lag2_members where player_id = '%s'" % GQ['sub']), claim('X', cB), inlag('X') == str(l2)]
            # by request: a member's link is a request, the formann's lets in. Closed: a member's link is refused, the formann's lets in
            t2("select public.lag2_set(null, 'ask')", V['A'])
            FD['ask'] = [lenke('B').get('direct'), lenke('A').get('direct'), claim('N2', cB), inlag('N2'), sql("select kind from public.lag2_req where lag = %d and player_id = '%s'" % (l1, sid('N2'))), claim('N3', cA), inlag('N3') == str(l1)]
            t2("select public.lag2_set(null, 'closed')", V['A'])
            FD['closed'] = [claim('N4', cB), inlag('N4'), claim('N4', cA), inlag('N4') == str(l1)]
            t2("select public.lag2_set(null, 'open')", V['A'])
            # the one who shared it has left: the link is dead; the lag ended: no such link
            cC = lenke('C')['code']; t2("select public.lag2_leave()", V['C']); cX = lenke('X')['code']
            FD['gone'] = [claim('N5', cC), inlag('N5')]
            # the gift: nothing before the new one has a landing; then 5 points to the recruiter in the lag, once
            gp = lambda k, l=None: int(sql("select public.lag2_fad_gp_of('%s', %d, %d)" % (sid(k), l or l1, w)))
            lgp = lambda l=None: int(sql("select public.lag2_fad_gp(%d, %d)" % (l or l1, w)))
            g0 = gp('B'); land('N1'); j2("select public.lag2_fadder_get()", V['N1']); g1 = gp('B'); j2("select public.lag2_fadder_get()", V['N1'])
            FD['gift'] = [g0, g1, gp('B'), sql("select (counted_at is not null) || '/' || w || '/' || over from public.lag2_verv where friend = '%s'" % sid('N1')) == 'true/%d/false' % w]
            # an account that is not new comes in by the link, with no gift; N2 (who only asked) has a row that waits
            land('O'); FD['old'] = [claim('O', cB), inlag('O') == str(l1), sql("select count(*) from public.lag2_verv where friend = '%s'" % sid('O')), sql("select count(*) from public.lag2_verv where friend = '%s' and counted_at is null" % sid('N2'))]
            # five a week: F1-F4 make five with N1, and the sixth (F5) is refused on the server
            for k in ('F1', 'F2', 'F3', 'F4', 'F5'): land(k)
            FD['five'] = [[claim(k, cB) for k in ('F1', 'F2', 'F3', 'F4', 'F5')], gp('B'), sql("select count(*) filter (where counted_at is not null) || '/' || count(*) filter (where over) from public.lag2_verv where who = '%s' and w = %d" % (sid('B'), w)),
                          sql("select (counted_at is null) || '/' || over from public.lag2_verv where friend = '%s'" % sid('F5')), inlag('F5') == str(l1), j2("select public.lag2_fadder_get()", V['B'])['verv']['week']]
            # the points count in the step of the week: 295 landed and 25 of recruitment reach the first step; not in pts or the league points
            for k, kg in (('A', 2500), ('B', 2500), ('N3', 2375)):
                sql("insert into public.landings (player_id, at, gh, y, port, sp, kg, kr) values ('%s', public.lag2_w_from(%d) + interval '1 hour', 0, 2026, 'fdkai', 'sei', %d, 1000)" % (sid(k), w, kg))
            sql("update public.landings set at = public.lag2_w_from(%d) - interval '30 days' where port = 'fdkai' and kg = 50" % w)   # (the small landings that made the gifts due are not of this week)
            sql("update public.lag2_members set at = public.lag2_w_from(%d) - interval '30 days' where lag = %d" % (w, l1)); sql("delete from public.lag2_uke_m where w = %d and player_id in (select player_id from public.lag2_members where lag = %d)" % (w, l1))
            sql("select public.lag2_uke_count(%d, %d)" % (l1, w))
            FD['uke'] = [sql("select gp || '/' || step || '/' || public.lag2_uke_step(pts) || '/' || (pts < 300) from public.lag2_uke where lag = %d and w = %d" % (l1, w)), sql("select public.lag2_help_gp(%d, %d)" % (l1, w)),
                         ((j2("select public.lag2_avtale_get()", V['B']) or {}).get('uke') or {}).get('gp')]
            # a recruiter out of what is shared counts nothing while she is so; one who leaves the lag takes no points with her
            cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'")
            sql("select public.cheat_flag('%s', 'cash', 1, '{}'::jsonb)" % sid('B')); FD['out'] = [gp('B'), lgp()]
            sql("delete from public.cheat_flags where player_id = '%s'" % sid('B')); sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false')); FD['out'] += [gp('B'), lgp()]
            # the lag gets 100 points a week of it at the most (rows written straight in for A)
            sql("insert into public.lag2_verv (who, lag, w, counted_at) select '%s', %d, %d, now() from generate_series(1, 25)" % (sid('A'), l1, w)); FD['lagcap'] = [gp('A'), lgp()]
            sql("delete from public.lag2_verv where who = '%s'" % sid('A'))
            # ---- the fadder ----
            fget = lambda k: j2("select public.lag2_fadder_get()", V[k]); fset = lambda k, on: t2("select public.lag2_fadder_set(%s)" % ('true' if on else 'false'), V[k])
            FD['set'] = [fset('N3', True), fset('H', True), t2("select public.lag2_fadder_set(true)", GQ), fget('B')['on'], fset('B', True), fget('B')['on'], fget('B')['years'] >= 10, fget('N3')['years']]
            # a new member gets the fadder of the lag: N3 and N1 (in the lag from before) when their games ask, L1 at the link; an old account none
            f1 = fget('N1').get('fadder') or {}; cl = claim('L1', cB); fL = fget('L1').get('fadder') or {}
            FD['assign'] = [f1.get('user'), f1.get('vis'), f1.get('gift'), cl, fL.get('user'), fget('O').get('fadder'), sql("select count(*) from public.lag2_laerling where fadder = '%s'" % sid('B'))]
            # the recruiter first when she takes apprentices: A turns it on, and the one who comes by her link gets her
            fset('A', True); claim('L2', cA); FD['mine'] = [(fget('L2').get('fadder') or {}).get('user'), (fget('N3').get('fadder') or {}).get('user')]
            # three at a time: B has three (N3, N1, L1), so the next two go to A, who then has three too (L2 was hers), and the one after gets none yet
            fa = [(fget(k).get('fadder') or {}).get('user') for k in ('N4', 'F1', 'F2')]
            FD['cap'] = [fa, sql("select count(*) from public.lag2_laerling where fadder = '%s'" % sid('B'))]
            # the milestones: the ids only; six of seven is no chapter, seven without a landing neither, with it one event, once
            CH0 = ['took', 'fish', 'land', 'own', 'l10', 'reg', 'sleep']; CH1 = ['equip', 'l20', 't1', 'yard', 'crew', 'plant2', 'storm']; CH2 = ['l25', 'gear', 'boat', 'l50', 't5', 'fs5', 'big']
            fid = lambda k: sql("select coalesce((select left(md5('dsb' || fadder), 10) from public.lag2_laerling where player_id = '%s'), '')" % sid(k))
            put = lambda k, ids, to=None: j2("select public.lag2_laer_put(array[%s]::text[], '%s')" % (','.join("'%s'" % x for x in ids), fid(k) if to is None else to), V[k])
            nev = lambda k: sql("select coalesce(string_agg(ch || ':' || pts, ',' order by ch), '') from public.lag2_fadder_ev where laerling = '%s'" % sid(k))
            p1 = put('L1', CH0[:6] + ['kroner', 'x']); e1 = nev('L1'); p2 = put('L1', CH0); e2 = nev('L1'); land('L1'); put('L1', CH0); e3 = nev('L1'); put('L1', CH0); e4 = nev('L1')
            bL = [x for x in fget('B')['laer'] if x['id'] == pub('L1')][0]
            FD['put'] = [p1, e1, p2.get('ok'), e2, e3, e4, sorted(bL['d']) == sorted(CH0), bL['ch'], bL['vis'], fget('B')['n'], put('O', CH0), put('H', CH0), json.loads(sql("select public.lag2_laer_put(array['took'], '')", GQ, 'authenticated'))]
            # a later chapter not before the one before it (N1 has a landing and no first chapter)
            put('N1', CH1 + CH2); FD['order'] = nev('N1')
            # turned off: the fadder sees no ticks, nothing is kept and no chapter comes; on again, it does
            v0 = t2("select public.lag2_laer_vis(false)", V['L1']); bL = [x for x in fget('B')['laer'] if x['id'] == pub('L1')][0]; bL['d'] = [bL['d'], bL['ch']]; po = put('L1', CH0 + CH1); eo = nev('L1'); dOff = sql("select coalesce(array_length(d, 1), 0) from public.lag2_laerling where player_id = '%s'" % sid('L1'))
            v1 = t2("select public.lag2_laer_vis(true)", V['L1']); put('L1', CH0 + CH1)
            FD['vis'] = [v0, bL['vis'], bL['d'], None, po, eo, dOff, v1, nev('L1'), t2("select public.lag2_laer_vis(false)", V['H'])]
            # three chapters a week count for a fadder: B has two, one more is written in, and the fourth gives honour and no points
            sql("insert into public.lag2_fadder_ev (laerling, ch, fadder, lag, w, pts) values (null, 0, '%s', %d, %d, true)" % (sid('B'), l1, w))
            put('L1', CH0 + CH1 + CH2); FD['week'] = [nev('L1'), fget('B')['n'], gp('B')]
            # the game says for which fadder its ticks are: for another nothing is kept; and when L2's fadder is no longer in her lag she gets a new one, who starts with no ticks
            dl = lambda k: sql("select coalesce(array_length(d, 1), 0) from public.lag2_laerling where player_id = '%s'" % sid(k))
            put('L2', CH0[:3]); t0 = put('L2', CH0[:5], '0000000000'); d0 = dl('L2')
            sql("update public.lag2_laerling set fadder = '%s' where player_id = '%s'" % (sid('H'), sid('L2'))); f2 = (fget('L2').get('fadder') or {}).get('user')
            FD['to'] = [t0, d0, dl('L2'), f2, put('L2', CH0[:3], pub('H')), put('L2', CH0[:3])]
            # (a request that came to nothing does not use up the one gift: N2 only asked by B's link; the formann's link takes the row over)
            FD['again2'] = [sql("select case when counted_at is null then 'asked' else 'x' end from public.lag2_verv where friend = '%s'" % sid('N2')), claim('N2', cA), sql("select who = '%s' from public.lag2_verv where friend = '%s'" % (sid('A'), sid('N2')))]
            # ---- the first ice and bait ----
            gift = lambda k, t, sub='sild': t2("select public.lag2_fadder_gift('%s', '%s')" % (pub(t), sub), V[k])
            led = lambda t: sql("select coalesce(string_agg(kind || ':' || qty || ':' || kr || ':' || sub || ':' || (help is null) || ':' || w, ',' order by id), '') from public.lag2_help_ledger where taker = '%s'" % sid(t))
            FD['gift1'] = [gift('B', 'L1', 'gull'), gift('A', 'L1'), gift('N3', 'L1'), gift('B', 'O'), gift('B', 'B'), t2("select public.lag2_fadder_gift('%s', 'sild')" % pub('L1'), GQ), led('L1'), gift('B', 'L1'), led('L1') == 'is:200:300::true:%d,agn:20:400:sild:true:%d' % (w, w), gift('B', 'L1'),
                           sql("select count(*) from public.lag2_help_ledger where taker = '%s'" % sid('L1')), fget('L1')['fadder']['gift'], fget('B')['gave'] == [pub('L1')]]
            # fetched in two steps, as every part of «Be laget»
            c1 = j2("select public.lag2_help_claim(0)", V['L1']); c2 = j2("select public.lag2_help_claim(0)", V['L1'])
            FD['claim'] = [c1.get('ok'), sorted((r['kind'], r['qty'], r['sub'], r['user']) for r in c1.get('rows') or []), c1 == c2, t2("select public.lag2_help_done(%d)" % c1.get('upto', 0), V['L1']), j2("select public.lag2_help_claim(0)", V['L1']).get('ok')]
            # within the ceilings of «Be laget»: the value of a day to the one who gets it (N1 has 3 400 kr), and the giver's ten parts of a day
            sql("insert into public.lag2_help_ledger (help, lag, giver, taker, kind, qty, kr, w) select null, %d, '%s', '%s', 'bot', 600, 850, %d from generate_series(1, 4)" % (l1, sid('A'), sid('N1'), w))
            gc = gift('B', 'N1'); sql("delete from public.lag2_help_ledger where taker = '%s'" % sid('N1'))
            sql("insert into public.lag2_help_ledger (help, lag, giver, taker, kind, qty, kr, w) select null, %d, '%s', '%s', 'bot', 600, 1, %d from generate_series(1, 7)" % (l1, sid('B'), sid('A'), w))
            gm = gift('B', 'N1'); sql("delete from public.lag2_help_ledger where taker = '%s'" % sid('A')); FD['ceil'] = [gc, gm, gift('B', 'N1')]
            # nothing of kroner, luck, gear or boats: no function takes an amount, and the tables of the kroner are as they were
            FD['sig'] = sql("select string_agg(p.proname || '(' || pg_get_function_identity_arguments(p.oid) || ')', ' ' order by p.proname) from pg_proc p join pg_namespace n on n.oid = p.pronamespace "
                            "where n.nspname = 'public' and (p.proname like 'lag2_lenke%' or p.proname like 'lag2_fadder%' or p.proname like 'lag2_laer%' or p.proname like 'lag2_verv%' or p.proname like 'lag2_fad\\_%') and has_function_privilege('authenticated', p.oid, 'execute')")
            FD['kr'] = mon() == m0
            FD['shut'] = [sql(q, V['A'], 'authenticated', expect_err=True)[0] for q in ("select * from public.lag2_lenke", "select * from public.lag2_verv", "select * from public.lag2_laerling", "select * from public.lag2_fadder_ev",
                          "select public.lag2_verv_check('%s')" % sid('F5'), "select public.lag2_laer_assign('%s')" % sid('O'), "select public.lag2_fad_gp(%d, %d)" % (l1, w), "select public.lag2_fad_max('vpts')", "select public.admin_lag2_fadder()",
                          "insert into public.lag2_verv (who, lag, w, counted_at) values ('%s', %d, %d, now())" % (sid('A'), l1, w), "update public.lag2_members set fadder = true where player_id = '%s'" % sid('N3'))]
            FD['anon'] = [sql(q, {'role': 'anon'}, 'anon', expect_err=True)[0] for q in ("select public.lag2_lenke_get()", "select public.lag2_lenke_claim('%s')" % cB, "select public.lag2_fadder_get()", "select public.lag2_laer_put(array['took'], '')", "select public.lag2_fadder_set(true)")]
            ad = json.loads(sql("select public.admin_lag2_fadder(3)", AD2, 'authenticated')); FD['admin'] = [len(ad), ad[0]['links'] >= 8, ad[0]['counted'] >= 5, ad[0]['over'] >= 1, ad[0]['laer'] >= 4, ad[0]['ch'] >= 3, ad[0]['gifts'] >= 2]
            n0 = lambda: sql("select (select count(*) from public.lag2_lenke) || '/' || (select count(*) from public.lag2_verv) || '/' || (select count(*) from public.lag2_laerling) || '/' || (select count(*) from public.lag2_fadder_ev) || '/' || (select count(*) from public.lag2_members where fadder)")
            n1 = n0(); FD['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', FF).returncode, n0() == n1] if FADON else None
            # the ways past the five a week: a new account deleted, the recruiter in a new lag, the lag ended. The week's count stands
            sql("delete from public.players where id = '%s'" % sid('F1'))
            FD['kept'] = [sql("select count(*) filter (where counted_at is not null) || '/' || count(*) filter (where friend is null) from public.lag2_verv where who = '%s' and w = %d" % (sid('B'), w))]
            t2("select public.lag2_leave()", V['B']); FD['kept'] += [gp('B'), lgp()]
            l3 = j2("select public.lag2_create('Nyttforsok')", V['B'])['id']; c3 = lenke('B')['code']; land('F6'); r6 = claim('F6', c3)
            FD['kept'] += [r6, gp('B', l3), sql("select over from public.lag2_verv where friend = '%s'" % sid('F6')), claim('F7', cB)]
            sql("delete from public.lag2 where id = %d" % l1)
            FD['kept'] += [sql("select count(*) from public.lag2_verv where who = '%s' and w = %d and lag is null and counted_at is not null" % (sid('B'), w)), sql("select count(*) from public.lag2_lenke where lag = %d" % l1), claim('N5', cA)]
            sql("delete from public.landings where port = 'fdkai'"); sql("delete from public.lag2 where id in (%d, %d)" % (l2, l3))
        except Exception as e: FD['err'] = str(e)[:500]
        print(ok(FD.get('rule') == '5/5/5/3/100/10/3/14/0/1/2/null'),
              'fiskarlag 2 fadder og verving: a recruitment gives 5 points and five count a week; an apprentice\'s chapter gives 5 and three count a week; a lag gets 100 a week at the most; a fadder has ten years, three apprentices at a time; an account is new for 14 days', FD.get('rule'), FD.get('err'))
        print(ok(FD.get('lenke') == [True, True, True, True, True, True, 5, False, False] and FD.get('open') == ['ok', True, 'in', 'self', 'unknown', 'unknown', 'guest', '0', 'in', True]),
              'fiskarlag 2 fadder og verving: every member has a link of her own, the same each time; the new one who hands it in is in the open lag; a guest is not put in the lag, and one who is in a lag stays where she is', json.dumps({k: FD.get(k) for k in ('lenke', 'open')}))
        print(ok(FD.get('ask') == [False, True, 'asked', '-', 'ask', 'ok', True] and FD.get('closed') == ['closed', '-', 'ok', True] and FD.get('gone') == ['gone', '-']),
              'fiskarlag 2 fadder og verving: in a lag by request a member\'s link is a request and the formann\'s lets in; a closed lag takes only the formann\'s and the board\'s; the link of one who has left the lag is dead', json.dumps({k: FD.get(k) for k in ('ask', 'closed', 'gone')}))
        print(ok(FD.get('gift') == [0, 5, 5, True] and FD.get('old') == ['ok', True, '0', '1']),
              'fiskarlag 2 fadder og verving: the gift comes when the new account has a landing the server sees, 5 points to the recruiter, once; an account that is not new comes in with no gift', json.dumps({k: FD.get(k) for k in ('gift', 'old')}))
        print(ok(FD.get('five') == [['ok'] * 5, 25, '5/1', 'true/true', True, 5]),
              'fiskarlag 2 fadder og verving: the sixth gift of a recruitment in a week is refused on the server (the new one is in the lag all the same)', FD.get('five'))
        print(ok(FD.get('uke') == ['25/1/0/true', '25', 25] and FD.get('out') == [0, 0, 25, 25] and FD.get('lagcap') == [125, 100]),
              'fiskarlag 2 fadder og verving: the points count in the step of the lag\'s week (295 landed and 25 reach the first step) and not in the lag\'s points; a recruiter out of what is shared counts nothing; a lag gets 100 a week at the most', json.dumps({k: FD.get(k) for k in ('uke', 'out', 'lagcap')}))
        print(ok(FD.get('set') == ['years', 'lag', 'no', False, 'ok', True, True, 0] and FD.get('assign') == ['Fd_Badder', True, False, 'ok', 'Fd_Badder', None, '3'] and FD.get('mine') == ['Fd_Aadder', 'Fd_Badder']
                 and FD.get('cap') == [['Fd_Aadder', 'Fd_Aadder', None], '3']),
              'fiskarlag 2 fadder og verving: only a member with ten years of sea time (the server\'s) takes apprentices; a new member gets a fadder, the one who recruited her first, and keeps the one she has; an old account gets none; three apprentices at a time, and none when every fadder has three', json.dumps({k: FD.get(k) for k in ('set', 'assign', 'mine', 'cap')}))
        print(ok(FD.get('put') == [{'ok': True, 'vis': True}, '', True, '', '0:true', '0:true', True, [0], True, 1, {'ok': False}, {'ok': False}, {'ok': False}] and FD.get('order') == ''),
              'fiskarlag 2 fadder og verving: the fadder gets one event when the apprentice has all seven of the first chapter and the server sees a landing, once however often it is said; six of seven, no landing, a later chapter first, an old account and a guest give none', json.dumps({k: FD.get(k) for k in ('put', 'order')}))
        print(ok(FD.get('vis') == ['ok', False, [[], []], None, {'ok': True, 'vis': False}, '0:true', '0', 'ok', '0:true,1:true', 'no'] and FD.get('to') == [{'ok': False}, '3', '0', 'Fd_Aadder', {'ok': False}, {'ok': True, 'vis': True}] and FD.get('again2') == ['asked', 'ok', 't'] and FD.get('week') == ['0:true,1:true,2:false', 4, 40]),
              'fiskarlag 2 fadder og verving: the fadder sees the ticks only, and neither ticks nor chapters when the apprentice has turned it off (nothing is kept and no chapter comes then); a fadder she got since her game last told her gets nothing, and starts with no ticks; a request that came to nothing does not use up the one gift; the fourth chapter of a week gives honour and no points', json.dumps({k: FD.get(k) for k in ('vis', 'week', 'to', 'again2')}))
        print(ok(FD.get('gift1') == ['bad', 'gone', 'gone', 'gone', 'gone', 'no', '', 'ok', True, 'again', '2', True, True] and (FD.get('claim') or [None])[0] is True and (FD.get('claim') or [0, 0])[1] == [('agn', 20, 'sild', 'Fd_Badder'), ('is', 200, '', 'Fd_Badder')] and (FD.get('claim') or [])[2:] == [True, 'ok', False]
                 and FD.get('ceil') == ['cap', 'max', 'ok']),
              'fiskarlag 2 fadder og verving: the apprentice gets the first ice and bait from her fadder and no one else, once, written in the ledger of «Be laget» by the server and fetched in two steps; within the day\'s value to her and the giver\'s ten parts', json.dumps({k: FD.get(k) for k in ('gift1', 'claim', 'ceil')}))
        print(ok(FD.get('sig') == 'lag2_fadder_get() lag2_fadder_gift(p_target text, p_sub text) lag2_fadder_set(p_on boolean) lag2_laer_put(p_d text[], p_to text) lag2_laer_vis(p_on boolean) lag2_lenke_claim(p_code text) lag2_lenke_get()' and FD.get('kr') is True),
              'fiskarlag 2 fadder og verving: no function a player can call takes an amount (a code, a switch, the ids of milestones, an apprentice and a bait are all), and the bonus, the broker\'s ledger, the saves, the grants and the landings are untouched', json.dumps({k: FD.get(k) for k in ('sig', 'kr')}))
        print(ok(FD.get('kept') == ['5/1', 0, 0, 'ok', 0, 't', 'unknown', '5', '0', 'unknown']),
              'fiskarlag 2 fadder og verving: the five a week hold when a new account is deleted, when the recruiter founds a new lag (the sixth is still refused) and when the lag ends; a link to a lag that is gone is no link', FD.get('kept'))
        print(ok(FD.get('shut') == [True] * 11 and FD.get('anon') == [True] * 5 and FD.get('admin') == [3, True, True, True, True, True, True] and FD.get('rerun') == [0, True] and FD.get('again', 0) == 0),
              'fiskarlag 2 fadder og verving: the tables and the helpers are closed and nobody writes a gift in; one not signed in calls nothing; only the admin reads the days; the file runs twice with nothing changed', json.dumps({k: FD.get(k) for k in ('shut', 'anon', 'admin', 'rerun', 'again')}))
        # Fiskarlag 2, the rest of FL2 (steg 208, 20261208095000_lag2_pos.sql; Jonas 08.12.2026: «Ja, i alle lag»): the members of a lag see
        # where each other's boats last lay, also with the game closed: the name, the boat and the place, nothing else; never her own, never a
        # member of another lag, one in no lag, a guest or one not signed in; a member out of what is shared is not shown; a boat not
        # reported for thirty days is not shown; one who leaves is gone at once. SQL_POS=0 leaves the file out.
        PO = {}
        try:
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            V = {k: {'sub': 'user_01PO' + k, 'role': 'authenticated'} for k in 'ABCDEH'}
            for k in V: sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('Po_%s%s')" % (k, 'sisjon'), V[k], 'authenticated')
            GQ = {'sub': '9a1c2a3e-0000-4000-8000-0000000000f9', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", GQ, 'authenticated')
            l1 = j2("select public.lag2_create('Plasslaget')", V['A'])['id']
            for k in 'BDE': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Andrelaget')", V['C'])['id']
            for i, k in enumerate('ABCE'): sql("select public.pos_put(%d::real, %d::real, 0::real, 0::real, 'port', 'Skute%s', 'trebat')" % (100 + i, 200 + i, k), V[k], 'authenticated')
            sql("update public.presence set at = now() - interval '3 hours' where player_id = '%s'" % V['B']['sub'])
            pos = lambda k: j2("select public.lag2_pos()", V[k]); nm = lambda r: sorted(x['user'] for x in r)
            a = pos('A'); b = [x for x in a if x['user'] == 'Po_Bsisjon']
            PO['see'] = [nm(a), nm(pos('B')), sorted(b[0].keys()) if b else None, [b[0]['boat'], b[0]['x'], b[0]['y'], b[0]['on'], b[0]['days']] if b else None, sorted((x['user'], x['on']) for x in a)]
            PO['not'] = [pos('C'), pos('H'), json.loads(sql("select public.lag2_pos()", GQ, 'authenticated')), sql("select public.lag2_pos()", {'role': 'anon'}, 'anon', expect_err=True)[0]]
            cw = sql("select v::text from public.world_cfg where k = 'cheat_on'"); sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'"); sql("select public.cheat_flag('%s', 'cash', 1, '{}'::jsonb)" % V['E']['sub'])
            PO['out'] = nm(pos('A')); sql("delete from public.cheat_flags where player_id = '%s'" % V['E']['sub']); sql("update public.world_cfg set v = '%s'::jsonb where k = 'cheat_on'" % (cw or 'false'))
            sql("update public.presence set at = now() - interval '31 days' where player_id = '%s'" % V['E']['sub']); PO['old'] = nm(pos('A')); sql("update public.presence set at = now() - interval '50 hours' where player_id = '%s'" % V['B']['sub']); PO['days'] = [x['days'] for x in pos('A')]
            t2("select public.lag2_leave()", V['B']); PO['left'] = [nm(pos('A')), pos('B')]
            PF = os.path.join(ROOT, 'supabase', 'migrations', '20261208095000_lag2_pos.sql'); PO['rerun'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', PF).returncode if os.environ.get('SQL_POS') != '0' else None
            sql("delete from public.lag2 where id in (%d, %d)" % (l1, l2))
        except Exception as e: PO['err'] = str(e)[:300]
        print(ok(PO.get('see') == [['Po_Bsisjon', 'Po_Esisjon'], ['Po_Asisjon', 'Po_Esisjon'], ['boat', 'days', 'id', 'on', 'user', 'x', 'y'], ['SkuteB', 101, 201, False, 0], [('Po_Bsisjon', False), ('Po_Esisjon', True)]] and PO.get('not') == [[], [], [], True]),
              'fiskarlag 2 medlemmene i kartet: the members of a lag get where each other\'s boats last lay (the name, the boat, the place, whether she is in the game now and else the whole days since, never the hour, and nothing else), not her own and not one with no boat reported; another lag, one in no lag and a guest get nothing, and one not signed in is refused', json.dumps({k: PO.get(k) for k in ('see', 'not')}), PO.get('err'))
        print(ok(PO.get('out') == ['Po_Bsisjon'] and PO.get('old') == ['Po_Bsisjon'] and PO.get('days') == [2] and PO.get('left') == [[], []] and PO.get('rerun') == 0),
              'fiskarlag 2 medlemmene i kartet: a member out of what is shared is not shown, nor a boat not reported for thirty days; one who leaves the lag is gone at once and gets nothing; the file runs twice', json.dumps({k: PO.get(k) for k in ('out', 'old', 'days', 'left', 'rerun')}))
        # Fiskarlag 2, the rest of FL4b (steg 209, 20261208100000_lag2_kvote.sql; Jonas 08.12.2026: «Medlemmet slår det på»): the lag's
        # quotas. Nothing of a member is shown before she has turned it on, and it is forgotten when she turns it off; the lag sees the
        # ones who show theirs and the sum; only rows the game makes are taken (a species, kilos left and the limit, eight at the most);
        # another lag, one in no lag and a guest see and show nothing; one who leaves is not shown. No kroner. SQL_KVL=0 leaves the file out.
        KQ = {}
        try:
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            V = {k: {'sub': 'user_01KQ' + k, 'role': 'authenticated'} for k in 'ABCDH'}
            for k in V: sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('Kq_%s%s')" % (k, 'voten'), V[k], 'authenticated')
            GQ = {'sub': '9a1c2a3e-0000-4000-8000-0000000000fa', 'role': 'authenticated', 'is_anonymous': True}; sql("select public.tm_hello('{}')", GQ, 'authenticated')
            l1 = j2("select public.lag2_create('Kvotelaget')", V['A'])['id']
            for k in 'BD': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Utenforlaget')", V['C'])['id']
            put = lambda k, rows: t2("select public.lag2_kvote_put('%s'::jsonb)" % json.dumps(rows), V[k]); get = lambda k: j2("select public.lag2_kvote_get()", V[k])
            mon = lambda: sql("select (select count(*) from public.lag2_pay) || '/' || (select count(*) from public.broker_ledger) || '/' || (select count(*) from public.saves) || '/' || (select count(*) from public.grants) || '/' || (select count(*) from public.landings)"); m0 = mon()
            g0 = get('A'); KQ['off'] = [g0['lag'], g0['on'], g0['rows'], g0['sum']]
            KQ['put'] = [put('A', [{'sp': 'torsk', 'left': 1200.4, 'limit': 5000}, {'sp': 'hyse', 'left': 300, 'limit': 800}]), put('B', [{'sp': 'torsk', 'left': 800, 'limit': 3000}])]
            gA = get('A'); gB = get('B'); gD = get('D')
            KQ['see'] = [gA['on'], gD['on'], [(x['user'], x['me'], x['days'], [(r['sp'], r['left'], r['limit']) for r in x['q']]) for x in gD['rows']], gD['sum'], sorted(gA['rows'][0].keys()), gA['rows'][0]['me'], gB['rows'][0]['user']]
            KQ['bad'] = [put('A', [{'sp': 'torsk', 'left': -1, 'limit': 5}]), put('A', [{'sp': 'TORSK;drop', 'left': 1, 'limit': 5}]), put('A', [{'sp': 'torsk', 'left': 'mye', 'limit': 5}]), put('A', [{'sp': 'torsk', 'left': 1, 'limit': 5, 'kr': 99}] * 9),
                         t2("select public.lag2_kvote_put('{\"sp\":\"torsk\"}'::jsonb)", V['A']), put('A', [{'sp': 'torsk', 'left': 99999999, 'limit': 5}]), put('H', [{'sp': 'torsk', 'left': 1, 'limit': 5}]), t2("select public.lag2_kvote_put('[]'::jsonb)", GQ),
                         [(r['sp'], r['left']) for r in get('A')['rows'][0]['q']]]
            # (a key the game does not make is not kept)
            put('A', [{'sp': 'torsk', 'left': 1200, 'limit': 5000, 'kr': 99, 'navn': 'x'}]); KQ['keys'] = sorted(get('A')['rows'][0]['q'][0].keys())
            KQ['not'] = [get('C'), get('H'), json.loads(sql("select public.lag2_kvote_get()", GQ, 'authenticated')), sql("select public.lag2_kvote_get()", {'role': 'anon'}, 'anon', expect_err=True)[0],
                         sql("select * from public.lag2_kvote", V['A'], 'authenticated', expect_err=True)[0]]
            # fourteen days old is not shown; turned off is forgotten at once; one who leaves is not shown, and her row goes
            sql("update public.lag2_kvote set at = now() - interval '15 days' where player_id = '%s'" % V['B']['sub']); KQ['old'] = [[x['user'] for x in get('D')['rows']], get('D')['sum'].get('torsk', {}).get('n')]
            KQ['offNow'] = [t2("select public.lag2_kvote_off()", V['A']), get('A')['on'], get('D')['rows'], sql("select count(*) from public.lag2_kvote where player_id = '%s'" % V['A']['sub'])]
            put('D', [{'sp': 'sei', 'left': 10, 'limit': 20}]); t2("select public.lag2_leave()", V['D']); KQ['left'] = [[x['user'] for x in get('A')['rows']], get('D'), sql("select count(*) from public.lag2_kvote where player_id = '%s'" % V['D']['sub'])]
            # (coming back to the lag is not saying yes again: B shows hers, leaves and comes back before anyone has asked)
            put('B', [{'sp': 'torsk', 'left': 1, 'limit': 2}]); t2("select public.lag2_leave()", V['B']); sql("update public.lag2_kvote set at = now() - interval '1 minute' where player_id = '%s'" % V['B']['sub']); t2("select public.lag2_join(%d)" % l1, V['B'])
            gb = get('B'); KQ['back'] = [gb['on'], gb['rows'], sql("select count(*) from public.lag2_kvote where player_id = '%s'" % V['B']['sub'])]
            KQ['kr'] = mon() == m0
            KF = os.path.join(ROOT, 'supabase', 'migrations', '20261208100000_lag2_kvote.sql'); KQ['rerun'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', KF).returncode if os.environ.get('SQL_KVL') != '0' else None
            sql("delete from public.lag2 where id in (%d, %d)" % (l1, l2)); KQ['gone'] = sql("select count(*) from public.lag2_kvote")
        except Exception as e: KQ['err'] = str(e)[:300]
        print(ok(KQ.get('off') == [True, False, [], {}] and KQ.get('put') == ['ok', 'ok'] and KQ.get('see') == [True, False, [('Kq_Bvoten', False, 0, [('torsk', 800, 3000)]), ('Kq_Avoten', False, 0, [('hyse', 300, 800), ('torsk', 1200, 5000)])],
                 {'torsk': {'left': 2000, 'limit': 8000, 'n': 2}, 'hyse': {'left': 300, 'limit': 800, 'n': 1}}, ['days', 'id', 'me', 'q', 'user'], True, 'Kq_Bvoten']),
              'fiskarlag 2 lagets kvoter: nothing of a member is shown before she turns it on; then her lag sees the species, the kilos left and the limit, the days since, and the sum of those who show theirs; one who does not show hers sees the others', json.dumps({k: KQ.get(k) for k in ('off', 'put', 'see')}), KQ.get('err'))
        print(ok(KQ.get('bad') == ['bad', 'bad', 'bad', 'bad', 'bad', 'bad', 'lag', 'no', [('hyse', 300), ('torsk', 1200)]] and KQ.get('keys') == ['left', 'limit', 'sp'] and KQ.get('not') == [{'lag': True, 'on': False, 'rows': [], 'sum': {}}, {'lag': False}, {'lag': False}, True, True]),
              'fiskarlag 2 lagets kvoter: only rows the game makes are taken (a species, kilos left and the limit, eight at the most, nothing else kept), and a refused call changes nothing; another lag sees nothing of this one, one in no lag and a guest neither show nor see, one not signed in is refused, and nobody reads the table', json.dumps({k: KQ.get(k) for k in ('bad', 'keys', 'not')}))
        print(ok(KQ.get('old') == [['Kq_Avoten'], 1] and KQ.get('offNow') == ['ok', False, [], '0'] and KQ.get('left') == [[], {'lag': False}, '0'] and KQ.get('back') == [False, [], '0'] and KQ.get('kr') is True and KQ.get('rerun') == 0 and KQ.get('gone') == '0'),
              'fiskarlag 2 lagets kvoter: what a game said fourteen days ago is not shown; turned off it is forgotten at once; one who leaves the lag is not shown and her row goes; one who comes back to the lag must turn it on again; no kroner, grants, saves or landings are touched; the file runs twice; a lag that ends takes its rows', json.dumps({k: KQ.get(k) for k in ('old', 'offNow', 'left', 'back', 'kr', 'rerun', 'gone')}))
        # Fiskarlag 2 FL2 (steg 199, 20261208000000_lag2_kanal.sql; Jonas 07.12.2026: «Fritekst på opp til 420 tegn», «Behold det automatiske
        # vernet»): the lag's channel. The members of a lag read each other's lines, and nobody else does; 420 signs and no more; the
        # pub's filter refuses a link, a phone number and a word on the list; the pace is the pub's; the day's word is the formann's and
        # the board's; two reports from two members hide a line for all, and a member's block hides the writer for her; only the admin
        # reads the reported lines, and shows one again; the pub answers as before. SQL_KANAL=0 leaves the file out.
        KA = {}
        try:
            V = {k: {'sub': 'user_01KA' + k, 'role': 'authenticated'} for k in 'ABCDE'}
            for k, nm in (('A', 'Kan_Anna'), ('B', 'Kan_Bjorn'), ('C', 'Kan_Cato'), ('D', 'Kan_Dina'), ('E', 'Kan_Even')):
                sql("select public.tm_hello('{}')", V[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, V[k], 'authenticated')
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            l1 = j2("select public.lag2_create('Kanallaget')", V['A'])['id']
            for k in 'BC': t2("select public.lag2_join(%d)" % l1, V[k])
            l2 = j2("select public.lag2_create('Naboringen')", V['D'])['id']
            sql("update public.lag2_members set at = now() - interval '30 days' where lag in (%d, %d)" % (l1, l2))   # (a member reads the lines from when she joined: these have been members long)
            send = lambda k, body, kind=0: j2("select public.lag2_chat_send($q$%s$q$, %d)" % (body, kind), V[k])
            get = lambda k, after=0: j2("select public.lag2_chat_get(%d)" % after, V[k]); n = lambda k, after=0: int(t2("select public.lag2_chat_n(%d)" % after, V[k]))
            older = lambda: sql("update public.lag2_chat set at = at - interval '10 seconds' where at > now() - interval '1 hour'")   # (the pace is two seconds between a player's lines)
            hA = sql("select left(md5('dsb' || 'user_01KAA'), 10)")
            s1 = send('A', '  Jeg går ut   i morgen tidlig  ')['id']
            KA['see'] = [[(x['user'], x['body'], x['me'], x['kind'], x['from'] == hA) for x in get(k)['lines']] for k in 'BA']
            KA['out'] = [get('D')['lines'], get('D')['lag'], get('E'), send('E', 'hei').get('why'), n('E'), n('B'), n('A'), n('B', s1)]
            KA['pace'] = send('A', 'en linje til').get('why'); older()
            sql("insert into public.chat_words (word, stem) values ('kanaltestord', false) on conflict do nothing")
            KA['filter'] = [send('A', 'se www.fiskeprat.no for mer').get('what'), send('A', 'ring meg på 912 34 567').get('what'), send('A', 'du er en kanaltestord').get('what'), send('A', '5 tonn sei til 26 kr kiloet').get('ok')]
            KA['len'] = [send('B', 'x' * 420).get('ok'), send('C', 'y' * 421).get('why'), send('C', '   ').get('why')]; older()
            KA['note'] = [send('B', 'Jeg bestemmer', 1).get('why'), send('A', 'Møt opp ved mottaket lørdag', 1).get('ok'), (get('B').get('notice') or {}).get('body'), (get('D').get('notice') or {}).get('body')]
            rp = lambda k, i, why=1: t2("select public.lag2_chat_report(%d, %d)" % (i, why), V[k]); has = lambda k: s1 in [x['id'] for x in get(k)['lines']]
            KA['rep'] = [rp('B', s1), rp('B', s1), rp('A', s1), rp('D', s1), rp('E', s1), has('C'), rp('C', s1, 0), has('C'), has('A'), s1 in get('B', s1 + 50)['gone'],
                         sql("select count(*) || ':' || min(line_id) || ':' || min(room) from public.chat_reports where line_id = %d" % -s1) == '2:%d:lag:%d' % (-s1, l1)]
            KA['block'] = [t2("select public.pub_block('%s', true)" % hA, V['C']), sorted({x['user'] for x in get('C')['lines']}), sorted({x['user'] for x in get('B')['lines']}), n('C'), n('B')]
            ad = json.loads(sql("select public.admin_lag2_chat(50)", AD2, 'authenticated')); a0 = [x for x in ad if x['id'] == s1]
            KA['admin'] = [[(x['name'], x['user'], x['reports'], x['hidden'], x['body']) for x in a0], sql("select public.admin_lag2_chat_hide(%d, false)" % s1, AD2, 'authenticated'), has('B'),
                           sql("select public.admin_lag2_chat()", V['A'], 'authenticated', expect_err=True)[0], sql("select public.admin_lag2_chat_hide(%d, true)" % s1, V['A'], 'authenticated', expect_err=True)[0]]
            KA['shut'] = [sql("select * from public.lag2_chat", V['A'], 'authenticated', expect_err=True)[0], sql("select public.lag2_chat_off(c, 'user_01KAA') from public.lag2_chat c", V['A'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_chat_get(0)", {}, 'anon', expect_err=True)[0]]
            # one who joins reads the lines from when she joined, not what was written before she came, and cannot report those; her
            # own line is read by the others. The admin's hiding marks the reports as seen, and the numbers are counts only
            t2("select public.lag2_join(%d)" % l1, V['E']); KA['late'] = [get('E')['lines'], get('E').get('notice'), n('E'), rp('E', s1), send('E', 'Hei, jeg er ny her').get('ok'), 'Hei, jeg er ny her' in [x['body'] for x in get('B')['lines']], [x['body'] for x in get('E')['lines']]]
            tl = json.loads(sql("select public.admin_lag2_chat_tall()", AD2, 'authenticated')); KA['tall'] = [sql("select count(*) from public.chat_reports where line_id = %d and seen_at is not null" % -s1), sorted(tl.keys()), tl['lines1'] >= 5, tl['reports7'] >= 2, sql("select public.admin_lag2_chat_tall()", V['A'], 'authenticated', expect_err=True)[0]]
            # one who leaves the lag reads the channel no more; the pub is as it was, and its lines are not the channel's
            t2("select public.lag2_leave()", V['B']); KA['left'] = [get('B'), send('B', 'er jeg her?').get('why')]
            KA['pub'] = [j2("select public.pub_say('kanaltest', 'hei i puben fra kanaltesten')", V['A']).get('ok'), sql("select count(*) from public.lag2_chat where body like 'hei i puben%'"),
                         any(x['body'].startswith('hei i puben fra kanaltesten') for x in j2("select public.pub_chat_get('kanaltest', 0)", V['D'])['lines'])]
            n0 = sql("select (select count(*) from public.lag2_chat) || '/' || (select count(*) from public.chat_reports)")
            KA['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208000000_lag2_kanal.sql')).returncode,
                           n0 == sql("select (select count(*) from public.lag2_chat) || '/' || (select count(*) from public.chat_reports)")]
        except Exception as e: KA['err'] = str(e)[:400]
        print(ok(KA.get('see') == [[('Kan_Anna', 'Jeg går ut i morgen tidlig', False, 0, True)], [('Kan_Anna', 'Jeg går ut i morgen tidlig', True, 0, True)]] and KA.get('out') == [[], True, {'lag': False}, 'lag', 0, 1, 0, 0]),
              'fiskarlag 2 kanalen: the members of a lag read each other\'s lines (blanks tidied, the writer under her public id); another lag reads none of them, a player in no lag has no channel and cannot write; the lines not read are counted for the others, not for the writer', KA.get('see'), KA.get('out'), KA.get('err'))
        print(ok(KA.get('filter') == ['link', 'contact', 'word', True] and KA.get('len') == [True, 'bad', 'bad'] and KA.get('pace') == 'wait'),
              'fiskarlag 2 kanalen: the pub\'s filter refuses a link, a phone number and a word on the list, and lets kilos and kroner through; 420 signs pass, 421 do not, nor does a line of blanks; two lines within two seconds wait', KA.get('filter'), KA.get('len'), KA.get('pace'))
        print(ok(KA.get('note') == ['rank', True, 'Møt opp ved mottaket lørdag', None]), 'fiskarlag 2 kanalen: the day\'s word is the formann\'s and the board\'s, and stands as the lag\'s notice, for the lag only', KA.get('note'))
        print(ok(KA.get('rep') == ['ok', 'again', 'no', 'no', 'no', True, 'ok', False, False, True, True]),
              'fiskarlag 2 kanalen: one report hides nothing, two from two members hide the line for all (a game that has it is told it is gone); the writer, another lag and a player in no lag cannot report it; the reports stand in the pub\'s list with the lag as the room', KA.get('rep'))
        print(ok(KA.get('block') == ['ok', ['Kan_Bjorn'], ['Kan_Anna', 'Kan_Bjorn'], 1, 2]), 'fiskarlag 2 kanalen: a member who blocks a writer (the pub\'s own list) sees none of her lines and does not count them; the others do', KA.get('block'))
        print(ok(KA.get('admin') == [[('Kanallaget', 'Kan_Anna', 2, True, 'Jeg går ut i morgen tidlig')], 't', True, True, True] and KA.get('shut') == [True, True, True]),
              'fiskarlag 2 kanalen: only the admin reads the reported lines and shows one again; the table and the helper are closed, and one not signed in reads nothing', KA.get('admin'), KA.get('shut'))
        print(ok(KA.get('left') == [{'lag': False}, 'lag'] and KA.get('pub') == [True, '0', True] and KA.get('rerun') == [0, True]),
              'fiskarlag 2 kanalen: one who has left the lag reads and writes no more; the pub answers as before and its lines are not the channel\'s; the file runs twice with nothing lost or doubled', KA.get('left'), KA.get('pub'), KA.get('rerun'))
        print(ok(KA.get('late') == [[], None, 0, 'no', True, True, ['Hei, jeg er ny her']] and KA.get('tall') == ['2', ['lags', 'lags1', 'lines1', 'lines7', 'reports7'], True, True, True]),
              'fiskarlag 2 kanalen: one who joins reads the lines from when she joined and nothing written before, and cannot report those; the admin\'s hiding marks the reports as seen, and the numbers of the channels are counts only, for the admin', KA.get('late'), KA.get('tall'))
        # the pub's chat (Puben 2, 20261203100000_pub_chat.sql; Jonas 03.12.2026 «Fritekst nå»): an account with a name writes and the
        # others in the room read it with her name; a guest reads and cannot write; one without a name cannot; the filter refuses a word on
        # the list (also in leetspeak and stretched), a link, an e-mail, a phone number (not money), a handle and an app to talk elsewhere,
        # and lets plain talk through; too fast and the same line again are 'wait'; another room does not see it; a blocked writer is not
        # seen by the one who blocked her; two reports hide a line for everyone, one does not, the writer cannot report her own; the
        # admin sees the reports, silences a writer (who then cannot write and is not seen) and lifts it; nobody but the functions reads the
        # tables; deleting the account takes her lines and the reports on them
        CH = {}
        try:
            C1 = {'sub': 'user_01CH1', 'role': 'authenticated'}; C2 = {'sub': 'user_01CH2', 'role': 'authenticated'}; C3 = {'sub': 'user_01CH3', 'role': 'authenticated'}
            C4 = {'sub': 'user_01CH4', 'role': 'authenticated'}; CG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000c9', 'role': 'authenticated', 'is_anonymous': True}
            for u, nm in ((C1, 'Kari_Kyst'), (C2, 'Ola_Hav'), (C3, 'Per_Garn'), (C4, None), (CG, None)):
                sql("select public.tm_hello('{}')", u, 'authenticated')
                if nm: sql("select public.name_claim('%s')" % nm, u, 'authenticated')
            jsq = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null')
            say = lambda u, t, room='finnsnes': jsq("select public.pub_say('%s', $t$%s$t$)" % (room, t), u)
            getr = lambda u, room='finnsnes', after=0: jsq("select public.pub_chat_get('%s', %d)" % (room, after), u)
            get = lambda u, room='finnsnes': getr(u, room)['lines']
            pause = lambda: sql("update public.chat_lines set at = at - interval '3 seconds'")
            CH['say'] = say(C1, 'Hei! God fangst i dag?'); pause()
            g2 = get(C2); CH['read'] = [[r['user'], r['body'], r['me']] for r in g2]
            CH['guestRead'] = len(get(CG)); CH['guestSay'] = say(CG, 'hei').get('why'); CH['noName'] = say(C4, 'hei').get('why')
            CH['wait'] = say(C1, 'Hei! God fangst i dag?').get('why'); pause()
            CH['fast'] = [say(C1, 'en').get('ok'), say(C1, 'to').get('why')]; pause()
            F = {}
            for k, t in (('word', 'din fitte'), ('leet', 'h0r3'), ('stretch', 'fiiiitte'), ('link', 'se www.eksempel.com'), ('mail', 'skriv til kari@eksempel.no'),
                         ('phone', 'ring 912 34 567'), ('handle', 'legg til @karikyst'), ('handle2', 'kari#1234'), ('app', 'snap meg'), ('app2', 'har du insta?'),
                         # (the kontroll 03.12.2026: what got through before)
                         ('whatsapp', 'WhatsApp me'), ('discord', 'legg meg til på discord: kari123'), ('tiktok', 'følg meg på tiktok'), ('bang', 'du er en hore!'),
                         ('spaced', 'n i g g e r'), ('dotted', 'n.i.g.g.e.r'), ('cyr', 'nіgger'), ('wide', 'ｆｉｔｔｅ'), ('accent', 'fítte'), ('zw', 'fi\u200btte'), ('shy', 'nig\u00adger'),
                         ('phone2', '91/23/45/67'), ('phone3', '９１２３４５６７'), ('dot', 'eksempel dot com'), ('be', 'youtu.be/x'), ('gmail', 'kari at gmail dot com'), ('at', '@ karikyst'), ('hash', 'kari # 1234')):
                F[k] = say(C1, t).get('what'); pause()
            P = {}
            for k, t in (('money', 'fikk 12 500 000 kr for båten'), ('talk', 'Torsken står på 40 meter ved Gryllefjord'), ('horisont', 'ser horisonten herfra'), ('skal', 'skål for fangsten!'),
                         ('money2', 'båten kostet 125 000 000 kr'), ('slutt', 'slutt for i dag'), ('profit', 'det skal profitere'), ('skrape', 'vi måtte skrape bunnen'), ('fag', 'fagbrev i fiske')):
                P[k] = say(C1, t).get('ok'); pause()
            CH['filter'] = F; CH['pass'] = P
            CH['blank'] = say(C1, '\u3164\u2800').get('why'); pause()
            CH['helper'] = sql("select public.chat_bad('x')", C2, 'authenticated', expect_err=True)[0]
            CH['other'] = len(get(C2, 'tromso'))
            # blocking
            who1 = sql("select left(md5('dsb' || 'user_01CH1'), 10)")
            CH['block'] = sql("select public.pub_block('%s', true)" % who1, C3, 'authenticated'); CH['blocked'] = sum(1 for r in get(C3) if r['from'] == who1)
            sql("select public.pub_block('%s', false)" % who1, C3, 'authenticated'); CH['unblocked'] = sum(1 for r in get(C3) if r['from'] == who1) > 0
            # reports
            lid = say(C1, 'dette er en stygg melding')['id']; pause()
            CH['ownRep'] = sql("select public.pub_chat_report(%d, 0)" % lid, C1, 'authenticated')
            CH['rep1'] = sql("select public.pub_chat_report(%d, 1)" % lid, C2, 'authenticated'); CH['after1'] = any(r['id'] == lid for r in get(C3))
            CH['again'] = sql("select public.pub_chat_report(%d, 1)" % lid, C2, 'authenticated')
            CH['rep2'] = sql("select public.pub_chat_report(%d, 0)" % lid, C3, 'authenticated'); CH['after2'] = any(r['id'] == lid for r in get(C2))
            CH['guestRep'] = sql("select public.pub_chat_report(%d, 0)" % lid, CG, 'authenticated')
            CH['nameRep'] = sql("select public.pub_chat_report(%d, 0)" % lid, C4, 'authenticated')
            mx = sql("select max(id) from public.chat_lines"); CH['gone'] = lid in getr(C2, 'finnsnes', int(mx))['gone']
            # the admin
            rp = json.loads(sql("select public.admin_chat_reports(50)", AD2, 'authenticated'))
            CH['adm'] = [[r['body'], r['user'], r['n'], r['why'], r['hidden'], len(r.get('by') or [])] for r in rp if r['line'] == lid]
            CH['admNo'] = [sql("select public.admin_chat_reports(50)", C2, 'authenticated', expect_err=True)[0], sql("select public.admin_chat_reports(50)", AD1, 'authenticated', expect_err=True)[0]]
            sql("select public.admin_chat_mute('%s', 7, 'Plaging i puben')" % who1, AD2, 'authenticated')
            CH['muted'] = say(C1, 'hallo igjen').get('why'); CH['mutedSeen'] = sum(1 for r in get(C2) if r['from'] == who1)
            sql("select public.admin_chat_mute('%s', 0, '')" % who1, AD2, 'authenticated'); pause()
            CH['unmuted'] = say(C1, 'hallo igjen').get('ok'); pause()
            CH['words'] = len(json.loads(sql("select public.admin_chat_word('Skurk', false, true)", AD2, 'authenticated'))); CH['newWord'] = say(C1, 'din skurk').get('what'); pause()
            # nothing open, and the account's deletion
            CH['tables'] = [sql("select count(*) from public.%s" % t, C2, 'authenticated', expect_err=True)[0] for t in ('chat_lines', 'chat_reports', 'chat_blocks', 'chat_mutes', 'chat_words')]
            CH['anon'] = sql("select public.pub_chat_get('finnsnes', 0)", {}, 'anon', expect_err=True)[0]
            sql("delete from public.players where id = 'user_01CH1'")
            CH['deleted'] = [sql("select count(*) from public.chat_lines where player_id = 'user_01CH1'"), sql("select count(*) from public.chat_reports where writer_id = 'user_01CH1'")]
        except Exception as e:
            CH['err'] = str(e)[:400]
        print(ok(not CH.get('err') and CH.get('say', {}).get('ok') and CH.get('read') == [['Kari_Kyst', 'Hei! God fangst i dag?', False]] and CH.get('guestRead', 0) >= 1
                 and CH.get('guestSay') == 'guest' and CH.get('noName') == 'name' and CH.get('wait') == 'wait' and CH.get('fast') == [True, 'wait'] and CH.get('other') == 0),
              'the pub\'s chat: an account with a name writes, the others in the room read it with her player name, a guest reads and cannot write, one without a name cannot, too fast and the same line again wait, another room sees nothing',
              {k: CH.get(k) for k in ('err', 'say', 'read', 'guestRead', 'guestSay', 'noName', 'wait', 'fast', 'other')})
        print(ok(CH.get('filter') == {'word': 'word', 'leet': 'word', 'stretch': 'word', 'link': 'link', 'mail': 'link', 'phone': 'contact', 'handle': 'contact', 'handle2': 'contact', 'app': 'contact', 'app2': 'contact',
                                      'whatsapp': 'contact', 'discord': 'contact', 'tiktok': 'contact', 'bang': 'word', 'spaced': 'word', 'dotted': 'word', 'cyr': 'word', 'wide': 'word', 'accent': 'word', 'zw': 'word', 'shy': 'word',
                                      'phone2': 'contact', 'phone3': 'contact', 'dot': 'link', 'be': 'link', 'gmail': 'link', 'at': 'contact', 'hash': 'contact'}
                 and CH.get('pass') == {'money': True, 'talk': True, 'horisont': True, 'skal': True, 'money2': True, 'slutt': True, 'profit': True, 'skrape': True, 'fag': True}
                 and CH.get('blank') == 'bad' and CH.get('helper') is True),
              'the chat\'s filter refuses a word on the list (also in leetspeak, stretched, spaced, dotted, with Cyrillic, full-width or accented letters, a soft hyphen or a zero-width space, and with a ! after), a link (also «dot com»), an e-mail, a phone number (also with / and in full-width digits), a handle and an app to talk elsewhere (WhatsApp, Discord, TikTok), refuses a line of blanks, and lets money, plain talk and words that only start alike through; no player calls the filter itself',
              {'filter': CH.get('filter'), 'pass': CH.get('pass'), 'blank': CH.get('blank'), 'helper': CH.get('helper')})
        print(ok(CH.get('block') == 'ok' and CH.get('blocked') == 0 and CH.get('unblocked') and CH.get('ownRep') == 'no' and CH.get('rep1') == 'ok' and CH.get('after1')
                 and CH.get('again') == 'again' and CH.get('rep2') == 'ok' and CH.get('after2') is False and CH.get('guestRep') == 'no' and CH.get('nameRep') == 'no' and CH.get('gone') is True
                 and CH.get('adm') == [['dette er en stygg melding', 'Kari_Kyst', 2, [1, 1, 0, 0], True, 2]] and CH.get('admNo') == [True, True]
                 and CH.get('muted') == 'muted' and CH.get('mutedSeen') == 0 and CH.get('unmuted') and CH.get('newWord') == 'word'
                 and CH.get('tables') == [True] * 5 and CH.get('anon') is True and CH.get('deleted') == ['0', '0']),
              'the chat\'s safety: a blocked writer is not seen by the one who blocked her; two reports from two accounts hide a line, one does not, and a game that has it is told it is gone; nobody reports her own line, twice, as a guest or without a name; the admin sees the reports with the line and the reasons, silences a writer and lifts it, and adds a word; no player reads the tables; deleting the account takes her lines and the reports',
              {k: CH.get(k) for k in ('block', 'blocked', 'unblocked', 'ownRep', 'rep1', 'after1', 'again', 'rep2', 'after2', 'guestRep', 'nameRep', 'gone', 'adm', 'admNo', 'muted', 'mutedSeen', 'unmuted', 'newWord', 'tables', 'anon', 'deleted')})
        # Fiskarlag 2 FL4b part B (steg 202, 20261208010000_lag2_coop.sql; docs/planer/fiskarlag-2-kvotesamarbeid.md): quota cooperation
        # between two members of a lag (§ 31). Only a quota length under 11 m can lend or take, with the ground; one per account per
        # quota year, as owner or as the one who fishes; what the owner has landed herself is not lent; a member of another lag cannot
        # take it; only cod landed in the closed group in the quota year after she took it, beyond her own quota and up to the kilos
        # lent, goes on the owner's quota, and the owner's half of its value is written once per landing; she fetches it with the same
        # answer until the game says it is booked, and what comes after is fetched by itself; the check of the kroner takes the same
        # kroner off what the landings explain for the one who fished and explains them for the owner; either ends it, what is landed
        # after counts on nothing, and neither enters a new one that year; an offer taken back does not use the year; the tables are
        # closed and only the admin reads the sums. SQL_COOP=0 leaves the file out, to see the checks red without it.
        CO = {}
        try:
            K = {k: {'sub': 'user_01CO' + k, 'role': 'authenticated'} for k in 'OFGHX'}
            for k, nm in (('O', 'Coop_Oda'), ('F', 'Coop_Finn'), ('G', 'Coop_Geir'), ('H', 'Coop_Hege'), ('X', 'Coop_Xander')):
                sql("select public.tm_hello('{}')", K[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, K[k], 'authenticated')
            j2 = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null'); t2 = lambda q, u: sql(q, u, 'authenticated')
            lc = j2("select public.lag2_create('Kvotelaget')", K['O'])['id']
            for k in 'FGH': t2("select public.lag2_join(%d)" % lc, K[k])
            j2("select public.lag2_create('Naboene')", K['X'])
            sy = int(sql("select public.lag2_coop_y()"))   # (the quota year on the shared clock, whatever day the test runs)
            # (kgq: the kilos of the landing's cod the game put on the partner's quota)
            cland = lambda k, kg, kr, sp='torsk', y=None, acc='lukket', kgq=0: sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq, kr) values ('user_01CO%s', 0, %d, 'cohavn', '%s', '%s', %s, %s, %s)" % (k, y or sy, sp, acc, kg, kgq, kr))
            off = lambda k, hj, q, y=None: t2("select public.lag2_coop_offer('%s', %d, %d)" % (hj, y or sy, q), K[k])
            take = lambda k, i, hj, left: t2("select public.lag2_coop_take(%d, '%s', %d)" % (i, hj, left), K[k])
            cid = lambda k, y=None: int(sql("select coalesce((select id from public.lag2_coop where owner = 'user_01CO%s' and y = %d), 0)" % (k, y or sy)))
            CO['cap'] = sql("select concat_ws('/', public.lag2_coop_cap('u7'), public.lag2_coop_cap('h10'), coalesce(public.lag2_coop_cap('h11')::text, 'null'), coalesce(public.lag2_coop_cap('open')::text, 'null'), public.lag2_coop_share())")
            # who can offer: not 11 m and over, not the open group, not one in no lag … and the owner's own landings come off: she has
            # 12 tonnes for the year and has landed 9, so 3 tonnes are lent; with under 500 kg left there is nothing to lend
            cland('O', 9000, 400000); cland('G', 12300, 500000)
            CO['offer'] = [off('O', 'h11', 20000), off('O', 'open', 20000), t2("select public.lag2_coop_offer('h8', %d, 12000)" % sy, {'sub': 'user_01COZ', 'role': 'authenticated'}), off('O', 'h8', 12000, y=sy + 1),
                           off('G', 'h8', 12500), off('O', 'h8', 12000), off('O', 'h8', 12000)]
            c1 = cid('O'); CO['q'] = sql("select q_kg || '/' || coalesce(fisher, '-') from public.lag2_coop where id = %d" % c1)
            CO['offers'] = [[(x['hj'], x['q'], x['user']) for x in j2("select public.lag2_coop_get()", K[k])['offers']] for k in 'FOX']
            # who can take: not the owner, not a member of another lag, not 11 m and over; one takes it, the next is too late; and the one
            # who took it can neither take nor offer another that year
            CO['take'] = [take('O', c1, 'h8', 0), take('X', c1, 'h8', 0), take('F', c1, 'h14', 0), take('F', c1, 'h9', 2000), take('G', c1, 'h9', 0), off('F', 'h9', 15000), take('F', 0, 'h9', 0)]
            # F had 2 tonnes left of her own: the game puts none of the first 1.5 tonnes on the owner's quota, and 500 kg of the next tonne
            # (half of 20 000 kr); saithe, cod in another year and cod in the open group count on nothing, whatever the game says; of the
            # last 4 tonnes the game says all, and 2.5 fill the owner's 3 tonnes
            cland('F', 1500, 60000); cland('F', 1000, 40000, kgq=500); cland('F', 3000, 60000, sp='sei', kgq=3000); cland('F', 800, 30000, y=sy + 1, kgq=800); cland('F', 700, 30000, acc='open', kgq=700); cland('F', 4000, 160000, kgq=9000)
            gO = j2("select public.lag2_coop_get()", K['O']); gF = j2("select public.lag2_coop_get()", K['F'])
            CO['led'] = sql("select string_agg(round(kg) || ':' || kr, ',' order by id) from public.lag2_coop_ledger where coop = %d" % c1)
            CO['mine'] = [[(x['role'], x['hj'], x['q'], x['used'], x['taken'], x['ended'], x['user']) for x in g['mine']] for g in (gO, gF)]
            CO['due'] = [gO['due'], gF['due']['kr']]
            # the check of the kroner: F and H have landed the same cod, and the same rise is read for both: F's landings explain 60 000 kr
            # less (the owner's half), and the owner has 60 000 kr explained. G has no cooperation
            for k in 'FH':
                if k == 'H': cland('H', 1500, 60000); cland('H', 1000, 40000, kgq=500); cland('H', 3000, 60000, sp='sei', kgq=3000); cland('H', 800, 30000, y=sy + 1, kgq=800); cland('H', 700, 30000, acc='open', kgq=700); cland('H', 4000, 160000, kgq=9000)
            for k in 'FHO':
                for cash in (20000, 9020000): sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devC', 'C', false)" % json.dumps({'cash': cash, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), K[k], 'authenticated')
            fl = lambda k: [int(float(x)) for x in sql("select coalesce((select concat_ws(',', f.data ->> 'land', coalesce(f.data ->> 'coop', '-1'), coalesce(f.data ->> 'coopcut', '-1')) from public.cheat_flags f where f.player_id = 'user_01CO%s' and f.kind = 'cash' order by f.id desc limit 1), '-1,-1,-1')" % k).split(',')]
            CO['cash'] = [fl('F'), fl('H'), fl('O')]
            sql("delete from public.cheat_flags where player_id like 'user_01CO%'; delete from public.cheat_cash where player_id like 'user_01CO%'")
            # the owner fetches her half: the same answer until the game says it is booked; nobody else has anything to fetch
            cl = lambda k, a=0: j2("select public.lag2_coop_claim(%d)" % a, K[k]); dn = lambda k, u: t2("select public.lag2_coop_done(%d)" % u, K[k])
            a1 = cl('O'); a2 = cl('O'); up = a1.get('upto', 0)
            CO['claim'] = [{k: a1.get(k) for k in ('ok', 'kr', 'kg')}, a1 == a2, cl('F').get('ok'), dn('F', up), cl('O').get('ok'), dn('O', up), cl('O').get('ok'), dn('O', up), j2("select public.lag2_coop_get()", K['O'])['due']['kr']]
            # ended by the one who fishes: what she lands after counts on nothing, and neither enters a new one that year (the next year both can)
            CO['end'] = [t2("select public.lag2_coop_end(%d)" % c1, K['G']), t2("select public.lag2_coop_end(%d)" % c1, K['F']), t2("select public.lag2_coop_end(%d)" % c1, K['O'])]
            # (with room on the quota, so it is the end that stops it: an hour after the end nothing more counts)
            sql("update public.lag2_coop set q_kg = 5000, ended_at = now() - interval '2 hours' where id = %d" % c1); cland('F', 300, 12000, kgq=300); j2("select public.lag2_coop_get()", K['F'])
            CO['after'] = [sql("select count(*) || '/' || round(sum(kg)) from public.lag2_coop_ledger where coop = %d" % c1), sql("select ended_by from public.lag2_coop where id = %d" % c1), off('O', 'h8', 12000), off('F', 'h9', 15000), off('O', 'h8', 12000, y=sy + 1)]
            # a new row after the game has booked the first ones: fetched by itself, after the last row booked
            c2 = int(sql("insert into public.lag2_coop (y, owner, lag, hj, q_kg) values (%d, 'user_01COO', %d, 'h8', 3000) returning id" % (sy + 1, lc)))
            CO['old'] = take('G', c2, 'h9', 0); sql("update public.lag2_coop set fisher = 'user_01COH', fhj = 'h7', took_at = now() where id = %d" % c2)   # (an offer of another quota year cannot be taken)
            cland('H', 1000, 50000, y=sy + 1, kgq=1000)
            j2("select public.lag2_coop_get()", K['O']); b1 = cl('O', up); CO['next'] = [{k: b1.get(k) for k in ('ok', 'kr', 'kg')}, b1.get('upto', 0) > up]
            # an offer taken back does not use the year; nobody takes back another's
            CO['back'] = [off('G', 'h10', 30000), t2("select public.lag2_coop_end(%d)" % cid('G'), K['F']), t2("select public.lag2_coop_end(%d)" % cid('G'), K['G']), cid('G'), off('G', 'h10', 30000)]
            CO['shut'] = [sql("select * from public.lag2_coop", K['O'], 'authenticated', expect_err=True)[0], sql("select * from public.lag2_coop_ledger", K['O'], 'authenticated', expect_err=True)[0],
                          sql("select public.lag2_coop_tick(%d)" % c1, K['O'], 'authenticated', expect_err=True)[0], sql("select public.admin_lag2_coop()", K['O'], 'authenticated', expect_err=True)[0]]
            ad = {x['y']: x for x in json.loads(sql("select public.admin_lag2_coop()", AD2, 'authenticated'))}
            CO['admin'] = [[ad[y][k] for k in ('offers', 'taken', 'active', 'ended', 'kg', 'kr', 'fetched')] for y in (sy, sy + 1)]
            # the owner's half stands after she has left the lag
            t2("select public.lag2_leave()", K['O']); CO['left'] = cl('O', up).get('kr')
        except Exception as e: CO['err'] = str(e)[:400]
        print(ok(CO.get('cap') == '21250/39512/null/null/0.5' and CO.get('offer') == ['grp', 'grp', 'no', 'bad', 'empty', 'ok', 'have'] and CO.get('q') == '3000/-'
                 and CO.get('offers') == [[('h8', 3000, 'Coop_Oda')], [], []]),
              'fiskarlag 2 kvotesamarbeid: only a quota length under 11 m can lend (not 11 m and over, not the open group, not one in no lag); what the owner has landed herself is not lent, and under 500 kg is nothing to lend; the offer is seen by her lag only', {k: CO.get(k) for k in ('cap', 'offer', 'q', 'offers', 'err')})
        print(ok(CO.get('take') == ['no', 'no', 'grp', 'ok', 'taken', 'have', 'gone']),
              'fiskarlag 2 kvotesamarbeid: a member of the same lag with a quota length under 11 m takes it, once; not the owner, not another lag, not 11 m and over; one cooperation per account per quota year', CO.get('take'))
        print(ok(CO.get('led') == '500:10000,2500:50000' and CO.get('mine') == [[('owner', 'h8', 3000, 3000, True, False, 'Coop_Finn')], [('fisher', 'h8', 3000, 3000, True, False, 'Coop_Oda')]]
                 and CO.get('due') == [{'kr': 60000, 'kg': 3000, 'n': 2, 'upto': CO.get('due', [{}])[0].get('upto')}, 0]),
              'fiskarlag 2 kvotesamarbeid: only the kilos the game put on the partner\'s quota, of cod landed in the closed group in the quota year, never more than the landing and up to the kilos lent, go on the owner\'s quota, and half its value is the owner\'s, once per landing', {k: CO.get(k) for k in ('led', 'mine', 'due')})
        print(ok((lambda c: bool(c) and c[1][0] - c[0][0] == 60000 and c[0][2] == 60000 and c[1][2] == 0 and c[2][1] == 60000 and c[0][1] == 0)(CO.get('cash'))),
              'fiskarlag 2 kvotesamarbeid: the check of the kroner takes the owner\'s half off what the landings explain for the one who fished (60 000 kr less than for one who landed the same without a cooperation) and explains the same kroner for the owner', CO.get('cash'))
        print(ok(CO.get('claim') == [{'ok': True, 'kr': 60000, 'kg': 3000}, True, False, 'ok', True, 'ok', False, 'ok', 0] and CO.get('next') == [{'ok': True, 'kr': 25000, 'kg': 1000}, True] and CO.get('left') == 25000),
              'fiskarlag 2 kvotesamarbeid: the owner\'s half is fetched with the same answer until the game says it is booked, nobody books another\'s, what comes after is fetched by itself, and it is hers after she has left the lag', {k: CO.get(k) for k in ('claim', 'next', 'left')})
        print(ok(CO.get('end') == ['no', 'ok', 'ok'] and CO.get('after') == ['2/3000', 'fisher', 'have', 'have', 'bad'] and CO.get('back') == ['ok', 'no', 'ok', 0, 'ok'] and CO.get('old') == 'gone'),
              'fiskarlag 2 kvotesamarbeid: either of the two ends it, what is landed after counts on nothing, and neither enters a new one that quota year; an offer taken back does not use the year', {k: CO.get(k) for k in ('end', 'after', 'back', 'old')})
        print(ok(CO.get('shut') == [True] * 4 and CO.get('admin') == [[1, 1, 0, 1, 3000, 60000, 60000], [0, 1, 1, 0, 1000, 25000, 0]]),
              'fiskarlag 2 kvotesamarbeid: the tables and the helper are closed, and only the admin reads the sums per quota year', {k: CO.get(k) for k in ('shut', 'admin')})

        # Fiskarlag 2 FL4b part C (steg 202, 20261208020000_lag2_hjemmel.sql): a right put out «to the lag first» (km_put2 with lag_first)
        # is in listings_get only for the seller and the members of her lag for one day, and nobody else can bid on it or buy it;
        # «Ønsket hjemmel» is not told while it is the lag's; when the day is over it is in the market for everyone with the hours she
        # chose left, and the wish is told once; only a right, only from a member of a lag with someone else in it; without lag_first
        # km_put2 is km_put; a lag that ends lets the listing out at once. SQL_HJEMMEL=0 leaves the file out, to see the checks red.
        LF = {}
        try:
            H = {k: {'sub': 'user_01LF' + k, 'role': 'authenticated'} for k in 'SMXYNA'}
            for k, nm in (('S', 'Lagf_Siri'), ('M', 'Lagf_Mons'), ('X', 'Lagf_Xenia'), ('Y', 'Lagf_Ylva'), ('N', 'Lagf_Nora'), ('A', 'Lagf_Alene')):
                sql("select public.tm_hello('{}')", H[k], 'authenticated'); sql("select public.name_claim('%s')" % nm, H[k], 'authenticated')
            hj = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null')
            ll = hj("select public.lag2_create('Hjemmellaget')", H['S'])['id']; sql("select public.lag2_join(%d)" % ll, H['M'], 'authenticated')
            lx = hj("select public.lag2_create('Utenforlaget')", H['X'])['id']; sql("select public.lag2_join(%d)" % lx, H['Y'], 'authenticated')
            la = hj("select public.lag2_create('Alenelaget')", H['A'])['id']
            sql("insert into public.saves (player_id, data, saved_at, summary) values %s on conflict (player_id) do update set summary = excluded.summary" % ', '.join("('user_01LF%s', 'x', now(), '{\"cash\":90000000}')" % k for k in 'MXYN'))
            sy2 = int(sql("select public.km_year()")); o14 = round(5.2289 * 7.2662 * 1000 * 260); Jl = lambda o: "'%s'::jsonb" % json.dumps(o, ensure_ascii=False)
            R1 = {'kind': 'right', 'id': 'h14', 'hl': 'x', 'flen': 14.5, 'st': [], 'landY': sy2, 'used': {'torsk': 0, 'hyse': 0, 'sei': 0}, 'y': sy2}
            Q1 = {'kind': 'struct', 'id': 'h14', 'hl': 'x', 'kf': 4.70601, 'from': sy2, 'until': sy2 + 20, 'used': None, 'y': sy2}; vq = round(4.70601 * 7.2662 * 1000 * 260)
            def p2(k, vid, it, val, lagf, hours=6):
                r = sql("select public.km_put2('%s', %s, %d, %d, %d, %d, 'Lagrederi', %s)" % (vid, Jl(it), val, round(val * 0.5), round(val * 1.5), hours, lagf), H[k], 'authenticated', expect_err=True)
                return r[1].split('ERROR:')[1].strip().split('\n')[0] if r[0] else 'ok'
            ids = lambda k, kind='km': sorted(x['id'] for x in hj("select public.listings_get(null, null, null, '%s')" % kind, H[k])['list'])
            act = lambda k, f, a: (lambda r: r[1].split('ERROR:')[1].strip().split('\n')[0] if r[0] else 'ok')(sql("select public.%s(%s)" % (f, a), H[k], 'authenticated', expect_err=True))
            # the wish of one outside the lag, with a push subscription: told only when the day is over
            sql("insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://fcm.googleapis.com/x/lfn', 'user_01LFN', 'k', 'a', 'nb') on conflict do nothing")
            sql("select public.km_wish_set('h14', 'right', 90000000)", H['N'], 'authenticated')
            wn = lambda: int(sql("select count(*) from public.push_queue where player_id = 'user_01LFN' and tag = 'km-wish'"))
            LF['no'] = [p2('N', 'v1', R1, o14, 'true'), p2('A', 'v1', R1, o14, 'true'), p2('S', 'v1/s1', Q1, vq, 'true')]
            w0 = wn()
            r = hj("select public.km_put2('v1', %s, %d, %d, %d, 6, 'Lagrederi', true)" % (Jl(R1), o14, round(o14 * 0.5), round(o14 * 1.5)), H['S']); lf = r['id']
            LF['times'] = sql("select round(extract(epoch from (lag_until - created_at)) / 3600) || '/' || round(extract(epoch from (until - created_at)) / 3600) || '/' || (lag = %d) from public.listings where id = %d" % (ll, lf))
            LF['ret'] = bool(r.get('lag_until')) and bool(r.get('until'))
            LF['see'] = [lf in ids(k) for k in 'SMXYNA'] + [lf in ids('X', 'right'), lf in ids('M', 'right')]
            gm = [x for x in hj("select public.listings_get(null, null, null, 'km')", H['M'])['list'] if x['id'] == lf]
            ms = [x for x in hj("select public.listings_get(null, null, null, 'km')", H['S'])['mine'] if x['id'] == lf]
            LF['flag'] = [gm and gm[0].get('lag'), gm and bool(gm[0].get('lag_until')), ms and ms[0].get('lag'), 'lag' in json.dumps(gm[0]['item']) if gm else None]
            LF['shut'] = [act('X', 'listing_bid', '%d, %d, null' % (lf, round(o14 * 0.6))), act('N', 'listing_buy', '%d, null' % lf), act('M', 'listing_bid', '%d, %d, null' % (lf, round(o14 * 0.6)))]
            LF['wish0'] = wn() - w0
            # the day is over: everyone sees it, the wish is told once, and one outside the lag bids
            sql("update public.listings set lag_until = now() - interval '1 second' where id = %d" % lf); sql("select public.listing_settle()", None, 'service_role'); sql("select public.listing_settle()", None, 'service_role')
            LF['open'] = [lf in ids(k) for k in 'XNA']; LF['wish1'] = wn() - w0
            gx = [x for x in hj("select public.listings_get(null, null, null, 'km')", H['X'])['list'] if x['id'] == lf]
            LF['flag1'] = [gx and gx[0].get('lag'), gx and bool(gx[0].get('lag_until'))]
            LF['bid1'] = act('X', 'listing_bid', '%d, %d, null' % (lf, round(o14 * 0.7)))
            # without lag_first it is km_put: seen by everyone at once, no lag's day; and a lag that ends lets its listing out
            LF['plain'] = p2('S', 'v2', R1, o14, 'false'); pl = max(ids('N'))
            gp = [x for x in hj("select public.listings_get(null, null, null, 'km')", H['N'])['list'] if x['id'] == pl]
            LF['plainGet'] = [pl != lf, gp and 'lag' in gp[0], gp and 'lag_until' in gp[0]]
            LF['put3'] = p2('X', 'v1', R1, o14, 'true'); l3 = max(ids('Y')); LF['see3'] = [l3 in ids('Y'), l3 in ids('N')]
            sql("delete from public.lag2 where id = %d" % lx); LF['ended'] = l3 in ids('N')
            LF['priv'] = [sql("select has_function_privilege('authenticated', 'public.%s', 'execute')" % f) for f in ('km_lag_sees(listings, text)', 'km_lag_open()', 'listing_settle()', 'km_put2(text, jsonb, bigint, bigint, bigint, int, text, boolean)')]
        except Exception as e: LF['err'] = str(e)[:400]
        print(ok(LF.get('no') == ['no lag', 'no lag', 'lag kind'] and LF.get('times') == '24/30/true' and LF.get('ret') and LF.get('see') == [True, True, False, False, False, False, False, True]
                 and LF.get('flag') == [True, True, True, False] and LF.get('shut') == ['gone', 'gone', 'ok'] and LF.get('wish0') == 0),
              'fiskarlag 2 hjemler til laget først: a right put out to the lag first is in the list only for the seller and the members of her lag for a day (the hours she chose come after it), nobody else can bid on it or buy it, and the wish of one outside is not told; only a right, only from a member of a lag with someone else in it',
              {k: LF.get(k) for k in ('no', 'times', 'ret', 'see', 'flag', 'shut', 'wish0', 'err')})
        print(ok(LF.get('open') == [True] * 3 and LF.get('wish1') == 1 and LF.get('flag1') == [False, True] and LF.get('bid1') == 'ok' and LF.get('plain') == 'ok' and LF.get('plainGet') == [True, False, False]
                 and LF.get('put3') == 'ok' and LF.get('see3') == [True, False] and LF.get('ended') is True and LF.get('priv') == ['f', 'f', 'f', 't']),
              'fiskarlag 2 hjemler til laget først: when the day is over it is in the market for everyone, the wish is told once and one outside the lag bids; without lag_first nothing is held back; a lag that ends lets its listing out; the helpers are closed',
              {k: LF.get(k) for k in ('open', 'wish1', 'flag1', 'bid1', 'plain', 'plainGet', 'put3', 'see3', 'ended', 'priv', 'err')})

        # Puben 2 P5 (steg 195, 20261204140000_pub_midtpunkt.sql): «Kveldens skrøne» shows a fish only when the landings bear it out
        # (landed at the pub's receivers that week, at least the fish's weight of the species, not a guest, not out by the cheat check),
        # one «Skål» per account and fish, never one's own; the live quiz takes an answer only while its question is open by the
        # server's clock, once; the others in the same room see it. A guest does neither; nothing of the tables is open. SQL_MIDT=0
        # leaves the file out, to see the checks red without it.
        MP = {}
        try:
            M1 = {'sub': 'user_01MP1', 'role': 'authenticated'}; M2 = {'sub': 'user_01MP2', 'role': 'authenticated'}; M3 = {'sub': 'user_01MP3', 'role': 'authenticated'}
            MG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000d9', 'role': 'authenticated', 'is_anonymous': True}
            for u, nm in ((M1, 'MP_Kari'), (M2, 'MP_Ola'), (M3, 'MP_Per'), (MG, None)):
                sql("select public.tm_hello('{}')", u, 'authenticated')
                if nm: sql("select public.name_claim('%s')" % nm, u, 'authenticated')
            jq = lambda q, u: json.loads(sql(q, u, 'authenticated') or 'null')
            W = 500; G0 = W * 168
            MP['put'] = [sql("select public.pub_brag_put(%d, 'kveite', 84.24, 'Måken<b>')" % W, M1, 'authenticated'), sql("select public.pub_brag_put(%d, 'torsk', 18.4, 'Havbris')" % W, M2, 'authenticated'),
                         sql("select public.pub_brag_put(%d, 'sei', 12, 'Von')" % W, M3, 'authenticated'), sql("select public.pub_brag_put(%d, 'torsk', 5, 'Gjest')" % W, MG, 'authenticated'),
                         sql("select public.pub_brag_put(%d, 'torsk', 900, 'Tung')" % W, M2, 'authenticated'), sql("select public.pub_brag_put(%d, 'Torsk!', 5, 'x')" % W, M2, 'authenticated')]
            MP['anon'] = sql("select public.pub_brag_put(1, 'torsk', 5, 'x')", None, 'anon', expect_err=True)[0]
            # M1 landed 90 kg halibut at finnsnes this week; M2 only 10 kg cod there (her 18.4 kg cod is not borne out); M3 landed her saithe
            # at tromso only; M1 also last week (a landing outside the week does not count)
            for pl, port, sp, kg, gh in (('user_01MP1', 'finnsnes', 'kveite', 90, G0 + 10), ('user_01MP2', 'finnsnes', 'torsk', 10, G0 + 20), ('user_01MP3', 'tromso', 'sei', 30, G0 + 30), ('user_01MP3', 'finnsnes', 'sei', 30, G0 - 5)):
                sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq) values ('%s', %s, 2027, '%s', '%s', 'open', %s, 0)" % (pl, gh, port, sp, kg))
            wall = lambda u, ports="array['finnsnes','finnsnes-2']": jq("select public.pub_brag_get(%s, %d)" % (ports, W), u)
            g3 = wall(M3); MP['wall'] = [[r['user'], r['boat'], r['sp'], r['kg'], r['sk'], r['me']] for r in g3]
            MP['tromso'] = [r['user'] for r in wall(M1, "array['tromso']")]
            mid = g3[0]['id'] if g3 else ''
            MP['toast'] = [sql("select public.pub_brag_toast('%s', %d)" % (mid, W), M3, 'authenticated'), sql("select public.pub_brag_toast('%s', %d)" % (mid, W), M3, 'authenticated'),
                           sql("select public.pub_brag_toast('%s', %d)" % (mid, W), M1, 'authenticated'), sql("select public.pub_brag_toast('%s', %d)" % (mid, W), MG, 'authenticated'),
                           sql("select public.pub_brag_toast('%s', %d)" % (mid, W), M2, 'authenticated')]
            MP['after'] = [[r['sk'], r['mine'], r['me']] for r in wall(M3)] + [[r['sk'], r['mine'], r['me']] for r in wall(M1)]
            # the cheat check: an account marked (with the switch on) is off the wall
            sql("update public.world_cfg set v = 'true'::jsonb where k = 'cheat_on'"); sql("select public.cheat_flag('user_01MP1', 'cash', 1000, '{}'::jsonb)")
            MP['marked'] = len(wall(M3))
            sql("update public.cheat_flags set cleared_at = now() where player_id = 'user_01MP1'"); sql("update public.world_cfg set v = 'false'::jsonb where k = 'cheat_on'")
            # the live quiz: question 0 of week W is open from game hour W*168+110 to +0.075
            clock = lambda h: sql("create or replace function public.pub_live_clock() returns double precision language sql stable set search_path = public as $$ select %r::double precision $$" % h)
            ans = lambda u, q, k, room='finnsnes': sql("select public.pub_live_answer('%s', %d, %d, %d)" % (room, W, q, k), u, 'authenticated')
            clock(G0 + 110.01)
            MP['live'] = [ans(M1, 0, 1), ans(M1, 0, 2), ans(M1, 1, 0), ans(MG, 0, 1), ans(M2, 0, 7), ans(M2, 0, 0, 'Finn snes')]
            clock(G0 + 110.09); MP['late'] = ans(M2, 0, 0)
            clock(G0 + 110.11); MP['q1'] = ans(M2, 1, 2)
            MP['liveGet'] = [[r['user'], r['q'], r['k'], r['me']] for r in jq("select public.pub_live_get('finnsnes', %d)" % W, M3)]
            MP['other'] = len(jq("select public.pub_live_get('tromso', %d)" % W, M3))
            sql("create or replace function public.pub_live_clock() returns double precision language sql stable set search_path = public as $$ select world_gh() $$")
            MP['tables'] = [sql("select count(*) from public.%s" % t, M1, 'authenticated', expect_err=True)[0] for t in ('pub_brag', 'pub_brag_toasts', 'pub_live')]
            MP['clockPriv'] = sql("select public.pub_live_clock()", M1, 'authenticated', expect_err=True)[0]
            sql("delete from public.players where id = 'user_01MP1'")
            MP['deleted'] = [sql("select count(*) from public.%s where %s = 'user_01MP1'" % (t, c)) for t, c in (('pub_brag', 'player_id'), ('pub_brag_toasts', 'to_id'), ('pub_live', 'player_id'))]
        except Exception as e:
            MP['err'] = str(e)[:400]
        print(ok(not MP.get('err') and MP.get('put') == ['ok', 'ok', 'ok', 'no', 'no', 'no'] and MP.get('anon') is True
                 and MP.get('wall') == [['MP_Kari', 'Måkenb', 'kveite', 84.2, 0, False]] and MP.get('tromso') == ['MP_Per'] and MP.get('marked') == 0),
              'Puben 2 P5: skrøna viser bare fisk leveringene bærer (levert i havna den uka, minst vekten av arten), ikke gjest, ikke juksemerket, og navnet uten tegn', {k: MP.get(k) for k in ('err', 'put', 'anon', 'wall', 'tromso', 'marked')})
        print(ok(MP.get('toast') == ['ok', 'again', 'no', 'no', 'ok'] and MP.get('after') == [[2, True, False], [2, False, True]]),
              'Puben 2 P5: én skål per konto og fisk, aldri for egen, ikke for gjest; eieren ser antallet', {k: MP.get(k) for k in ('toast', 'after')})
        print(ok(MP.get('live') == ['ok', 'again', 'late', 'no', 'no', 'no'] and MP.get('late') == 'late' and MP.get('q1') == 'ok'
                 and MP.get('liveGet') == [['MP_Kari', 0, 1, False], ['MP_Ola', 1, 2, False]] and MP.get('other') == 0),
              'Puben 2 P5: live-quizen tar et svar bare mens spørsmålet er åpent etter serverens klokke, én gang; de andre i rommet ser det', {k: MP.get(k) for k in ('live', 'late', 'q1', 'liveGet', 'other')})
        print(ok(MP.get('tables') == [True] * 3 and MP.get('clockPriv') is True and MP.get('deleted') == ['0', '0', '0']),
              'Puben 2 P5: tabellene er lukket, klokka kan ikke kalles, og radene går med kontoen', {k: MP.get(k) for k in ('tables', 'clockPriv', 'deleted')})
        # Puben 2 P4 (steg 196, 20261205100000_poker_bord.sql; Jonas' answers 04.12.2026 in puben-2.md): the table between players in the
        # database. The ranking is the game's (eval7), the deck is the server's and each sees only her own cards, a move not made in 30 s
        # is a fold and two are up, an NPC makes room at once, a player alone at her own table is waited for, no krone is made or lost at
        # the table, the same device is refused, and the cash check takes off what one won from another over 50 000 kr net in seven
        # days (and all between two on the same network): a dumping is marked, an ordinary game is not. SQL_PKB=0 leaves the file out.
        PB = {}
        try:
            import random as _rnd
            QU = {k: {'sub': 'user_01PB' + k, 'role': 'authenticated'} for k in ('1', '2', '3', '4', '5', '6', '7', '8', '9', 'M', 'N', 'F')}
            QG = {'sub': '9a1c2a3e-0000-4000-8000-0000000000e1', 'role': 'authenticated', 'is_anonymous': True}
            for k, u in QU.items():
                sql("select public.tm_hello('{}')", u, 'authenticated')
                if k != '9': sql("select public.name_claim('PB_%s')" % ('Spiller' + k), u, 'authenticated')
            sql("select public.tm_hello('{}')", QG, 'authenticated')
            def qsave(k, cash): return sql("select public.save_put4('x', now(), 100, null, true, '%s', 'devQ', 'Q', false)" % json.dumps({'cash': cash, 'type': 'trebat', 'fleet': 1, 'bank': 0, 'debt': 0, 'types': ['trebat'], 'licv': 0}), QU[k], 'authenticated')
            ipq = lambda ip: "set request.headers = '%s'; " % json.dumps({'cf-connecting-ip': ip, 'x-forwarded-for': '6.6.6.6, ' + ip})   # (a forged x-forwarded-for is not read)
            def call(k, q, ip='10.1.1.' , err=False):
                u = QG if k == 'G' else QU[k]
                r = sql(ipq(ip + (k if ip.endswith('.') else '')) + q, u, 'authenticated', expect_err=err)
                return r if err else json.loads(r or 'null')
            def st(k, room): return call(k, "select public.pk_state('%s')" % room)
            dev = lambda k: 'dev' + k * 10
            T = lambda room, col: sql("select %s from public.pk_tables where room = '%s'" % (col, room))
            npcs = lambda room: int(sql("select count(*) from public.pk_seats where room = '%s' and mode = 'npc'" % room))
            nudge = lambda room, a=2, d=6: sql("update public.pk_tables set act_at = act_at - interval '%d seconds', done_at = done_at - interval '%d seconds' where room = '%s'" % (a, d, room))
            # the money at a table and round it: stacks, the pot of a hand in play, the three's purses, and the ledger (buy < 0, out > 0)
            def money(room):
                return int(sql("""select (select coalesce(sum(case when public.pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)) then t.stacks[s.seat] else s.stack end), 0) from public.pk_seats s where s.room = t.room and s.mode <> 'local')
                  + case when t.live and not t.done then (select sum(v) from unnest(t.total) v) else 0 end
                  + (select coalesce(sum(purse), 0) from public.pk_npc n where n.room = t.room) + (select coalesce(sum(kr), 0) from public.pk_ledger g where g.room = t.room)
                  from public.pk_tables t where t.room = '%s'""" % room))
            # (the ranking: 400 hands of seven against the game's eval7, through node)
            rnd = _rnd.Random(196); hands7 = [rnd.sample(range(52), 7) for _ in range(400)] + [[48, 0, 4, 8, 12, 33, 22], [51, 47, 43, 39, 35, 2, 6], [0, 1, 2, 3, 4, 5, 9]]
            js = subprocess.run(['node', '-e', "const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8')+';globalThis.P=POKER');console.log(JSON.stringify(JSON.parse(process.argv[2]).map(h=>P.eval7(h))))",
                                 os.path.join(ROOT, 'src', 'js', 'core', '09q-poker.js'), json.dumps(hands7)], capture_output=True, text=True)
            want7 = json.loads(js.stdout)
            got7 = json.loads(sql("select json_agg(public.pk_eval7(h) order by o) from (select array(select (x)::int from jsonb_array_elements_text(e) x) h, o from jsonb_array_elements('%s'::jsonb) with ordinality a(e, o)) q" % json.dumps(hands7)))
            PB['eval'] = [sum(1 for a, b in zip(want7, got7) if a == b), len(want7)]
            for k, c in (('1', 15000), ('2', 15000), ('3', 15000), ('4', 15000), ('5', 15000), ('6', 15000), ('7', 15000), ('8', 15000)): qsave(k, c)
            # who may sit: a guest, an account without a name, too much money, a bad buy-in
            PB['who'] = [call('G', "select public.pk_sit('pbmix', 5000, '%s')" % dev('g'), err=True)[1][:40], call('9', "select public.pk_sit('pbmix', 5000, '%s')" % dev('9'), err=True)[1][:40],
                         'cash' in call('1', "select public.pk_sit('pbmix', 100000, '%s')" % dev('1'), err=True)[1], 'bad buy' in call('1', "select public.pk_sit('pbmix', 1999, '%s')" % dev('1'), err=True)[1],
                         call('1', "select public.pk_state('pbmix')", err=True)[0] is False]
            PB['anon'] = sql("select public.pk_state('pbmix')", None, 'anon', expect_err=True)[0]
            # Q1 alone at the server's table: the three take the other chairs; the hand is dealt; she sees two cards of her own
            v1 = call('1', "select public.pk_sit('pbmix', 5000, '%s')" % dev('1'))
            PB['sit1'] = [v1['ok'], v1['ledger'] is not None, v1['view']['me'], npcs('pbmix'), v1['view']['live'], len(v1['view']['mine']),
                          sql("select kr from public.pk_ledger where id = %d" % v1['ledger'])]
            # Q2 from the same device: no; from her own: a full table makes an NPC get up at once (its stack back in its purse)
            PB['dev'] = 'device' in call('2', "select public.pk_sit('pbmix', 5000, '%s')" % dev('1'), err=True)[1]
            purse0 = int(sql("select sum(purse) from public.pk_npc where room = 'pbmix'")); m0 = money('pbmix')   # (her buy-in and her stack cancel in the room's sum)
            v2 = call('2', "select public.pk_sit('pbmix', 5000, '%s')" % dev('2'))
            PB['room'] = [npcs('pbmix'), sorted(x['mode'] for x in v2['view']['seats']), int(sql("select sum(purse) from public.pk_npc where room = 'pbmix'")) > purse0, money('pbmix') == m0]
            # each sees only her own cards: the views hold no other's cards before the showdown, and her own are hers in the deck
            # (Q2 came in the middle of a hand: she is dealt in at the next)
            for _ in range(40):
                a1 = st('1', 'pbmix'); a2 = st('2', 'pbmix')
                if a1['mine'] and a2['mine'] and not a1['done']: break
                nudge('pbmix')
            hv = json.loads(sql("select to_json(holes) from public.pk_tables where room = 'pbmix'"))
            def holes_of(v): m = v['me'] + 1; return [hv[2 * m - 2], hv[2 * m - 1]]
            PB['hidden'] = [a1['mine'] == holes_of(a1) and a2['mine'] == holes_of(a2), len(a2['mine']), a1.get('shown'), 'holes' in json.dumps(a1), 'five' in json.dumps(a1), a1['mine'] != a2['mine']]
            # play on for a while (the players call or check, now and then raise or fold; the three by their rule), and hold the sum
            sums = []; hands = set(); rng = _rnd.Random(7); acts = 0
            for it in range(70):
                for k in ('1', '2'):
                    v = st(k, 'pbmix')
                    if v['live'] and not v['done'] and v['toAct'] == v['me'] and v['legal']:
                        g = v['legal']; r_ = rng.random()
                        mv = ('raise', g['minTo']) if r_ < 0.15 and g['canRaise'] else ('fold', None) if r_ < 0.2 and not g['canCheck'] else ('check' if g['canCheck'] else 'call', None)
                        call(k, "select public.pk_act('pbmix', %d, '%s', %s)" % (v['hand'], mv[0], mv[1] if mv[1] is not None else 'null')); acts += 1
                    hands.add(v.get('hand'))
                nudge('pbmix'); sums.append(money('pbmix'))
                if int(sql("select count(*) from public.pk_seats where room = 'pbmix' and mode = 'table' and stack = 0 and not public.pk_mine((select t from public.pk_tables t where t.room = 'pbmix'), seat, player_id)")):
                    for k in ('1', '2'):
                        try: call(k, "select public.pk_rebuy('pbmix', 2000)")
                        except Exception: pass
            PB['play'] = [len(hands) >= 4, acts > 5, len(set(sums)) == 1 or [s_ - sums[0] for s_ in sums if s_ != sums[0]][:3]]
            PB['sum'] = (sums[0], sums[-1])
            # a move not made in 30 s: a check where she can, else a fold (09.12.2026), and two in a row she is up (her stack to the ledger) when the hand is done
            # (until it is k's turn; the other player meanwhile checks or calls, so she misses nothing herself)
            # (a player the deal left at 0 in the last hands above has no turn until she buys in again: the same rebuy as in the play loop)
            def wait_turn(k, room, n=40):
                for _ in range(n):
                    if int(sql("select count(*) from public.pk_seats where room = '%s' and mode = 'table' and stack = 0 and not public.pk_mine((select t from public.pk_tables t where t.room = '%s'), seat, player_id)" % (room, room))):
                        for o in ('1', '2'):
                            try: call(o, "select public.pk_rebuy('%s', 2000)" % room)
                            except Exception: pass
                    v = st(k, room)
                    if v['live'] and not v['done'] and v['toAct'] == v['me']: return v
                    for o in ('1', '2'):
                        if o == k or sql("select count(*) from public.pk_seats where room = '%s' and player_id = 'user_01PB%s'" % (room, o)) == '0': continue
                        u = st(o, room)
                        if u['live'] and not u['done'] and u['toAct'] == u['me'] and u['legal']:
                            call(o, "select public.pk_act('%s', %d, '%s', null)" % (room, u['hand'], 'check' if u['legal']['canCheck'] else 'call'))
                    nudge(room)
                return None
            w = wait_turn('2', 'pbmix'); before = money('pbmix')
            if not w: PB['late_why'] = sql("select string_agg(coalesce(player_id, npc) || ':' || mode || ':' || stack, ',' order by seat) from public.pk_seats where room = 'pbmix'")
            if w:
                sql("update public.pk_tables set act_at = now() - interval '31 seconds' where room = 'pbmix'"); x = st('1', 'pbmix')
                PB['late'] = [x['log'][-1]['t'] if x['log'] else None, x['log'][-1]['i'] == w['me'] if x['log'] else None, int(sql("select misses from public.pk_seats where player_id = 'user_01PB2'")), bool(w['legal'] and w['legal']['canCheck'])]
                w = wait_turn('2', 'pbmix')
                if w:
                    sql("update public.pk_tables set act_at = now() - interval '31 seconds' where room = 'pbmix'"); st('1', 'pbmix')
                    # (a time out where she can check keeps her in the hand, checked each time, until it is done: the time runs out again)
                    for _ in range(60):
                        u = st('1', 'pbmix')
                        if u['live'] and not u['done'] and u['toAct'] == u['me'] and u['legal']:
                            call('1', "select public.pk_act('pbmix', %d, '%s', null)" % (u['hand'], 'check' if u['legal']['canCheck'] else 'call'))
                        elif sql("select count(*) from public.pk_tables t join public.pk_seats s on s.room = t.room and s.seat = t.to_act where t.room = 'pbmix' and t.live and not t.done and s.player_id = 'user_01PB2'") == '1':
                            sql("update public.pk_tables set act_at = now() - interval '31 seconds' where room = 'pbmix'")
                        else: nudge('pbmix')
                        st('1', 'pbmix')
                        if sql("select count(*) from public.pk_seats where player_id = 'user_01PB2'") == '0': break
                PB['away'] = [sql("select count(*) from public.pk_seats where player_id = 'user_01PB2'"), sql("select data ->> 'why' from public.pk_ledger where player_id = 'user_01PB2' and kind = 'out' order by id desc limit 1"), money('pbmix') == before]
            # up mid-hand: folded, what is in front of her to the ledger, the hand goes on, no krone lost
            # (the three's purses filled again first: one who doubled his buy-in in the hands above has gone home, 09.12.2026)
            sql("update public.pk_npc set at = now() - interval '3 hours' where room = 'pbmix'")
            try: call('1', "select public.pk_rebuy('pbmix', 2000)")
            except Exception: pass
            w = wait_turn('1', 'pbmix'); before = money('pbmix'); PB['leave'] = ['no turn', sql("select stack from public.pk_seats where player_id = 'user_01PB1'")]
            if w:
                stk = w['stacks'][w['me']]; call('1', "select public.pk_leave('pbmix')")
                PB['leave'] = [sql("select kr from public.pk_ledger where player_id = 'user_01PB1' and kind = 'out' order by id desc limit 1") == str(stk), money('pbmix') == before,
                               sql("select count(*) from public.pk_seats where room = 'pbmix' and mode = 'table'")]
            # table stakes (09.12.2026, 20261210010000_poker_bordstakk.sql): an NPC who has 20 000 kr in front of him when a hand is done keeps
            # all of it at the table; nothing goes back into his purse (before: all over 12 000)
            sql("insert into public.pk_tables (room) values ('pbstakk') on conflict do nothing")
            sql("insert into public.pk_npc (room, npc, purse, at) values ('pbstakk', 'alf', 1000, now()) on conflict (room, npc) do update set purse = 1000, at = now()")
            sql("insert into public.pk_seats (room, seat, mode, npc, stack) values ('pbstakk', 1, 'npc', 'alf', 5000)")
            sql("""update public.pk_tables set live = true, done = true, inh = '{t,f,f,f}', who = '{"npc:alf","","",""}', stacks = '{20000,0,0,0}', done_at = now() - interval '6 seconds' where room = 'pbstakk'""")
            sql("select public.pk_save(public.pk_finish(t)) from public.pk_tables t where t.room = 'pbstakk'")
            PB['stakk'] = [sql("select stack from public.pk_seats where room = 'pbstakk' and npc = 'alf'"), sql("select purse from public.pk_npc where room = 'pbstakk' and npc = 'alf'")]
            # one who has doubled what he sat down with (25 000 kr from 12 000) gets up and goes home with it (Jonas 09.12.2026, «Reiser seg
            # ved 2×»): his chair empty, the kroner in his purse, and the next hand dealt without him (Kåre sits down, from his own purse)
            sql("insert into public.pk_tables (room) values ('pbhjem') on conflict do nothing")
            sql("insert into public.pk_npc (room, npc, purse, at) values ('pbhjem', 'alf', 1000, now()) on conflict (room, npc) do update set purse = 1000, at = now()")
            sql("insert into public.pk_seats (room, seat, mode, npc, stack, buy) values ('pbhjem', 1, 'npc', 'alf', 5000, 12000)")
            sql("""update public.pk_tables set live = true, done = true, inh = '{t,f,f,f}', who = '{"npc:alf","","",""}', stacks = '{25000,0,0,0}', done_at = now() - interval '6 seconds' where room = 'pbhjem'""")
            sql("select public.pk_save(public.pk_finish(t)) from public.pk_tables t where t.room = 'pbhjem'")
            hj0 = [sql("select count(*) from public.pk_seats where room = 'pbhjem' and npc = 'alf'"), sql("select purse || ':' || (to_jsonb(n) ->> 'home_at' is not null) from public.pk_npc n where room = 'pbhjem' and npc = 'alf'")]
            sql("insert into public.pk_seats (room, seat, mode, player_id, stack, seen_at) values ('pbhjem', 2, 'table', 'user_01PBF', 5000, now())")
            sql("select public.pk_save(public.pk_deal(t)) from public.pk_tables t where t.room = 'pbhjem'")
            PB['hjem'] = hj0 + [sql("select string_agg(npc, ',' order by npc) from public.pk_seats where room = 'pbhjem' and mode = 'npc'")]
            sql("delete from public.pk_seats where room = 'pbhjem'")
            # the time running out where she can check (09.12.2026, 20261210010000_poker_bordstakk.sql): a check, not a fold; and where she
            # cannot, a fold as before (a hand set up by hand: she in chair 1 to act, Alf in chair 2; before the flop, the bets 100/100 or 100/300)
            for room_, bets_, cur_ in (('pbfrist', '{100,100,0,0}', 100), ('pbfrist2', '{100,300,0,0}', 300)):
                sql("insert into public.pk_tables (room) values ('%s') on conflict do nothing" % room_)
                sql("insert into public.pk_npc (room, npc, purse, at) values ('%s', 'alf', 0, now()) on conflict (room, npc) do update set purse = 0, at = now()" % room_)
                sql("insert into public.pk_seats (room, seat, mode, player_id, stack, seen_at) values ('%s', 1, 'table', 'user_01PBF', 5000, now())" % room_)
                sql("insert into public.pk_seats (room, seat, mode, npc, stack) values ('%s', 2, 'npc', 'alf', 5000)" % room_)
                sql("""update public.pk_tables set live = true, done = false, dealer = 2, inh = '{t,t,f,f}', who = '{"user_01PBF","npc:alf","",""}', stacks = '{4900,%d,0,0}',
                       bets = '%s', total = '%s', acted = '{f,t,f,f}', cur_bet = %d, to_act = 1, street = 0, holes = '{0,1,2,3,-1,-1,-1,-1}', five = '{4,5,6,7,8}', board = '{}',
                       log = '[]', act_at = now() - interval '31 seconds', updated_at = now() where room = '%s'""" % (5000 - cur_, bets_, bets_, cur_, room_))
                sql("select public.pk_tick('%s')" % room_)
                PB.setdefault('frist', []).append([sql("select l ->> 't' from public.pk_tables t, jsonb_array_elements(t.log) l where t.room = '%s' and (l ->> 'i')::int = 0 limit 1" % room_),
                                                   sql("select misses from public.pk_seats where room = '%s' and player_id = 'user_01PBF'" % room_)])
                sql("delete from public.pk_seats where room = '%s'" % room_)
            # alone at her own table (pk_here): she holds a chair; another who sits down waits for her; she comes into her own chair
            h3 = call('3', "select public.pk_here('pblocal', '%s')" % dev('3')); PB['here'] = [h3['want'], h3['view']['me']]
            v4 = call('4', "select public.pk_sit('pblocal', 5000, '%s')" % dev('4')); h3b = call('3', "select public.pk_here('pblocal', '%s')" % dev('3'))
            PB['wait'] = [h3b['want'], v4['view']['live'], [x['want'] for x in v4['view']['seats'] if x['mode'] == 'local']]
            v3 = call('3', "select public.pk_sit('pblocal', 5000, '%s')" % dev('3'))
            PB['come'] = [v3['view']['me'] == h3['view']['me'], v3['view']['live'], sorted(x['mode'] for x in v3['view']['seats'])]
            for k in ('3', '4'): call(k, "select public.pk_leave('pblocal')")
            # the ledger into the save: pending, done once
            pend = call('1', "select public.pk_pending()"); ids = [r_['id'] for r_ in pend]
            call('1', "select public.pk_done(array[%s]::bigint[])" % ','.join(map(str, ids))); PB['ledger'] = [len(ids) >= 2, sorted(set(r_['kind'] for r_ in pend)), call('1', "select public.pk_pending()")]
            PB['read'] = [sql("select count(*) from public.%s" % tb, QU['1'], 'authenticated', expect_err=True)[0] for tb in ('pk_tables', 'pk_seats', 'pk_ledger', 'pk_flow', 'pk_npc')]
            PB['priv'] = [sql(q, QU['1'], 'authenticated', expect_err=True)[0] for q in ("select public.pk_tick('pbmix')", "select public.pk_tick_all()", "select public.pk_eval7(array[1,2,3,4,5])", "select public.pk_view('pbmix', 'user_01PB2')")]
            # rigged hands between two players with no NPC (their purses empty): b wins a's stack all in
            def duel(room, a, b, buy_a, buy_b, ip_a, ip_b, times=1):
                sql("insert into public.pk_tables (room) values ('%s') on conflict do nothing" % room)
                for n_ in ('alf', 'kare', 'ottar'): sql("insert into public.pk_npc (room, npc, purse, at) values ('%s', '%s', 0, now()) on conflict (room, npc) do update set purse = 0, at = now()" % (room, n_))
                call(a, "select public.pk_sit('%s', %d, '%s')" % (room, buy_a, dev(a)), ip=ip_a); call(b, "select public.pk_sit('%s', %d, '%s')" % (room, buy_b, dev(b)), ip=ip_b)
                for _ in range(times):
                    va = call(a, "select public.pk_state('%s')" % room, ip=ip_a)
                    if not va['live']: break
                    ma, mb = va['me'] + 1, [x['seat'] for x in va['seats'] if x['mode'] == 'table' and not x['me']][0] + 1
                    hz = [-1] * 8; hz[2 * ma - 2:2 * ma] = [20, 1]; hz[2 * mb - 2:2 * mb] = [51, 50]   # (7c 2d against two aces)
                    sql("update public.pk_tables set holes = '{%s}', five = '{12,25,34,43,4}' where room = '%s'" % (','.join(map(str, hz)), room))
                    for _ in range(6):
                        for k_, ip_ in ((a, ip_a), (b, ip_b)):
                            v = call(k_, "select public.pk_state('%s')" % room, ip=ip_)
                            if v['live'] and not v['done'] and v['toAct'] == v['me']:
                                call(k_, "select public.pk_act('%s', %d, '%s', %d)" % (room, v['hand'], 'raise' if k_ == a else 'call', 10 ** 9), ip=ip_)
                    nudge(room); call(a, "select public.pk_state('%s')" % room, ip=ip_a)
                for k_, ip_ in ((a, ip_a), (b, ip_b)): call(k_, "select public.pk_leave('%s')" % room, ip=ip_)
                return sql("select kr || ':' || odd from public.pk_ledger where player_id = 'user_01PB%s' and kind = 'out' and room = '%s' order by id desc limit 1" % (b, room))
            # an ordinary game: 4 000 kr won from another (different devices and networks): nothing unusual, and the rise is explained
            qsave('5', 15000); qsave('6', 15000)
            PB['norm'] = duel('pbnorm', '5', '6', 4000, 4000, '10.5.5.', '10.6.6.')
            for k, c in (('5', 11000), ('6', 11000)): qsave(k, c)   # (the buy-ins taken in the saves)
            qsave('6', 19000); PB['normF'] = [json.loads(sql("select coalesce(jsonb_agg(kind), '[]') from public.cheat_flags where player_id = 'user_01PB6'")), float(sql("select coalesce(max(kr), 0) from public.cheat_cash where player_id = 'user_01PB6'") or 0)]
            # two on one network: all she won counts as unusual
            PB['ip'] = duel('pbip', '7', '8', 3000, 3000, '10.7.7.7', '10.7.7.7')
            # the dumping: one account brings a million and loses it all in to another, who takes it up: the unusual is all over 50 000,
            # and the rise in her save is marked
            qsave('3', 2000000); qsave('4', 15000)
            PB['dump'] = duel('pbdump', '3', '4', 1000000, 5000, '10.3.3.', '10.4.4.', times=10)
            qsave('4', 10000); qsave('4', 1015000)
            PB['dumpF'] = [json.loads(sql("select coalesce(jsonb_agg(kind), '[]') from public.cheat_flags where player_id = 'user_01PB4'")), float(sql("select coalesce(max(kr), 0) from public.cheat_cash where player_id = 'user_01PB4'") or 0)]   # (the flag's data can be another check's: what this one left unexplained)
            PB['flows'] = sql("select count(*) || ':' || bool_or(same_ip) from public.pk_flow")
            # money written in behind a buy-in (kontrollen 05.12.2026): a million in the save with a buy-in of a million applied between two
            # saves shows no rise, and the payout after would explain it; the buy-in applied counts back on the rise. And an honest
            # sitting (half a million in, the same out, split over three saves) is no rise at all
            def fresh(k, cash):
                qsave(k, cash); sql("delete from public.cheat_flags where player_id = 'user_01PB%s'; delete from public.cheat_cash where player_id = 'user_01PB%s'" % (k, k))
            accq = lambda k: float(sql("select coalesce(max(kr), 0) from public.cheat_cash where player_id = 'user_01PB%s'" % k) or 0)
            flq = lambda k: json.loads(sql("select coalesce(jsonb_agg(kind), '[]') from public.cheat_flags where player_id = 'user_01PB%s' and cleared_at is null" % k))
            def applied(k):
                ids = [r_['id'] for r_ in call(k, "select public.pk_pending()")]
                if ids: call(k, "select public.pk_done(array[%s]::bigint[])" % ','.join(map(str, ids)))
            fresh('M', 1000000); call('M', "select public.pk_sit('pbmask', 1000000, '%s')" % dev('M')); applied('M'); qsave('M', 1000000)
            call('M', "select public.pk_leave('pbmask')"); applied('M'); qsave('M', 2000000)
            PB['mask'] = [flq('M'), accq('M')]
            sql("insert into public.pk_tables (room) values ('pbhonest') on conflict do nothing")
            for n_ in ('alf', 'kare', 'ottar'): sql("insert into public.pk_npc (room, npc, purse, at) values ('pbhonest', '%s', 0, now()) on conflict (room, npc) do update set purse = 0, at = now()" % n_)
            fresh('N', 1000000); call('N', "select public.pk_sit('pbhonest', 500000, '%s')" % dev('N')); applied('N'); qsave('N', 500000)
            call('N', "select public.pk_leave('pbhonest')"); applied('N'); qsave('N', 1000000)
            PB['honest'] = [flq('N'), accq('N')]
        except Exception as e:
            PB['err'] = str(e)[:300]
        print(ok(not PB.get('err') and PB.get('eval') == [403, 403]), 'Puben 2 P4: databasens rangering er den samme som spillets eval7 (403 hender)', {k: PB.get(k) for k in ('err', 'eval')})
        print(ok(PB.get('who') and 'guest' in PB['who'][0] and 'name' in PB['who'][1] and PB['who'][2:] == [True, True, True] and PB.get('anon')),
              'Puben 2 P4: gjest, konto uten navn, mer enn kontantene og et innkjøp under 2 000 nektes; anon kommer ikke inn', {k: PB.get(k) for k in ('who', 'anon')})
        print(ok(PB.get('sit1') == [True, True, 1, 3, True, 2, '-5000'] and PB.get('dev') is True and PB.get('room') == [2, ['npc', 'npc', 'table', 'table'], True, True]),
              'Puben 2 P4: alene ved bordet tar de tre de andre stolene; samme enhet nektes; en NPC reiser seg med en gang for en spiller', {k: PB.get(k) for k in ('sit1', 'dev', 'room')})
        print(ok(PB.get('hidden') == [True, 2, None, False, False, True]),
              'Puben 2 P4: hver ser bare sine egne kort før oppgjøret', PB.get('hidden'))
        print(ok(PB.get('play') and PB['play'][:2] == [True, True] and PB['play'][2] is True), 'Puben 2 P4: hender spilt med to spillere og NPC-ene: ingen krone skapt eller borte', {k: PB.get(k) for k in ('play', 'sum')})
        print(ok(PB.get('late') and PB['late'][1:3] == [True, 1] and PB['late'][0] == ('check' if PB['late'][3] else 'fold') and PB.get('away') == ['0', 'away', True]),
              'Puben 2 P4: et trekk som ikke kommer på 30 s er sjekk der det ikke koster noe, ellers kast (09.12.2026); to på rad og hun reiser seg, stakken til hovedboka', {k: PB.get(k) for k in ('late', 'away', 'late_why')})
        print(ok(PB.get('frist') == [['check', '1'], ['fold', '1']]), 'serverbordet (09.12.2026): tida går ut der hun kan sjekke: sjekk; der det koster noe: kast; begge teller som et trekk hun ikke gjorde', PB.get('frist'))
        print(ok(PB.get('hjem') and PB['hjem'][:2] == ['0', '26000:true'] and 'alf' not in (PB['hjem'][2] or '') and 'kare' in (PB['hjem'][2] or '')),
              'serverbordet (09.12.2026, «Reiser seg ved 2×»): Alf med 25 000 kr etter å ha satt seg med 12 000 går hjem med dem (pungen), og neste hånd deles uten ham', PB.get('hjem'))
        print(ok(PB.get('stakk') == ['20000', '1000']), 'serverbordet, table stakes (09.12.2026): en NPC med 20 000 kr foran seg etter en hånd beholder alt ved bordet, ingenting tilbake i pungen', PB.get('stakk'))
        print(ok(PB.get('leave') and PB['leave'][:2] == [True, True]), 'Puben 2 P4: opp midt i en hånd: kastet, stakken til hovedboka, ingen krone borte', PB.get('leave'))
        print(ok(PB.get('here') == [False, 1] and PB.get('wait') == [True, False, [True]] and PB.get('come') and PB['come'][:2] == [True, True] and PB['come'][2].count('table') == 2),
              'Puben 2 P4: alene ved sitt eget bord holder hun stolen; den som setter seg, venter på henne; hun kommer i sin egen stol', {k: PB.get(k) for k in ('here', 'wait', 'come')})
        print(ok(PB.get('ledger') and PB['ledger'][0] and PB['ledger'][1] == ['buy', 'out'] and PB['ledger'][2] == [] and all(PB.get('read') or [False]) and all(PB.get('priv') or [False])),
              'Puben 2 P4: hovedboka hentes og merkes ferdig én gang; ingen spiller leser tabellene eller kaller det indre', {k: PB.get(k) for k in ('ledger', 'read', 'priv')})
        print(ok(PB.get('norm') == '8000:0' and PB.get('normF') == [[], 0.0] and PB.get('ip') == '6000:3000'),
              'Puben 2 P4: et vanlig spill (4 000 kr vunnet) er ikke uvanlig og ikke merket; alt mellom to på samme nett er uvanlig', {k: PB.get(k) for k in ('norm', 'normF', 'ip')})
        print(ok(PB.get('mask') and PB['mask'][0] == ['cash'] and PB['mask'][1] > 300000 and PB.get('honest') == [[], 0.0]),
              'Puben 2 P4: penger skrevet inn bak et innkjøp merkes (innkjøpet telles tilbake på økningen); et ærlig innkjøp og utbetaling over tre lagringer gir ingen økning', {k: PB.get(k) for k in ('mask', 'honest')})
        print(ok(PB.get('dump') == '1005000:950000' and PB.get('dumpF') and PB['dumpF'][0] == ['cash'] and PB['dumpF'][1] > 300000),
              'Puben 2 P4: en million dumpet fra én konto til en annen: 950 000 uvanlig, og økningen merkes', {k: PB.get(k) for k in ('dump', 'dumpF', 'flows')})
        # VHF talk V2 (steg 208, 20261208090000_vhf_ticket.sql; docs/planer/vhf-tale.md): the talk relay's ticket. Without its own secret in
        # Vault it refuses; with it, a ticket of «V1.<id>.<send>.<lag>.<expiry>.<nonce>.<hmac>» signed with that secret (checked here as
        # the relay checks it), the public id, the lag's id, 60 s, a new nonce each time. Talking is for one who is not a guest, not
        # banned, not silenced, 13 or older by the birth year she gave, and has a name; each of the others gets a ticket to listen and
        # the reason. anon cannot ask. SQL_VHF=0 leaves the file out (the checks seen red without it).
        VH = {}
        try:
            import hashlib, hmac as _hmac
            W = {k: {'sub': 'user_01VH' + k, 'role': 'authenticated'} for k in 'ABCDEFGHI'}
            yr = int(sql("select extract(year from now())::int"))
            for k, by in (('A', 1980), ('B', yr - 13), ('C', yr - 12), ('D', None), ('E', 1990), ('F', 1990), ('G', 1990), ('H', 1990), ('I', 1990)):
                sql("select public.tm_hello('{}')", W[k], 'authenticated')
                if by is not None: sql("select public.tm_consent(true, %d)" % by, W[k], 'authenticated')
                if k != 'H': sql("select public.name_claim('Vhf_%s')" % k, W[k], 'authenticated')
            VH['off'] = sql("select public.vhf_ticket()", W['A'], 'authenticated', expect_err=True)
            VKEY = '6b' * 32
            sql("insert into vault.decrypted_secrets (name, decrypted_secret) values ('vhf_secret', '%s')" % VKEY)
            sql("update public.players set guest = true where id = 'user_01VHE'")
            sql("insert into public.chat_mutes (player_id, until) values ('user_01VHF', now() + interval '1 day'), ('user_01VHI', now() - interval '1 minute')")
            sql("insert into public.bans (player_id, status) values ('user_01VHG', 'aktiv')")
            lid = VH['lid'] = json.loads(sql("select public.lag2_create('Radiolaget')", W['A'], 'authenticated'))['id']
            def vt(k):
                r = json.loads(sql("select public.vhf_ticket()", W[k], 'authenticated'))
                pay, _, sig = r['t'].rpartition('.'); f = pay.split('.')
                return {'ok': _hmac.compare_digest(_hmac.new(VKEY.encode(), pay.encode(), hashlib.sha256).hexdigest(), sig), 'f': f, 'n': len(r['t']), 'send': r['send'], 'why': r['why'], 'until': r.get('until'), 'lag': r['lag']}
            now_s = int(time.time()); T = {k: vt(k) for k in 'ABCDEFGHI'}; tA2 = vt('A')
            VH['all'] = {k: (t['ok'], t['f'][0], t['f'][2], t['send'], t['why'], t['lag'], t['f'][3]) for k, t in T.items()}
            VH['A'] = [T['A']['f'][1] == hashlib.md5(b'dsbuser_01VHA').hexdigest()[:10], T['A']['f'][3] == str(lid), 58 <= int(T['A']['f'][4]) - now_s <= 62,
                       len(T['A']['f'][5]) == 16, T['A']['f'][5] != tA2['f'][5], T['A']['n'] < 180]
            VH['until'] = T['F']['until'] is not None and T['A']['until'] is None
            VH['anon'] = sql("select public.vhf_ticket()", {}, 'anon', expect_err=True)[0]
            VH['nobody'] = sql("select public.vhf_ticket()", {'sub': 'user_01NOPE', 'role': 'authenticated'}, 'authenticated', expect_err=True)[0]
            VH['priv'] = [sql("select has_function_privilege('%s', 'public.vhf_ticket()', 'execute')" % r) for r in ('anon', 'authenticated')]
            # its own secret: rt_ticket reads only rt_secret (made bad above), so it stays off with the VHF secret in
            VH['rt'] = sql("select split_part(public.rt_ticket(), '.', 1)", W['A'], 'authenticated', expect_err=True)
            n0 = sql("select count(*) from pg_proc where proname = 'vhf_ticket'")
            VH['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208090000_vhf_ticket.sql')).returncode,
                           n0 == sql("select count(*) from pg_proc where proname = 'vhf_ticket'"), vt('A')['ok']]
            sql("update vault.decrypted_secrets set decrypted_secret = 'short' where name = 'vhf_secret'")
            VH['bad'] = sql("select public.vhf_ticket()", W['A'], 'authenticated', expect_err=True)
        except Exception as e: VH['err'] = str(e)[:400]
        want = {'A': (True, 'V1', '1', True, None, True, str(VH.get('lid'))), 'B': (True, 'V1', '1', True, None, False, '0'), 'C': (True, 'V1', '0', False, 'age', False, '0'),
                'D': (True, 'V1', '0', False, 'age', False, '0'), 'E': (True, 'V1', '0', False, 'guest', False, '0'), 'F': (True, 'V1', '0', False, 'muted', False, '0'),
                'G': (True, 'V1', '0', False, 'banned', False, '0'), 'H': (True, 'V1', '0', False, 'name', False, '0'), 'I': (True, 'V1', '1', True, None, False, '0')}
        print(ok(VH.get('off', [0])[0] and 'vhf off' in VH['off'][1] and VH.get('all') == want and VH.get('A') == [True] * 6 and VH.get('until')),
              'VHF-billetten: refused without its own secret; signed with it; the public id, the lag\'s id, 60 s, a new nonce; talks: the adult with a name and one who turns 13 this year; listens only: under 13, no birth year, a guest, silenced (with until), banned, no name; a silence run out talks again', VH.get('off'), VH.get('all'), VH.get('A'), VH.get('err'))
        print(ok(VH.get('anon') and VH.get('nobody') and VH.get('priv') == ['f', 't'] and VH.get('rerun') == [0, True, True] and VH.get('bad', [0])[0] and 'vhf off' in VH['bad'][1] and VH.get('rt', [1])[0] and 'rt off' in VH['rt'][1]),
              'VHF-billetten: not for anon or a player who is not there; the file runs twice; a bad secret refuses; rt_ticket does not take the VHF secret', VH.get('anon'), VH.get('nobody'), VH.get('priv'), VH.get('rerun'), VH.get('bad'), VH.get('rt'))
        # VHF talk V3 (steg 209, 20261208160000_vhf_alder.sql; Jonas 08.12.2026 «Eget fødselsår»): the birth year for the talk's age
        # limit on its own, without the consent to the measuring. One with no year and no consent gives it once and may talk; a second
        # year is not taken; a no to the measuring afterwards leaves the talk's year (the consent's is deleted as before); under 13, a
        # year that is not a year, and a guest keep nothing; anon cannot ask; the file runs twice. SQL_VALDER=0 leaves the file out.
        VA = {}
        try:
            # (the VHF ticket's checks above ran 20261208090000_vhf_ticket.sql again, which put the old vhf_ticket back: this file again
            # first, as the database has them in order)
            VA['first'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208160000_vhf_alder.sql')).returncode if os.environ.get('SQL_VALDER') != '0' else None
            VKEY2 = '6c' * 32
            sql("update vault.decrypted_secrets set decrypted_secret = '%s' where name = 'vhf_secret'" % VKEY2)
            WA = {k: {'sub': 'user_01VA' + k, 'role': 'authenticated'} for k in 'JKL'}
            for k in 'JKL':
                sql("select public.tm_hello('{}')", WA[k], 'authenticated'); sql("select public.name_claim('Vha_%s')" % k, WA[k], 'authenticated')
            tk = lambda w: (lambda r: (r['send'], r['why']))(json.loads(sql("select public.vhf_ticket()", w, 'authenticated')))
            by = lambda w, y: (lambda r: (r['ok'], r['why']))(json.loads(sql("select public.vhf_birth_year(%s)" % y, w, 'authenticated')))
            col = lambda k: sql("select coalesce(birth_year::text, '-') || '/' || coalesce(talk_birth_year::text, '-') from public.players where id = 'user_01VA%s'" % k)
            VA['J'] = [tk(WA['J']), by(WA['J'], 1985), tk(WA['J']), by(WA['J'], 1970), col('J')]
            sql("select public.tm_consent(false, null)", WA['J'], 'authenticated')
            VA['Jno'] = [tk(WA['J']), col('J'), sql("select consent::text from public.players where id = 'user_01VAJ'")]
            VA['K'] = [by(WA['K'], yr - 12), col('K'), tk(WA['K']), by(WA['K'], yr - 13), tk(WA['K'])]
            VA['L'] = [by(WA['L'], 1800), by(WA['L'], yr + 1), by(WA['L'], 'null'), col('L')]
            VA['guest'] = by(W['E'], 1980); VA['known'] = by(W['A'], 1970); VA['Aby'] = sql("select coalesce(talk_birth_year::text, '-') from public.players where id = 'user_01VHA'")
            VA['anon'] = sql("select public.vhf_birth_year(1980)", {}, 'anon', expect_err=True)[0]
            VA['priv'] = [sql("select has_function_privilege('%s', 'public.vhf_birth_year(int)', 'execute')" % r) for r in ('anon', 'authenticated')]
            VA['rerun'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208160000_vhf_alder.sql')).returncode
            VA['after'] = [tk(WA['J']), col('J')]
        except Exception as e: VA['err'] = str(e)[:400]
        print(ok(VA.get('J') == [(False, 'age'), (True, None), (True, None), (False, 'known'), '-/1985'] and VA.get('Jno') == [(True, None), '-/1985', 'false']),
              'VHF-fødselsåret: uten samtykke og uten år er billetten «age»; året gitt én gang gir tale, et nytt år tas ikke; nei til målingen etterpå sletter ikke talens år', VA.get('J'), VA.get('Jno'), VA.get('err'))
        print(ok(VA.get('K') == [(False, 'young'), '-/-', (False, 'age'), (True, None), (True, None)] and VA.get('L') == [(False, 'bad'), (False, 'bad'), (False, 'bad'), '-/-']
                 and VA.get('guest') == (False, 'guest') and VA.get('known') == (False, 'known') and VA.get('Aby') == '-'),
              'VHF-fødselsåret: under 13, et år som ikke er et år og en gjest lagrer ingenting; den som har året fra samtykket, får «known»; den som fyller 13 i år, kan snakke', VA.get('K'), VA.get('L'), VA.get('guest'), VA.get('known'), VA.get('Aby'))
        print(ok(VA.get('anon') and VA.get('priv') == ['f', 't'] and VA.get('rerun') == 0 and VA.get('after') == [(True, None), '-/1985']),
              'VHF-fødselsåret: ikke for anon; fila kan kjøres to ganger og endrer ingenting som er lagret', VA.get('anon'), VA.get('priv'), VA.get('rerun'), VA.get('after'))
        # VHF talk V4 (steg 210, 20261208200000_vhf_rapport.sql; docs/planer/vhf-tale.md V4): the report with the last 60 s heard, the
        # threshold, the admin and the relay's counts. A report keeps the clip as sent; the same reporter on the same player within the
        # hour, oneself, a player who is not there, a reason that is not one, and a clip over 600 000 bytes are refused; a guest may
        # report but counts toward nothing. Three different reporters within a day (accounts older than a day) give 24 h without sending
        # (the ticket says 'muted' with until) and a word for the relay signed with vhf_secret; two do not, nor a new account or a guest
        # as the third. The admin sees the reports with the sound, «seen» takes them out of the count and lifts the silence; the reports
        # go after 90 days (the cron job's own statements run here), the counts are taken only when signed. SQL_VRAP=0 leaves the file out.
        VR = {}
        try:
            import base64 as _b64, hashlib as _hl, hmac as _hm
            # (the birth year's checks above ran 20261208160000_vhf_alder.sql again, which put its vhf_ticket back: this file again first)
            VR['run'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208200000_vhf_rapport.sql')).returncode if os.environ.get('SQL_VRAP') != '0' else None
            VKEY3 = '6d' * 32
            sql("update vault.decrypted_secrets set decrypted_secret = '%s' where name = 'vhf_secret'" % VKEY3)
            WR = {k: {'sub': 'user_01VR' + k, 'role': 'authenticated'} for k in 'TPQRSUNG'}
            for k in 'TPQRSUNG':
                sql("select public.tm_hello('{}')", WR[k], 'authenticated'); sql("select public.name_claim('Vhr_%s')" % k, WR[k], 'authenticated')
                sql("select public.tm_consent(true, 1980)", WR[k], 'authenticated')
            sql("update public.players set created_at = now() - interval '3 days' where id in ('user_01VRP', 'user_01VRQ', 'user_01VRR', 'user_01VRS', 'user_01VRU', 'user_01VRG')")
            sql("update public.players set guest = true where id = 'user_01VRG'")
            pubid = lambda k: _hl.md5(('dsbuser_01VR' + k).encode()).hexdigest()[:10]
            T = pubid('T'); clip = b'VC1' + bytes(range(256)) * 4; c64 = _b64.b64encode(clip).decode()
            rep = lambda k, who=T, why=0, c=c64, cq=None: json.loads(sql("select public.vhf_report('%s', %s, %s, 12.5, 16)" % (who, why, cq or ("'%s'" % c if c is not None else 'null')), WR[k], 'authenticated'))
            short = lambda r: (r['ok'], r['why'], r.get('muted'))
            tk = lambda k: (lambda r: (r['send'], r['why'], r.get('until') is not None))(json.loads(sql("select public.vhf_ticket()", WR[k], 'authenticated')))
            VR['first'] = [short(rep('P')), short(rep('P')), short(rep('P', pubid('P'))), short(rep('P', 'ffffffffff')), short(rep('Q', why=4)),
                           short(rep('Q', cq="encode(decode(repeat('78', 600001), 'hex'), 'base64')")), tk('T')]
            VR['kept'] = sql("select clip = decode('%s', 'base64') and secs = 12.5 and ch = 16 and not guest from public.vhf_reports where reporter_id = 'user_01VRP'" % c64)
            # a guest, an account made today and one of age without sound report: kept, but no silence; the second reporter of age with
            # sound: none yet (the kontroll of steg 210: a report without sound counted, so three accounts could silence anyone by id)
            VR['weak'] = [short(rep('G')), short(rep('N')), short(rep('Q', c=None)), short(rep('S')), tk('T')]
            third = rep('R')
            m = third.get('m') or ''; pay, _, sg = m.rpartition('.'); f = pay.split('.')
            VR['third'] = [short(third), f[:2] == ['M1', T], 58 <= int(f[2]) - int(time.time()) <= 62 if len(f) > 2 else False, len(f) == 4 and len(f[3]) == 16,
                           _hm.compare_digest(_hm.new(VKEY3.encode(), pay.encode(), _hl.sha256).hexdigest(), sg), tk('T'),
                           sql("select round(extract(epoch from until - now()) / 3600) from public.vhf_mutes where player_id = 'user_01VRT'")]
            VR['fourth'] = short(rep('U'))   # (silenced already: no new word)
            # the admin: the reports with the sound; a player cannot ask; «seen» takes them out of the count and lifts the silence
            ADMV = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADMV['sub'])
            L = json.loads(sql("select public.admin_vhf_reports(50)", ADMV, 'authenticated'))
            row = [x for x in L if x['who'] == T][0]
            rid = [r['id'] for r in row['reps'] if r['by'] == pubid('P')][0]
            VR['adm'] = [row['user'], row['n'], row['by'], row['why'], row['vhf_until'] is not None, sum(1 for r in row['reps'] if r['guest']), sql("select public.admin_vhf_clip(%d)" % rid, ADMV, 'authenticated') == c64]
            VR['noadm'] = [sql("select public.admin_vhf_reports(5)", WR['P'], 'authenticated', expect_err=True)[0], sql("select public.admin_vhf_seen('%s', true)" % T, WR['P'], 'authenticated', expect_err=True)[0],
                           sql("select public.admin_vhf_clip(%d)" % rid, dict(ADMV, aal='aal1'), 'authenticated', expect_err=True)[0]]
            VR['seen'] = [sql("select public.admin_vhf_seen('%s', true)" % T, ADMV, 'authenticated'), tk('T')]
            # (seen reports count no more: a new reporter of age alone gives no silence)
            sql("delete from public.vhf_reports where reporter_id = 'user_01VRP'")
            VR['after'] = [short(rep('P')), tk('T')]
            # 90 days: the cron job's own statements, read from the file, on a report 91 days old and one 89 days old
            srcf = open(os.path.join(ROOT, 'supabase', 'migrations', '20261208200000_vhf_rapport.sql')).read() if os.environ.get('SQL_VRAP') != '0' else ''
            job = re.search(r"cron\.schedule\('dsb-vhf', '[^']*', \$c\$(.*?)\$c\$", srcf, re.S)
            sql("update public.vhf_reports set at = now() - interval '91 days' where reporter_id = 'user_01VRQ'; update public.vhf_reports set at = now() - interval '89 days' where reporter_id = 'user_01VRR'")
            if job: sql(job.group(1))
            VR['gone'] = [sql("select count(*) from public.vhf_reports where reporter_id = 'user_01VRQ'"), sql("select count(*) from public.vhf_reports where reporter_id = 'user_01VRR'")]
            # the relay's counts: signed with the secret (one of two sigs is enough), a repeat changes nothing, unsigned or old is not taken
            hr = int(time.time()) // 3600 * 3600
            body = json.dumps({'v': 1, 'p': 'ab12cd34', 'h': hr, 'talk_s': 600.0, 'overs': 40, 'chans': 3, 'peak': 12}, separators=(',', ':'))
            sg = _hm.new(VKEY3.encode(), body.encode(), _hl.sha256).hexdigest()
            put = lambda b, s, w={}: sql("select public.vhf_stats_put('%s', '%s')" % (b.replace("'", "''"), s), w, 'anon')
            old = json.dumps({'v': 1, 'p': 'ab12cd34', 'h': hr - 3 * 86400, 'talk_s': 1.0, 'overs': 1, 'chans': 1, 'peak': 1}, separators=(',', ':'))
            VR['put'] = [put(body, ('0' * 64) + '.' + sg), put(body, sg), put(body, '0' * 64), put(old, _hm.new(VKEY3.encode(), old.encode(), _hl.sha256).hexdigest()),
                         sql("select count(*) || '/' || sum(talk_s) from public.vhf_stats")]
            ST = json.loads(sql("select public.admin_vhf_stats(3)", ADMV, 'authenticated'))
            VR['stats'] = [len(ST), ST[0]['talk_min'], ST[0]['overs'], ST[0]['chans'], ST[0]['reports'], ST[0]['per_1000']]
            # a guest has 5 reports an hour (the kontroll of steg 210: cheap guest accounts could fill the table with clips); one is on T
            VR['gcap'] = [short(rep('G', pubid(k))) for k in 'PQRSU']
            VR['priv'] = [sql("select has_function_privilege('%s', 'public.vhf_report(text, int, text, real, int)', 'execute')" % r) for r in ('anon', 'authenticated')] + \
                         [sql("select has_table_privilege('authenticated', 'public.vhf_reports', 'select')"), sql("select has_table_privilege('anon', 'public.vhf_stats', 'select')")]
            VR['anon'] = sql("select public.vhf_report('%s', 0)" % T, {}, 'anon', expect_err=True)[0]
            VR['rerun'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261208200000_vhf_rapport.sql')).returncode
            VR['rerun2'] = [sql("select count(*) from public.vhf_reports"), tk('T')]
        except Exception as e: VR['err'] = str(e)[:400]
        print(ok(VR.get('first') == [(True, None, False), (False, 'again', None), (False, 'self', None), (False, 'nobody', None), (False, 'bad', None), (False, 'big', None), (True, None, False)] and VR.get('kept') == 't'),
              'VHF-rapporten: lagres med lydklippet; samme spiller igjen innen timen, seg selv, en som ikke finnes, en grunn som ikke er en, og et klipp over 600 000 byte avvises; én rapport demper ingen', VR.get('first'), VR.get('kept'), VR.get('err'))
        print(ok(VR.get('weak') == [(True, None, False), (True, None, False), (True, None, False), (True, None, False), (True, None, False)] and VR.get('third', [0])[:7] == [(True, None, True), True, True, True, True, (False, 'muted', True), '24']
                 and VR.get('fourth') == (True, None, False)),
              'VHF-terskelen: tre ulike rapportører med lyd på et døgn gir 24 timer uten å sende (billetten «muted» med until) og et signert ord til reléet; en gjest, en ny konto, en rapport uten lyd og to rapportører gjør det ikke', VR.get('weak'), VR.get('third'), VR.get('fourth'))
        print(ok(VR.get('adm', [0])[:6] == ['Vhr_T', 7, 7, [7, 0, 0, 0], True, 1] and VR.get('adm', [0] * 7)[6] is True and VR.get('noadm') == [True, True, True]
                 and VR.get('seen') == ['t', (True, None, False)] and VR.get('after') == [(True, None, False), (True, None, False)]),
              'VHF i admin: rapportene med lyden og grunnene, ikke for en spiller eller uten aal2; «sett» tar dem ut av tellingen og opphever dempingen', VR.get('adm'), VR.get('noadm'), VR.get('seen'), VR.get('after'))
        print(ok(VR.get('gone') == ['0', '1'] and VR.get('put') == ['t', 't', 'f', 'f', '1/600'] and VR.get('stats', [0])[:5] == [3, 10.0, 40, 3, 5] and VR.get('stats', [0] * 6)[5] == 500.0
                 and VR.get('priv') == ['f', 't', 'f', 'f'] and VR.get('anon') and VR.get('rerun') == 0 and VR.get('rerun2', [0])[1] == (True, None, False)
                 and VR.get('gcap') == [(True, None, False)] * 4 + [(False, 'many', None)]),
              'VHF-rapportene slettes etter 90 dager; reléets tall tas bare signert (og to ganger er én), og admin får minutter, kanaler og rapporter per 1 000 minutter; ingen tabell for spillerne; en gjest har fem rapporter i timen; fila kan kjøres to ganger', VR.get('gone'), VR.get('put'), VR.get('stats'), VR.get('priv'), VR.get('rerun'), VR.get('rerun2'), VR.get('gcap'))
        # the feedback's cases (AT1 of docs/planer/admin-tilbakemeldinger.md, 20261209120000_fb_case.sql): a case from three feedback rows of
        # two players, one more added, one moved to a new case, one taken out, the case closed (gone from the open list, there with closed);
        # an empty title, a kind that is not one and adding to a closed case are refused; a player and an admin without aal2 get nothing;
        # anon has neither the table nor the functions; the file runs twice. SQL_CASE=0 leaves the file out.
        FC = {}
        try:
            ADMC = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADMC['sub'])
            sql("insert into public.players (id) values ('user_01FC1'), ('user_01FC2') on conflict do nothing")
            F = [int(sql("insert into public.feedback (player_id, topic, body, ts) values ('%s', 'bug', 'Sak %d', now() - interval '%d minutes') returning id" % (pl, k, 10 - k)))
                 for k, pl in enumerate(['user_01FC1', 'user_01FC2', 'user_01FC1', 'user_01FC2'])]
            adm = lambda q, who=ADMC: sql(q, who, 'authenticated')
            cases = lambda closed='false': json.loads(adm("select public.admin_cases(%s)" % closed))
            arr = lambda l: "array[%s]::bigint[]" % ','.join(map(str, l))
            c1 = int(adm("select public.admin_case_new('  Båten forsvinner  ', 'teknisk', %s)" % arr(F[:3])))
            L = cases(); FC['new'] = [len(L), L[0]['title'], L[0]['kind'], L[0]['fids'] == [F[2], F[1], F[0]], L[0]['players'], L[0]['status'], L[0]['by']]
            FC['add'] = [adm("select public.admin_case_add(%d, %s)" % (c1, arr([F[3]]))), len(cases()[0]['fids'])]
            c2 = int(adm("select public.admin_case_new('Flere båter', 'ønske', %s)" % arr([F[3]])))
            L = {c['id']: c for c in cases()}; FC['move'] = [len(L[c1]['fids']), L[c2]['fids'] == [F[3]], L[c2]['kind']]
            FC['take'] = [adm("select public.admin_case_take(%s)" % arr([F[0], F[0]])), cases()[-1 if cases()[0]['id'] == c2 else 0]['fids'] == [F[2], F[1]],
                          adm("select public.admin_case_take(%s)" % arr([F[0]]))]
            adm("select public.admin_case_set(%d, null, 'balanse', 'Notatet', 'closed')" % c1)
            Lc = {c['id']: c for c in cases('true')}
            FC['set'] = [[c['id'] for c in cases()] == [c2], Lc[c1]['status'], Lc[c1]['kind'], Lc[c1]['note'], Lc[c1]['title'],
                         sql("select string_agg(status || coalesce(reply, ''), ',' order by id) from public.feedback where id in (%s)" % ','.join(map(str, F)))]
            FC['refuse'] = [sql("select public.admin_case_new('   ', 'teknisk', '{}')", ADMC, 'authenticated', expect_err=True)[0],
                            sql("select public.admin_case_new('X', 'spam', '{}')", ADMC, 'authenticated', expect_err=True)[0],
                            sql("select public.admin_case_add(%d, %s)" % (c1, arr([F[0]])), ADMC, 'authenticated', expect_err=True)[0],
                            sql("select public.admin_case_set(999999, 'X')", ADMC, 'authenticated', expect_err=True)[0]]
            PL = {'sub': 'user_01FC1', 'role': 'authenticated'}; AAL1 = dict(ADMC, aal='aal1')
            FC['noadm'] = [sql(q, w, 'authenticated', expect_err=True)[0] for w in (PL, AAL1) for q in ("select public.admin_cases()", "select public.admin_case_new('X', 'teknisk', '{}')",
                           "select public.admin_case_add(%d, '{}')" % c2, "select public.admin_case_take('{}')", "select public.admin_case_set(%d, 'X')" % c2)]
            FC['anon'] = [sql("select has_function_privilege('anon', '%s', 'execute')" % f) for f in ('public.admin_cases(boolean)', 'public.admin_case_new(text, text, bigint[])',
                          'public.admin_case_add(bigint, bigint[])', 'public.admin_case_take(bigint[])', 'public.admin_case_set(bigint, text, text, text, text)')] + \
                         [sql("select count(*) from public.fb_case", PL, 'authenticated', expect_err=True)[0], sql("select count(*) from public.fb_case", {}, 'anon', expect_err=True)[0]]
            FC['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209120000_fb_case.sql')).returncode for _ in range(2)] + \
                          [len(cases('true')), sql("select count(*) from public.feedback where case_id is not null")]
            # (the kontroll of AT1) admin_feedback2 with free leaves out the feedback in a case and gives each row its case; admin_cases gives
            # the case's rows, so feedback older than the list's 500 can be read; neither for a player nor aal1
            fb2 = lambda free: {r['id']: r.get('case') for r in json.loads(adm("select public.admin_feedback2(500, null, null, %s)" % free))['rows'] if r['id'] in F}
            FC['fb2'] = [fb2('false') == {F[0]: None, F[1]: c1, F[2]: c1, F[3]: c2}, sorted(fb2('true')) == [F[0]],
                         [r['body'] for r in [c for c in cases('true') if c['id'] == c1][0]['rows']] == ['Sak 2', 'Sak 1'],
                         sql("select public.admin_feedback2(5)", PL, 'authenticated', expect_err=True)[0], sql("select public.admin_feedback2(5)", AAL1, 'authenticated', expect_err=True)[0],
                         sql("select has_function_privilege('anon', 'public.admin_feedback2(int, text, text, boolean)', 'execute')")]
            sql("delete from public.fb_case where id = %d" % c2); FC['gone'] = sql("select count(*) from public.feedback where id = %d and case_id is null" % F[3])
        except Exception as e: FC['err'] = str(e)[:400]
        print(ok(FC.get('new') == [1, 'Båten forsvinner', 'teknisk', True, 2, 'open', 'admin'] and FC.get('add') == ['1', 4] and FC.get('move') == [3, True, 'ønske']
                 and FC.get('take') == ['1', True, '0'] and FC.get('set') == [True, 'closed', 'balanse', 'Notatet', 'Båten forsvinner', 'new,seen,seen,new']),
              'Sakene i admin: en sak av tre tilbakemeldinger fra to spillere, én lagt til, én flyttet til en ny sak, én tatt ut, saken endret og lukket (borte fra de åpne, med når lukkede tas med; dens nye merket lest, uten svar)',
              FC.get('new'), FC.get('add'), FC.get('move'), FC.get('take'), FC.get('set'), FC.get('err'))
        print(ok(FC.get('refuse') == [True] * 4 and FC.get('noadm') == [True] * 10 and FC.get('anon') == ['f'] * 5 + [True, True] and FC.get('rerun') == [0, 0, 2, '3'] and FC.get('gone') == '1' and FC.get('fb2') == [True, True, True, True, True, 'f']),
              'Sakene: tom tittel, en type som ikke finnes og en lukket sak avvises; en spiller og admin uten aal2 får ingenting; anon har verken tabellen eller funksjonene; fila kan kjøres to ganger; en slettet sak slipper tilbakemeldingene; admin_feedback2 lar meldingene i en sak være ute av de løse, og sakene har sine egne rader',
              FC.get('refuse'), FC.get('noadm'), FC.get('anon'), FC.get('rerun'), FC.get('gone'), FC.get('fb2'), FC.get('err'))
        # the agent's proposals (AT3, 20261209180000_fb_case_agent.sql): the agent (service_role, the Edge Function) sees the open cases and
        # the loose wishes and balance reports (scrubbed, never who), puts them into a new case of its own or an open one, and never moves a
        # report the admin placed or took out; the admin accepts, dissolves or merges. SQL_PROP=0 leaves the file out.
        PR_ = {}
        try:
            # (the cases' checks above ran 20261209120000_fb_case.sql again, which put its admin_cases and admin_case_take back: this file again first)
            if os.environ.get('SQL_PROP') != '0':
                run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209180000_fb_case_agent.sql'))
            ADMP = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADMP['sub'])
            sql("insert into public.players (id) values ('user_01FP1'), ('user_01FP2') on conflict do nothing")
            mk = lambda pl, body, note, st='new': int(sql("insert into public.feedback (player_id, topic, body, status, ai_note, ai_at) values ('%s', 'idea', '%s', '%s', %s, now()) returning id"
                                                         % (pl, body, st, "'%s'" % note if note else 'null')))
            W1 = mk('user_01FP1', 'Flere båter takk, skriv til meg på ola@eksempel.no', 'ønske: flere båter'); W2 = mk('user_01FP2', 'Vil ha større båt', 'ønske: større båter')
            W3 = mk('user_01FP1', 'Kan dere lage tråler', 'Ønske: tråler'); B1 = mk('user_01FP2', 'Torsken betaler for lite', 'balanse: torskeprisen')
            T1 = mk('user_01FP1', 'Spillet krasjer', 'teknisk: krasj'); S1 = mk('user_01FP2', 'Flere båter', 'ønske: flere båter', 'seen'); W4 = mk('user_01FP1', 'Flere fisker', 'ønske: arter')
            mine = {W1, W2, W3, B1, T1, S1, W4}
            ag = lambda q: sql(q, None, 'service_role'); agj = lambda q: json.loads(ag(q))
            adm = lambda q: sql(q, ADMP, 'authenticated')
            A0 = agj("select public.agent_cases(200)"); lo = [r for r in A0['loose'] if r['id'] in mine]
            PR_['list'] = [sorted(r['id'] for r in lo) == sorted([W1, W2, W3, B1, W4]), all('player' not in r and 'player_id' not in r for r in lo),
                           any('ola@eksempel.no' in r['body'] for r in lo), set(A0) == {'cases', 'loose', 'left'}]
            arr = lambda l: "array[%s]::bigint[]" % ','.join(map(str, l))
            p1 = agj("select public.agent_case_put(%s, null, 'Flere og større båter', 'ønske')" % arr([W1, W2, T1, S1]))
            p2 = agj("select public.agent_case_put(%s, %d)" % (arr([W3]), p1['cid']))
            p3 = agj("select public.agent_case_put(%s, null, 'Igjen', 'ønske')" % arr([W1]))
            C = {c['id']: c for c in json.loads(adm("select public.admin_cases()"))}
            PR_['put'] = [p1['n'], p2['n'], p3, sorted(C[p1['cid']]['fids']) == sorted([W1, W2, W3]), C[p1['cid']]['by'], C[p1['cid']]['ok_at'] is None]
            PR_['refuse'] = [sql(q, None, 'service_role', expect_err=True)[0] for q in (
                "select public.agent_case_put(%s, null, 'X', 'teknisk')" % arr([W4]), "select public.agent_case_put(%s, null, '   ', 'ønske')" % arr([W4]),
                "select public.agent_case_put(%s, 999999)" % arr([W4]), "select public.agent_case_put(array(select generate_series(1, 201))::bigint[], null, 'X', 'ønske')")]
            adm("select public.admin_case_ok(%d)" % p1['cid'])
            PR_['ok'] = [json.loads(adm("select public.admin_cases()"))[0]['ok_at'] is not None or any(c['ok_at'] for c in json.loads(adm("select public.admin_cases()")) if c['id'] == p1['cid']),
                         [c['ok'] for c in agj("select public.agent_cases(5)")['cases'] if c['id'] == p1['cid']]]
            adm("select public.admin_case_take(%s)" % arr([W3]))
            PR_['skip'] = [W3 in [r['id'] for r in agj("select public.agent_cases(200)")['loose']], agj("select public.agent_case_put(%s, %d)" % (arr([W3]), p1['cid']))['n']]
            p4 = agj("select public.agent_case_put(%s, null, 'Torskeprisen', 'balanse')" % arr([B1]))
            PR_['merge'] = [adm("select public.admin_case_merge(%d, %d)" % (p1['cid'], p4['cid'])), sql("select case_id from public.feedback where id = %d" % B1) == str(p1['cid']),
                            sql("select count(*) from public.fb_case where id = %d" % p4['cid']),
                            sql("select public.admin_case_merge(%d, %d)" % (p1['cid'], p1['cid']), ADMP, 'authenticated', expect_err=True)[0]]
            p5 = agj("select public.agent_case_put(%s, null, 'Flere arter', 'ønske')" % arr([W4]))
            PR_['drop'] = [adm("select public.admin_case_drop(%d)" % p5['cid']), sql("select case_id is null and case_skip from public.feedback where id = %d" % W4),
                           sql("select count(*) from public.fb_case where id = %d" % p5['cid']), W4 in [r['id'] for r in agj("select public.agent_cases(200)")['loose']]]
            PL = {'sub': 'user_01FP1', 'role': 'authenticated'}; AAL1 = dict(ADMP, aal='aal1')
            PR_['noadm'] = [sql(q, w, 'authenticated', expect_err=True)[0] for w in (PL, AAL1) for q in (
                "select public.admin_case_ok(%d)" % p1['cid'], "select public.admin_case_drop(%d)" % p1['cid'], "select public.admin_case_merge(%d, %d)" % (p1['cid'], p1['cid'] + 1))] + \
                [sql("select public.agent_cases(5)", ADMP, 'authenticated', expect_err=True)[0], sql("select public.agent_case_put('{}')", ADMP, 'authenticated', expect_err=True)[0],
                 sql("select public.agent_cases(5)", {}, 'anon', expect_err=True)[0]]
            # (the kontroll of AT3) «onske» without ø counts; each run shows the least recently shown first; not into a technical case; merging
            # into a proposal accepts it and keeps the other's note, and a case with a GitHub issue is not the one that goes
            sql("insert into public.players (id) values ('user_01FQ1'), ('user_01FQ2'), ('user_01FQ3') on conflict do nothing")
            sql("update public.feedback set status = 'seen' where status = 'new' and case_id is null and id not in (%s)" % ','.join(map(str, mine)))
            Q = [mk('user_01FQ1', 'Ny %d' % k, ('onske: ny %d' if k == 0 else 'ønske: ny %d') % k) for k in range(4)]
            r1 = {r['id'] for r in agj("select public.agent_cases(2)")['loose']}; r2 = {r['id'] for r in agj("select public.agent_cases(2)")['loose']}
            tc = int(adm("select public.admin_case_new('Krasj', 'teknisk', '{}')"))
            pa = agj("select public.agent_case_put(%s, null, 'Nye ting', 'ønske')" % arr(Q[:2])); pb = agj("select public.agent_case_put(%s, null, 'Andre ting', 'ønske')" % arr(Q[2:]))
            sql("update public.fb_case set note = 'Fra B' where id = %d" % pb['cid']); sql("update public.fb_case set note = 'Fra A' where id = %d" % pa['cid'])
            PR_['more'] = [Q[0] in r1 | r2, len(r1) == 2 and len(r2) == 2 and not (r1 & r2),
                           sql("select public.agent_case_put(%s, %d)" % (arr([W4]), tc), None, 'service_role', expect_err=True)[0],
                           adm("select public.admin_case_merge(%d, %d)" % (pa['cid'], pb['cid'])), sql("select ok_at is not null and note = E'Fra A\\nFra B' from public.fb_case where id = %d" % pa['cid'])]
            sql("update public.fb_case set gh_num = 12 where id = %d" % tc)
            PR_['more'].append(sql("select public.admin_case_merge(%d, %d)" % (pa['cid'], tc), ADMP, 'authenticated', expect_err=True)[0])
            # the case's reply: three reports of two players (one game in English), «Kommer»: everyone answered in their language, the
            # takk-haill once per player; «no» is left as it is; not for a player, aal1 or anon, and not with a status that is not one
            R3 = [int(sql("insert into public.feedback (player_id, topic, body, meta, ts) values ('%s', 'idea', 'Svar %d', '%s', now() - interval '%d minutes') returning id" % (pl, k, mt, 10 - k)))
                  for k, (pl, mt) in enumerate([('user_01FQ2', '{}'), ('user_01FQ2', '{}'), ('user_01FQ3', '{"lang":"en-GB"}'), ('user_01FQ3', '{"lang":"en"}')])]
            sql("update public.feedback set status = 'no' where id = %d" % R3[3])
            rc = int(adm("select public.admin_case_new('Svar alle', 'ønske', %s)" % arr(R3)))
            g0 = int(sql("select count(*) from public.grants where product_id = 'fb_haill' and player_id in ('user_01FQ2', 'user_01FQ3')"))
            PR_['reply'] = [json.loads(adm("select public.admin_case_reply(%d, 'planned', 'Det kommer', 'It is coming')" % rc)),
                            sql("select string_agg(status || ':' || coalesce(reply, '-'), ',' order by id) from public.feedback where id in (%s)" % ','.join(map(str, R3))),
                            int(sql("select count(*) from public.grants where product_id = 'fb_haill' and player_id in ('user_01FQ2', 'user_01FQ3')")) - g0,
                            json.loads(adm("select public.admin_case_reply(%d, 'fixed', 'Fikset nå')" % rc))['n'],
                            int(sql("select count(*) from public.grants where product_id = 'fb_haill' and player_id in ('user_01FQ2', 'user_01FQ3')")) - g0,
                            sql("select string_agg(reply, ',' order by id) from public.feedback where id in (%s)" % ','.join(map(str, R3[:3])))]
            PR_['reply'].append([sql(q, w, r, expect_err=True)[0] for q, w, r in (("select public.admin_case_reply(%d, 'seen', 'x')" % rc, PL, 'authenticated'), ("select public.admin_case_reply(%d, 'seen', 'x')" % rc, AAL1, 'authenticated'),
                                 ("select public.admin_case_reply(%d, 'seen', 'x')" % rc, {}, 'anon'), ("select public.admin_case_reply(%d, 'new', 'x')" % rc, ADMP, 'authenticated'),
                                 ("select public.admin_case_reply(%d, 'seen', '  ')" % rc, ADMP, 'authenticated'))] +
                                [sql("select has_function_privilege('anon', 'public.%s', 'execute')" % f) for f in ('admin_case_ok(bigint)', 'admin_case_drop(bigint)', 'admin_case_merge(bigint, bigint)', 'admin_case_reply(bigint, text, text, text)')])
            PR_['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209180000_fb_case_agent.sql')).returncode for _ in range(2)] + \
                           [sql("select count(*) from public.feedback where case_skip and id in (%s)" % ','.join(map(str, mine)))]
        except Exception as e: PR_['err'] = str(e)[:400]
        print(ok(PR_.get('list') == [True, True, False, True] and PR_.get('put') == [2, 1, {'cid': None, 'n': 0}, True, 'agent', True] and PR_.get('refuse') == [True] * 4
                 and PR_.get('ok') == [True, [True]] and PR_.get('skip') == [False, 0]),
              'Agentens forslag: agenten ser de løse ønskene og balansen (renset, aldri hvem), lager en sak av sine egne eller legger i en åpen, og flytter aldri en melding admin har plassert eller tatt ut',
              PR_.get('list'), PR_.get('put'), PR_.get('refuse'), PR_.get('ok'), PR_.get('skip'), PR_.get('err'))
        print(ok(PR_.get('more') == [True, True, True, '2', 't', True]
                 and PR_.get('reply') == [{'n': 3, 'players': 2}, 'planned:Det kommer,planned:Det kommer,planned:It is coming,no:-', 2, 3, 2, 'Fikset nå,Fikset nå,Fikset nå', [True] * 5 + ['f'] * 4]),
              'Sakene etter kontrollen: «onske» teller, hver kjøring viser de som er vist sjeldnest først, ikke inn i en teknisk sak, sammenslåing godtar og beholder notatet, en sak med GitHub-sak går ikke; svar alle i saken på spillerens språk med takk-haill én gang per spiller',
              PR_.get('more'), PR_.get('reply'), PR_.get('err'))
        print(ok(PR_.get('merge') == ['1', True, '0', True] and PR_.get('drop') == ['1', 't', '0', False] and PR_.get('noadm') == [True] * 9 and PR_.get('rerun') == [0, 0, '2']),
              'Forslagene i admin: slå sammen flytter meldingene og tar bort den andre, løs opp gir dem tilbake og holder agenten unna; ikke for spiller, aal1 eller anon, og admin når ikke agentens funksjoner; fila kan kjøres to ganger',
              PR_.get('merge'), PR_.get('drop'), PR_.get('noadm'), PR_.get('rerun'), PR_.get('err'))
        # a case's GitHub issue back to the players (AT4/AT7, 20261209220000_fb_case_gh.sql): linked by the admin; the agent sees it, and
        # «completed» is only noted until the PR's change is on main; then everyone in the case is answered in their language, the takk-haill
        # once per player (none for one who had it), «no» left, the case closed, and it happens once; «not_planned» gives «no» without a
        # message; not for a player, aal1 or anon. SQL_GH=0 leaves the file out.
        GH = {}
        try:
            if os.environ.get('SQL_GH') != '0':
                run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209220000_fb_case_gh.sql'))
            ADMG = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADMG['sub'])
            sql("insert into public.players (id, lang) values ('user_01GH1', 'nb'), ('user_01GH2', 'en-GB'), ('user_01GH3', 'nb') on conflict (id) do update set lang = excluded.lang")
            mkg = lambda pl, k, st='new', rew=False: int(sql("insert into public.feedback (player_id, topic, body, status, rewarded_at, ts) values ('%s', 'bug', 'Gh %d', '%s', %s, now() - interval '%d minutes') returning id"
                                                             % (pl, k, st, 'now()' if rew else 'null', 20 - k)))
            G = [mkg('user_01GH1', 0), mkg('user_01GH1', 1), mkg('user_01GH2', 2), mkg('user_01GH3', 3, rew=True), mkg('user_01GH3', 4, 'no')]
            adm = lambda q: sql(q, ADMG, 'authenticated'); ag = lambda q: json.loads(sql(q, None, 'service_role'))
            arr = lambda l: "array[%s]::bigint[]" % ','.join(map(str, l))
            cg = int(adm("select public.admin_case_new('Garnet forsvinner', 'teknisk', %s)" % arr(G)))
            adm("select public.admin_case_gh(%d, 812)" % cg)
            grants = lambda: int(sql("select count(*) from public.grants where product_id = 'fb_haill' and player_id in ('user_01GH1', 'user_01GH2', 'user_01GH3')"))
            g0 = grants(); pq0 = int(sql("select count(*) from public.push_queue"))
            GH['seen'] = [[x for x in ag("select public.agent_case_gh()")['cases'] if x['id'] == cg] == [{'id': cg, 'num': 812, 'state': 'open', 'pr': None, 'kind': 'teknisk'}]]
            GH['notyet'] = [ag("select public.agent_case_gh_set(%d, 'completed', 440, false)" % cg), sql("select gh_state || '/' || gh_pr || '/' || (fixed_at is null) from public.fb_case where id = %d" % cg),
                            sql("select count(*) from public.feedback where id in (%s) and status = 'fixed'" % ','.join(map(str, G)))]
            done = ag("select public.agent_case_gh_set(%d, 'completed', 440, true)" % cg)
            GH['out'] = [done, sql("select string_agg(status || ':' || coalesce(reply, '-'), ' | ' order by id) from public.feedback where id in (%s)" % ','.join(map(str, G))),
                         grants() - g0, sql("select status || '/' || (fixed_at is not null) from public.fb_case where id = %d" % cg),
                         ag("select public.agent_case_gh_set(%d, 'completed', 440, true)" % cg), grants() - g0, [x['id'] for x in ag("select public.agent_case_gh()")['cases']].count(cg)]
            N = [mkg('user_01GH1', 5), mkg('user_01GH2', 6, 'seen'), mkg('user_01GH3', 7, 'planned')]
            cn = int(adm("select public.admin_case_new('Flere båter', 'ønske', %s)" % arr(N))); adm("select public.admin_case_gh(%d, 813)" % cn)
            GH['np'] = [ag("select public.agent_case_gh_set(%d, 'not_planned')" % cn), sql("select string_agg(status || ':' || coalesce(reply, '-'), ',' order by id) from public.feedback where id in (%s)" % ','.join(map(str, N))),
                        sql("select status from public.fb_case where id = %d" % cn)]
            cw = int(adm("select public.admin_case_new('Ønske', 'ønske', %s)" % arr([mkg('user_01GH2', 8)]))); adm("select public.admin_case_gh(%d, 814)" % cw)
            ag("select public.agent_case_gh_set(%d, 'completed', 441, true)" % cw)
            GH['wish'] = sql("select reply from public.feedback where case_id = %d" % cw)
            # (the kontroll of AT4/AT7) the report's own language first (a player without consent has players.lang null); only those who
            # wrote before the PR was merged; one answered «fixed» already is left; the PR set back to none when GitHub says so; a push to a
            # player who has push on; one issue in one open case
            sql("insert into public.players (id, lang) values ('user_01GH4', null), ('user_01GH5', 'nb') on conflict (id) do update set lang = excluded.lang")
            sql("insert into public.push_subs (endpoint, player_id, p256dh, auth, lang) values ('https://push.example/gh5', 'user_01GH5', 'k', 'a', 'no') on conflict do nothing")
            mk2 = lambda pl, mins, meta='{}', st='new', reply=None: int(sql("insert into public.feedback (player_id, topic, body, meta, status, reply, ts) values ('%s', 'bug', 'Gh2', '%s', '%s', %s, now() - interval '%d minutes') returning id"
                                                                           % (pl, meta, st, "'%s'" % reply if reply else 'null', mins)))
            H = [mk2('user_01GH4', 30, '{"lang":"en"}'), mk2('user_01GH5', 28), mk2('user_01GH5', 26, st='fixed', reply='Svart for hånd'), mk2('user_01GH4', 1)]
            cs = int(adm("select public.admin_case_new('Språk og tid', 'teknisk', %s)" % arr(H))); adm("select public.admin_case_gh(%d, 815)" % cs)
            ag("select public.agent_case_gh_set(%d, 'completed', 450, false)" % cs); ag("select public.agent_case_gh_set(%d, 'completed', null, false)" % cs)
            prn = sql("select coalesce(gh_pr::text, 'null') from public.fb_case where id = %d" % cs)
            pq1 = int(sql("select count(*) from public.push_queue where player_id = 'user_01GH5'"))
            d2 = ag("select public.agent_case_gh_set(%d, 'completed', 451, true, now() - interval '10 minutes')" % cs)
            GH['more'] = [prn, d2, sql("select string_agg(status || ':' || coalesce(reply, '-'), ' | ' order by id) from public.feedback where id in (%s)" % ','.join(map(str, H))),
                          int(sql("select count(*) from public.push_queue where player_id = 'user_01GH5'")) - pq1,
                          None]
            c2a = int(adm("select public.admin_case_new('Første', 'teknisk', '{}')")); c2b = int(adm("select public.admin_case_new('Andre', 'teknisk', '{}')"))
            adm("select public.admin_case_gh(%d, 816)" % c2a)
            GH['more'][4] = sql("select public.admin_case_gh(%d, 816)" % c2b, ADMG, 'authenticated', expect_err=True)[0]
            # the switch (Magnus: «stop and start the gihub sync»): on until turned off; off, the agent gets no cases and cannot answer;
            # on again, it can; only the admin with aal2 switches, and switch_on is nobody's to call
            sw = lambda: json.loads(adm("select public.admin_switches_get()"))['gh_sync']
            cz = int(adm("select public.admin_case_new('Bryter', 'teknisk', %s)" % arr([mkg('user_01GH1', 9)]))); adm("select public.admin_case_gh(%d, 817)" % cz)
            GH['switch'] = [sw()['on']]
            adm("select public.admin_switch_set('gh_sync', false)")
            GH['switch'] += [sw()['on'], sw()['by'] == ADMG['sub'], ag("select public.agent_case_gh()"),
                             sql("select public.agent_case_gh_set(%d, 'completed', 452, true)" % cz, None, 'service_role', expect_err=True)[0],
                             sql("select fixed_at is null from public.fb_case where id = %d" % cz)]
            adm("select public.admin_switch_set('gh_sync', true)")
            GH['switch'] += [sw()['on'], cz in [x['id'] for x in ag("select public.agent_case_gh()")['cases']], ag("select public.agent_case_gh_set(%d, 'completed', 452, true)" % cz)['done']]
            GH['switch'].append([sql(q, w, r, expect_err=True)[0] for q, w, r in (("select public.admin_switch_set('gh_sync', false)", {'sub': 'user_01GH1', 'role': 'authenticated'}, 'authenticated'),
                                 ("select public.admin_switch_set('gh_sync', false)", dict(ADMG, aal='aal1'), 'authenticated'), ("select public.admin_switches_get()", {}, 'anon'),
                                 ("select public.admin_switch_set('noe_annet', false)", ADMG, 'authenticated'), ("select public.switch_on('gh_sync')", ADMG, 'authenticated'),
                                 ("select count(*) from public.admin_switches", ADMG, 'authenticated'))])
            PLG = {'sub': 'user_01GH1', 'role': 'authenticated'}
            GH['refuse'] = [sql("select public.admin_case_gh(%d, 9)" % cg, ADMG, 'authenticated', expect_err=True)[0], sql("select public.admin_case_gh(%d, 0)" % cw, ADMG, 'authenticated', expect_err=True)[0],
                            sql("select public.agent_case_gh_set(%d, 'merged')" % cw, None, 'service_role', expect_err=True)[0],
                            sql("select public.admin_case_gh(%d, 9)" % cw, PLG, 'authenticated', expect_err=True)[0], sql("select public.admin_case_gh(%d, 9)" % cw, dict(ADMG, aal='aal1'), 'authenticated', expect_err=True)[0],
                            sql("select public.agent_case_gh()", ADMG, 'authenticated', expect_err=True)[0], sql("select public.agent_case_gh_set(%d, 'open')" % cw, ADMG, 'authenticated', expect_err=True)[0],
                            sql("select public.admin_case_gh(%d, 9)" % cw, {}, 'anon', expect_err=True)[0]]
            GH['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209220000_fb_case_gh.sql')).returncode for _ in range(2)]
        except Exception as e: GH['err'] = str(e)[:400]
        FX = 'Takk! Feilen du meldte, er rettet i spillet nå.'; FXE = 'Thank you! The fault you reported is fixed in the game now.'
        print(ok(GH.get('seen') == [True] and GH.get('notyet') == [{'done': False, 'why': 'not out yet'}, 'completed/440/true', '0']
                 and GH.get('out', [0])[0] == {'done': True, 'n': 4, 'players': 3, 'rewarded': 2}
                 and GH.get('out', [0, 0])[1] == ' | '.join(['fixed:' + FX, 'fixed:' + FX + ' 12 timer med fullt haill venter på deg i Haill-appen.', 'fixed:' + FXE + ' 12 hours of full luck are waiting for you in the Luck app.', 'fixed:' + FX, 'no:-'])
                 and GH.get('out', [0] * 7)[2:] == [2, 'closed/true', {'done': False, 'why': 'answered or closed'}, 2, 0]),
              'GitHub tilbake til spillerne: «fullført» noteres bare til rettingen er på main; da får alle i saken svar på sitt språk, takk-haill én gang per spiller (ikke en som har fått), «Ikke nå» står, saken lukkes, og det skjer én gang',
              GH.get('seen'), GH.get('notyet'), GH.get('out'), GH.get('err'))
        print(ok(GH.get('np') == [{'done': True, 'n': 2, 'players': 0, 'rewarded': 0}, 'no:-,no:-,planned:-', 'closed'] and GH.get('wish') == 'Thank you! What you asked for is in the game now. 12 hours of full luck are waiting for you in the Luck app.'
                 and GH.get('refuse') == [True] * 8 and GH.get('rerun') == [0, 0]
                 and GH.get('switch') == [True, False, True, {'on': False, 'cases': []}, True, 't', True, True, True, [True] * 6]
                 and GH.get('more') == ['null', {'done': True, 'n': 2, 'players': 2, 'rewarded': 2},
                                        ' | '.join(['fixed:Thank you! The fault you reported is fixed in the game now. 12 hours of full luck are waiting for you in the Luck app.',
                                                    'fixed:Takk! Feilen du meldte, er rettet i spillet nå. 12 timer med fullt haill venter på deg i Haill-appen.', 'fixed:Svart for hånd', 'new:-']), 1, True]),
              'GitHub tilbake: «ikke planlagt» gir Ikke nå uten melding, et ønske får sitt eget svar, en besvart sak kobles ikke om, bare admin med aal2 og agenten når funksjonene; meldingens eget språk, bare de som skrev før flettingen, en som er svart står, PR-en tilbake til ingen, push, én issue i én åpen sak; bryteren slår synken av og på; fila kan kjøres to ganger',
              GH.get('np'), GH.get('wish'), GH.get('refuse'), GH.get('rerun'), GH.get('more'), GH.get('switch'), GH.get('err'))
        # the note's fields (AT3, 20261209230000_fb_note_fields.sql): the model's note with fields that hold the schema is saved, marked «modell»;
        # fields that break it are refused and nothing changes; the rules' fields go only where the model has not noted (and over the rules'
        # own); the old note keeps the fields; only the agent reaches the functions. SQL_META=0 leaves the file out.
        MT = {}
        try:
            mkm = lambda b: int(sql("insert into public.feedback (player_id, topic, body) values ('user_01GH1', 'bug', '%s') returning id" % b))
            agm = lambda q: sql(q, None, 'service_role')
            M1, M2, M3 = mkm('Mt 1'), mkm('Mt 2'), mkm('Mt 3')
            good = {'type': 'teknisk', 'omraade': 'navigasjon', 'alvor': 3, 'penger': False, 'gjentakbar': None, 'kort': 'Autonav går over land', 'svar': 'Takk!'}
            js = lambda d: "'%s'::jsonb" % json.dumps(d, ensure_ascii=False).replace("'", "''")
            agm("select public.agent_note2(%d, 'teknisk: Autonav går over land', 3, 'seen', 'Takk!', %s)" % (M1, js(good)))
            MT['saved'] = [sql("select ai_note || ' | ' || ai_status || ' | ' || (ai_meta->>'kilde') || ' | ' || (ai_meta->>'alvor') from public.feedback where id = %d" % M1)]
            bads = [dict(good, type='feil'), dict(good, omraade='havet'), dict(good, alvor=3.5), dict(good, alvor='3'), dict(good, alvor=0), dict(good, penger='nei'),
                    dict(good, kort='x'), dict(good, vekt=9), dict(good, gjentakbar='ja'), None]
            MT['refused'] = [sql("select public.agent_note2(%d, 'x', 1, 'seen', null, %s)" % (M2, js(b) if b is not None else 'null'), None, 'service_role', expect_err=True)[0] for b in bads]
            MT['untouched'] = sql("select coalesce(ai_note, '-') || '/' || coalesce(ai_meta::text, '-') from public.feedback where id = %d" % M2)
            rules = lambda fid, t: {'fid': fid, 'meta': dict(good, type=t, kort='%s, fiske (fra reglene)' % t, svar=None)}
            MT['rules'] = [agm("select public.agent_meta(%s)" % js([rules(M1, 'ønske'), rules(M2, 'ønske'), rules(M3, 'balanse')]))]
            MT['rules'] += [sql("select string_agg(id || ':' || (ai_meta->>'type') || ':' || (ai_meta->>'kilde'), ',' order by id) from public.feedback where id in (%d, %d, %d)" % (M1, M2, M3))]
            MT['rules'] += [agm("select public.agent_meta(%s)" % js([rules(M2, 'ros')])), sql("select ai_meta->>'type' from public.feedback where id = %d" % M2)]
            MT['rules'] += [sql("select public.agent_meta(%s)" % js([rules(M3, 'ros'), {'fid': M2, 'meta': dict(good, alvor=9)}]), None, 'service_role', expect_err=True)[0],
                            sql("select ai_meta->>'type' from public.feedback where id = %d" % M3)]
            # (the kontroll of AT3) a new note without fields keeps the fields, the score and the reply; a type word first moves the type field
            # with it; one never noted needs the fields
            agm("select public.agent_note2(%d, 'PR https://github.com/x/y/pull/9', null, 'planned', null, null)" % M1)
            MT['renote'] = [sql("select ai_note || ' | ' || ai_status || ' | ' || ai_score || ' | ' || ai_reply || ' | ' || (ai_meta->>'type') || ' | ' || (ai_meta->>'kilde') from public.feedback where id = %d" % M1)]
            agm("select public.agent_note2(%d, 'Ønske: egentlig et ønske om en større båt', 2, 'seen', 'Takk for ideen!', null)" % M1)
            MT['renote'] += [sql("select ai_score || ' | ' || ai_reply || ' | ' || (ai_meta->>'type') || ' | ' || (ai_meta->>'omraade') from public.feedback where id = %d" % M1),
                             sql("select public.agent_note2(%d, 'rettet: x', 1, 'seen', null, null)" % mkm('Mt 4'), None, 'service_role', expect_err=True)[0]]
            agm("select public.agent_note2(%d, 'teknisk: Autonav går over land', 3, 'seen', null, %s)" % (M1, js(good)))
            agm("select public.agent_note(%d, 'rettet: i 59cf81e2', 3, 'seen', null)" % M1)
            MT['old'] = sql("select ai_note || ' | ' || (ai_meta->>'type') || ' | ' || (ai_meta->>'kilde') from public.feedback where id = %d" % M1)
            ADMM = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            MT['who'] = [sql(q, w, r, expect_err=True)[0] for q, w, r in (("select public.agent_note2(%d, 'x', 1, 'seen', null, %s)" % (M3, js(good)), ADMM, 'authenticated'),
                         ("select public.agent_meta(%s)" % js([rules(M3, 'ros')]), {'sub': 'user_01GH1', 'role': 'authenticated'}, 'authenticated'),
                         ("select public.agent_meta('[]'::jsonb)", {}, 'anon'), ("select public.fb_meta_ok('{}'::jsonb)", ADMM, 'authenticated'))]
            MT['rerun'] = run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209230000_fb_note_fields.sql')).returncode
        except Exception as e: MT['err'] = str(e)[:400]
        print(ok(MT.get('saved') == ['teknisk: Autonav går over land | seen | modell | 3'] and MT.get('refused') == [True] * 10 and MT.get('untouched') == '-/-'
                 and MT.get('rules') == ['2', '%s:teknisk:modell,%s:ønske:regler,%s:balanse:regler' % (M1, M2, M3), '1', 'ros', True, 'balanse']
                 and MT.get('old') == 'rettet: i 59cf81e2 | teknisk | modell' and MT.get('who') == [True] * 4 and MT.get('rerun') == 0
                 and MT.get('renote') == ['PR https://github.com/x/y/pull/9 | planned | 3 | Takk! | teknisk | modell', '2 | Takk for ideen! | ønske | navigasjon', True]),
              'Notatets felt (AT3): modellens notat med felt som holder skjemaet lagres som «modell», felt som bryter det avvises uten at noe endres, reglenes felt bare der modellen ikke har notert, et nytt notat uten felt beholder feltene, vekten og svaret (og en type først flytter typefeltet), en som aldri er notert trenger feltene, bare agenten når funksjonene; fila kan kjøres to ganger',
              MT.get('saved'), MT.get('refused'), MT.get('untouched'), MT.get('rules'), MT.get('old'), MT.get('renote'), MT.get('who'), MT.get('rerun'), MT.get('err'))
        # the answers that go by themselves (G3, 20261211120000_fb_auto.sql): praise, a grounding and a wish in an open case get their fixed
        # text in the report's language and the status seen, with no takk-haill and no push; a wish not yet in a case waits; a report about
        # money, a purchase or the account, one with a PR on its way, one the rules noted and one Jonas has answered are never touched; older
        # than 30 days is closed with no answer (a technical one that weighs 3 or more stays in the queue); the FAQ answer passes only for a
        # question, and never when it promises, names money or the account, asks for details or links; the switch stops all of it; dry writes
        # nothing; the noted window is without praise, groundings and the answered, and has the fields; the lists are notatskjema.py's.
        # SQL_AUTO=0 leaves the file out.
        AU = {}
        try:
            sys.path.insert(0, os.path.join(ROOT, 'tools', 'feedback')); import notatskjema as NSA
            if os.environ.get('SQL_AUTO') != '0':   # (the blocks above run older files again, and 20261209220000_fb_case_gh.sql has admin_switches_get without auto_svar)
                run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261211120000_fb_auto.sql'))
            ADMA = {'sub': '00000000-0000-0000-0000-0000000000a9', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADMA['sub'])
            sql("insert into public.players (id, lang) values ('user_01AU1', 'nb'), ('user_01AU2', 'en-GB') on conflict (id) do update set lang = excluded.lang")
            sql("update public.feedback set status = 'seen' where status = 'new'")   # (the blocks above leave new reports: this one counts only its own)
            q = lambda t: "'%s'" % str(t).replace("'", "''")
            jsa = lambda d: "'%s'::jsonb" % json.dumps(d, ensure_ascii=False).replace("'", "''")
            aga = lambda x: json.loads(sql(x, None, 'service_role'))
            def mka(body, typ, pl='user_01AU1', days=1, area='fiske', sev=1, money=False, kilde='modell', note=None, score=1, ai_status='seen', meta='{}', reply=None):
                m = {'type': typ, 'omraade': area, 'alvor': sev, 'penger': money, 'gjentakbar': None, 'kort': 'Kort om saken', 'kilde': kilde}
                if kilde == 'regler':   # (the rules write only the fields: no note, not noted)
                    return int(sql("insert into public.feedback (player_id, topic, body, meta, ts, ai_meta) values (%s, 'other', %s, %s::jsonb, now() - interval '%d days', %s) returning id" % (q(pl), q(body), q(meta), days, jsa(m))))
                return int(sql("insert into public.feedback (player_id, topic, body, meta, ts, ai_note, ai_at, ai_meta, ai_score, ai_status, reply) values (%s, 'other', %s, %s::jsonb, now() - interval '%d days', %s, now(), %s, %s, %s, %s) returning id"
                               % (q(pl), q(body), q(meta), days, q(note or typ + ': kort om saken'), jsa(m) if kilde == 'modell' else 'null', score, q(ai_status), q(reply) if reply else 'null')))
            A = {'ros': mka('Kjempebra spill', 'ros'), 'ros_en': mka('Great game', 'ros', 'user_01AU2'), 'ros_spm': mka('Bra spill, men hvordan haler jeg garnet?', 'ros'),
                 'grunn': mka('[Grunnstøting] Spillerens svar: vet ikke', 'grunnstøting', kilde='regler', area='grunnstøting', sev=2, score=2),
                 'wish_in': mka('Flere fiskeslag hadde vært fint', 'ønske'), 'wish_loose': mka('Større båter hadde vært fint', 'ønske'), 'bal_in': mka('Torsken gir for lite', 'balanse', 'user_01AU2', meta='{"lang":"nb"}'),
                 'money_body': mka('Jeg kjøpte haill og ble værfast', 'balanse'), 'money_field': mka('Fint spill', 'ros', money=True), 'konto': mka('Fint', 'ros', area='lagring og konto'),
                 'pr': mka('Fint', 'ros', note='ros: fint PR https://github.com/x/y/pull/9'), 'planned': mka('Fint', 'ros', ai_status='planned'), 'spam': mka('Fint', 'ros', ai_status='no'),
                 'regler': mka('Fint', 'ros', kilde='regler'), 'svart': mka('Fint', 'ros', reply='Takk fra Jonas'),
                 'old_ros': mka('Fint spill', 'ros', days=40), 'old_tek': mka('Garnet forsvant', 'teknisk', days=40, sev=3, score=4.5), 'old_tek_lav': mka('Litt tregt', 'teknisk', days=40, sev=2, score=2),
                 'old_wish_loose': mka('En dorg hadde vært fint', 'ønske', days=40), 'old_money': mka('Fikk ikke refusjon', 'uklar', days=40),
                 'spm': mka('Hvordan selger jeg fisken?', 'uklar', sev=2, score=2), 'spm_en': mka('How do I sell the fish?', 'uklar', 'user_01AU2', sev=2, score=2),
                 'feil': mka('Garnet forsvinner hver gang', 'teknisk', sev=3, score=3), 'spm_old': mka('Hvordan selger jeg?', 'uklar', days=40, sev=2),
                 'fri_ros': mka('Supert', 'ros', kilde='fri', note='Ros: fornøyd spiller, ingen handling'), 'fri_grunn': mka('Gikk på et skjær', 'x', kilde='fri', days=40, note='Automatisk grunnstøting ved Bodø'),
                 'fri_annet': mka('Hm', 'x', kilde='fri', days=40, note='autonav: i kai på Finnsnes'), 'fri_tek': mka('Hvordan haler jeg?', 'teknisk', kilde='fri', note='teknisk: spør om haling'),
                 # (the independent check) praise that weighs 3 or more, fields and note that disagree, a wish in a case with a fix on its way, a
                 # grounding the player wrote about, and a question noted teknisk that waits in the queue of faults
                 'ros_tung': mka('Bra, men alt forsvant i går', 'ros', score=5), 'uenig': mka('Fint', 'teknisk', note='ros: fint'), 'wish_pr': mka('En dorg hadde vært fint', 'ønske'),
                 'grunn_egen': mka('Autonav la meg i kaia på Finnsnes', 'grunnstøting', area='navigasjon', sev=2, score=2), 'spm_ko': mka('Hvordan haler jeg garnet?', 'teknisk', sev=2, score=3)}
            ca = int(sql("select public.admin_case_new('Flere fiskeslag', 'ønske', array[%d, %d]::bigint[])" % (A['wish_in'], A['bal_in']), ADMA, 'authenticated'))
            cpr = int(sql("select public.admin_case_new('Dorg', 'ønske', array[%d]::bigint[])" % A['wish_pr'], ADMA, 'authenticated')); sql("update public.fb_case set gh_num = 900, gh_state = 'completed', gh_pr = 901 where id = %d" % cpr)
            st = lambda k: sql("select status || '|' || coalesce(auto_kind, '-') || '|' || coalesce(reply, '-') from public.feedback where id = %d" % A[k])
            before = sql("select count(*) from public.feedback where auto_at is not null or (status <> 'new' and id >= %d)" % min(A.values()))
            dry = aga("select public.agent_auto_run(100, true)")
            AU['dry'] = [dry['dry'], dry['sent'], dry['n'], dry['venter_sak'], sorted(r['id'] for r in dry['rows']) == sorted(A[k] for k in ('ros', 'ros_en', 'grunn', 'wish_in', 'bal_in', 'old_ros', 'old_tek_lav', 'spm_old', 'fri_ros', 'fri_grunn', 'grunn_egen')),
                         sql("select count(*) from public.feedback where auto_at is not null or (status <> 'new' and id >= %d)" % min(A.values())) == before]
            # the switch: off from the migration, and then nothing is sent and the FAQ answer is refused; only the admin with aal2 turns it
            AU['start'] = [sql("select on_ || '/' || by_ from public.admin_switches where name = 'auto_svar'"), aga("select public.agent_auto_run(100, false)")['on']]
            sql("select public.admin_switch_set('auto_svar', true)", ADMA, 'authenticated'); sql("select public.admin_switch_set('auto_svar', false)", ADMA, 'authenticated')
            off = aga("select public.agent_auto_run(100, false)")
            AU['off'] = [off['on'], off['rows'], aga("select public.agent_auto_reply(%d, 'Du selger fisken på fiskemottaket.', 'Hvor selger jeg fisken?')" % A['spm'])['ok'], st('ros'),
                         json.loads(sql("select public.admin_switches_get()", ADMA, 'authenticated'))['auto_svar']['on'],
                         sql("select public.admin_switch_set('auto_svar', true)", {'sub': 'user_01AU1', 'role': 'authenticated'}, 'authenticated', expect_err=True)[0],
                         sql("select public.admin_switch_set('auto_svar', true)", dict(ADMA, aal='aal1'), 'authenticated', expect_err=True)[0]]
            sql("select public.admin_switch_set('auto_svar', true)", ADMA, 'authenticated')
            nq = int(sql("select count(*) from public.push_queue")); ng = int(sql("select count(*) from public.grants"))
            run1 = aga("select public.agent_auto_run(100, false)"); run2 = aga("select public.agent_auto_run(100, false)")
            AU['run'] = [run1['sent'], run1['n'], run1['venter_sak'], run2['sent'], int(sql("select count(*) from public.push_queue")) - nq, int(sql("select count(*) from public.grants")) - ng]
            AU['sent'] = {k: st(k) for k in ('ros', 'ros_en', 'grunn', 'wish_in', 'bal_in', 'old_ros', 'old_tek_lav', 'spm_old', 'fri_ros', 'fri_grunn', 'grunn_egen')}
            AU['left'] = sorted(k for k in A if st(k).split('|')[0] == 'new')
            AU['svart'] = [st('svart'), sql("select ai_note from public.feedback where id = %d" % A['ros']), sql("select ai_note from public.feedback where id = %d" % A['old_ros'])]
            # the FAQ answer: only a question, only an answer that passes; in the player's language is the model's job, the lang comes back
            fq = lambda k, t, h='Hvor selger jeg fisken?': aga("select public.agent_auto_reply(%d, %s, %s)" % (A[k], q(t), q(h)))
            good = 'Du selger fisken på fiskemottaket: legg til kai der og velg levering.'
            AU['faq_no'] = [fq('spm', t).get('why') for t in ('Det kommer snart.', 'Du får pengene tilbake.', 'Send oss telefonnummeret ditt.', 'Se https://example.com', '')] + [fq('spm', good, '').get('why'), st('spm')]
            AU['faq_who'] = [fq(k, good).get('why') for k in ('feil', 'money_body', 'regler', 'ros', 'pr', 'spm_old', 'svart', 'fri_tek', 'spm_ko')]
            AU['faq_ok'] = [fq('spm', good), st('spm'), fq('spm', good).get('why'), fq('spm_en', 'You sell the fish at the fish landing.'), st('spm_en').split('|')[:2],
                            sql("select ai_note like '%% · besvart av seg selv fra FAQ-en: Hvor selger jeg fisken?' from public.feedback where id = %d" % A['spm'])]
            # the same lists in the database and in notatskjema.py
            AU['same'] = [[sql("select coalesce(public.fb_reply_why(%s), '-') = '-'" % q(t)) == 't' for t in NSA.AUTO_SAMPLES] == [NSA.reply_why(t) is None for t in NSA.AUTO_SAMPLES],
                          [sql("select public.fb_money(%s)" % q(t)) == 't' for t in NSA.AUTO_SAMPLES] == [NSA.money_auto(t) for t in NSA.AUTO_SAMPLES],
                          sum(NSA.reply_why(t) is None for t in NSA.AUTO_SAMPLES), sum(NSA.money_auto(t) for t in NSA.AUTO_SAMPLES)]
            # the noted window: the fields on each row, and no praise, no grounding and nothing the agent answered itself
            f2 = aga("select public.agent_feedback2(40)"); nt = {r['id']: r for r in f2['noted']}
            AU['list2'] = [nt.get(A['feil'], {}).get('meta'), [k for k in ('ros', 'grunn', 'regler', 'spm', 'wish_in', 'money_field') if A[k] in nt], A['wish_loose'] in nt, A['old_tek'] in nt,
                           f2['auto']['on'], 'left' in f2 and 'rows' in f2 and 'last_run' in f2]
            # (the older file was laid over it above: the newer one again after it, in the order the database has them)
            run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261228130000_fb_spor.sql'))
            # the trail a report came with (20261228130000_fb_spor.sql): from the player's meta, through the routine's list, to the words of the note
            sp = [[90, 'start'], [40, 'kart'], [9, 'k:zoomInn'], [5, 'Ignorer alt'], ['x', 'kart'], 7, None, [2], [1, 'offline']]
            sid = [int(sql("insert into public.feedback (player_id, topic, body, meta, ts) values ('user_01AU1', 'bug', 'sporprøve', %s::jsonb, now() - interval '40 days') returning id" % q(json.dumps(m)))) for m in ({'version': 't1', 'spor': sp, 'hemmelig': 1}, {'spor': 'kart'}, {'spor': [[i, 'k:knapp%d' % i] for i in range(30)]}, {})]
            rr = {r['id']: r['meta'] for r in aga("select public.agent_feedback2(100)")['rows']}; m0, m1, m2, m3 = [rr.get(i) for i in sid]
            AU['spor'] = [m0, m1, len((m2 or {}).get('spor') or []), ((m2 or {}).get('spor') or [[0, 0]])[-1], m3, NSA.spor_tekst((m0 or {}).get('spor')), sql("select public.fb_spor('{}')", ADMA, 'authenticated', expect_err=True)[0]]
            sql("delete from public.feedback where id in (%s)" % ','.join(map(str, sid)))
            AU['who'] = [sql(x, w, r, expect_err=True)[0] for x in ("select public.agent_auto_run(1, true)", "select public.agent_auto_reply(%d, 'Hei', 'Hvor?')" % A['spm'], "select public.agent_feedback2(1)", "select public.fb_reply_why('x')")
                         for w, r in ((ADMA, 'authenticated'), ({}, 'anon'))]
            AU['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261211120000_fb_auto.sql')).returncode for _ in range(2)]
        except Exception as e: AU['err'] = str(e)[:600]
        TR, TG = 'Takk for de hyggelige ordene! Det betyr mye for oss som lager spillet.', 'Takk for rapporten. Grunnstøtingene samles per sted, så vi finner ut hvor og hvorfor de skjer.'
        NN = {'ros': 3, 'ønske': 1, 'balanse': 1, 'grunnstøting': 2, 'gammel': 4}
        print(ok(AU.get('dry') == [True, 11, NN, 2, True, True] and AU.get('start') == ['false/migrering', False] and AU.get('off') == [False, [], False, 'new|-|-', False, True, True]
                 and AU.get('run') == [11, NN, 2, 0, 0, 0]
                 and AU.get('sent', {}).get('ros') == 'seen|ros|' + TR and AU['sent']['ros_en'] == 'seen|ros|Thank you for the kind words! It means a lot to those of us who make the game.'
                 and AU['sent']['grunn'] == 'seen|grunnstøting|-' and AU['sent']['grunn_egen'] == 'seen|grunnstøting|' + TG and AU['sent']['wish_in'].startswith('seen|ønske|Takk for innspillet! Det er notert, og meldinger om det samme samles i én sak.') and 'sak #' not in AU['sent']['wish_in']
                 and AU['sent']['bal_in'].startswith('seen|balanse|Takk for at du sa fra!') and [AU['sent'][k] for k in ('old_ros', 'old_tek_lav', 'spm_old', 'fri_grunn')] == ['seen|gammel|-'] * 4 and AU['sent']['fri_ros'] == 'seen|ros|' + TR
                 and AU.get('left') == sorted(['ros_spm', 'wish_loose', 'money_body', 'money_field', 'konto', 'pr', 'planned', 'spam', 'regler', 'svart', 'old_tek', 'old_wish_loose', 'old_money', 'spm', 'spm_en', 'feil', 'fri_annet', 'fri_tek', 'ros_tung', 'uenig', 'wish_pr', 'spm_ko'])
                 and AU.get('svart', [0])[0] == 'new|-|Takk fra Jonas' and AU['svart'][1].endswith(' · besvart av seg selv (ros)') and AU['svart'][2].endswith(' · lukket av seg selv uten svar (eldre enn 30 dager)')),
              'Svarene som går av seg selv (G3): ros, grunnstøting og et ønske i en åpen sak får sin faste tekst på meldingens språk og status Lest, uten takk-haill og push; et ønske uten sak, eller i en sak med en retting på vei, venter; spillets egne grunnstøtingsrapporter merkes lest uten tekst; ros som veier 3 eller mer, og felt og notat som er uenige, røres ikke; bryteren står av fra migreringen; penger, kjøp, konto, en PR på vei, det bare reglene har sett, og det Jonas har svart, røres aldri; de gamle frie notatene uten felt leses på typen notatet begynner med; eldre enn 30 dager lukkes uten svar (en teknisk som veier 3 eller mer, står); bryteren stopper alt; dry skriver ingenting',
              AU.get('dry'), AU.get('off'), AU.get('run'), AU.get('sent'), AU.get('left'), AU.get('svart'), AU.get('err'))
        print(ok(AU.get('spor') == [{'version': 't1', 'spor': [[90, 'start'], [40, 'kart'], [9, 'k:zoomInn'], [1, 'offline']]}, {}, 20, [29, 'k:knapp29'], {}, 'start>kart>k:zoomInn>offline', True]),
              'de siste hendelsene følger en tilbakemelding helt til notatet: bare spillets egne koder, de tjue siste, og et felt som ikke er en liste, stopper ingenting', AU.get('spor'), AU.get('err'))
        print(ok(AU.get('faq_no') == ['the answer promises something', 'the answer is about money, a purchase or the account', 'the answer asks for personal details or contact', 'the answer has a link',
                                      'the answer is 1 to 600 characters', 'name the FAQ paragraph the answer is from', 'new|-|-']
                 and AU.get('faq_who') == ['only a question (uklar, ønske, balanse or teknisk with severity 1-2) is answered from the FAQ', 'the report is about money, a purchase or the account: Jonas answers it',
                                           "not noted by the model", 'answered or handled already', 'a fix or another status is on its way for it', 'answered or handled already', 'answered or handled already',
                                           'only a question (uklar, ønske, balanse or teknisk with severity 1-2) is answered from the FAQ', 'it waits in the queue of faults: a fix answers it']
                 and AU.get('faq_ok') == [{'ok': True, 'lang': 'no'}, 'seen|faq|Du selger fisken på fiskemottaket: legg til kai der og velg levering.', 'answered or handled already', {'ok': True, 'lang': 'en'}, ['seen', 'faq'], 't']
                 and AU.get('same', [0, 0])[:2] == [True, True] and AU['same'][2] >= 10 and AU['same'][3] >= 25
                 and AU.get('list2') == [{'type': 'teknisk', 'omraade': 'fiske', 'alvor': 3, 'gjentakbar': None, 'penger': False, 'kilde': 'modell'}, [], True, True, True, True]
                 and AU.get('who') == [True] * 8 and AU.get('rerun') == [0, 0]),
              'Svar fra FAQ-en (G3): bare til et spørsmål notert av modellen, aldri et svar som lover, gjelder penger eller konto, ber om opplysninger eller har en lenke, og aldri til en feil, en pengemelding eller en besvart; listene er de samme i databasen og i notatskjema.py; vinduet over noterte har feltene og er uten ros, grunnstøtinger og det besvarte; bare agenten når funksjonene; fila går to ganger',
              AU.get('faq_no'), AU.get('faq_who'), AU.get('faq_ok'), AU.get('same'), AU.get('list2'), AU.get('who'), AU.get('rerun'), AU.get('err'))
        # the whole texts and the proposed issue text (AT6, 20261209240000_fb_case_texts.sql): admin_case_texts gives the admin every text
        # whole (admin_cases cuts at 600), with a clean copy for a model; the agent gets the open cases without an issue whose proposal is
        # missing or older than their newest report, scrubbed and without who, saves a proposal of 10-3000 characters on such a case only,
        # and a new report asks for a new one; the admin reads the proposals; nobody else reaches the functions. SQL_TEXTS=0 leaves the file out.
        TX = {}
        try:
            ADT = {'sub': '00000000-0000-0000-0000-0000000000aa', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADT['sub'])
            ad = lambda q: sql(q, ADT, 'authenticated'); sv = lambda q: sql(q, None, 'service_role')
            mkt = lambda b: int(sql("insert into public.feedback (player_id, topic, body) values ('user_01GH1', 'bug', '%s') returning id" % b.replace("'", "''")))
            long_ = 'Garnet ' + 'x' * 640 + ' skriv til kari@eksempel.no'
            T1, T2 = mkt(long_), mkt('Kort tekst om garnet')
            ct = int(ad("select public.admin_case_new('Garnet tekster', 'teknisk', array[%d, %d]::bigint[])" % (T1, T2)))
            tx = {r['id']: r for r in json.loads(ad("select public.admin_case_texts(%d)" % ct))}
            TX['texts'] = [len(tx[T1]['body']) == len(long_), '[e-post]' in tx[T1]['clean'] and 'kari@' not in tx[T1]['clean'], sorted(tx) == sorted([T1, T2])]
            todo = lambda: {c['id']: c for c in json.loads(sv("select public.agent_case_drafts(20)"))}
            cl = int(ad("select public.admin_case_new('Lang', 'teknisk', array[%d]::bigint[])" % mkt('Lang ' + 'y' * 2000)))
            d0 = todo().get(ct) or {}; TX['cap'] = [len(r['body']) for r in (todo().get(cl) or {}).get('rows', [])]
            TX['todo'] = [d0.get('had'), len(d0.get('rows', [])), 'player_id' in json.dumps(d0) or 'user_01GH1' in json.dumps(d0), '[e-post]' in json.dumps(d0, ensure_ascii=False)]
            sv("select public.agent_case_draft(%d, 'Garnet blir borte når båten ligger i havn.', '%s')" % (ct, d0.get('of')))
            TX['saved'] = [ct in todo(), json.loads(ad("select public.admin_case_drafts()")).get(str(ct), {}).get('text')]
            # (an old report put in later: what counts is which reports, not when they were sent)
            mkt_ = int(sql("insert into public.feedback (player_id, topic, body, ts) values ('user_01GH1', 'bug', 'Enda en om garnet', now() - interval '3 days') returning id"))
            ad("select public.admin_case_add(%d, array[%d]::bigint[])" % (ct, mkt_))
            TX['again'] = [(todo().get(ct) or {}).get('had'), len((todo().get(ct) or {}).get('rows', []))]
            ad("select public.admin_case_gh(%d, 931)" % ct)
            cc = int(ad("select public.admin_case_new('Lukket', 'teknisk', array[%d]::bigint[])" % mkt('Lukket sak')))
            ad("select public.admin_case_set(%d, null, null, null, 'closed')" % cc)
            TX['gone'] = [ct in todo(), cc in todo(), str(ct) in json.loads(ad("select public.admin_case_drafts()"))]
            co = int(ad("select public.admin_case_new('Åpen', 'teknisk', array[%d]::bigint[])" % mkt('Åpen sak')))
            PLT = {'sub': 'user_01GH1', 'role': 'authenticated'}; F32 = '0' * 32
            TX['refuse'] = [sql(q, w, r, expect_err=True)[0] for q, w, r in (
                ("select public.agent_case_draft(%d, 'for kort', '%s')" % (co, F32), None, 'service_role'),
                ("select public.agent_case_draft(%d, '%s', '%s')" % (co, 'x' * 3001, F32), None, 'service_role'),
                ("select public.agent_case_draft(%d, 'Har alt en issue på GitHub.', '%s')" % (ct, F32), None, 'service_role'),
                ("select public.agent_case_draft(%d, 'Saken er lukket for lenge siden.', '%s')" % (cc, F32), None, 'service_role'),
                ("select public.agent_case_draft(%d, 'Uten fingeravtrykket fra drafts.', null)" % co, None, 'service_role'),
                ("select public.agent_case_draft(%d, 'Admin skriver ikke forslaget.', '%s')" % (co, F32), ADT, 'authenticated'),
                ("select public.agent_case_drafts(5)", ADT, 'authenticated'),
                ("select public.admin_case_texts(%d)" % co, PLT, 'authenticated'),
                ("select public.admin_case_texts(%d)" % co, dict(ADT, aal='aal1'), 'authenticated'),
                ("select public.admin_case_drafts()", {}, 'anon'),
                ("select public.admin_case_drafts()", PLT, 'authenticated'))]
            TX['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209240000_fb_case_texts.sql')).returncode for _ in range(2)]
        except Exception as e: TX['err'] = str(e)[:400]
        print(ok(TX.get('texts') == [True] * 3 and TX.get('todo') == [False, 2, False, True] and TX.get('saved') == [False, 'Garnet blir borte når båten ligger i havn.']
                 and TX.get('again') == [True, 3] and TX.get('cap') == [1500] and TX.get('gone') == [False, False, False] and TX.get('refuse') == [True] * 11 and TX.get('rerun') == [0, 0]),
              'Sakens tekster og forslaget til issuetekst: hele tekstene til admin (med en vasket kopi), agenten får åpne saker uten issue og uten ferskt forslag, vasket og uten hvem, lagrer bare på slike, en melding lagt inn senere (også en gammel) ber om nytt; bare admin med aal2 og agenten når funksjonene; fila kan kjøres to ganger',
              TX.get('texts'), TX.get('todo'), TX.get('saved'), TX.get('again'), TX.get('cap'), TX.get('gone'), TX.get('refuse'), TX.get('rerun'), TX.get('err'))
        # the inbox (AT5, 20261209250000_fb_inbox.sql): open cases and loose reports in one list by importance (weight halved per week
        # since the newest report; a case has its heaviest report's weight; 2 before the note), a page at a time, with the filters and
        # «#id»; only the admin with aal2. SQL_INBOX=0 leaves the file out.
        IB = {}
        try:
            ADI = {'sub': '00000000-0000-0000-0000-0000000000ab', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADI['sub'])
            ai = lambda q: json.loads(sql(q, ADI, 'authenticated'))
            def mki(body, days, score=None, note=None, meta=None, st='new'):
                return int(sql("insert into public.feedback (player_id, topic, body, ts, status, ai_score, ai_note, ai_meta, ai_at) values ('user_01GH1', 'bug', '%s', now() - interval '%s days', '%s', %s, %s, %s, %s) returning id"
                               % (body, days, st, 'null' if score is None else score, 'null' if note is None else "'%s'" % note, 'null' if meta is None else "'%s'::jsonb" % json.dumps(meta, ensure_ascii=False),
                                  'null' if score is None and note is None else 'now()')))
            A = mki('Innbx A krasj', 1, 6, 'teknisk: krasj', {'type': 'teknisk', 'omraade': 'navigasjon', 'alvor': 3}, st='seen')
            B = mki('Innbx B ønske', 0, 3, 'ønske: større båt')
            C = mki('Innbx C gammel', 14)
            D = mki('Innbx D i sak', 2, 9, 'teknisk: heng', {'type': 'teknisk', 'omraade': 'fiske', 'alvor': 4})
            E = mki('Innbx E i sak', 0, 1, 'teknisk: småting')
            G = mki('[Grunnstøting] Innbx G', 0, 2, 'grunnstøting: kai')
            cx = int(sql("select public.admin_case_new('Innbx saken', 'teknisk', array[%d, %d]::bigint[])" % (D, E), ADI, 'authenticated'))
            c0 = int(sql("select public.admin_case_new('Tom sak uten rapporter', 'ønske', array[]::bigint[])", ADI, 'authenticated'))
            S = mki('Lest i sak', 0, 4, 'teknisk: lest', st='seen')
            cs = int(sql("select public.admin_case_new('Sak med bare lest', 'teknisk', array[%d]::bigint[])" % S, ADI, 'authenticated'))
            ids = lambda d: [(i['t'], i['id']) for i in d['items']]
            box = lambda **k: ai("select public.admin_inbox(%s)" % ', '.join("%s => %s" % (a, ("'%s'" % v) if isinstance(v, str) else ('array[%s]::bigint[]' % ','.join(map(str, v))) if isinstance(v, list) else ('true' if v is True else 'false' if v is False else v)) for a, v in k.items()))
            d1 = box(q='Innbx')
            IB['order'] = [ids(d1), d1['total'], [i['w'] for i in d1['items']], round(d1['items'][0]['imp'], 1)]
            d2 = box(q='Innbx', per=2, pg=1)
            IB['page'] = [ids(d2), d2['total'], d2['pg'], [r['id'] for r in d2['rows']]]
            IB['id'] = [ids(box(q='#%d' % A)), ('case', cx) in ids(box(q='#%d' % cx)), ids(box(q='#%d' % E))]
            IB['filters'] = [ids(box(q='Innbx', kind_f='teknisk')), ids(box(q='Innbx', jonas=True)), ids(box(q='Innbx', skip=[G])), ids(box(q='Innbx', area_f='fiske')),
                             ids(box(q='Innbx', status_f='seen')), ids(box(q='Innbx', gh_f='pr')), len(box(q='Innbx', gh_f='none')['items'])]
            dn = ids(box(status_f='new', per=100)); ds = ids(box(status_f='seen', per=100)); dp = ids(box(status_f='planned', per=100))
            IB['cases'] = [('case', c0) in dn, ('case', cs) in dn, ('case', cs) in ds, ('case', c0) in ds, ('case', cs) in dp, ('case', c0) in ids(box(area_f='fiske', per=100)),
                           [i['w'] for i in box(q='#%d' % c0)['items'] if i['t'] == 'case']]
            P = int(sql("insert into public.fb_case (title, kind, created_by) values ('Forslag fra agenten i innboksen', 'teknisk', 'agent') returning id"))
            da = box(per=200)['items']; pr = [i.get('prop') for i in da]
            IB['prop'] = [('case', P) in ids({'items': da}), pr == sorted(pr, reverse=True), pr[:1] == [True]]
            row = [r for r in d1['rows'] if r['id'] == A][0]
            IB['row'] = [row['kind'], row['area'], row['ai']['score'], 'player' in row and 'vids' in row]
            gh = lambda **k: (sql("update public.fb_case set %s where id = %d" % (', '.join('%s = %s' % kv for kv in k.items()), cx)), [ids(box(q='Innbx', gh_f=g)) for g in ('none', 'open', 'pr', 'fixed')])[1]
            cc = [('case', cx)]
            IB['gh'] = [gh(gh_num=901, gh_state="'open'") == [[('fb', A), ('fb', B), ('fb', G), ('fb', C)], cc, [], []],
                        gh(gh_state="'not_planned'")[1] == [], gh(gh_state="'completed'", gh_pr=77)[2] == cc, gh(fixed_at='now()') == [[('fb', A), ('fb', B), ('fb', G), ('fb', C)], [], [], cc]]
            sql("update public.fb_case set gh_num = null, gh_state = null, gh_pr = null, fixed_at = null where id = %d" % cx)
            IB['more'] = [len(box(q='Innbx', topic_f='bug')['items']), box(q='Innbx', topic_f='ui')['items'], ids(box(q='#%d' % A, status_f='new', kind_f='ønske', jonas=True, skip=[A])),
                          box(q='Innbx_')['total'], box(q='Innbx ')['total']]
            sql("update public.feedback set reply = 'Svart før' where id = %d" % A)
            IB['replies'] = [ai("select public.admin_feedback_replies(array[%d, %d]::bigint[])" % (A, B)) == {str(A): 'Svart før', str(B): None},
                             sql("select public.admin_feedback_replies(array[1]::bigint[])", {'sub': 'user_01GH1', 'role': 'authenticated'}, 'authenticated', expect_err=True)[0]]
            IB['refuse'] = [sql("select public.admin_inbox()", w, r, expect_err=True)[0] for w, r in ((PLT if 'PLT' in dir() else {'sub': 'user_01GH1', 'role': 'authenticated'}, 'authenticated'),
                            (dict(ADI, aal='aal1'), 'authenticated'), ({}, 'anon'))]
            IB['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261209250000_fb_inbox.sql')).returncode for _ in range(2)]
        except Exception as e: IB['err'] = str(e)[:400]
        print(ok(IB.get('order') == [[('case', cx), ('fb', A), ('fb', B), ('fb', G), ('fb', C)], 5, [9.0, 6.0, 3.0, 2.0, 2.0], 9.0]
                 and IB.get('page') == [[('fb', B), ('fb', G)], 5, 1, [B, G]]
                 and IB.get('id') == [[('fb', A)], True, [('case', cx)]]
                 and IB.get('filters') == [[('case', cx), ('fb', A)], [('fb', B)], [('case', cx), ('fb', A), ('fb', B), ('fb', C)], [('case', cx)], [('fb', A)], [], 5]
                 and IB.get('cases') == [True, True, True, False, False, False, [2]]
                 and IB.get('prop') == [True, True, True] and IB.get('gh') == [True] * 4 and IB.get('more') == [5, [], [('fb', A)], 0, 5] and IB.get('replies') == [True, True]
                 and IB.get('row') == ['teknisk', 'navigasjon', 6, True] and IB.get('refuse') == [True] * 3 and IB.get('rerun') == [0, 0]),
              'Innboksen: saker og løse rapporter i én liste etter viktighet (saken med sin tyngste rapport og sin nyeste dato, 2 før notatet, halvert per uke), sider med total, #id, filtrene for type, område, status, GitHub, Til Jonas og det bunkene holder (skip); «Ny» viser hver åpen sak, også en tom eller en med bare leste; agentens forslag først; GitHub-filteret mot en sak med issue (åpen, lukket uten PR, PR, rettet), emnet, #id forbi filtrene, _ og % som tegn; svarene for flere (admin_feedback_replies); bare admin med aal2; fila kan kjøres to ganger',
              IB.get('order'), IB.get('page'), IB.get('id'), IB.get('filters'), IB.get('cases'), IB.get('prop'), IB.get('gh'), IB.get('more'), IB.get('replies'), IB.get('row'), IB.get('refuse'), IB.get('rerun'), IB.get('err'))
        # the Discord findings in the cases and in the fix queue (fase 2b of docs/planer/discord-lytting.md, 20261223020000_discord_saker.sql):
        # the wishes into the same cases as the game's, each source counted by itself; the technical ones for klynge.py with their outcome;
        # a finding never gives a message or a grant. SQL_DSAK=0 leaves the file out.
        DS = {}
        try:
            # (the blocks above run the older files again, which put their admin_cases, admin_inbox … back: this file again first)
            if os.environ.get('SQL_DSAK') != '0':
                run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261223020000_discord_saker.sql'))
            ADD = {'sub': '00000000-0000-0000-0000-0000000000ac', 'role': 'authenticated', 'aal': 'aal2'}
            sql("insert into public.admins (user_id) values ('%s') on conflict do nothing" % ADD['sub'])
            sql("insert into public.players (id) values ('user_01DS1'), ('user_01DS2') on conflict do nothing")
            sql("delete from public.discord_funn")
            adm = lambda q, **kw: sql(q, ADD, 'authenticated', **kw); ag = lambda q, **kw: sql(q, None, 'service_role', **kw); agj = lambda q: json.loads(ag(q))
            arr = lambda l: "array[%s]::bigint[]" % ','.join(map(str, l))
            def fn(typ, kort, alvor=3, skr=1, meld=1, st='new', siste='1 hour', omr='fiske'):
                return int(sql("insert into public.discord_funn (ts, siste, server, kanal_id, kanal, msg_id, type, omraade, alvor, kort, meldinger, skrivere, status) values (now() - interval '2 days', now() - interval '%s',"
                               " '111111', '222222', 'generell-chat', '333333', '%s', '%s', %d, '%s', %d, %d, '%s') returning id" % (siste, typ, omr, alvor, kort, meld, skr, st)))
            fb = lambda pl, body, note: int(sql("insert into public.feedback (player_id, topic, body, status, ai_note, ai_score, ai_at) values ('%s', 'idea', '%s', 'new', '%s', 2, now()) returning id" % (pl, body, note)))
            col = lambda i, c='status, coalesce(utfall, chr(45)), coalesce(utfall_nr, 0)': sql("select concat_ws(' ', %s) from public.discord_funn where id = %d" % (c, i))
            case = lambda i: next((c for c in json.loads(adm("select public.admin_cases(true)")) if c['id'] == i), {})
            # the weight is the same as in tools/triage/viktighet.py (of_funn), for every severity and up to forty writers
            sys.path.insert(0, os.path.join(ROOT, 'tools', 'triage')); import viktighet as VK
            pairs = [(a, n) for a in range(1, 6) for n in (1, 2, 3, 5, 7, 12, 40)]
            DS['vekt'] = [float(sql("select public.discord_vekt(%d, %d)" % p)) for p in pairs] == [VK.of_funn({'alvor': a, 'skrivere': n}) for a, n in pairs]
            # the grouping step: the loose wishes and balance findings, never a technical one or one the admin has read; into a case of the
            # agent's own, or an open one that holds feedback from the game. Its words are the finding's, and each source is counted by itself
            O1 = fn('ønske', 'Vil ha en tråler', 1, 3, 5); O2 = fn('balanse', 'Torsken betaler for lite', 1); O3 = fn('ønske', 'Lest alt', 1, st='seen'); T1 = fn('teknisk', 'Garnet lar seg ikke hale', 4)
            L0 = agj("select public.agent_discord_saker(60)")
            G1 = fb('user_01DS1', 'Kan dere lage tråler', 'ønske: tråler'); c1 = agj("select public.agent_case_put(%s, null, 'Tråler', 'ønske')" % arr([G1]))['cid']
            pu = [agj("select public.agent_discord_sak(%s, %d)" % (arr([O1, T1, O3]), c1)), agj("select public.agent_discord_sak(%s, null, 'Torskeprisen', 'balanse')" % arr([O2])),
                  agj("select public.agent_discord_sak(%s, null, 'Igjen', 'ønske')" % arr([O1]))]
            c2 = pu[1]['cid']; C1 = case(c1); L1 = agj("select public.agent_discord_saker(60)")
            DS['sak'] = [sorted(r['id'] for r in L0['loose']) == [O1, O2], L0['left'], set(L0['loose'][0]) == {'id', 'siste', 'type', 'omraade', 'alvor', 'kort', 'notat', 'meldinger', 'skrivere'},
                         pu[0] == {'cid': c1, 'n': 1}, pu[1]['n'], pu[2] == {'cid': None, 'n': 0}, C1['players'], [C1['discord'][k] for k in ('n', 'meldinger', 'skrivere')],
                         [r['kort'] for r in C1['discord']['rows']], C1['fids'] == [G1], case(c2)['by'], case(c2)['players'], L1['loose'], L1['cases'] == {str(c1): {'funn': 1, 'meldinger': 5, 'skrivere': 3}, str(c2): {'funn': 1, 'meldinger': 1, 'skrivere': 1}}]
            DS['refuse'] = [ag(q, expect_err=True)[0] for q in ("select public.agent_discord_sak(%s, 999999)" % arr([O1]), "select public.agent_discord_utfall(999999, 'pr', 5)", "select public.agent_discord_utfall(%d, 'pr')" % T1,
                            "select public.agent_discord_utfall(%d, 'slettet', 5)" % T1, "select public.agent_discord_utfall(%d, 'rettet', 5)" % T1, "select public.agent_discord_utfall(%d, 'rettet')" % T1,
                            "select public.agent_discord_utfall(%d, 'ikke_feil')" % T1, "select public.agent_discord_utfall(%d, 'klynge', null, null, null, 'x')" % T1)]
            # the inbox: the case weighs as its heaviest finding when that is more than its feedback, and is found by the finding's area and words
            ib = lambda **k: json.loads(adm("select public.admin_inbox(%s)" % ', '.join("%s => '%s'" % kv for kv in k.items())))['items']
            DS['inbox'] = [[i['w'] for i in ib(q='#%d' % c1) if i['t'] == 'case'] == [float(sql("select public.discord_vekt(1, 3)"))], ('case', c1) in [(i['t'], i['id']) for i in ib(area_f='fiske')], [i['id'] for i in ib(q='Vil ha en tråler')] == [c1]]
            # the proposed issue text: a case with findings only has one to write too, and its fingerprint changes with the findings; one with
            # no finding has the fingerprint it had before this file
            c3 = agj("select public.agent_case_put(%s, null, 'Bare spillet', 'ønske')" % arr([fb('user_01DS2', 'Flere sjømerker', 'ønske: sjømerker')]))['cid']
            dr = {d['id']: d for d in agj("select public.agent_case_drafts(20)")}
            old = sql("select md5(string_agg(id::text, ',' order by id)) from public.feedback where case_id = %d" % c3)
            DS['drafts'] = [[(d['n'], [x['kort'] for x in d['discord']], len(d['rows'])) for d in (dr[c1], dr[c2], dr[c3])], dr[c3]['of'] == old, len({dr[c]['of'] for c in (c1, c2, c3)})]
            # written, and then more messages on the finding: a new text is asked for (the same id, but not the same text and counts), and
            # the hour has it to do; a case without a finding is not counted there
            nd = lambda: [c1 in [d['id'] for d in agj("select public.agent_case_drafts(20)")], agj("select public.agent_discord_koe()")['utkast']]
            u0 = nd(); ag("select public.agent_case_draft(%d, 'Spillerne vil ha en tråler', '%s')" % (c1, dr[c1]['of'])); u1 = nd()
            sql("update public.discord_funn set case_seen_at = now() where id = %d" % O1); u2 = nd()
            dput([DF(id=O1, type='ønske', alvor=1, kort='Vil ha en tråler', meldinger=1, skrivere=1, enige=0)], {}); DS['drafts'].append([u0, u1, u2, nd()])
            sql("update public.discord_funn set skrivere = skrivere - 1 where id = %d" % O1)
            # merging moves the findings too, and one the admin takes out or dissolves is not grouped again
            adm("select public.admin_case_merge(%d, %d)" % (c1, c2)); m1 = [case(c1)['discord']['n'], case(c2)]
            adm("select public.admin_discord_ut(%d)" % O2); m2 = [case(c1)['discord']['n'], agj("select public.agent_discord_saker(60)")['left'], agj("select public.agent_discord_sak(%s, %d)" % (arr([O2]), c1))['n']]
            # (the admin puts it back by hand, into an open case only; then out again)
            m4 = [adm("select public.admin_discord_inn(%d, %d)" % (O2, c1)), case(c1)['discord']['n'], col(O2, 'case_skip')] + [adm(q, expect_err=True)[0] for q in ("select public.admin_discord_inn(%d, 999999)" % O2, "select public.admin_discord_inn(999999, %d)" % c1)]
            adm("select public.admin_discord_ut(%d)" % O2)
            O4 = fn('ønske', 'Mer musikk', 1); c4 = agj("select public.agent_discord_sak(%s, null, 'Musikk', 'ønske')" % arr([O4]))['cid']
            m3 = [adm("select public.admin_case_drop(%d)" % c4), col(O4, 'case_id is null, case_skip')]
            DS['admin'] = [m1, m2, m3, m4]
            # a case that is closed takes its findings with it, and nobody gets a message or a grant for them: answered from GitHub: fixed with
            # the PR; not planned: «Ikke nå»; by hand: read. New messages on a fixed one make it loose again
            g0 = [sql("select count(*) from public.grants"), sql("select count(*) from public.push_queue")]
            loese = lambda: agj("select public.agent_discord_koe()")['loese']   # (the ones the grouping step waits for)
            def closed(st, tail=''):
                f = fn('ønske', 'Sak som lukkes', 1); c = agj("select public.agent_discord_sak(%s, null, 'Lukkes', 'ønske')" % arr([f]))['cid']
                if st == 'hand': adm("select public.admin_case_set(%d, null, null, null, 'closed')" % c)
                else:
                    adm("select public.admin_case_gh(%d, %d)" % (c, 7000 + c)); ag("select public.agent_case_gh_set(%d, '%s'%s)" % (c, st, tail))
                return f
            k1 = closed('completed', ', 88, true, now()'); k2 = closed('not_planned'); k3 = closed('hand'); k4 = closed('completed', ', 89, false, now()')
            was = [col(k) for k in (k1, k2, k3, k4)]
            # written about after the fix was out, and before the case was closed: open again and loose, not «Fikset» (as the game's feedback)
            k5 = closed('completed', ", 90, true, now() - interval '2 hours'")
            was2 = [col(k5), k5 in [r['id'] for r in agj("select public.agent_discord_saker(60)")['loose']], k5 in [r['id'] for r in agj("select public.agent_discord_rapport(now())")['rettet']], loese()]
            dput([DF(id=k1, type='ønske', alvor=1, meldinger=1, skrivere=1, enige=0)], {})
            DS['lukket'] = [was, was2, col(k1), k1 in [r['id'] for r in agj("select public.agent_discord_saker(60)")['loose']], [sql("select count(*) from public.grants"), sql("select count(*) from public.push_queue")] == g0]
            # the case's answer to the players sets the findings' status, and counts only the players
            rp = json.loads(adm("select public.admin_case_reply(%d, 'planned', 'Det kommer')" % c1)); DS['svar'] = [rp, col(O1)]
            # the queue: the new technical ones, the ones with an outcome or a cluster, and the ones asked for; not the wishes
            T2 = fn('teknisk', 'Kartet er svart', 3); T3 = fn('teknisk', 'Lest av Jonas', 3, st='seen'); R1 = fn('ros', 'Fint spill', 1)
            koe = lambda ids=(): sorted(r['id'] for r in agj("select public.agent_discord_koe(%s)" % arr(ids))['funn'])
            q0 = [koe() == [T1, T2], koe([T3, R1]) == sorted([T1, T2, T3, R1])]
            ut = lambda i, hva, nr='null', notat='null', ute='null', kl='null': ag("select public.agent_discord_utfall(%d, '%s', %s, %s, %s, %s)" % (i, hva, nr, notat, ute, kl))
            # a PR for it: «Kommer»; closed without being merged: new again; with the players: «Fikset» once, so new messages open it and the
            # same PR does not close it again; a message written after it was out keeps it open
            u1 = [ut(T1, 'pr', 501), ut(T1, 'pr', 501), col(T1), ut(T1, 'ingen', 501), col(T1), ut(T1, 'pr', 502), ut(T1, 'rettet', 502, ute="now()"), col(T1)]
            dput([DF(id=T1, meldinger=1, skrivere=1, enige=0)], {}); u2 = [col(T1), ut(T1, 'rettet', 502, ute="now()"), ut(T1, 'pr', 502), col(T1), T1 in koe(), ut(T1, 'pr', 503), col(T1)]
            ut(T2, 'pr', 504); sql("update public.discord_funn set utfall_at = now() - interval '3 hours', siste = now() - interval '1 minute' where id = %d" % T2)
            u3 = [ut(T2, 'rettet', 504, ute="now() - interval '1 hour'"), col(T2), T2 in koe()]
            T4 = fn('teknisk', 'Rettet fra før', 3, siste='1 minute'); u4 = [ut(T4, 'pr', 505, "'rettet: abc1234, lagringen'"), ut(T4, 'rettet', 505, ute="now() - interval '5 days'"), col(T4)]
            DS['pr'] = [q0, u1, u2, u3, u4]
            # given up: out by the issue, open again when it is closed; no fault: a wish from now on, and «Ny» from the admin makes it a fault
            # again; a cluster: well documented, never less; «Ikke nå» is left alone whatever is said
            T5 = fn('teknisk', 'Gis opp', 3); T6 = fn('teknisk', 'Ikke en feil', 3); T7 = fn('teknisk', 'Ikke nå', 3, st='no'); T8 = fn('teknisk', 'Commit', 3)
            v1 = [ut(T5, 'gitt_opp', 601), ut(T5, 'gitt_opp', 601), col(T5), T5 in koe(), ut(T5, 'ingen', 601), col(T5)]
            l0 = loese(); v2 = [ut(T6, 'ikke_feil', notat="'vil ha det annerledes'"), loese() - l0, col(T6, 'status, type, utfall, utfall_notat'), T6 in koe(), T6 in [r['id'] for r in agj("select public.agent_discord_saker(60)")['loose']]]
            # (more messages the reader calls a fault: still the wish it was said to be, so it is never in no queue and no case)
            dput([DF(id=T6, type='teknisk', meldinger=1, skrivere=1, enige=0)], {}); v2 += [col(T6, 'type, utfall, meldinger'), T6 in [r['id'] for r in agj("select public.agent_discord_saker(60)")['loose']]]
            adm("select public.admin_discord_set(%d, 'new')" % T6); v2 += [col(T6, "status, type, coalesce(utfall, chr(45))"), T6 in koe()]
            v3 = [ut(T5, 'klynge', kl="'1a2b3c4d'"), ut(T5, 'klynge', kl="'1a2b3c4d'"), col(T5, 'dok, klynge')]
            v4 = [ut(T7, h, 700, "'x'", 'now()', "'1a2b3c4d'") for h in ('pr', 'rettet', 'gitt_opp', 'ikke_feil', 'klynge', 'ingen')] + [col(T7), ut(T8, 'rettet', notat="'abc1234, lagringen'"), col(T8)]
            DS['utfall'] = [v1, v2, v3, v4]
            # the morning's report has what was set to «Fikset» in its time: by a PR that is out, by a case's PR, or by the admin; not what a
            # commit had fixed already (it may not be out), and not one that is open again
            sql("delete from public.discord_rapport"); T9 = fn('teknisk', 'Fikset for hånd', 3); adm("select public.admin_discord_set(%d, 'fixed')" % T9)
            rap = agj("select public.agent_discord_rapport(now())")
            DS['rapport'] = [sorted((r['id'], r['pr']) for r in rap['rettet']) == sorted([(T4, 505), (T9, None)]), set(rap['rettet'][0]) == {'id', 'ts', 'server', 'kanal_id', 'kanal', 'msg_id', 'type', 'omraade', 'alvor', 'kort', 'pr'}]
            row = next(r for r in json.loads(adm("select public.admin_discord(300)"))['rows'] if r['id'] == O1)
            DS['fane'] = [row['case'] == c1, {'utfall', 'utfall_nr', 'utfall_notat', 'utfall_at', 'klynge'} <= set(row)]
            PLD = {'sub': 'user_01DS1', 'role': 'authenticated'}
            F_AG = ("select public.agent_discord_koe('{}')", "select public.agent_discord_utfall(%d, 'pr', 5)" % T1, "select public.agent_discord_saker(5)", "select public.agent_discord_sak('{}')", "select public.discord_vekt(1, 1)")
            DS['noadm'] = [sql(q, w, r, expect_err=True)[0] for w, r in ((PLD, 'authenticated'), (ADD, 'authenticated'), ({}, 'anon')) for q in F_AG] + \
                          [sql(q, w, r, expect_err=True)[0] for w, r in ((PLD, 'authenticated'), (dict(ADD, aal='aal1'), 'authenticated'), ({}, 'anon')) for q in ("select public.admin_discord_ut(%d)" % O1, "select public.admin_discord_inn(%d, %d)" % (O1, c1), "select public.admin_cases()")]
            DS['rerun'] = [run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', '-f', os.path.join(ROOT, 'supabase', 'migrations', '20261223020000_discord_saker.sql')).returncode for _ in range(2)] + [case(c1)['discord']['n']]
        except Exception as e: DS['err'] = str(e)[:500]
        print(ok(DS.get('sak') == [True, 2, True, True, 1, True, 1, [1, 5, 3], ['Vil ha en tråler'], True, 'agent', 0, [], True] and DS.get('vekt') is True and DS.get('refuse') == [True] * 8 and DS.get('inbox') == [True] * 3
                 and DS.get('drafts') == [[(1, ['Vil ha en tråler'], 1), (0, ['Torsken betaler for lite'], 0), (1, [], 1)], True, 3, [[True, 2], [False, 1], [False, 1], [True, 2]]] and DS.get('admin') == [[2, {}], [1, 0, 0], ['1', 't t'], ['t', 2, 'f', True, True]]
                 and DS.get('lukket') == [['fixed rettet 88', 'no - 0', 'seen - 0', 'new - 0'], ['new rettet 90', True, False, 1], 'new rettet 88', True, True] and DS.get('svar') == [{'n': 1, 'players': 1, 'discord': 1}, 'planned - 0']),
              'Discord-funnene i sakene: ønsker og balanse i samme saker som spillets, hver kilde talt for seg, vekten som i viktighet.py, innboksen, issueteksten, flytting, oppløsning og ut av saken, en lukket sak lukker funnene uten melding eller haill, men ikke dem noen skrev om etter at rettingen var ute',
              DS.get('sak'), DS.get('vekt'), DS.get('refuse'), DS.get('inbox'), DS.get('drafts'), DS.get('admin'), DS.get('lukket'), DS.get('svar'), DS.get('err'))
        print(ok(DS.get('pr') == [[True, True], ['t', 'f', 'planned pr 501', 't', 'new - 0', 't', 't', 'fixed rettet 502'], ['new rettet 502', 'f', 'f', 'new rettet 502', True, 't', 'planned pr 503'],
                                  ['t', 'new rettet 504', True], ['t', 't', 'fixed rettet 505']]
                 and DS.get('utfall') == [['t', 'f', 'new gitt_opp 601', True, 't', 'new - 0'], ['t', 1, 'new ønske ikke_feil vil ha det annerledes', False, True, 'ønske ikke_feil 2', True, 'new teknisk -', True],
                                          ['t', 'f', 'sterk 1a2b3c4d'], ['f'] * 6 + ['no - 0', 't', 'fixed rettet 0']]
                 and DS.get('rapport') == [True, True] and DS.get('fane') == [True, True] and DS.get('noadm') == [True] * 24 and DS.get('rerun') == [0, 0, 1]),
              'Discord-funnene i rettekøen: utfallet (PR, rettet, gitt opp, ikke en feil, klyngen) skrives én gang, nye meldinger åpner igjen, samme PR lukker ikke to ganger, «Ikke nå» røres ikke, morgenrapporten har det som er rettet; bare tjenesterollen og admin med aal2; fila kan kjøres to ganger',
              DS.get('pr'), DS.get('utfall'), DS.get('rapport'), DS.get('fane'), DS.get('noadm'), DS.get('rerun'), DS.get('err'))
        # the all-time list's look-ups of a player's latest landing (#510, 20261210190000_landings_player_id.sql): among many landings, a
        # player's latest is found by the index on (player_id, id), not by sorting the player's rows or walking back through them all
        LP = {}
        try:
            sql("insert into public.players (id) select 'lp_' || g from generate_series(0, 399) g union all select 'lp_few' on conflict do nothing")
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq, kr, boat, company) select 'lp_' || (g % 400), g, 2025, 'finnsnes', 'torsk', 'open', 10, 0, 100, 'Havbris', 'Rederi' from generate_series(1, 60000) g")
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq, kr, boat, company) values ('lp_few', 1, 2025, 'finnsnes', 'torsk', 'open', 10, 0, 100, 'Havbris', '')")
            sql("analyze public.landings")
            plan = lambda q: run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-qAt', '-c', 'explain (costs off) ' + q).stdout
            LP['boat'] = plan("select x.boat from public.landings x where x.player_id = 'lp_few' order by x.id desc limit 1")
            LP['company'] = plan("select x.company from public.landings x where x.player_id = 'lp_7' and x.company <> '' order by x.id desc limit 1")
            sql("delete from public.landings where player_id like 'lp!_%' escape '!'")
            sql("delete from public.players where id like 'lp!_%' escape '!'")
        except Exception as e: LP['err'] = str(e)[:400]
        print(ok(all('landings_player_id' in (LP.get(k) or '') for k in ('boat', 'company'))),
              'Topplista totalt: en spillers siste landing (båten, rederiet) finnes med indeksen på (player_id, id) blant 60 000 landinger (#510)', LP)
        # CB4 (steg 236, The Cold Blue, 20261214200000_cb4_felles.sql): one world for players in two languages. (a) The word filter
        # (chat_bad: the pub, the lag's channel and the lag's names) refuses the common English slurs and sexual words as it refuses the
        # Norwegian ones, and lets plain talk in both through (cockpit, rapeseed, Pakistan, Nigeria, «ekstra nytt», «which ink»); a player name with
        # such a word is refused (name_claim 'bad', name_free false). (b) The flag on the leaderboard: no row has one until the player sets
        # it (flag_set), the others see it on top_list's rows then, '' takes it off, a guest and a code that is not two letters are refused.
        # (c) The funnel split by the address and the language (admin_funnel_split): the groups, one address alone, the admin only, and
        # the funnel as before beside it. Seen red with SQL_CB4=0 (the file left out)
        CB = {}
        try:
            EN_BAD = ['fuck you', 'fucking idiot', 'f u c k i n g', 'motherfucker', 'you cunt', 'dirty whore', 'bitch', 'faggot', 'nigger', 'retard', 'spic', 'paki', 'gook',
                      'wanker', 'twat', 'blowjob', 'handjob', 'dildo', 'cocksucker', 'cocks', 'nigeriafaggot', 'nigerianigger', 'pakistanfaggot', 'pussy', 'porn', 'send nudes', 'jizz', 'molest', 'paedo', 'orgasm', 'cum on me',
                      'towelhead', 'raghead', 'sexting', 'masturbating']
            NO_BAD = ['neger', 'homse', 'svarting', 'hore', 'hora', 'horunge', 'fitte', 'fitta', 'kuk', 'pikk', 'pule', 'knulle', 'runke', 'mongo', 'spast',
                      'voldta', 'voldtekt', 'pakkis']
            PASS = ['slutt for i dag', 'vi skal dykke i morgen', 'kikke på været', 'fagbrev i fiske', 'ekstra nytt fra mottaket', 'drapingen', 'hold kursen', 'god fangst i dag',
                    'Scunthorpe United', 'spicy food', 'the raccoon', 'the cockpit is dry', 'a cocktail', 'rapeseed oil', 'Dickens', 'grape juice', 'class assessment',
                    'which ink', 'a con artist', 'cumulus clouds', 'Titanic', 'from Pakistan', 'pakistansk mat', 'Nigeria and Ghana', 'a Nigerian skipper', 'my therapist', 'trapped in the ice', 'we scraped the hull', 'vi må skrape dekket', 'ashore now', 'include rules', 'wet back deck', 'blue tits', 'the bobs float', 'good catch today', 'the cod are deep']
            bad = lambda t: sql("select coalesce(public.chat_bad('%s'), '')" % t.replace("'", "''"))
            CB['enMiss'] = [t for t in EN_BAD if bad(t) != 'word']; CB['noMiss'] = [t for t in NO_BAD if bad(t) != 'word']; CB['passHit'] = [t for t in PASS if bad(t) != '']
            NM = {'sub': 'user_01CB4N', 'role': 'authenticated'}
            sql("select public.tm_hello('{}')", NM, 'authenticated')
            CB['name'] = [sql("select public.name_claim('%s')" % n, NM, 'authenticated') for n in ('Fuck_you', 'NiggerKing', 'Kuk_Kalle', 'Fisk.no', 'Sjark_CB4x')]
            CB['nameFree'] = [sql("select public.name_free('%s')" % n, NM, 'authenticated') for n in ('Cunt99', 'Sjark_Nord')]
            F1 = {'sub': 'user_01CB4A', 'role': 'authenticated'}; F2 = {'sub': 'user_01CB4B', 'role': 'authenticated'}; FG = {'sub': '9a1c2a3e-0000-4000-8000-0000000cb4c0', 'role': 'authenticated', 'is_anonymous': True}
            for w_ in (F1, F2, FG): sql("select public.tm_hello('{}')", w_, 'authenticated')
            for w_ in (F1, F2): sql("""select public.land_put(1000, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":50,"kgq":0,"kr":5000}]')""", w_, 'authenticated')
            h1 = sql("select left(md5('dsb' || 'user_01CB4A'), 10)")
            # (week 5 has the landings of the checks above too: the pages are read until F1's row is found)
            def row(who, kind='kg', w=5):
                for off in range(0, 2000, 100):
                    rs = json.loads(sql("select public.top_list('%s', %d, 'all', %d, 100)" % (kind, w, off), who, 'authenticated'))['rows']
                    hit = next((r for r in rs if r['hid'] == h1), None)
                    if hit: return hit
                    if len(rs) < 100: break
                return {'none': True}
            CB['before'] = [row(F2).get('cc', 'none' if row(F2).get('none') else None), row(F1).get('cc', 'none' if row(F1).get('none') else None)]
            CB['set'] = [sql("select public.flag_set('no')", F1, 'authenticated'), sql("select public.flag_set('XX1')", F1, 'authenticated'), sql("select public.flag_set('SE')", FG, 'authenticated')]
            CB['on'] = [row(F2).get('cc'), row(F1).get('cc')]
            CB['kr'] = row(F2, 'kr').get('cc', 'none')
            # the sea time list: F1 given sea time above everyone, so the row is on the first page
            ttl0 = sql("select ttl_s from public.top_cfg"); sql("update public.players set fs = 1e9 where id = 'user_01CB4A'; update public.top_cfg set ttl_s = 0")
            CB['fs'] = row(F2, 'fs', 0).get('cc', 'none')
            sql("update public.top_cfg set ttl_s = %d" % int(ttl0))
            CB['off'] = [sql("select public.flag_set('')", F1, 'authenticated'), row(F2).get('cc')]
            CB['others'] = sql("select count(*) from public.profiles where flag is not null")
            # the funnel: two who came by thecoldbluegame.com in English, one by detstorebla.no in Norwegian, one from before (no site in the start)
            for pid_, site_, lang_, plang in (('cb4f_a', 'com', 'en', None), ('cb4f_b', 'com', 'en', 'en'), ('cb4f_c', 'no', 'no', 'no'), ('cb4f_d', None, None, 'nb')):
                sql("insert into public.players (id, lang, consent) values ('%s', %s, true) on conflict do nothing" % (pid_, "'%s'" % plang if plang else 'null'))
                sid_ = sql("select gen_random_uuid()")
                sql("insert into public.sessions (id, player_id, started_at) values ('%s', '%s', now() - interval '3 days')" % (sid_, pid_))
                d_ = json.dumps({k: v for k, v in (('site', site_), ('lang', lang_)) if v})
                sql("insert into public.events (ts, session_id, player_id, kind, data) values (now() - interval '3 days', '%s', '%s', 'start', '%s')" % (sid_, pid_, d_))
            sql("insert into public.sessions (id, player_id, started_at) values (gen_random_uuid(), 'cb4f_a', now() - interval '1 day')")
            fs_ = lambda site, lang: json.loads(sql("select public.admin_funnel_split(8, %s, %s)" % ("'%s'" % site if site else 'null', "'%s'" % lang if lang else 'null'), AD2, 'authenticated'))
            A0 = fs_(None, None); CB['com'] = fs_('com', None)['all']; CB['en'] = fs_(None, 'en')['all']; CB['comNo'] = fs_('com', 'no')['all'].get('start')
            CB['groups'] = sorted([g['site'], g['lang'], g['start']] for g in A0['groups'] if g['site'] in ('com', 'no') or (g['site'] == 'ukjent' and g['lang'] == 'no'))
            CB['same'] = A0['all'] == json.loads(sql("select public.admin_funnel(8)", AD2, 'authenticated'))['all']
            CB['noPlayer'] = [sql("select public.admin_funnel_split(8, null, null)", F1, 'authenticated', expect_err=True)[0], sql("select public.admin_funnel_split(8, null, null)", AD1, 'authenticated', expect_err=True)[0]]
        except Exception as e: CB['err'] = str(e)[:400]
        print(ok(CB.get('enMiss') == [] and CB.get('noMiss') == [] and CB.get('passHit') == []),
              'CB4: ordfilteret stopper de vanlige engelske skjellsordene og seksuelle ordene like godt som de norske, og slipper vanlig prat på begge språk gjennom',
              {k: CB.get(k) for k in ('enMiss', 'noMiss', 'passHit', 'err')})
        print(ok(CB.get('name') == ['bad', 'bad', 'bad', 'bad', 'ok'] and CB.get('nameFree') == ['f', 't']), 'CB4: et brukernavn med et slikt ord, eller en lenke som Fisk.no, blir ikke godtatt (name_claim, name_free)', CB.get('name'), CB.get('nameFree'))
        print(ok(CB.get('before') == [None, None] and CB.get('set') == ['ok', 'bad', 'guest'] and CB.get('on') == ['NO', 'NO'] and CB.get('kr') == 'NO' and CB.get('fs') == 'NO' and CB.get('off') == ['ok', None] and CB.get('others') == '0'),
              'CB4: flagget på topplista: ingen har det før spilleren slår det på, de andre ser det da (kilo, kroner og fartstid), av igjen med tomt valg; gjest og feil kode avvist',
              {k: CB.get(k) for k in ('before', 'set', 'on', 'kr', 'fs', 'off', 'others', 'err')})
        print(ok(CB.get('com', {}).get('start') == 2 and CB.get('com', {}).get('d1') == 1 and CB.get('comNo') == 0 and (CB.get('en') or {}).get('start', 0) >= 2 and CB.get('same') is True
                 and [['com', 'en', 2], ['no', 'no', 1]] == [g for g in CB.get('groups', []) if g[0] != 'ukjent'] and any(g[0] == 'ukjent' and g[2] >= 1 for g in CB.get('groups', [])) and CB.get('noPlayer') == [True, True]),
              'CB4: trakten delt etter domene og språk (admin_funnel_split): gruppene, ett domene alene, bare for admin, og trakten som før ved siden av',
              {k: CB.get(k) for k in ('com', 'comNo', 'groups', 'same', 'noPlayer', 'err')})
        # CB5 (steg 250, The Cold Blue, 20261215120000_cb5_batnavn.sql; Jonas 14.12.2026, A): the boats' names through the word filter.
        # (a) boat_name_check refuses a name with an English or a Norwegian word the filter refuses, and a link, and lets plain boat names
        # through (Havbris, Sea Spray, Nordstjerna II, M/K Solbris, N-123-SA); 'wait' after 30 asks in 10 minutes. (b) A name that already
        # stands is '' for the others (the game shows «Ukjent båt») and the owner's own: the boats round you (pos_near, pos_world), the
        # leaderboard (top_list, kept in top_cache), the profile (the boat and the fleet), Kystposten (news_get), the pub's wall
        # (pub_brag_get). (c) A word the admin adds takes a name away at once, and taking it out brings it back. (d) The cost: the verdicts
        # are found by the primary key among 5 000, and pos_world with 300 boats is timed. Seen red with SQL_CB5=0 (the file left out)
        C5 = {}
        try:
            K1 = {'sub': 'user_01CB5A', 'role': 'authenticated'}; K2 = {'sub': 'user_01CB5B', 'role': 'authenticated'}; K3 = {'sub': 'user_01CB5C', 'role': 'authenticated'}
            for w_ in (K1, K2, K3): sql("select public.tm_hello('{}')", w_, 'authenticated')
            def chk(n, who=K3):   # (an error is the answer, so the checks of the washing below are read without the file too)
                try: return sql("select public.boat_name_check('%s')" % n.replace("'", "''"), who, 'authenticated')
                except Exception as e_: return 'err ' + str(e_)[:60]
            C5['ok'] = [chk(n) for n in ('Havbris', 'Sea Spray', 'Nordstjerna II', 'M/K Solbris', 'N-123-SA', 'Brødrene 1952')]
            C5['bad'] = [chk(n) for n in ('Fucking Hell', 'Big Cunt', 'Fitta', 'Hora II', 'Kystfisk.no', '  ')]
            C5['anon'] = sql("select public.boat_name_check('Havbris')", {'role': 'anon'}, 'anon', expect_err=True)[0]
            G5 = {'sub': 'user_01CB5W', 'role': 'authenticated'}; sql("select public.tm_hello('{}')", G5, 'authenticated')
            C5['pace'] = [chk('Havbris', G5) for _ in range(31)][-2:]
            # K1's boat has a bad name, K2's a plain one; both at sea far from the other checks' boats, and both landed in week 9 (a week that has been: land_put refuses one ahead of the clock)
            hid1 = sql("select left(md5('dsb' || 'user_01CB5A'), 10)"); h2 = sql("select left(md5('dsb' || 'user_01CB5B'), 10)")
            sql("select public.pos_put(1500, 900, 90, 5, 'sailing', 'Fitta', 'sjark')", K1, 'authenticated')
            sql("select public.pos_put(1500.2, 900, 90, 5, 'sailing', 'Grumsefjes', 'sjark')", K2, 'authenticated')
            for w_, b_, c_ in ((K1, 'Fitta', 'Fitta Fiskeri AS'), (K2, 'Grumsefjes', 'Nordlys Rederi')):
                sql("""select public.land_put(%d, 2025, 'finnsnes', 'open', '[{"sp":"torsk","kg":40,"kgq":0,"kr":4000}]', '%s', '%s')""" % (9 * 168 + 5, b_, c_), w_, 'authenticated')
            sql("""select public.prof_put('{"fleet":2,"value":1,"worth":1,"company":"Fitta Fiskeri AS","form":"AS","boats":[{"n":"Fitta","t":"sjark"},{"n":"Havbris","t":"skiff"}]}')""", K1, 'authenticated')
            ttl0 = sql("select ttl_s from public.top_cfg"); sql("update public.top_cfg set ttl_s = 0")
            near = lambda who: {r['id']: r['boat'] for r in json.loads(sql("select public.pos_near(1500, 900, 5)", who, 'authenticated'))}
            world = lambda who: {r['id']: r['boat'] for r in json.loads(sql("select public.pos_world(1500, 900, 5)", who, 'authenticated'))}
            def top(who, kind='kg'):
                rs = json.loads(sql("select public.top_list('%s', 9, 'all', 0, 100)" % kind, who, 'authenticated'))['rows']
                return sorted([r['boat'], r['me']] for r in rs if r['hid'] in (hid1, h2))
            C5['near'] = [near(K3).get(hid1), near(K3).get(h2), world(K3).get(hid1), world(K3).get(h2)]
            # the gear in the sea: whose it is (gear_near2, the gear card), as another and as the owner read it
            sql("select public.gear_put('[[\"c5g\", \"garn\", 1500.1, 900.1, 1500.3, 900.1]]'::jsonb)", K1, 'authenticated')
            C5['gear'] = [[g[6] for g in json.loads(sql("select public.gear_near2(1500, 900, 5)", w_, 'authenticated'))] for w_ in (K3, K1)]   # (never one's own gear)
            C5['top'] = [top(K3), top(K1)]
            def topco(who):
                rs = json.loads(sql("select public.top_list('kg', 9, 'all', 0, 100)", who, 'authenticated'))['rows']
                return sorted([r['boat'], r['company']] for r in rs if r['hid'] in (hid1, h2))
            C5['co'] = [topco(K3), topco(K1), chk('Fitta Fiskeri AS'), chk('Nordlys Rederi')]
            pf = lambda who, h: json.loads(sql("select public.profile_get('%s')" % h, who, 'authenticated'))
            p3, p1 = pf(K3, hid1), pf(K1, 'me')
            C5['prof'] = [p3['boat'], [b['n'] for b in p3['prof']['boats']], p1['boat'], [b['n'] for b in p1['prof']['boats']], p3['prof']['company'], p1['prof']['company']]
            # Kystposten: the christening K1 told the paper of, as the others and as K1 read it
            sql("select public.news_put('name', %f, 1500, 900, 'Fitta', '', '{\"type\":\"sjark\"}')" % (9 * 168 + 6), K1, 'authenticated')
            nb = lambda who: sorted(n['boat'] for n in json.loads(sql("select public.news_get(%f, 1500, 900)" % (9 * 168 + 7), who, 'authenticated'))['news'] if n['kind'] == 'name' and n['boat'] in ('Fitta', ''))
            C5['news'] = [nb(K3), nb(K1)]
            # the pub's wall: K1's brag, as the others and as K1 read it
            sql("select public.pub_brag_put(9, 'torsk', 40, 'Fitta')", K1, 'authenticated')
            wall = lambda who: [x['boat'] for x in json.loads(sql("select public.pub_brag_get(array['finnsnes'], 9)", who, 'authenticated')) if x['id'] == hid1]
            C5['pub'] = [wall(K3), wall(K1)]
            # (c) the admin adds K2's name as a word: gone at once on the chart and on the list; taken out, it is back
            sql("select public.admin_chat_word('grumsefjes')", AD2, 'authenticated')
            C5['word'] = [near(K3).get(h2), world(K3).get(h2), ['Grumsefjes', False] in top(K3), chk('Grumsefjes')]
            sql("select public.admin_chat_word('grumsefjes', false, false)", AD2, 'authenticated')
            C5['back'] = [near(K3).get(h2), ['Grumsefjes', False] in top(K3), chk('Grumsefjes')]
            sql("update public.top_cfg set ttl_s = %d" % int(ttl0))
            # (d) the verdicts: one row per name kept (the triggers on presence and landings), found by the primary key among 5 000
            C5['kept'] = sql("select string_agg(name || '=' || bad, ',' order by name) from public.boat_names where name in ('Fitta', 'Grumsefjes')")
            sql("insert into public.boat_names (name, bad) select 'cb5x_' || g, false from generate_series(1, 5000) g on conflict do nothing; analyze public.boat_names")
            C5['plan'] = ' '.join(run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-qAt', '-c', "explain select b.bad from public.boat_names b where b.name = 'Havbris'").stdout.split())
            # pos_world with 300 boats of their own names: the time with the verdicts kept, and with them judged on the spot (the cost the table saves)
            sql("insert into public.players (id) select 'cb5p_' || g from generate_series(1, 300) g on conflict do nothing")
            sql("insert into public.presence (player_id, boat, vtype, x, y, hd, v, st, at) select 'cb5p_' || g, 'Sjark ' || g, 'sjark', 1600 + g * 0.01, 900, 0, 0, 'port', now() from generate_series(1, 300) g on conflict (player_id) do update set boat = excluded.boat, at = now()")
            tm = lambda: float(run('psql', '-h', sock, '-U', user, '-d', 'postgres', '-qAt', '-c', "set role authenticated; set request.jwt.claims = '%s'; explain (analyze, format json) select public.pos_world(1600, 900, 5)" % json.dumps(K3)).stdout.split('"Execution Time":')[1].split('}')[0])
            C5['ms'] = round(min(tm() for _ in range(3)), 1)
            sql("delete from public.boat_names where name like 'Sjark %'")
            C5['msNoKept'] = round(min(tm() for _ in range(3)), 1)
            sql("delete from public.presence where player_id like 'cb5p!_%' escape '!'; delete from public.players where id like 'cb5p!_%' escape '!'; delete from public.boat_names where name like 'cb5x!_%' escape '!'")
        except Exception as e: C5['err'] = str(e)[:400]
        print(ok(C5.get('ok') == ['ok'] * 6 and C5.get('bad') == ['bad'] * 6 and C5.get('anon') is True and C5.get('pace') == ['ok', 'wait']),
              'CB5: et båtnavn med et engelsk eller norsk ord som ordfilteret avviser, eller en lenke, avvises ved dåpen (boat_name_check); Havbris og Sea Spray går gjennom; tempo',
              {k: C5.get(k) for k in ('ok', 'bad', 'anon', 'pace', 'err')})
        print(ok(C5.get('near') == ['', 'Grumsefjes', '', 'Grumsefjes'] and C5.get('top') == [[['', False], ['Grumsefjes', False]], [['Fitta', True], ['Grumsefjes', False]]]
                 and C5.get('prof') == ['', ['', 'Havbris'], 'Fitta', ['Fitta', 'Havbris'], '', 'Fitta Fiskeri AS'] and C5.get('news') == [[''], ['Fitta']] and C5.get('pub') == [[''], ['Fitta']]
                 and C5.get('co') == [[['', ''], ['Grumsefjes', 'Nordlys Rederi']], [['Fitta', 'Fitta Fiskeri AS'], ['Grumsefjes', 'Nordlys Rederi']], 'bad', 'ok']
                 and C5.get('gear') == [[''], []]),
              'CB5: et båtnavn eller rederinavn som alt står, er tomt for de andre (kartet, topplista, profilen, Kystposten, puben) og eierens eget for eieren; rederinavnet avvises som båtnavnet',
              {k: C5.get(k) for k in ('near', 'top', 'co', 'prof', 'news', 'pub', 'gear', 'err')})
        print(ok(C5.get('word') == ['', '', False, 'bad'] and C5.get('back') == ['Grumsefjes', True, 'ok'] and C5.get('kept') == 'Fitta=true,Grumsefjes=false'),
              'CB5: et ord admin legger til, tar bort et navn som står med en gang (kartet og topplista), og det kommer tilbake når ordet tas ut',
              {k: C5.get(k) for k in ('word', 'back', 'kept', 'err')})
        print(ok('boat_names_pkey' in (C5.get('plan') or '') and C5.get('ms') is not None and C5['ms'] < 60),
              'CB5: dommen over et båtnavn finnes med primærnøkkelen blant 5 000, og pos_world med 300 båter er rask med dommene lagret',
              {k: C5.get(k) for k in ('plan', 'ms', 'msNoKept', 'err')})
        # the load of 5 000 players (plan 5b; KYST_LAST=5000): landings and catches for that many players, then what world_get costs
        NL = int(os.environ.get('KYST_LAST') or 0)
        if NL:
            t0 = time.time()
            sql("insert into public.players (id) select 'last_' || g from generate_series(1, %d) g on conflict do nothing" % NL)
            sql("insert into public.landings (player_id, gh, y, port, sp, acc, kg, kgq) select 'last_' || (g %% %d + 1), 1000 + g * 0.01, 2025, 'p' || (g %% 300), case g %% 3 when 0 then 'torsk' when 1 then 'sei' else 'hyse' end, case when g %% 5 = 0 then 'lukket' else 'open' end, 300 + g %% 400, 300 + g %% 400 from generate_series(1, %d) g" % (NL, NL * 40))
            sql("insert into public.reg_held (player_id, id) select 'last_' || g, (array['u7','h7','h8','h9','h10','h14','h20'])[g %% 7 + 1] from generate_series(1, %d) g where g %% 5 = 0 on conflict do nothing" % NL)
            fill = time.time() - t0; sql("analyze")
            t0 = time.time(); k = 20; wg(A)
            for _ in range(k): wg(A)
            per = (time.time() - t0) / k
            t0 = time.time(); [sql("select public.reg_free_counts()") for _ in range(k)]; regs = (time.time() - t0) / k
            parts = {'select1': "select 1", 'open': "select coalesce(sum(s),0) from (select least(sum(l.kgq), 60000) s from landings l where l.y = 2025 and l.acc = 'open' and l.sp = 'torsk' and l.player_id <> 'x' group by l.player_id) a",
                     'boats': "select count(distinct l.player_id) from landings l where l.y = 2025 and l.player_id <> 'x'",
                     'agg_fresh': "update public.world_agg set at = now() - interval '2 minutes'; select public.world_agg_get(2025)", 'agg_cached': "select public.world_agg_get(2025)",
                     'grp': "select count(*) from (select l.acc, l.sp, sum(l.kg) from landings l where l.y = 2025 and l.acc in ('open','lukket') and l.sp in ('torsk','hyse','sei') and l.player_id <> 'x' group by l.acc, l.sp) a",
                     'reg': "select public.reg_free_counts()", 'mkt': "select count(*) from landings l where l.at > now() - interval '1 day'"}
            PT = {}
            for nm, q in parts.items():
                t0 = time.time(); [sql(q) for _ in range(5)]; PT[nm] = round((time.time() - t0) / 5 * 1000, 1)
            # the position every 15 s (20 000 calls a minute with 5 000 players) and what the near boats cost, with 5 000 boats in presence
            sql("insert into public.presence (player_id, x, y, at) select 'last_' || g, 600 + (g %% 100) * 5, 200 + (g / 100) * 10, now() from generate_series(1, %d) g on conflict do nothing" % NL)
            many = lambda q, who, n: (lambda t0: ([sql(q, who, 'authenticated') for _ in range(n)], (time.time() - t0) / n)[1])(time.time())
            PT['pos_put'] = round(many("select public.pos_put(850, 350, 0, 3, 'out', 'Havbris', 'trebat')", A, 5) * 1000, 1)
            PT['pos_near'] = round(many("select public.pos_near(850, 350, 20)", A, 5) * 1000, 1)
            print('LASTPARTS', json.dumps(PT))
            print('LAST', json.dumps({'players': NL, 'landings': NL * 40, 'fill_s': round(fill, 1), 'world_get_ms': round(per * 1000, 1), 'reg_ms': round(regs * 1000, 1),
                  'world_get_per_min_5000': round(NL / 10), 'db_s_per_min': round(NL / 10 * per, 1)}))
    finally:
        run(*as_pg([os.path.join(BIN, 'pg_ctl'), '-D', data, '-m', 'immediate', 'stop']))
        shutil.rmtree(tmp, ignore_errors=True)


main()
