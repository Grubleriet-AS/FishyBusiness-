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
--
-- agent_cases(lim) (service_role, the Edge Function feedback-agent): the open cases (no player's text, only how many) and the loose
--   ones to group: new, in no case, not skipped, noted by the routine as ønske or balanse; the text through agent_scrub, never who.
-- agent_case_put(fids, cid, title, kind): those of the fids that are loose as above into the open case cid, or into a new case
--   (created_by agent) with the title and kind ønske or balanse; a report the admin has placed or skipped is never moved.
-- admin_case_ok(cid), admin_case_drop(cid) (its reports back in the list, skipped; the case gone), admin_case_merge(into, from).

alter table public.fb_case add column if not exists ok_at timestamptz;
alter table public.feedback add column if not exists case_skip boolean not null default false;

create or replace function public.admin_cases(closed boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'note', c.note, 'status', c.status,
            'gh_num', c.gh_num, 'gh_state', c.gh_state, 'gh_at', c.gh_at, 'fixed_at', c.fixed_at, 'by', c.created_by, 'at', c.created_at, 'ok_at', c.ok_at,
            'fids', coalesce(f.fids, '[]'::jsonb), 'players', coalesce(f.players, 0), 'last', f.last, 'rows', coalesce(f.rows, '[]'::jsonb)) order by coalesce(f.last, c.created_at) desc), '[]'::jsonb)
          from fb_case c
          left join lateral (select jsonb_agg(x.id order by x.ts desc) fids, count(distinct x.player_id) players, max(x.ts) last,
                                    jsonb_agg(jsonb_build_object('id', x.id, 'ts', x.ts, 'status', x.status, 'topic', x.topic, 'rating', x.rating, 'body', left(x.body, 600)) order by x.ts desc) rows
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
  update feedback set case_id = admin_case_merge.into_id where case_id = admin_case_merge.from_id;
  get diagnostics n = row_count;
  -- (the admin merged into it: the case is the admin's from now on, not a proposal)
  update fb_case set ok_at = coalesce(ok_at, now()), updated_at = now() where id = admin_case_merge.into_id;
  delete from fb_case where id = admin_case_merge.from_id;
  return n;
end $$;

create or replace function public.agent_cases(lim int default 60) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  return jsonb_build_object(
    'cases', (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'by', c.created_by, 'ok', c.created_by = 'admin' or c.ok_at is not null,
                'n', (select count(*) from feedback x where x.case_id = c.id)) order by c.id), '[]'::jsonb)
              from fb_case c where c.status = 'open'),
    'loose', (select coalesce(jsonb_agg(jsonb_build_object('id', f.id, 'ts', f.ts, 'topic', f.topic, 'rating', f.rating, 'body', agent_scrub(f.body), 'note', f.ai_note) order by f.ts desc), '[]'::jsonb)
              from (select * from feedback x where x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*(ønske|balanse)'
                    order by x.ts desc limit greatest(1, least(coalesce(agent_cases.lim, 60), 200))) f),
    'left', (select count(*) from feedback x where x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*(ønske|balanse)'));
end $$;

create or replace function public.agent_case_put(fids bigint[], cid bigint default null, title text default null, kind text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c bigint := agent_case_put.cid; n int;
begin
  if coalesce(array_length(agent_case_put.fids, 1), 0) > 200 then raise exception 'at most 200 at a time'; end if;
  if c is not null then
    perform 1 from fb_case where id = c and status = 'open' for update;
    if not found then raise exception 'no open case %', c; end if;
  elsif not exists (select 1 from feedback x where x.id = any(coalesce(agent_case_put.fids, '{}')) and x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*(ønske|balanse)') then
    return jsonb_build_object('cid', null, 'n', 0);
  else
    if coalesce(agent_case_put.kind, '') not in ('ønske', 'balanse') then raise exception 'kind must be ønske or balanse'; end if;
    if char_length(btrim(coalesce(agent_case_put.title, ''))) not between 1 and 120 then raise exception 'title of 1 to 120 characters'; end if;
    insert into fb_case (title, kind, created_by) values (btrim(agent_case_put.title), agent_case_put.kind, 'agent') returning id into c;
  end if;
  update feedback x set case_id = c where x.id = any(coalesce(agent_case_put.fids, '{}')) and x.status = 'new' and x.case_id is null and not x.case_skip and x.ai_note ~* '^\s*(ønske|balanse)';
  get diagnostics n = row_count;
  update fb_case set updated_at = now() where id = c;
  return jsonb_build_object('cid', c, 'n', n);
end $$;

revoke all on function public.admin_case_ok(bigint), public.admin_case_drop(bigint), public.admin_case_merge(bigint, bigint) from public, anon;
grant execute on function public.admin_case_ok(bigint), public.admin_case_drop(bigint), public.admin_case_merge(bigint, bigint) to authenticated;
revoke all on function public.agent_cases(int), public.agent_case_put(bigint[], bigint, text, text) from public, anon, authenticated;
grant execute on function public.agent_cases(int), public.agent_case_put(bigint[], bigint, text, text) to service_role;
