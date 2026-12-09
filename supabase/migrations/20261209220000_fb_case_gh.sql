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
-- agent_case_gh_set(cid, state, pr, out) (op casegh_set): what GitHub says; out = the PR's change is on main. Done once per case.

alter table public.fb_case add column if not exists gh_pr int;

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
  update fb_case set gh_num = admin_case_gh.num, gh_state = case when admin_case_gh.num is null then null else 'open' end, gh_pr = null, gh_at = now(), updated_at = now()
   where id = admin_case_gh.cid and fixed_at is null;
  if not found then raise exception 'no case % that is not answered from GitHub already', admin_case_gh.cid; end if;
end $$;

create or replace function public.agent_case_gh() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'num', c.gh_num, 'state', c.gh_state, 'pr', c.gh_pr, 'kind', c.kind) order by c.id), '[]'::jsonb)
    from fb_case c where c.status = 'open' and c.gh_num is not null and c.fixed_at is null;
$$;

create or replace function public.agent_case_gh_set(cid bigint, state text, pr int default null, out_ boolean default false) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c fb_case; r record; lg text; n int := 0; players int := 0; given int := 0;
begin
  if agent_case_gh_set.state not in ('open', 'completed', 'not_planned') then raise exception 'bad state %', agent_case_gh_set.state; end if;
  select * into c from fb_case where id = agent_case_gh_set.cid for update;
  if not found or c.gh_num is null then raise exception 'no case % with an issue', agent_case_gh_set.cid; end if;
  if c.fixed_at is not null or c.status <> 'open' then return jsonb_build_object('done', false, 'why', 'answered or closed'); end if;
  update fb_case set gh_state = agent_case_gh_set.state, gh_pr = coalesce(agent_case_gh_set.pr, gh_pr), gh_at = now(), updated_at = now() where id = c.id;
  if agent_case_gh_set.state = 'not_planned' then
    update feedback set status = 'no', handled_at = now() where case_id = c.id and status in ('new', 'seen');
    get diagnostics n = row_count;
    update fb_case set status = 'closed' where id = c.id;
    return jsonb_build_object('done', true, 'n', n, 'players', 0, 'rewarded', 0);
  end if;
  if agent_case_gh_set.state <> 'completed' or not coalesce(agent_case_gh_set.out_, false) then return jsonb_build_object('done', false, 'why', 'not out yet'); end if;
  -- out with the players: everyone in the case answered in their language (as agent_fixed, 20261118200000_agent_fixed.sql), the
  -- takk-haill on each player's newest report when none of theirs in the case has had it
  for r in select x.id, x.player_id, row_number() over (partition by x.player_id order by x.ts desc) k,
                  bool_or(x.rewarded_at is not null) over (partition by x.player_id) had
             from feedback x where x.case_id = c.id and x.status <> 'no' order by x.ts desc loop
    lg := coalesce((select p.lang from players p where p.id = r.player_id), (select max(s.lang) from push_subs s where s.player_id = r.player_id), 'no');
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

revoke all on function public.admin_case_gh(bigint, int) from public, anon;
grant execute on function public.admin_case_gh(bigint, int) to authenticated;
revoke all on function public.agent_case_gh(), public.agent_case_gh_set(bigint, text, int, boolean) from public, anon, authenticated;
grant execute on function public.agent_case_gh(), public.agent_case_gh_set(bigint, text, int, boolean) to service_role;
