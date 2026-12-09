-- The agent proposes cases for the wishes (AT3 of docs/planer/admin-tilbakemeldinger.md, 09.12.2026). Magnus: «i want to be able to
-- group wishes (prefferably via LLM first), then make an issue based on the group». The routine's light model (tools/feilretting/RUTINE.md
-- step 3) reads the open cases and the loose wishes and balance reports, and puts them into a case it names or into one that is open;
-- the admin accepts the proposal, dissolves it, merges it with another, or moves a report. Nothing goes to GitHub from here.
--
-- Only additions: two columns with a default, new functions, and admin_cases and admin_case_take replaced with the same arguments
-- (20261209120000_fb_case.sql; no released page calls them yet).
--
-- fb_case.ok_at: when the admin accepted an agent's proposal (null while it is one; the admin's own cases are not proposals).
-- feedback.case_skip: the admin took this report out of a case or dissolved its case; the agent does not put it in one again.
-- feedback.case_seen_at: when agent_cases last showed this loose report, so each run sees the least recently shown first and a report
--   that is like nothing else does not stand in the way of the ones behind it (the pile of well over 500 is gone through 60 at a time).
--
-- agent_cases(lim) (service_role, the Edge Function feedback-agent): the open cases (no player's text, only how many) and the loose
--   ones to group: new, in no case, not skipped, noted by the routine as ønske or balanse; the text through agent_scrub, never who.
-- agent_case_put(fids, cid, title, kind): those of the fids that are loose as above into the open case cid, or into a new case
--   (created_by agent) with the title and kind ønske or balanse; a report the admin has placed or skipped is never moved.
-- admin_case_ok(cid), admin_case_drop(cid) (its reports back in the list, skipped; the case gone), admin_case_merge(into, from) (the
--   note of the case that goes is kept under the other's; a case with a GitHub issue is not the one that goes; merging into a proposal
--   accepts it).

alter table public.fb_case add column if not exists ok_at timestamptz;
alter table public.feedback add column if not exists case_skip boolean not null default false;
alter table public.feedback add column if not exists case_seen_at timestamptz;

create or replace function public.admin_cases(closed boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'note', c.note, 'status', c.status,
            'gh_num', c.gh_num, 'gh_state', c.gh_state, 'gh_at', c.gh_at, 'fixed_at', c.fixed_at, 'by', c.created_by, 'at', c.created_at, 'ok_at', c.ok_at,
            'fids', coalesce(f.fids, '[]'::jsonb), 'players', coalesce(f.players, 0), 'last', f.last, 'rows', coalesce(f.rows, '[]'::jsonb)) order by coalesce(f.last, c.created_at) desc), '[]'::jsonb)
          from fb_case c
          left join lateral (select jsonb_agg(x.id order by x.ts desc) fids, count(distinct x.player_id) players, max(x.ts) last,
                                    jsonb_agg(jsonb_build_object('id', x.id, 'ts', x.ts, 'status', x.status, 'topic', x.topic, 'rating', x.rating, 'body', left(x.body, 600), 'reply', x.reply,
                                      'lang', x.meta->>'lang', 'nk', substring(lower(x.ai_note) from '^\s*([a-zæøå]+)')) order by x.ts desc) rows
                             from feedback x where x.case_id = c.id) f on true
          where c.status = 'open' or coalesce(admin_cases.closed, false));
end $$;

