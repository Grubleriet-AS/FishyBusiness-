-- CB5 (steg 250, docs/planer/the-cold-blue.md): the boats' names through the word filter. Jonas 14.12.2026, A («Ja, i et eget steg»):
-- the server refuses a boat name with a word chat_bad refuses when the boat is named, and a name that already stands is shown as
-- «Ukjent båt» to the others. The company's name, the other free text the players see, the same way (Jonas 15.12.2026: «Ja, i samme
-- PR»; «Ukjent rederi»).
--
-- 1. boat_name_check(name): 'ok' or 'bad', asked by the game before it names the boat (ui/08-actions.js boatChristen and the cards that
--    name her, ui/10f-cloud.js) or the company (ui/phone/14-act.js). The same test as the player's name (name_claim): chat_bad, so the words, and also a link, an e-mail
--    address, a phone number or the name of an app for talking elsewhere (Kystfisk.no): a name every player sees is not a way to be found
--    elsewhere either. The game keeps its own name (S.boatName, the save) whatever the server says; the server only says no first.
-- 2. The name is washed where it is read, not where it is kept: every function that hands another player's boat or company name to a
--    player gives '' for one the filter refuses (boat_show), and the game shows «Ukjent båt» / «Unknown boat» for a boat. The owner gets their own name as
--    before (boat_show(name, owner)). A name that passes today goes too as soon as the list gets another word. The pushes that name
--    another's boat (the week's best, a boat for sale) say «en båt» / «Ukjent båt» for it. The admin's own views (the dashboard, the
--    cheat list, the feedback) show the name as it is.
-- 3. The cost: chat_bad takes about a quarter of a millisecond for a name, and pos_world gives up to 300 boats every few seconds. So the
--    verdict is kept per name in boat_names (one row per name the server has seen), written when the name comes in (a trigger on
--    presence, landings, news and profiles), and read with the primary key. A name without a verdict (one that came another way) is
--    judged on the spot. When the admin changes the word list (chat_words, /admin «Pubpraten»), every verdict is judged again at once.
--    The leaderboard washes the rows it keeps in top_cache when the list is counted, once a minute, not at every call.
--
-- New: two tables, five functions (boat_bad, boat_show, boat_name_check, and the triggers' two), seven triggers, the verdicts of the names
-- already kept; and the bodies of 24 functions with the arguments they had, each as it stood (pg_get_functiondef after every earlier
-- file, 20261214200000_cb4_felles.sql included) with only the names washed. Safe to run again.

-- 3. the verdicts
create table if not exists public.boat_names (name text primary key, bad boolean not null, at timestamptz not null default now());
alter table public.boat_names enable row level security;
revoke all on table public.boat_names from public, anon, authenticated;

-- does the filter refuse this boat name (false for an empty one)
create or replace function public.boat_bad(name text) returns boolean language sql stable security definer set search_path = public as $$
  select coalesce(btrim(boat_bad.name), '') <> ''
     and coalesce((select b.bad from boat_names b where b.name = boat_bad.name), chat_bad(boat_bad.name) is not null)
$$;
revoke all on function public.boat_bad(text) from public, anon, authenticated;

-- 2. the boat's name as another player sees it: '' for one the filter refuses, the owner's own (who = the caller) as it is
create or replace function public.boat_show(name text, who text default null) returns text language sql stable security definer set search_path = public as $$
  select case when boat_show.who is not null and boat_show.who = pid() then boat_show.name when boat_bad(boat_show.name) then '' else boat_show.name end
$$;
revoke all on function public.boat_show(text, text) from public, anon, authenticated;

-- the verdict of a name kept, once (the column the trigger's argument names: boat or company)
create or replace function public.boat_names_note() returns trigger language plpgsql security definer set search_path = public as $$
declare v text := to_jsonb(new) ->> tg_argv[0];
begin
  if coalesce(btrim(v), '') <> '' and not exists (select 1 from boat_names b where b.name = v) then
    insert into boat_names (name, bad) values (v, chat_bad(v) is not null) on conflict (name) do nothing;
  end if;
  return new;
end $$;
revoke all on function public.boat_names_note() from public, anon, authenticated;
drop trigger if exists boat_names_note on public.presence;
create trigger boat_names_note after insert or update of boat on public.presence for each row execute function public.boat_names_note('boat');
drop trigger if exists boat_names_note on public.landings;
create trigger boat_names_note after insert or update of boat on public.landings for each row execute function public.boat_names_note('boat');
drop trigger if exists boat_names_note_co on public.landings;
create trigger boat_names_note_co after insert or update of company on public.landings for each row execute function public.boat_names_note('company');
drop trigger if exists boat_names_note on public.news;
create trigger boat_names_note after insert or update of boat on public.news for each row execute function public.boat_names_note('boat');
drop trigger if exists boat_names_note_co on public.news;
create trigger boat_names_note_co after insert or update of company on public.news for each row execute function public.boat_names_note('company');
drop trigger if exists boat_names_note_co on public.profiles;
create trigger boat_names_note_co after insert or update of company on public.profiles for each row execute function public.boat_names_note('company');

-- the word list changed: every verdict judged again
create or replace function public.boat_names_again() returns trigger language plpgsql security definer set search_path = public as $$
begin
  update boat_names b set bad = x.v, at = now() from (select n.name, chat_bad(n.name) is not null v from boat_names n) x where x.name = b.name and b.bad is distinct from x.v;
  return null;
end $$;
revoke all on function public.boat_names_again() from public, anon, authenticated;
drop trigger if exists boat_names_again on public.chat_words;
create trigger boat_names_again after insert or update or delete on public.chat_words for each statement execute function public.boat_names_again();

-- the names already kept (the boats on the sea now, every landing's boat and company, the news', the profiles' companies)
insert into public.boat_names (name, bad)
select q.n, public.chat_bad(q.n) is not null
  from (select pr.boat n from public.presence pr union select l.boat from public.landings l union select l.company from public.landings l
        union select n.boat from public.news n union select n.company from public.news n union select pf.company from public.profiles pf) q
 where btrim(coalesce(q.n, '')) <> ''
on conflict (name) do nothing;

-- 1. the game asks before it names the boat or the company: 'ok', or 'bad' for a name the filter refuses, or 'wait' after 30 asks in 10 minutes (the
-- filter is shut to the players so no one tries lines against the list without a pace, 20261203100000_pub_chat.sql; the game lets the
-- name through on 'wait', and the others see it washed anyway). The name is cleaned as pos_put and prof_put clean it (40 characters: a
-- company's name is longer than a boat's).
create table if not exists public.boat_name_asks (player_id text primary key, n int not null default 0, since timestamptz not null default now());
alter table public.boat_name_asks enable row level security;
revoke all on table public.boat_name_asks from public, anon, authenticated;
create or replace function public.boat_name_check(name text) returns text language plpgsql security definer set search_path = public as $$
declare p text := pid(); n text := left(btrim(regexp_replace(coalesce(boat_name_check.name, ''), '[<>&"''`\\]', '', 'g')), 40); k int;
begin
  if p is null then raise exception 'not signed in'; end if;
  insert into boat_name_asks as a (player_id, n, since) values (p, 1, now())
    on conflict (player_id) do update set n = case when a.since < now() - interval '10 minutes' then 1 else a.n + 1 end,
                                         since = case when a.since < now() - interval '10 minutes' then now() else a.since end
    returning a.n into k;
  if k > 30 then return 'wait'; end if;
  if n = '' then return 'bad'; end if;
  -- (not kept in boat_names: a name only asked about is not a name anyone sees, and the table is not filled by asking)
  return case when boat_bad(n) then 'bad' else 'ok' end;
end $$;
revoke all on function public.boat_name_check(text) from public, anon, authenticated;
grant execute on function public.boat_name_check(text) to authenticated;

-- pos_near: the boats round you (AIS, the chart, the pub, 3D): the caller is not among them; the verdicts joined in, as boat_show reads them, so the many boats cost a join and not two calls each (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.pos_near(x real, y real, r real)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'boat', case when q.bbad or (q.bbad is null and boat_bad(q.boat)) then '' else q.boat end, 'vtype', q.vtype, 'x', q.x, 'y', q.y,
           'hd', q.hd, 'v', q.v, 'st', q.st, 'liv', q.liv, 'lk', q.lk, 'ck', q.ck, 'rt', q.rt, 'user', coalesce(q.uname, ''), 'fs', round(q.pfs::numeric),
           'age', round(extract(epoch from (now() - q.at))::numeric, 1)) order by q.d), '[]'::jsonb)
    from (select pr.*, bn.bad as bbad, pl.fs as pfs, nm.name as uname, (pr.x - pos_near.x) ^ 2 + (pr.y - pos_near.y) ^ 2 as d
          from presence pr join players pl on pl.id = pr.player_id left join names nm on nm.player_id = pr.player_id and nm.removed_at is null left join boat_names bn on bn.name = pr.boat
          where pr.player_id is distinct from pid() and not pl.guest and pr.at > now() - interval '2 minutes'
            and abs(pr.x - pos_near.x) <= least(greatest(pos_near.r, 1), 80) and abs(pr.y - pos_near.y) <= least(greatest(pos_near.r, 1), 80)
          order by d limit 40) q
$function$;

-- pos_world: the boats along the coast, as pos_near (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.pos_world(x real, y real, r real DEFAULT 25)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'boat', case when q.bbad or (q.bbad is null and boat_bad(q.boat)) then '' else q.boat end, 'vtype', q.vtype, 'x', q.x, 'y', q.y,
           'hd', q.hd, 'v', q.v, 'st', q.st, 'liv', case when q.d <= least(greatest(pos_world.r, 1), 80) ^ 2 then q.liv else '' end,
           'lk', case when q.d <= least(greatest(pos_world.r, 1), 80) ^ 2 then q.lk else '' end,
           'ck', case when q.d <= least(greatest(pos_world.r, 1), 80) ^ 2 then q.ck else '' end,
           'rt', case when q.d <= least(greatest(pos_world.r, 1), 80) ^ 2 then q.rt else '' end,
           'user', coalesce(q.uname, ''), 'fs', round(q.pfs::numeric),
           'age', round(extract(epoch from (now() - q.at))::numeric, 1)) order by q.d), '[]'::jsonb)
    from (select pr.*, bn.bad as bbad, pl.fs as pfs, nm.name as uname, (pr.x - pos_world.x) ^ 2 + (pr.y - pos_world.y) ^ 2 as d
          from presence pr join players pl on pl.id = pr.player_id left join names nm on nm.player_id = pr.player_id and nm.removed_at is null left join boat_names bn on bn.name = pr.boat
          where pr.player_id is distinct from pid() and not pl.guest and pr.at > now() - interval '2 minutes'
          order by d limit 300) q
