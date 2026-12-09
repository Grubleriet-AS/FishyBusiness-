-- The feedback's cases (AT1 of docs/planer/admin-tilbakemeldinger.md, 09.12.2026). Magnus: «figure out how to group feedback on topic
-- and make github issues out of them in a smooth way», and the choice V1 A: the case and its GitHub link in columns of their own, not
-- as words in ai_note read back with a regex. A case gathers feedback about the same thing; later steps put the agent's proposals and
-- the GitHub issue on it (AT3, AT6), and the reply to every player in it when the issue is fixed (AT7). Started empty: the klynge:<id>
-- words in the old notes are not carried over (Magnus 09.12.2026), so this file changes no row.
--
-- Only additions: one table, one column that may be null, an index and new functions. admin_feedback and admin_feedback_set, which
-- the released admin page calls, are not touched: the page reads the cases with admin_cases and puts them on the rows itself.
--
-- admin_cases(closed): the cases, open ones only unless closed, newest first, each with its feedback ids (fids), how many players,
--   the newest feedback's time and its feedback rows in short (rows: id, time, status, topic, rating, the text), so a case can be read
--   even when its feedback is older than the 500 the list fetches.
-- admin_feedback2(lim, topic_f, status_f, free): admin_feedback with each row's case, and with free only the feedback in no case, so
--   the feedback in open cases (new until the case closes) does not take the places of the loose ones under the 500. admin_feedback
--   stays as it is for the admin page already out; it goes in a session with Jonas when nothing calls it.
-- admin_case_new(title, kind, fids): a new case with those feedback rows in it (moved out of another case if they were in one); its id.
-- admin_case_add(cid, fids): the rows into an existing open case; how many moved.
-- admin_case_take(fids): the rows out of whatever case they are in; how many.
-- admin_case_set(cid, title, kind, note, status): changes what is given (null leaves it). Closing a case marks its feedback that is still
--   new as seen (no reply, no thanks-haill: admin_feedback_set gives that only for planned and fixed), so it leaves the new ones for good.
-- Every function is the admin's only (is_admin(): the admins table and the second factor, aal2).

create table if not exists public.fb_case (
  id bigint generated always as identity primary key,
  title text not null check (char_length(btrim(title)) between 1 and 200),
  kind text not null default 'teknisk' check (kind in ('teknisk', 'ønske', 'balanse', 'uklar')),
  note text not null default '' check (char_length(note) <= 4000),
  status text not null default 'open' check (status in ('open', 'closed')),
  -- the GitHub issue (AT6) and what became of it (AT7): open, completed or not_planned, and when the fix reached main
  gh_num int,
  gh_state text check (gh_state is null or gh_state in ('open', 'completed', 'not_planned')),
  gh_at timestamptz,
  fixed_at timestamptz,
  created_by text not null default 'admin' check (created_by in ('admin', 'agent')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.fb_case enable row level security;
revoke all on public.fb_case from anon, authenticated;

alter table public.feedback add column if not exists case_id bigint references public.fb_case(id) on delete set null;
create index if not exists feedback_case on public.feedback (case_id) where case_id is not null;

create or replace function public.admin_cases(closed boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'note', c.note, 'status', c.status,
            'gh_num', c.gh_num, 'gh_state', c.gh_state, 'gh_at', c.gh_at, 'fixed_at', c.fixed_at, 'by', c.created_by, 'at', c.created_at,
            'fids', coalesce(f.fids, '[]'::jsonb), 'players', coalesce(f.players, 0), 'last', f.last, 'rows', coalesce(f.rows, '[]'::jsonb)) order by coalesce(f.last, c.created_at) desc), '[]'::jsonb)
          from fb_case c
          left join lateral (select jsonb_agg(x.id order by x.ts desc) fids, count(distinct x.player_id) players, max(x.ts) last,
                                    jsonb_agg(jsonb_build_object('id', x.id, 'ts', x.ts, 'status', x.status, 'topic', x.topic, 'rating', x.rating, 'body', left(x.body, 600)) order by x.ts desc) rows
                             from feedback x where x.case_id = c.id) f on true
          where c.status = 'open' or coalesce(admin_cases.closed, false));
end $$;

create or replace function public.admin_case_new(title text, kind text default 'teknisk', fids bigint[] default '{}') returns bigint
language plpgsql security definer set search_path = public as $$
declare cid bigint;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  insert into fb_case (title, kind) values (btrim(admin_case_new.title), coalesce(admin_case_new.kind, 'teknisk')) returning id into cid;
  update feedback set case_id = cid where id = any(coalesce(admin_case_new.fids, '{}'));
  return cid;
