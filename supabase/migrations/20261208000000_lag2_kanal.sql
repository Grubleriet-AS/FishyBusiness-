-- Fiskarlag 2, FL2 (steg 199; docs/planer/fiskarlag-2.md): the lag's channel.
--
-- Jonas 07.12.2026 (V2): «Fritekst på opp til 420 tegn. Trenger ikke moderering.», and, asked what that means for the automatic
-- guard: «Behold det automatiske vernet». So: free text of up to 420 signs between the members of a lag; nobody reads or approves
-- it, but the pub's filter stands (chat_bad, 20261203100000_pub_chat.sql: the word list, links, e-mail, phone numbers, handles and
-- apps to talk elsewhere), a member can report a line (two accounts hide it) and block a writer (pub_block, the same list as in the
-- pub), and one who is silenced or banned there is so here.
--
-- The pub's chat_lines has a check of 140 signs that cannot be changed in an automatic track, so the channel has its own table. The
-- reports go to the pub's chat_reports, with the line's id negative (the two tables count their ids each for itself) and the room
-- 'lag:<id>', so the admin's list of reports has them. The lines can be read for seven days, by those who were members when they
-- were written, and are deleted after thirty (a daily job, as for the pub's).
--
-- kind 1 is the day's word from the formann or the board: a line like the others, and the newest one of the last day stands at the top.
--
-- Only additions: one table and new functions. pub_say, pub_chat_get, pub_chat_report and the pub's tables are as they were.

create table if not exists public.lag2_chat (
  id bigserial primary key,
  lag bigint not null references public.lag2(id) on delete cascade,
  player_id text not null references public.players(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 420),
  kind smallint not null default 0 check (kind in (0, 1)),
  hidden boolean not null default false,
  at timestamptz not null default now()
);
create index if not exists lag2_chat_lag on public.lag2_chat (lag, id desc);
create index if not exists lag2_chat_player on public.lag2_chat (player_id, at desc);
create index if not exists lag2_chat_at on public.lag2_chat (at);
alter table public.lag2_chat enable row level security;
revoke all on public.lag2_chat from anon, authenticated;

-- write a line in my lag's channel (p_kind 1: the day's word, from the formann or the board):
-- {ok:true, id} or {ok:false, why: 'no' | 'guest' | 'name' | 'banned' | 'muted' (with until) | 'lag' (in no lag) | 'rank' | 'wait' | 'filter' (with what) | 'bad'}
create or replace function public.lag2_chat_send(p_body text, p_kind int default 0) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t text; m timestamptz; bad text; nid bigint; l bigint; r int; k int := case when p_kind = 1 then 1 else 0 end;
begin
  if p is null then return jsonb_build_object('ok', false, 'why', 'no'); end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if banned(p) then return jsonb_build_object('ok', false, 'why', 'banned'); end if;
  if not exists (select 1 from names where player_id = p and removed_at is null) then return jsonb_build_object('ok', false, 'why', 'name'); end if;
  select until into m from chat_mutes where player_id = p and until > now();
  if m is not null then return jsonb_build_object('ok', false, 'why', 'muted', 'until', m); end if;
  select q.lag, q.rank into l, r from lag2_members q where q.player_id = p;
  if l is null then return jsonb_build_object('ok', false, 'why', 'lag'); end if;
  if k = 1 and r < 1 then return jsonb_build_object('ok', false, 'why', 'rank'); end if;
  t := btrim(regexp_replace(regexp_replace(normalize(coalesce(p_body, ''), NFC), '[[:cntrl:]\u00ad\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e007f]', '', 'g'), '\s+', ' ', 'g'));
  if btrim(chat_norm(t)) = '' or btrim(chat_norm(t)) !~ '[[:alnum:][:punct:]]' then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  -- (one call at a time per player, so calls sent together cannot all pass the pace before any is written)
  perform pg_advisory_xact_lock(hashtextextended('lag2_chat:' || p, 0));
  if char_length(t) < 1 or char_length(t) > 420 then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  if exists (select 1 from lag2_chat c where c.player_id = p and c.at > now() - interval '2 seconds')
     or (select count(*) from lag2_chat c where c.player_id = p and c.at > now() - interval '1 minute') >= 12
     or (select count(*) from lag2_chat c where c.player_id = p and c.at > now() - interval '1 hour') >= 120
     or exists (select 1 from lag2_chat c where c.player_id = p and c.at > now() - interval '1 minute' and lower(c.body) = lower(t)) then
    return jsonb_build_object('ok', false, 'why', 'wait');
  end if;
  bad := chat_bad(t);
  if bad is not null then return jsonb_build_object('ok', false, 'why', 'filter', 'what', bad); end if;
  insert into lag2_chat (lag, player_id, body, kind) values (l, p, t, k) returning id into nid;
  delete from lag2_chat c where c.at < now() - interval '30 days';
  return jsonb_build_object('ok', true, 'id', nid);