$function$;

-- top_list: the leaderboard: the rows kept in top_cache are washed once when the list is counted (once a minute), not at every call; the caller's own row comes from top_base as before; the sea time list reads each shown row's boat (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.top_list(kind text, w integer DEFAULT 0, grp text DEFAULT 'all'::text, off integer DEFAULT 0, n integer DEFAULT 20, h0 double precision DEFAULT NULL::double precision, h1 double precision DEFAULT NULL::double precision)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); k text := case when top_list.kind in ('kr', 'tot', 'tkg', 'fs') then top_list.kind else 'kg' end;
  mo boolean := top_list.h0 is not null and top_list.h1 is not null;
  g text := case when top_list.grp in ('open', 'lukket') then top_list.grp else 'all' end;
  bk text; ck text; ts timestamptz; ttl int; got boolean;
begin
  if p is null then raise exception 'not signed in'; end if;
  off := least(greatest(coalesce(top_list.off, 0), 0), 100000); n := least(greatest(coalesce(top_list.n, 20), 1), 100);
  if mo and k in ('kg', 'kr') and (h0 <> h0 or h1 <> h1 or abs(h0) > 1e7 or h1 <= h0 or h1 - h0 > 32 * 24) then raise exception 'bad month'; end if;
  if k in ('kg', 'kr') and not mo and (w is null or w < 0 or w > 100000) then raise exception 'bad week'; end if;
  -- the list the rows are kept under: kg and kr of a week or a month in a group are one list ranked two ways, as tot and tkg are
  bk := case when k in ('tot', 'tkg') then 'tot' when k = 'fs' then 'fs' else 'kg' end;
  ck := case when bk <> 'kg' then bk else 'kg|' || g || '|' || case when mo then 'm' || h0::text || '|' || h1::text else 'w' || w::text end end;
  ttl := coalesce((select c.ttl_s from top_cfg c), 60);
  select tk.at into ts from top_keys tk where tk.key = ck;
  if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
    -- (a list never counted waits for the one counting it; one that is only old is read as it stands while another call counts it)
    if ts is null then perform pg_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); got := true;
    else got := pg_try_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); end if;
    if got then
      select tk.at into ts from top_keys tk where tk.key = ck;
      if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
        delete from top_cache tc where tc.key = ck;
        insert into top_cache (key, player_id, kg, kr, fs, boat, company, port)
          select ck, b.player_id, b.kg, b.kr, b.fs, boat_show(b.boat), boat_show(b.company), b.port from top_base(bk, g, w, h0, h1) b;
        insert into top_keys (key, at) values (ck, clock_timestamp()) on conflict (key) do update set at = excluded.at;
        -- (the lists nobody has asked for in a day are taken away, by one call at a time)
        if pg_try_advisory_xact_lock(hashtextextended('top_list|sweep', 0)) then
          delete from top_cache tc using top_keys tk where tk.key = tc.key and tk.at < now() - interval '1 day';
          delete from top_keys tk where tk.at < now() - interval '1 day';
        end if;
      end if;
    end if;
  end if;
  -- 'fs': the registered players by the server's sea time (players.fs, capped in pos_put), the level in years as fsOf counts it. Only the
  -- level: the skills are the player's own, and haill is never in it. A guest sees only themselves (rank among the registered), as above.
  if k = 'fs' then
    return (
      with c as (select tc.player_id, tc.fs from top_cache tc where tc.key = ck and tc.player_id <> p
                 union all select b.player_id, b.fs from top_base(bk, g, w, h0, h1, p) b),
      r as (select c.player_id, c.fs, rank() over (order by c.fs desc) rk from c)
      select jsonb_build_object(
        'kind', k, 'grp', 'all',
        'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'y', fs_years(a.fs), 'me', player_id = p,
                            'boat', coalesce(boat_show((select x.boat from landings x where x.player_id = a.player_id order by x.id desc limit 1), a.player_id), ''),
                            'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                            'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), '')) || top_flag(a.player_id) order by rk, a.player_id)
                          from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
        'off', off,
        'mine', (select jsonb_build_object('rank', rk, 'y', fs_years(fs)) from r where player_id = p),
        'n', (select count(*) from r)));
  end if;
  return (
    with c as (select tc.player_id, tc.kg, tc.kr, tc.boat, tc.company, tc.port from top_cache tc where tc.key = ck and tc.player_id <> p
               union all select b.player_id, b.kg, b.kr, b.boat, b.company, b.port from top_base(bk, g, w, h0, h1, p) b),
    r as (select c.*, rank() over (order by case when k in ('kg', 'tkg') then c.kg else c.kr end desc) rk from c)
    select jsonb_build_object(
      'kind', k, 'grp', g,
      'rows', coalesce((select jsonb_agg((jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'boat', coalesce(boat, ''),
                          'company', coalesce(company, ''), 'port', port,
                          'kg', round(kg::numeric), 'kr', round(kr::numeric), 'me', player_id = p,
                          'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                          'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), ''))
                          || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = a.player_id)) else '{}'::jsonb end
                          || top_flag(a.player_id)) order by rk, a.player_id)
                        from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
      'off', off,
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric), 'kr', round(kr::numeric))
                     || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = p)) else '{}'::jsonb end from r where player_id = p),
      'n', (select count(*) from c)));
