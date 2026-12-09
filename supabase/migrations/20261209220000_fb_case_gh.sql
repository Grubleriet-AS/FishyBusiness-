-- A case's GitHub issue, followed back to the players (AT4 and AT7 of docs/planer/admin-tilbakemeldinger.md, 09.12.2026). Magnus:
-- «Would be super nice to have that github connection loop back and reply "we have fixed this now" if that issue gets solved.»
-- The admin links a case to an issue (by hand until AT6 makes the issue from admin). Every hour tools/triage/klynge.py --belonn reads
-- each linked issue: closed as completed by a PR whose change has reached main (the players' version, not only the test address)
-- answers every report in the case «fixed» in the player's language with the takk-haill once per player, and closes the case; closed as
-- not planned marks the reports «no» without a message (Magnus 09.12.2026: once per player, «"not planned" sets "Ikke nå" without a
-- message»). An issue closed without a PR is only noted: the admin answers the case by hand (admin_case_reply).
--
-- Only additions: one column, new functions, and admin_cases replaced with the same arguments (20261209180000_fb_case_agent.sql, not
-- released yet).
--
-- fb_case.gh_pr: the PR that closed the issue. gh_state open / completed / not_planned; fixed_at: when the fix was seen on main.
-- admin_case_gh(cid, num): link the case to issue num (null unlinks); the state starts over.
-- agent_case_gh() (service_role, feedback-agent op casegh): the open cases with an issue, for klynge.py to look up.
-- agent_case_gh_set(cid, state, pr, out_, since) (op casegh_set): what GitHub says; pr is exactly the PR that closed it (null when none);
--   out_ = its change is with the players (on main, in the build that is out, past the emergency brake's window: klynge.py decides);
--   since = when the PR was merged: a report that came after it (it may say the fault is still there) is not answered, nor one that is
--   answered «fixed» already. Done once per case. The player's language is the report's own (meta.lang, as admin_case_reply), then
--   players.lang, then the push subscription's.
-- The switch (Magnus 09.12.2026: «Id like tooling to stop and start the gihub sync too»): admin_switches holds gh_sync, on until it is
--   turned off (admin_switch_set). Off, agent_case_gh gives no cases and agent_case_gh_set refuses, so nobody is answered from GitHub
--   whatever the routine does; on again, what happened on GitHub meanwhile is taken at the next hour.
-- One issue belongs to one open case (link the other case into it with «Flytt alt dit» instead): two would answer and reward twice.
-- An issue reopened after the players were answered is a new case: the answered one stays closed.

alter table public.fb_case add column if not exists gh_pr int;

create table if not exists public.admin_switches (
  name text primary key check (name in ('gh_sync')),
  on_ boolean not null,
  at timestamptz not null default now(),
  by_ text
);
alter table public.admin_switches enable row level security;
revoke all on public.admin_switches from anon, authenticated;

create or replace function public.switch_on(name text) returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select s.on_ from admin_switches s where s.name = switch_on.name), true);
$$;

create or replace function public.admin_switches_get() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object('gh_sync', coalesce((select jsonb_build_object('on', s.on_, 'at', s.at, 'by', s.by_) from admin_switches s where s.name = 'gh_sync'), jsonb_build_object('on', true, 'at', null, 'by', null)));
end $$;

create or replace function public.admin_switch_set(name text, on_ boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_switch_set.on_ is null then raise exception 'on or off'; end if;
  insert into admin_switches (name, on_, at, by_) values (admin_switch_set.name, admin_switch_set.on_, now(), auth.uid()::text)
    on conflict on constraint admin_switches_pkey do update set on_ = excluded.on_, at = excluded.at, by_ = excluded.by_;
end $$;

create or replace function public.admin_cases(closed boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'note', c.note, 'status', c.status,
            'gh_num', c.gh_num, 'gh_state', c.gh_state, 'gh_at', c.gh_at, 'gh_pr', c.gh_pr, 'fixed_at', c.fixed_at, 'by', c.created_by, 'at', c.created_at, 'ok_at', c.ok_at,
            'fids', coalesce(f.fids, '[]'::jsonb), 'players', coalesce(f.players, 0), 'last', f.last, 'rows', coalesce(f.rows, '[]'::jsonb)) order by coalesce(f.last, c.created_at) desc), '[]'::jsonb)
          from fb_case c
          left join lateral (select jsonb_agg(x.id order by x.ts desc) fids, count(distinct x.player_id) players, max(x.ts) last,
                                    jsonb_agg(jsonb_build_object('id', x.id, 'ts', x.ts, 'status', x.status, 'topic', x.topic, 'rating', x.rating, 'body', left(x.body, 600), 'reply', x.reply,
                                      'lang', x.meta->>'lang', 'nk', substring(lower(x.ai_note) from '^\s*([a-zæøå]+)')) order by x.ts desc) rows
                             from feedback x where x.case_id = c.id) f on true
          where c.status = 'open' or coalesce(admin_cases.closed, false));
end $$;

create or replace function public.admin_case_gh(cid bigint, num int) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_case_gh.num is not null and admin_case_gh.num < 1 then raise exception 'bad issue number'; end if;
  if admin_case_gh.num is not null and exists (select 1 from fb_case o where o.gh_num = admin_case_gh.num and o.id <> admin_case_gh.cid and o.status = 'open') then
    raise exception 'issue % is linked to another open case: merge them instead', admin_case_gh.num; end if;
  update fb_case set gh_num = admin_case_gh.num, gh_state = case when admin_case_gh.num is null then null else 'open' end, gh_pr = null, gh_at = now(), updated_at = now()
   where id = admin_case_gh.cid and fixed_at is null;
  if not found then raise exception 'no case % that is not answered from GitHub already', admin_case_gh.cid; end if;
end $$;