end $$;

create or replace function public.admin_case_add(cid bigint, fids bigint[]) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  -- (locked, so a case closed at the same time does not get new feedback that its closing did not mark seen)
  perform 1 from fb_case where id = admin_case_add.cid and status = 'open' for update;
  if not found then raise exception 'no open case %', admin_case_add.cid; end if;
  update feedback set case_id = admin_case_add.cid where id = any(coalesce(admin_case_add.fids, '{}'));
  get diagnostics n = row_count;
  update fb_case set updated_at = now() where id = admin_case_add.cid;
  return n;
end $$;

create or replace function public.admin_case_take(fids bigint[]) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update feedback set case_id = null where id = any(coalesce(admin_case_take.fids, '{}')) and case_id is not null;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.admin_case_set(cid bigint, title text default null, kind text default null, note text default null, status text default null) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update fb_case set title = coalesce(btrim(admin_case_set.title), fb_case.title), kind = coalesce(admin_case_set.kind, fb_case.kind),
         note = coalesce(admin_case_set.note, fb_case.note), status = coalesce(admin_case_set.status, fb_case.status), updated_at = now()
   where id = admin_case_set.cid;
  if not found then raise exception 'no case %', admin_case_set.cid; end if;
  if admin_case_set.status = 'closed' then update feedback set status = 'seen', handled_at = now() where case_id = admin_case_set.cid and feedback.status = 'new'; end if;
end $$;

create or replace function public.admin_feedback2(lim int default 100, topic_f text default null, status_f text default null, free boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'ts', ts, 'player', player_id, 'topic', topic, 'rating', rating, 'body', body,
               'img', img is not null, 'kb', coalesce(char_length(img), 0) / 1365,
               'nimg', (img is not null)::int + (select count(*) from feedback_img i where i.fid = r.id),
               'vids', (select coalesce(jsonb_agg(jsonb_build_object('path', m.path, 'mime', m.mime, 'mb', round(m.bytes / 1048576.0, 1), 'secs', round(m.secs::numeric), 'done', m.done) order by m.id), '[]'::jsonb)
                        from feedback_media m where m.fid = r.id),
               'meta', meta, 'status', status, 'reply', reply, 'rewarded', rewarded_at is not null, 'case', case_id,
               'ai', case when ai_at is null then null else jsonb_build_object('note', ai_note, 'score', ai_score, 'status', ai_status, 'reply', ai_reply, 'at', ai_at) end) order by ts desc), '[]'::jsonb)
             from (select * from feedback f where (topic_f is null or f.topic = topic_f) and (status_f is null or f.status = status_f)
                   and (not coalesce(admin_feedback2.free, false) or f.case_id is null)
                   order by ts desc limit greatest(1, least(lim, 500))) r),
    'topics', (select coalesce(jsonb_object_agg(topic, n), '{}'::jsonb) from (select topic, count(*) n from feedback group by topic) t),
    'status', (select coalesce(jsonb_object_agg(status, n), '{}'::jsonb) from (select status, count(*) n from feedback group by status) s),
    'rating', (select round(avg(rating)::numeric, 2) from feedback where rating is not null and ts > now() - interval '30 days'),
    'mb', (select round((coalesce(sum(char_length(img)), 0) + (select coalesce(sum(char_length(i.img)), 0) from feedback_img i)) / 1048576.0, 1) from feedback),
    'vmb', (select round(coalesce(sum(bytes), 0) / 1048576.0, 1) from feedback_media where done),
    'orphans', jsonb_array_length(admin_media_orphans()));
end $$;

revoke all on sequence public.fb_case_id_seq from anon, authenticated;
revoke all on function public.admin_feedback2(int, text, text, boolean), public.admin_cases(boolean), public.admin_case_new(text, text, bigint[]), public.admin_case_add(bigint, bigint[]),
  public.admin_case_take(bigint[]), public.admin_case_set(bigint, text, text, text, text) from public, anon;
grant execute on function public.admin_feedback2(int, text, text, boolean), public.admin_cases(boolean), public.admin_case_new(text, text, bigint[]), public.admin_case_add(bigint, bigint[]),
  public.admin_case_take(bigint[]), public.admin_case_set(bigint, text, text, text, text) to authenticated;