end $function$;

-- world_top: the leaderboard from before top_list (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.world_top(w integer, grp text DEFAULT 'open'::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); g text := case when world_top.grp = 'lukket' then 'lukket' else 'open' end; cap real := case when world_top.grp = 'lukket' then 60000 else 10000 end; co boolean := cheat_on();
begin
  if p is null then raise exception 'not signed in'; end if;
  if w is null or w < 0 or w > 100000 then raise exception 'bad week'; end if;
  return (
    with l as (select x.* from landings x where x.acc = g and x.gh >= world_top.w * 168.0 and x.gh < (world_top.w + 1) * 168.0
                 and (x.player_id = p or (not exists (select 1 from players gp where gp.id = x.player_id and gp.guest) and not (co and exists (select 1 from cheat_flags cf where cf.player_id = x.player_id and cf.cleared_at is null))))),
    t as (select l.player_id, sum(least(l.kg, cap)) kg, (array_agg(l.boat order by l.id desc))[1] boat, (array_agg(l.company order by l.id desc))[1] company from l group by l.player_id),
    pt as (select distinct on (player_id) player_id, port from (select l.player_id, l.port, sum(l.kg) k from l group by l.player_id, l.port) a order by player_id, k desc),
    r as (select t.*, pt.port, rank() over (order by t.kg desc) rk from t left join pt using (player_id))
    select jsonb_build_object(
      'grp', g,
      'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'boat', boat_show(boat, player_id), 'company', case when g = 'lukket' then boat_show(company, player_id) else '' end, 'port', port, 'kg', round(kg::numeric), 'me', player_id = p,
                          'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), '')) order by rk, kg desc)
                        from (select * from r order by rk limit 20) a), '[]'::jsonb),
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric)) from r where player_id = p),
      'n', (select count(*) from t)));
end $function$;