end $$;

-- a line is off for me when it is hidden (by reports or the admin), or its writer is blocked by me, silenced, banned or without a name
create or replace function public.lag2_chat_off(c public.lag2_chat, p text) returns boolean language sql stable security definer set search_path = public as $$
  select c.hidden or exists (select 1 from chat_blocks b where b.player_id = p and b.target_id = c.player_id)
      or exists (select 1 from chat_mutes mu where mu.player_id = c.player_id and mu.until > now()) or banned(c.player_id)
      or not exists (select 1 from names nm where nm.player_id = c.player_id and nm.removed_at is null)
$$;

-- my lag's channel: the lines after id p_after from the last seven days and from when I joined the lag (one who joins an open lag
-- does not read what was written before she came), oldest first, the eighty newest at the most, and the ids in the window that are
-- gone since, so a game that has them takes them away:
-- {lag:true, lines:[{id, from (the public id), user (player name), body, age (s), me, kind}], gone:[id],
--  notice:{id, from, user, body, age, me} (the newest day's word of the last 24 hours), rank}. In no lag: {lag:false}. Null when not
-- signed in. (What is off is worked out for each writer in the window, not for each line: a lag has thirty writers at the most)
create or replace function public.lag2_chat_get(p_after bigint default 0) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; since timestamptz;
begin
  if p is null then return null; end if;
  select q.lag, q.rank, greatest(q.at, now() - interval '7 days') into l, r, since from lag2_members q where q.player_id = p;
  if l is null then return jsonb_build_object('lag', false); end if;
  return (
    with win as (select c.id, c.player_id, c.body, c.kind, c.at, c.hidden from lag2_chat c where c.lag = l and c.at >= since order by c.id desc limit 400),
         wr as (select d.player_id, (select nm.name from names nm where nm.player_id = d.player_id and nm.removed_at is null) as name,
                       exists (select 1 from chat_blocks b where b.player_id = p and b.target_id = d.player_id)
                         or exists (select 1 from chat_mutes mu where mu.player_id = d.player_id and mu.until > now()) or banned(d.player_id) as bad
                  from (select distinct w.player_id from win w) d),
         x as (select w.*, wr.name, (w.hidden or wr.bad or wr.name is null) as off from win w join wr on wr.player_id = w.player_id)
    select jsonb_build_object('lag', true, 'rank', r,
      'lines', coalesce((select jsonb_agg(jsonb_build_object('id', y.id, 'from', left(md5('dsb' || y.player_id), 10), 'user', y.name, 'body', y.body,
                 'age', round(extract(epoch from (now() - y.at))::numeric), 'me', y.player_id = p, 'kind', y.kind) order by y.id)
          from (select * from x where not off and id > coalesce(p_after, 0) order by id desc limit 80) y), '[]'::jsonb),
      'gone', coalesce((select jsonb_agg(x.id order by x.id) from x where x.off and x.id <= coalesce(p_after, 0)), '[]'::jsonb),
      'notice', (select jsonb_build_object('id', x.id, 'from', left(md5('dsb' || x.player_id), 10), 'user', x.name, 'body', x.body, 'age', round(extract(epoch from (now() - x.at))::numeric), 'me', x.player_id = p)
                   from x where x.kind = 1 and not x.off and x.at > now() - interval '24 hours' order by x.id desc limit 1)));
end $$;

-- how many lines there are in my lag's channel after id p_after that I have not written (for the number on the app), 99 at the most
create or replace function public.lag2_chat_n(p_after bigint default 0) returns int
language sql stable security definer set search_path = public as $$
  select count(*)::int from (select 1 from lag2_chat c join lag2_members q on q.lag = c.lag and q.player_id = pid()
    where c.id > coalesce(p_after, 0) and c.player_id <> pid() and c.at >= greatest(q.at, now() - interval '7 days') and not lag2_chat_off(c, pid()) limit 99) x
$$;

-- report a line in my lag's channel (why: 0 bullying, 1 foul language, 2 sexual, 3 other): 'ok', 'again' (reported it before) or 'no'.
-- Two accounts hide it. As in the pub: only an account with a name that is not banned or silenced reports, only a line it can see
-- (of its own lag, from the last seven days and from when it joined, not hidden, not its own, not from one it has blocked), thirty an
-- hour at the most
create or replace function public.lag2_chat_report(p_line bigint, p_why int) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); c lag2_chat%rowtype;
begin
  if p is null or is_guest() or not exists (select 1 from players where id = p and not guest) then return 'no'; end if;
  if banned(p) or exists (select 1 from chat_mutes where player_id = p and until > now()) or not exists (select 1 from names where player_id = p and removed_at is null) then return 'no'; end if;
  if p_why is null or p_why < 0 or p_why > 3 then return 'no'; end if;
  select x.* into c from lag2_chat x join lag2_members q on q.lag = x.lag and q.player_id = p where x.id = p_line and x.at >= greatest(q.at, now() - interval '7 days') and not x.hidden;
  if c.id is null or c.player_id = p then return 'no'; end if;
  if exists (select 1 from chat_blocks where player_id = p and target_id = c.player_id) then return 'no'; end if;
  if (select count(*) from chat_reports where reporter_id = p and at > now() - interval '1 hour') >= 30 then return 'no'; end if;
  insert into chat_reports (line_id, reporter_id, writer_id, room, body, why) values (-c.id, p, c.player_id, 'lag:' || c.lag, c.body, p_why)
    on conflict (line_id, reporter_id) do nothing;
  if not found then return 'again'; end if;
  if (select count(distinct reporter_id) from chat_reports where line_id = -c.id) >= 2 then update lag2_chat set hidden = true where id = c.id; end if;
  return 'ok';
end $$;

-- the admin: the lines of the lags' channels that have been reported, newest first: [{id, lag, name (the lag's), user, body, reports,
-- hidden, at}], and hiding a line or showing it again
create or replace function public.admin_lag2_chat(lim int default 200) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'lag', x.lag, 'name', x.lname, 'user', x.uname, 'body', x.body, 'reports', x.n, 'hidden', x.hidden, 'at', x.at) order by x.last desc)
    from (select c.id, c.lag, g.name as lname, (select nm.name from names nm where nm.player_id = c.player_id and nm.removed_at is null) as uname, c.body, c.hidden, c.at,
                 count(distinct rp.reporter_id) as n, max(rp.at) as last
            from chat_reports rp join lag2_chat c on c.id = -rp.line_id join lag2 g on g.id = c.lag
           where rp.line_id < 0 group by c.id, g.name order by max(rp.at) desc limit least(greatest(coalesce(lim, 200), 1), 500)) x), '[]'::jsonb);