create or replace function public.admin_case_take(fids bigint[]) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update feedback set case_id = null, case_skip = true where id = any(coalesce(admin_case_take.fids, '{}')) and case_id is not null;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.admin_case_ok(cid bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update fb_case set ok_at = coalesce(ok_at, now()), updated_at = now() where id = admin_case_ok.cid;
  if not found then raise exception 'no case %', admin_case_ok.cid; end if;
end $$;

create or replace function public.admin_case_drop(cid bigint) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  perform 1 from fb_case where id = admin_case_drop.cid for update;
  if not found then raise exception 'no case %', admin_case_drop.cid; end if;
  update feedback set case_id = null, case_skip = true where case_id = admin_case_drop.cid;
  get diagnostics n = row_count;
  delete from fb_case where id = admin_case_drop.cid;
  return n;
end $$;

create or replace function public.admin_case_merge(into_id bigint, from_id bigint) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_case_merge.into_id = admin_case_merge.from_id then raise exception 'same case'; end if;
  perform 1 from fb_case where id in (admin_case_merge.into_id, admin_case_merge.from_id) order by id for update;
  if not exists (select 1 from fb_case where id = admin_case_merge.into_id and status = 'open') then raise exception 'no open case %', admin_case_merge.into_id; end if;
  if not exists (select 1 from fb_case where id = admin_case_merge.from_id) then raise exception 'no case %', admin_case_merge.from_id; end if;
  if exists (select 1 from fb_case where id = admin_case_merge.from_id and gh_num is not null) then raise exception 'case % has a GitHub issue: merge into it instead', admin_case_merge.from_id; end if;
  update fb_case t set note = left(concat_ws(E'\n', nullif(t.note, ''), nullif(f.note, '')), 4000) from fb_case f where t.id = admin_case_merge.into_id and f.id = admin_case_merge.from_id;
  update feedback set case_id = admin_case_merge.into_id where case_id = admin_case_merge.from_id;
  get diagnostics n = row_count;
  -- (the admin merged into it: the case is the admin's from now on, not a proposal)
  update fb_case set ok_at = coalesce(ok_at, now()), updated_at = now() where id = admin_case_merge.into_id;
  delete from fb_case where id = admin_case_merge.from_id;
  return n;
end $$;

-- admin_case_reply(cid, st, nb, en): the same answer to every report in the case (not those marked «no»), in English to a player whose
--   game is in English (meta.lang en…) when en is given, and the status st. Magnus 09.12.2026: «how can i reply to users in one case?».
--   «Kommer» and «Fikset» give the takk-haill and the push once per player, on that player's newest report (admin_feedback_set), not
--   once per report: a player with three reports in the case gets one.
create or replace function public.admin_case_reply(cid bigint, st text, nb text, en text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r record; n int := 0; players int := 0; ans text;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_case_reply.st not in ('seen', 'planned', 'fixed', 'no') then raise exception 'bad status %', admin_case_reply.st; end if;
  if char_length(btrim(coalesce(admin_case_reply.nb, ''))) not between 1 and 2000 or char_length(coalesce(admin_case_reply.en, '')) > 2000 then raise exception 'the answer is 1 to 2000 characters'; end if;
  if not exists (select 1 from fb_case where id = admin_case_reply.cid) then raise exception 'no case %', admin_case_reply.cid; end if;
  for r in select x.id, x.player_id, x.meta->>'lang' lang, row_number() over (partition by x.player_id order by x.ts desc) k
             from feedback x where x.case_id = admin_case_reply.cid and x.status <> 'no' order by x.ts desc loop
    ans := case when r.lang like 'en%' and nullif(btrim(admin_case_reply.en), '') is not null then admin_case_reply.en else admin_case_reply.nb end;
    if r.k = 1 then perform admin_feedback_set(r.id, admin_case_reply.st, ans); players := players + 1;
    else update feedback set status = admin_case_reply.st, reply = nullif(btrim(ans), ''), handled_at = now() where id = r.id; end if;
    n := n + 1;
  end loop;
  update fb_case set updated_at = now() where id = admin_case_reply.cid;
  return jsonb_build_object('n', n, 'players', players);
end $$;

create or replace function public.agent_cases(lim int default 60) returns jsonb
language plpgsql security definer set search_path = public as $$
declare ids bigint[];
begin
  select coalesce(array_agg(id), '{}') into ids from (select x.id from feedback x where x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*([øo]nske|balanse)'
    order by x.case_seen_at nulls first, x.ts desc limit greatest(1, least(coalesce(agent_cases.lim, 60), 200))) s;
  update feedback set case_seen_at = now() where id = any(ids);
  return jsonb_build_object(
    'cases', (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'by', c.created_by, 'ok', c.created_by = 'admin' or c.ok_at is not null,
                'n', (select count(*) from feedback x where x.case_id = c.id)) order by c.id), '[]'::jsonb)
              from fb_case c where c.status = 'open'),
    'loose', (select coalesce(jsonb_agg(jsonb_build_object('id', f.id, 'ts', f.ts, 'topic', f.topic, 'rating', f.rating, 'body', agent_scrub(f.body), 'note', f.ai_note) order by f.ts desc), '[]'::jsonb)
              from feedback f where f.id = any(ids)),
    'left', (select count(*) from feedback x where x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*([øo]nske|balanse)'));
end $$;

create or replace function public.agent_case_put(fids bigint[], cid bigint default null, title text default null, kind text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c bigint := agent_case_put.cid; n int;
begin
  if coalesce(array_length(agent_case_put.fids, 1), 0) > 200 then raise exception 'at most 200 at a time'; end if;
  if c is not null then
    -- (only a wish or balance case: a technical case is klynge.py's and the admin's)
    perform 1 from fb_case where id = c and status = 'open' and fb_case.kind in ('ønske', 'balanse') for update;
    if not found then raise exception 'no open wish or balance case %', c; end if;
  elsif not exists (select 1 from feedback x where x.id = any(coalesce(agent_case_put.fids, '{}')) and x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*([øo]nske|balanse)') then
    return jsonb_build_object('cid', null, 'n', 0);
  else
    if coalesce(agent_case_put.kind, '') not in ('ønske', 'balanse') then raise exception 'kind must be ønske or balanse'; end if;
    if char_length(btrim(coalesce(agent_case_put.title, ''))) not between 1 and 120 then raise exception 'title of 1 to 120 characters'; end if;
    insert into fb_case (title, kind, created_by) values (btrim(agent_case_put.title), agent_case_put.kind, 'agent') returning id into c;
  end if;
  update feedback x set case_id = c where x.id = any(coalesce(agent_case_put.fids, '{}')) and x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*([øo]nske|balanse)';
  get diagnostics n = row_count;
  -- (the admin placed them in the meantime: no empty proposal)
  if n = 0 and agent_case_put.cid is null then delete from fb_case where id = c; return jsonb_build_object('cid', null, 'n', 0); end if;
  update fb_case set updated_at = now() where id = c;
  return jsonb_build_object('cid', c, 'n', n);
end $$;

revoke all on function public.admin_case_ok(bigint), public.admin_case_drop(bigint), public.admin_case_merge(bigint, bigint), public.admin_case_reply(bigint, text, text, text) from public, anon;
grant execute on function public.admin_case_ok(bigint), public.admin_case_drop(bigint), public.admin_case_merge(bigint, bigint), public.admin_case_reply(bigint, text, text, text) to authenticated;
revoke all on function public.agent_cases(int), public.agent_case_put(bigint[], bigint, text, text) from public, anon, authenticated;
grant execute on function public.agent_cases(int), public.agent_case_put(bigint[], bigint, text, text) to service_role;