-- ev_top: the season event's board (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.ev_top(ev text, y integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); e text := left(regexp_replace(coalesce(ev_top.ev, ''), '[^a-z0-9_]', '', 'g'), 16); co boolean := cheat_on();
begin
  if p is null then raise exception 'not signed in'; end if;
  if y is null or y < 2025 or y > 2200 or e = '' then raise exception 'bad event'; end if;
  return (
    with l as (select * from landings x where x.ev = e and x.y = ev_top.y and x.acc in ('open', 'lukket')
                 and (x.player_id = p or (not exists (select 1 from players gp where gp.id = x.player_id and gp.guest) and not (co and exists (select 1 from cheat_flags cf where cf.player_id = x.player_id and cf.cleared_at is null))))),
    t as (select l.player_id, sum(least(l.kg, 60000)) kg, (array_agg(l.boat order by l.id desc))[1] boat from l group by l.player_id),
    pt as (select distinct on (player_id) player_id, port from (select l.player_id, l.port, sum(l.kg) k from l group by l.player_id, l.port) a order by player_id, k desc),
    r as (select t.*, pt.port, rank() over (order by t.kg desc) rk from t left join pt using (player_id)),
    pl as (select l.port, sum(least(l.kg, 60000)) kg from l group by l.port)
    select jsonb_build_object(
      'ev', e, 'y', ev_top.y,
      'kg', coalesce((select round(sum(kg)::numeric) from t), 0),
      'n', (select count(*) from t),
      'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'boat', boat_show(boat, player_id), 'port', port, 'kg', round(kg::numeric), 'me', player_id = p) order by rk, kg desc) from (select * from r order by rk limit 50) a), '[]'::jsonb),
      'plants', coalesce((select jsonb_agg(jsonb_build_object('port', port, 'kg', round(kg::numeric)) order by kg desc) from (select * from pl order by kg desc limit 10) b), '[]'::jsonb),
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric)) from r where player_id = p)));
end $function$;

-- lop_top: the race's board (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.lop_top(wk text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare me text := pid(); w text := case when lop_top.wk ~ '^[0-9]{4}-W[0-9]{2}$' then lop_top.wk else lop_wk(now()) end; g boolean := is_guest();
begin
  if me is null then raise exception 'not signed in'; end if;
  return (
    with l as (select x.* from lop_runs x where x.course = 'lnk' and x.st = 'done' and x.week = w
                 and (x.player_id = me or (not g and x.flag is null and not exists (select 1 from players gp where gp.id = x.player_id and gp.guest)
                      and not cheat_out(x.player_id)))),
    b as (select distinct on (l.player_id, l.cls) l.* from l order by l.player_id, l.cls, l.min, l.id),
    r as (select b.*, rank() over (partition by b.cls order by b.min) rk from b),
    c as (select distinct cls from r)
    select jsonb_build_object('wk', w, 'cls', coalesce(jsonb_object_agg(c.cls, jsonb_build_object(
      'rows', (select jsonb_agg(jsonb_build_object('rank', a.rk, 'boat', boat_show(a.boat, a.player_id), 'type', a.vtype, 'min', round(a.min::numeric),
                 'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), ''),
                 'me', a.player_id = me, 'id', left(md5('dsb' || a.player_id), 10)) order by a.rk, a.min)
               from (select * from r r2 where r2.cls = c.cls order by r2.rk, r2.min limit 20) a),
      'n', (select count(*) from r r3 where r3.cls = c.cls),
      'mine', (select jsonb_build_object('rank', r4.rk, 'min', round(r4.min::numeric), 'boat', r4.boat) from r r4 where r4.cls = c.cls and r4.player_id = me))), '{}'::jsonb))
    from c);
end $function$;