end $$;
create or replace function public.admin_lag2_chat_hide(p_line bigint, p_hide boolean) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update lag2_chat set hidden = coalesce(p_hide, true) where id = p_line;
  if not found then return false; end if;
  update chat_reports set seen_at = now() where line_id = -p_line and seen_at is null;
  return true;
end $$;
-- the admin: the numbers of the channels (counts only, never a line): the lines of the last day and the last seven, the lags with a
-- line the last day of all lags, and the reports of the last seven days
create or replace function public.admin_lag2_chat_tall() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object('lines1', (select count(*) from lag2_chat where at > now() - interval '1 day'), 'lines7', (select count(*) from lag2_chat where at > now() - interval '7 days'),
    'lags1', (select count(distinct lag) from lag2_chat where at > now() - interval '1 day'), 'lags', (select count(*) from lag2),
    'reports7', (select count(*) from chat_reports where line_id < 0 and at > now() - interval '7 days'));
end $$;

revoke all on function public.lag2_chat_off(public.lag2_chat, text) from public, anon, authenticated;
revoke all on function public.lag2_chat_send(text, int), public.lag2_chat_get(bigint), public.lag2_chat_n(bigint), public.lag2_chat_report(bigint, int),
  public.admin_lag2_chat(int), public.admin_lag2_chat_hide(bigint, boolean), public.admin_lag2_chat_tall() from public, anon, authenticated;
grant execute on function public.lag2_chat_send(text, int), public.lag2_chat_get(bigint), public.lag2_chat_n(bigint), public.lag2_chat_report(bigint, int),
  public.admin_lag2_chat(int), public.admin_lag2_chat_hide(bigint, boolean), public.admin_lag2_chat_tall() to authenticated;

-- ---------- kept for 30 days, also when nobody writes (as the pub's lines, 20261203100000_pub_chat.sql) ----------
do $$ begin
  create extension if not exists pg_cron;
  perform cron.unschedule('dsb-lag2-chat') where exists (select 1 from cron.job where jobname = 'dsb-lag2-chat');
  perform cron.schedule('dsb-lag2-chat', '47 3 * * *', $c$ delete from public.lag2_chat where at < now() - interval '30 days'; $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