create or replace function public.agent_case_gh() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('on', switch_on('gh_sync'), 'cases', case when switch_on('gh_sync') then
    (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'num', c.gh_num, 'state', c.gh_state, 'pr', c.gh_pr, 'kind', c.kind) order by c.id), '[]'::jsonb)
       from fb_case c where c.status = 'open' and c.gh_num is not null and c.fixed_at is null) else '[]'::jsonb end);
$$;

create or replace function public.agent_case_gh_set(cid bigint, state text, pr int default null, out_ boolean default false, since timestamptz default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c fb_case; r record; lg text; n int := 0; players int := 0; given int := 0;
begin
  if agent_case_gh_set.state not in ('open', 'completed', 'not_planned') then raise exception 'bad state %', agent_case_gh_set.state; end if;
  if not switch_on('gh_sync') then raise exception 'the GitHub sync is off (admin_switches)'; end if;
  select * into c from fb_case where id = agent_case_gh_set.cid for update;
  if not found or c.gh_num is null then raise exception 'no case % with an issue', agent_case_gh_set.cid; end if;
  if c.fixed_at is not null or c.status <> 'open' then return jsonb_build_object('done', false, 'why', 'answered or closed'); end if;
  update fb_case set gh_state = agent_case_gh_set.state, gh_pr = agent_case_gh_set.pr, gh_at = now(), updated_at = now() where id = c.id;
  if agent_case_gh_set.state = 'not_planned' then
    update feedback set status = 'no', handled_at = now() where case_id = c.id and status in ('new', 'seen');
    get diagnostics n = row_count;
    update fb_case set status = 'closed' where id = c.id;
    return jsonb_build_object('done', true, 'n', n, 'players', 0, 'rewarded', 0);
  end if;
  if agent_case_gh_set.state <> 'completed' or not coalesce(agent_case_gh_set.out_, false) then return jsonb_build_object('done', false, 'why', 'not out yet'); end if;
  -- out with the players: everyone in the case answered in their language (as agent_fixed, 20261118200000_agent_fixed.sql), the
  -- takk-haill on each player's newest report when none of theirs in the case has had it
  for r in select y.* from (select x.id, x.player_id, x.status, x.ts, x.meta->>'lang' mlang,
                  row_number() over (partition by x.player_id order by (x.status not in ('no', 'fixed') and (agent_case_gh_set.since is null or x.ts <= agent_case_gh_set.since)) desc, x.ts desc) k,
                  bool_or(x.rewarded_at is not null) over (partition by x.player_id) had
             from feedback x where x.case_id = c.id) y
            where y.status not in ('no', 'fixed') and (agent_case_gh_set.since is null or y.ts <= agent_case_gh_set.since) order by y.ts desc loop
    lg := coalesce(r.mlang, (select p.lang from players p where p.id = r.player_id), (select max(s.lang) from push_subs s where s.player_id = r.player_id), 'no');
    update feedback set status = 'fixed', handled_at = now(), ai_status = 'fixed',
           reply = case when lg like 'en%'
             then case c.kind when 'ønske' then 'Thank you! What you asked for is in the game now.' when 'balanse' then 'Thank you! We have adjusted what you told us about.' else 'Thank you! The fault you reported is fixed in the game now.' end
                  || case when r.k = 1 and not r.had then ' 12 hours of full luck are waiting for you in the Luck app.' else '' end
             else case c.kind when 'ønske' then 'Takk! Det du ønsket deg, er i spillet nå.' when 'balanse' then 'Takk! Vi har justert det du meldte om.' else 'Takk! Feilen du meldte, er rettet i spillet nå.' end
                  || case when r.k = 1 and not r.had then ' 12 timer med fullt haill venter på deg i Haill-appen.' else '' end end,
           ai_note = left(coalesce(ai_note || ' · ', '') || 'Sluppet med sak #' || c.id || ', issue #' || c.gh_num || coalesce(', PR #' || agent_case_gh_set.pr, ''), 4000)
     where id = r.id;
    n := n + 1;
    if r.k = 1 then
      players := players + 1;
      if not r.had then
        insert into grants (player_id, product_id, data) values (r.player_id, 'fb_haill', '{"give":"haill","type":"takk","reward":true}'::jsonb || jsonb_build_object('fid', r.id));
        update feedback set rewarded_at = now() where id = r.id;
        given := given + 1;
        if exists (select 1 from push_subs s where s.player_id = r.player_id) then
          insert into push_queue (player_id, send_at, tag, title, body, kind, expires_at) values (r.player_id, now(), 'dsb-takk-' || r.id,
            case when lg like 'en%' then 'Fixed in the game' else 'Rettet i spillet' end,
            case when lg like 'en%' then 'Thank you for telling us. 12 hours of full luck are waiting in the Luck app.'
                 else 'Takk for at du sa fra. 12 timer med fullt haill venter i Haill-appen.' end, 'srv', now() + interval '24 hours');
        end if;
      end if;
    end if;
  end loop;
  update fb_case set fixed_at = now(), status = 'closed' where id = c.id;
  return jsonb_build_object('done', true, 'n', n, 'players', players, 'rewarded', given);
end $$;

revoke all on function public.admin_case_gh(bigint, int), public.admin_switches_get(), public.admin_switch_set(text, boolean) from public, anon;
grant execute on function public.admin_case_gh(bigint, int), public.admin_switches_get(), public.admin_switch_set(text, boolean) to authenticated;
revoke all on function public.switch_on(text) from public, anon, authenticated;
revoke all on function public.agent_case_gh(), public.agent_case_gh_set(bigint, text, int, boolean, timestamptz) from public, anon, authenticated;
grant execute on function public.agent_case_gh(), public.agent_case_gh_set(bigint, text, int, boolean, timestamptz) to service_role;