-- profile_get: the profile: the boat she is on and the fleet's names (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.profile_get(hid text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); q text; co boolean := cheat_on();
begin
  if p is null then raise exception 'not signed in'; end if;
  if profile_get.hid = 'me' then q := p;   -- (the caller's own, who does not know the public id)
  else select pl.id into q from players pl where left(md5('dsb' || pl.id), 10) = profile_get.hid and (not pl.guest or pl.id = p); end if;
  if q is null then return null; end if;
  return (
    with mine as (select pt.kg, pt.kr, pt.ports from player_tot pt where pt.player_id = q),
    tot as (select pt.player_id, pt.kr from player_tot pt join players gp on gp.id = pt.player_id
              where pt.player_id = q or (not gp.guest and not (co and exists (select 1 from cheat_flags cf where cf.player_id = pt.player_id and cf.cleared_at is null)))),
    rk as (select player_id, r from (select player_id, rank() over (order by kr desc) r from tot) z where player_id = q)
    select jsonb_build_object(
      'hid', left(md5('dsb' || q), 10), 'me', q = p,
      'user', coalesce((select nm.name from names nm where nm.player_id = q and nm.removed_at is null), ''),
      'fs', (select round(pl.fs::numeric) from players pl where pl.id = q),
      'since', (select pl.created_at from players pl where pl.id = q),
      'f', (select fo.no from founders fo where fo.player_id = q),
      'img', (select a.img from avatars a where a.player_id = q and a.state = 'ok'),
      'boat', boat_show((select pr.boat from presence pr where pr.player_id = q), q), 'vtype', (select pr.vtype from presence pr where pr.player_id = q),
      'prof', (select jsonb_build_object('fleet', pf.fleet, 'value', least(pf.value, cheat_value_cap(pf.player_id)), 'worth', least(pf.worth, cheat_worth_cap(pf.player_id)), 'company', boat_show(pf.company, q), 'form', pf.form, 'ach', pf.ach,
                                         'boats', case when q = p then pf.boats else (select coalesce(jsonb_agg(case when boat_bad(e.b ->> 'n') then e.b || jsonb_build_object('n', '') else e.b end order by e.o), '[]'::jsonb) from jsonb_array_elements(pf.boats) with ordinality e(b, o)) end, 'recs', pf.recs, 'sk', pf.sk, 'at', pf.at) from profiles pf where pf.player_id = q),
      'kg', (select round(coalesce(kg, 0)::numeric) from mine), 'kr', (select round(coalesce(kr, 0)::numeric) from mine), 'ports', (select ports from mine),
      'rank', (select r from rk where player_id = q), 'n', (select count(*) from tot)));
end $function$;

-- news_get: Kystposten: the news and the landings (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.news_get(gh double precision, x real, y real, r real DEFAULT 150)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  if news_get.gh is null or news_get.gh <> news_get.gh or abs(news_get.gh) > 1e7 then raise exception 'bad time'; end if;
  return (
    with n as (select * from news s where s.removed_at is null and s.gh > news_get.gh - 168 and s.gh <= news_get.gh + 1),
    pick as ((select n.id from n order by n.gh desc limit 60)
             union (select n.id from n where news_get.x is not null and (n.x - news_get.x) ^ 2 + (n.y - news_get.y) ^ 2 <= least(greatest(coalesce(news_get.r, 150), 10), 400) ^ 2 order by n.gh desc limit 40)),
    l as (select lx.* from landings lx where lx.gh > news_get.gh - 24 and lx.gh <= news_get.gh + 1
            and (lx.player_id = p or not exists (select 1 from players gp where gp.id = lx.player_id and gp.guest))),
    -- one landing is a player's rows at one time and harbour
    lg as (select l.player_id, l.gh, l.port, l.acc, sum(l.kg) kg, (array_agg(l.sp order by l.kg desc))[1] sp, max(l.boat) boat, max(l.company) company from l group by l.player_id, l.gh, l.port, l.acc)
    select jsonb_build_object(
      'news', coalesce((select jsonb_agg(jsonb_build_object('id', n.id, 'gh', n.gh, 'kind', n.kind, 'x', n.x, 'y', n.y, 'boat', boat_show(n.boat, n.player_id), 'company', boat_show(n.company, n.player_id), 'd', n.d, 'me', n.player_id = p) order by n.gh desc)
                        from n where n.id in (select pick.id from pick)), '[]'::jsonb),
      'land', coalesce((select jsonb_agg(jsonb_build_object('gh', a.gh, 'port', a.port, 'acc', a.acc, 'kg', round(a.kg::numeric), 'sp', a.sp, 'boat', boat_show(a.boat, a.player_id), 'company', case when a.acc = 'lukket' then boat_show(a.company, a.player_id) else '' end, 'me', a.player_id = p) order by a.kg desc)
                        from (select * from lg order by lg.kg desc limit 30) a), '[]'::jsonb)));
end $function$;

-- news_first: Kystposten: the first landings of the season (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.news_first(since double precision)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  if news_first.since is null or news_first.since <> news_first.since or abs(news_first.since) > 1e7 then raise exception 'bad time'; end if;
  return coalesce((
    select jsonb_agg(jsonb_build_object('gh', a.gh, 'port', a.port, 'kg', round(a.kg::numeric), 'boat', boat_show(a.boat, a.player_id),
                     'company', case when a.acc = 'lukket' then boat_show(a.company, a.player_id) else '' end, 'me', a.player_id = p) order by a.gh, a.id)
      from (select lx.player_id, lx.gh, lx.port, lx.acc, sum(lx.kg) kg, min(lx.id) id, max(lx.boat) boat, max(lx.company) company
              from landings lx
             where lx.sp = 'torsk' and lx.acc in ('open', 'lukket') and lx.gh >= news_first.since and lx.gh < news_first.since + 720
               and not exists (select 1 from players gp where gp.id = lx.player_id and gp.guest)
             group by lx.player_id, lx.gh, lx.port, lx.acc
            having sum(lx.kg) >= 30
             order by lx.gh, min(lx.id)
             limit 10) a), '[]'::jsonb);
end $function$;

-- pub_brag_get: the pub's wall (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.pub_brag_get(ports text[], wk integer)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  with here as (select distinct l.player_id from landings l
                 where l.port = any (ports[1:12]) and l.gh >= wk * 168.0 and l.gh < (wk + 1) * 168.0),
       landed as (select l.player_id, l.sp, sum(l.kg) as kg from landings l
                   where l.player_id in (select player_id from here) and l.gh >= wk * 168.0 and l.gh < (wk + 1) * 168.0 group by l.player_id, l.sp),
       wall as (select fb.player_id, fb.sp, fb.kg, fb.boat from pub_brag fb
                  join players pl on pl.id = fb.player_id and not pl.guest
                  join landed d on d.player_id = fb.player_id and d.sp = fb.sp and d.kg >= fb.kg
                 where fb.w = wk and not cheat_out(fb.player_id) and not banned(fb.player_id)
                 order by fb.kg desc limit 8)
  select coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.player_id), 10), 'user', coalesce(nm.name, ''), 'boat', boat_show(x.boat, x.player_id), 'sp', x.sp, 'kg', x.kg,
           'sk', (select count(*) from pub_brag_toasts t where t.to_id = x.player_id and t.w = wk),
           'mine', exists (select 1 from pub_brag_toasts t where t.to_id = x.player_id and t.w = wk and t.from_id = pid()),
           'me', x.player_id = pid()) order by x.kg desc), '[]'::jsonb)
    from wall x left join names nm on nm.player_id = x.player_id and nm.removed_at is null
$function$;

-- gb_get: the guestbook (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.gb_get(place text)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object(
    'n', (select count(distinct g.player_id) from guestbook g join players pl on pl.id = g.player_id where g.place = gb_get.place and not pl.guest),
    'rows', coalesce((select jsonb_agg(jsonb_build_object('user', coalesce(nm.name, ''), 'boat', boat_show(r.boat, r.player_id), 'k', r.k, 'me', r.player_id = pid(),
        'age', round(extract(epoch from (now() - r.at))::numeric)) order by r.at desc)
      from (select g.* from guestbook g join players pl on pl.id = g.player_id where g.place = gb_get.place and not pl.guest order by g.at desc limit 30) r
      left join names nm on nm.player_id = r.player_id and nm.removed_at is null), '[]'::jsonb))
$function$;

-- hails_get: a hail from another boat (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.hails_get(since bigint)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('id', h.id, 'from', coalesce(nm.name, ''), 'fid', left(md5('dsb' || h.from_id), 10), 'boat', coalesce(boat_show(pr.boat), ''), 'k', h.k,
           'friend', exists (select 1 from friends f where f.a = least(h.from_id, h.to_id) and f.b = greatest(h.from_id, h.to_id)),
           'age', round(extract(epoch from (now() - h.at))::numeric)) order by h.id), '[]'::jsonb)
    from (select * from hails where to_id = pid() and id > coalesce(hails_get.since, 0) and at > now() - interval '10 minutes' order by id limit 30) h
    left join names nm on nm.player_id = h.from_id and nm.removed_at is null
    left join presence pr on pr.player_id = h.from_id
$function$;

-- friends_get: the friends (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.friends_get()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  with me as (select pid() as p),
       fr as (select case when f.a = (select p from me) then f.b else f.a end as id from friends f where f.a = (select p from me) or f.b = (select p from me))
  select jsonb_build_object(
    'code', (select code from friend_codes where player_id = (select p from me)),
    'friends', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || fr.id), 10), 'user', coalesce(nm.name, ''),
        'boat', coalesce(boat_show(pr.boat), ''), 'vtype', coalesce(pr.vtype, ''), 'x', pr.x, 'y', pr.y, 'hd', pr.hd, 'st', coalesce(pr.st, ''),
        'age', case when pr.at is null then null else round(extract(epoch from (now() - pr.at))::numeric) end) order by pr.at desc nulls last)
      from fr left join presence pr on pr.player_id = fr.id left join names nm on nm.player_id = fr.id and nm.removed_at is null), '[]'::jsonb),
    'in', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || r.from_id), 10), 'user', coalesce(nm.name, ''),
        'age', round(extract(epoch from (now() - r.at))::numeric)) order by r.at desc)
      from (select * from friend_req where to_id = (select p from me) order by at desc limit 30) r left join names nm on nm.player_id = r.from_id and nm.removed_at is null), '[]'::jsonb),
    'out', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || r.to_id), 10), 'user', coalesce(nm.name, '')) order by r.at desc)
      from (select * from friend_req where from_id = (select p from me) order by at desc limit 30) r left join names nm on nm.player_id = r.to_id and nm.removed_at is null), '[]'::jsonb))
$function$;

-- tow_open: the boats that need a tow (never the caller's) (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.tow_open(x real, y real, r real)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'user', coalesce(nm.name, ''), 'boat', coalesce(boat_show(pr.boat), ''), 'x', t.x, 'y', t.y,
           'age', round(extract(epoch from (now() - t.at))::numeric)) order by (t.x - tow_open.x) ^ 2 + (t.y - tow_open.y) ^ 2), '[]'::jsonb)
    from tows t left join names nm on nm.player_id = t.needer and nm.removed_at is null left join presence pr on pr.player_id = t.needer
   where t.st = 'ask' and t.needer is distinct from pid() and t.at > now() - interval '20 minutes'
     and (t.x - tow_open.x) ^ 2 + (t.y - tow_open.y) ^ 2 <= least(greatest(tow_open.r, 1), 60) ^ 2
$function$;

-- tow_mine: the other boat in a tow (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.tow_mine()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  with t as (select * from tows where (needer = pid() or (helper = pid() and st in ('come', 'tow'))) and upd > now() - interval '1 day' order by id desc limit 1),
       o as (select case when t.needer = pid() then t.helper else t.needer end as oid from t)
  select case when not exists (select 1 from t) then null else jsonb_build_object(
    'id', t.id, 'role', case when t.needer = pid() then 'needer' else 'helper' end, 'st', t.st, 'port', t.port, 'x', t.x, 'y', t.y,
    'age', round(extract(epoch from (now() - t.at))::numeric), 'upd', round(extract(epoch from (now() - t.upd))::numeric),
    'other', (select jsonb_build_object('user', coalesce(nm.name, ''), 'boat', coalesce(boat_show(pr.boat), ''), 'x', pr.x, 'y', pr.y, 'hd', pr.hd, 'v', pr.v,
                'age', round(extract(epoch from (now() - pr.at))::numeric)) from o left join presence pr on pr.player_id = o.oid
                left join names nm on nm.player_id = o.oid and nm.removed_at is null where o.oid is not null)) end
  from t
$function$;

-- lag2_tows: the lag's boats that need a tow (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.lag2_tows()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'user', coalesce(nm.name, ''), 'boat', coalesce(boat_show(pr.boat), ''),
           'age', round(extract(epoch from (now() - t.at))::numeric)) order by t.at desc), '[]'::jsonb)
    from tows t join lag2_members a on a.player_id = t.needer join lag2_members b on b.lag = a.lag and b.player_id = pid()
    left join names nm on nm.player_id = t.needer and nm.removed_at is null left join presence pr on pr.player_id = t.needer
   where t.st = 'ask' and t.needer is distinct from pid() and t.at > now() - interval '20 minutes'
$function$;

-- lag2_get: the lag's members (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.lag2_get()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); l bigint; r int;
begin
  if p is null then return null; end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return jsonb_build_object('guest', true); end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is null then
    return jsonb_build_object('lag', null,
      'inv', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col, 'n', lag2_n(g.id), 'by', coalesce(nm.name, '')) order by q.at desc)
        from lag2_req q join lag2 g on g.id = q.lag left join names nm on nm.player_id = q.by and nm.removed_at is null where q.player_id = p and q.kind = 'inv'), '[]'::jsonb),
      'asked', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col) order by q.at desc)
        from lag2_req q join lag2 g on g.id = q.lag where q.player_id = p and q.kind = 'ask'), '[]'::jsonb),
      'old', (select port from lag_members where player_id = p));
  end if;
  perform lag2_fix(l);
  select m.rank into r from lag2_members m where m.player_id = p;
  update lag2 g set reg_at = now(), reg = (select d.reg from landings d join lag2_members m on m.player_id = d.player_id
      where m.lag = l and d.at > now() - interval '14 days' and coalesce(d.reg, '') <> '' group by d.reg order by sum(d.kg) desc limit 1)
   where g.id = l and (g.reg_at is null or g.reg_at < now() - interval '6 hours');
  return jsonb_build_object(
    'lag', (select jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col, 'mode', g.mode, 'lang', g.lang, 'at', g.at, 'n', lag2_n(g.id), 'cap', 30, 'reg', g.reg)
      from lag2 g where g.id = l),
    'rank', r,
    'members', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || m.player_id), 10), 'user', coalesce(nm.name, ''), 'boat', coalesce(boat_show(coalesce(pr.boat, pl.boat), m.player_id), ''),
        'rank', m.rank, 'me', m.player_id = p, 'on', coalesce(pr.at > now() - interval '2 minutes', false),
        'st', case when pr.at > now() - interval '2 minutes' then coalesce(pr.st, '') else '' end,
        'days', floor(extract(epoch from (now() - lag2_seen(m.player_id))) / 86400)::int,
        'land', lag2_seen(m.player_id) <= now() - interval '30 days') order by m.rank desc, m.at asc, m.player_id)
      from lag2_members m join players pl on pl.id = m.player_id left join presence pr on pr.player_id = m.player_id
      left join names nm on nm.player_id = m.player_id and nm.removed_at is null where m.lag = l), '[]'::jsonb),
    'asks', case when r >= 1 then coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'user', coalesce(nm.name, '')) order by q.at)
      from lag2_req q left join names nm on nm.player_id = q.player_id and nm.removed_at is null where q.lag = l and q.kind = 'ask'), '[]'::jsonb) else '[]'::jsonb end,
    'invs', case when r >= 1 then coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'user', coalesce(nm.name, '')) order by q.at desc)
      from lag2_req q left join names nm on nm.player_id = q.player_id and nm.removed_at is null where q.lag = l and q.kind = 'inv'), '[]'::jsonb) else '[]'::jsonb end);
end $function$;

-- lag2_pos: the lag's members on the chart (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.lag2_pos()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); l bigint;
begin
  if p is null or is_guest() or lag2_banned(p) then return '[]'::jsonb; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return '[]'::jsonb; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.player_id), 10),
        'user', coalesce((select nm.name from names nm where nm.player_id = x.player_id and nm.removed_at is null), ''),
        'boat', boat_show(x.boat, x.player_id), 'x', x.x, 'y', x.y, 'on', x.at > now() - interval '3 minutes', 'days', floor(extract(epoch from (now() - x.at)) / 86400)::int) order by x.at desc)
    from (select m.player_id, pr.boat, pr.x, pr.y, pr.at from lag2_members m join presence pr on pr.player_id = m.player_id
           where m.lag = l and m.player_id <> p and pr.at > now() - interval '30 days' and not cheat_out_world(m.player_id) and not lag2_banned(m.player_id)
           order by pr.at desc limit 100) x), '[]'::jsonb);
end $function$;

-- lag_board: the old lag's board (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.lag_board()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('user', coalesce(nm.name, ''), 'boat', boat_show(x.boat, x.player_id), 'k', x.k, 'sp', x.sp, 'place', x.place, 'nm', x.nm,
           'age', round(extract(epoch from (now() - x.at))::numeric), 'me', x.player_id = pid()) order by x.at desc), '[]'::jsonb)
    from (select * from lag_posts x where x.port = (select m.port from lag_members m where m.player_id = pid()) and x.at > now() - interval '48 hours' order by x.at desc limit 30) x
    left join names nm on nm.player_id = x.player_id and nm.removed_at is null
$function$;

-- listings_get: Kystmegleren's boats for sale and the caller's bids on them (the seller's own as they are) (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.listings_get(x real DEFAULT NULL::real, y real DEFAULT NULL::real, r real DEFAULT NULL::real, kind text DEFAULT 'boat'::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); out jsonb; ks text[];
begin
  if p is null then raise exception 'not signed in'; end if;
  ks := case coalesce(listings_get.kind, 'boat') when 'boat' then array['boat'] when 'right' then array['right'] when 'struct' then array['struct'] when 'km' then array['right', 'struct'] end;
  if ks is null then raise exception 'bad kind'; end if;
  perform listing_settle();
  select jsonb_build_object(
    'now', now(),
    'list', coalesce((select jsonb_agg(z.j order by z.d, z.u) from (
        select jsonb_build_object('id', l.id, 'type', l.type, 'name', boat_show(l.name, l.seller), 'vessel', case when l.seller is distinct from p and boat_bad(l.name) then l.vessel - 'pgear' - 'name' else l.vessel - 'pgear' end, 'value', l.value, 'lic_kr', l.lic_kr, 'start', l.start_kr,
          'buynow', l.buynow, 'top', l.top_kr, 'bids', l.bids_n, 'port', l.port, 'x', l.x, 'y', l.y, 'at', l.created_at, 'until', l.until, 'seller', boat_show(l.seller_name, l.seller),
          'mine', l.seller = p, 'top_me', l.top_player = p, 'kind', l.kind) || case when l.kind = 'boat' then '{}'::jsonb else jsonb_build_object('item', l.item) end
          || case when l.lag_until is null then '{}'::jsonb else jsonb_build_object('lag_until', l.lag_until, 'lag', l.lag is not null and l.lag_until > now()) end j,
          case when l.kind <> 'boat' or listings_get.x is null or listings_get.y is null then 0 else sqrt(power(l.x - listings_get.x, 2) + power(l.y - listings_get.y, 2)) end d,
          l.until u
        from listings l where l.state = 'open' and l.until > now() and l.kind = any(ks) and km_lag_sees(l, p)
          and (l.kind <> 'boat' or listings_get.r is null or listings_get.x is null or listings_get.y is null
               or sqrt(power(l.x - listings_get.x, 2) + power(l.y - listings_get.y, 2)) <= listings_get.r)
        order by d, l.until limit 200) z), '[]'::jsonb),
    'mine', coalesce((select jsonb_agg(jsonb_build_object('id', l.id, 'vid', l.vid, 'name', l.name, 'state', l.state, 'start', l.start_kr, 'buynow', l.buynow, 'top', l.top_kr,
          'bids', l.bids_n, 'until', l.until, 'price', l.price, 'port', l.port, 'kind', l.kind) || case when l.kind = 'boat' then '{}'::jsonb else jsonb_build_object('item', l.item) end
          || case when l.lag_until is null then '{}'::jsonb else jsonb_build_object('lag_until', l.lag_until, 'lag', l.lag is not null and l.lag_until > now()) end
          order by l.created_at desc)
        from listings l where l.seller = p and l.kind = any(ks) and (l.state = 'open' or l.settled_at > now() - interval '1 day')), '[]'::jsonb),
    'bids', coalesce((select jsonb_agg(jsonb_build_object('listing', b.listing, 'kr', b.kr, 'fee', b.fee, 'top', l.top_kr, 'until', l.until, 'name', boat_show(l.name, l.seller), 'state', l.state, 'kind', l.kind))
        from bids b join listings l on l.id = b.listing where b.player_id = p and b.state = 'held'), '[]'::jsonb),
    'sold', coalesce((select jsonb_agg(jsonb_build_object('type', s.type, 'price', s.price, 'port', s.port, 'at', s.settled_at, 'kind', s.kind)
          || case when s.kind = 'boat' then '{}'::jsonb else jsonb_build_object('id', s.item->>'id', 'value', s.value) end order by s.settled_at desc)
        from (select * from listings l where l.state = 'sold' and l.kind = any(ks) and l.settled_at > now() - interval '30 days' order by l.settled_at desc
              limit case when 'boat' = any(ks) then 12 else 30 end) s), '[]'::jsonb)
  ) into out;
  return out;
end $function$;

-- broker_pending: Kystmegleren's rows for the game: a bid, a bid given back, a boat bought by another (the boat the caller bought is theirs, as it is) (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.broker_pending(km boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  perform listing_settle();
  return coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'kind', g.kind, 'listing', g.listing, 'kr', g.kr, 'data', case when g.kind <> 'boat' and g.data ? 'name' and boat_bad(g.data ->> 'name') and not exists (select 1 from listings l where l.id = g.listing and l.seller = p) then g.data || jsonb_build_object('name', '') else g.data end, 'lk', g.lk) order by g.id)
    from broker_ledger g where g.player_id = p and g.done_at is null and (coalesce(broker_pending.km, false) or g.lk = 'boat')), '[]'::jsonb);
end $function$;

-- broker_tell: the push about a boat for sale that suits a wish (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.broker_tell(l listings)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare w record; at_ text := left(regexp_replace(coalesce(l.vessel->>'at', ''), '[^[:alnum:] æøåÆØÅ.-]', '', 'g'), 40);
begin
  for w in select bw.player_id, coalesce((select max(s.lang) from push_subs s where s.player_id = bw.player_id), 'no') lg from broker_wish bw join broker_types t on t.type = l.type
            where bw.player_id <> coalesce(l.seller, '') and (bw.cls is null or bw.cls = t.cls) and least(l.start_kr, coalesce(l.buynow, l.start_kr)) <= bw.max_kr
              and (bw.told_at is null or bw.told_at < now() - interval '12 hours')
              and exists (select 1 from push_subs s where s.player_id = bw.player_id)
              and not exists (select 1 from presence pr where pr.player_id = bw.player_id and pr.at > now() - interval '2 minutes') loop
    insert into push_queue (player_id, send_at, tag, title, body, kind, expires_at) values (w.player_id, now(), 'mkt-wish', 'Kystmegleren',
      case when w.lg like 'en%' then 'A boat that suits your wish is for sale: «' || coalesce(nullif(boat_show(l.name), ''), 'Unknown boat') || '»' || case when at_ <> '' then ' at the yard in ' || at_ else '' end || '.'
           else 'En båt som passer ønsket ditt, er til salgs: «' || coalesce(nullif(boat_show(l.name), ''), 'Ukjent båt') || '»' || case when at_ <> '' then ' ved verftet i ' || at_ else '' end || '.' end,
      'srv', now() + interval '12 hours');
    update broker_wish set told_at = now() where player_id = w.player_id;
  end loop;
exception when others then return;   -- a push must never stop a listing
end $function$;

-- push_week_best: the push about the week's best fisher, to everyone who landed that week («en båt» for a name the filter refuses) (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.push_week_best(viewer text, OUT best_no text, OUT best_en text)
 RETURNS record
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare o record; c record; co boolean := cheat_on();
begin
  best_no := ''; best_en := '';
  select x.boat, x.kg into o from (select boat_show((array_agg(l.boat order by l.id desc))[1]) boat, sum(least(l.kg, 10000)) kg from landings l join players pl on pl.id = l.player_id
      where l.acc = 'open' and l.at > now() - interval '7 days' and not coalesce(pl.guest, false)
        and (l.player_id is not distinct from viewer or not (co and exists (select 1 from cheat_flags cf where cf.player_id = l.player_id and cf.cleared_at is null))) group by l.player_id order by 2 desc limit 1) x;
  select x.boat, x.kg into c from (select boat_show((array_agg(l.boat order by l.id desc))[1]) boat, sum(least(l.kg, 60000)) kg from landings l join players pl on pl.id = l.player_id
      where l.acc = 'lukket' and l.at > now() - interval '7 days' and not coalesce(pl.guest, false)
        and (l.player_id is not distinct from viewer or not (co and exists (select 1 from cheat_flags cf where cf.player_id = l.player_id and cf.cleared_at is null))) group by l.player_id order by 2 desc limit 1) x;
  if o.kg is not null then
    best_no := 'Ukas beste fisker i åpen gruppe er «' || coalesce(nullif(o.boat, ''), 'en båt') || '» med ' || replace(round((o.kg / 1000)::numeric, 1)::text, '.', ',') || ' t.';
    best_en := 'The week''s best fisher in the open group is «' || coalesce(nullif(o.boat, ''), 'a boat') || '» with ' || round((o.kg / 1000)::numeric, 1)::text || ' t.';
  end if;
  if c.kg is not null then
    best_no := btrim(best_no || ' I lukket gruppe: «' || coalesce(nullif(c.boat, ''), 'en båt') || '» med ' || replace(round((c.kg / 1000)::numeric, 1)::text, '.', ',') || ' t.');
    best_en := btrim(best_en || ' In the closed group: «' || coalesce(nullif(c.boat, ''), 'a boat') || '» with ' || round((c.kg / 1000)::numeric, 1)::text || ' t.');
  end if;
end $function$;

-- gear_near2: the owner of the gear in the sea (the gear card) (the body as it stands, from pg_get_functiondef, with the names washed)
CREATE OR REPLACE FUNCTION public.gear_near2(x real, y real, r real)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_array(q.kind, q.x1, q.y1, q.x2, q.y2, coalesce(q.uname, ''), coalesce(boat_show(q.boat, q.player_id), '')) order by q.d), '[]'::jsonb)
    from (select g.*, nm.name as uname, pr.boat, (g.x1 - gear_near2.x) ^ 2 + (g.y1 - gear_near2.y) ^ 2 as d
          from gear_sets g join players pl on pl.id = g.player_id
            left join names nm on nm.player_id = g.player_id and nm.removed_at is null
            left join presence pr on pr.player_id = g.player_id
          where g.player_id is distinct from pid() and not pl.guest and g.at > now() - interval '14 days'
            and abs(g.x1 - gear_near2.x) <= least(greatest(gear_near2.r, 1), 60) and abs(g.y1 - gear_near2.y) <= least(greatest(gear_near2.r, 1), 60)
          order by d limit 300) q
$function$;
