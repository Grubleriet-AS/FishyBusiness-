-- Fiskarlag 2, FL5 (steg 203; docs/planer/fiskarlag-2.md and fiskarlag-2-liga.md): the league of the lags.
--
--  * the season is four real weeks: season s is the weeks 4s … 4s+3 (lag2_w; week 48, Monday 07.12.2026, is the first of season 12).
--  * a lag's league points of a week (lag2_uke.lp, lag2_liga_pts): the sum of the ten members with most points that week (1 000 at the
--    most), and 100, 200 or 300 for each agreement filled, by its size. A lag of twelve can measure itself against one of thirty, and
--    nobody pulls the lag down by being away. The game has the same numbers (LAG_LIGA in core/09r-lag.js; tests/unit/lag.test.mjs
--    reads this file and holds the two together). The season's points are the sum of its weeks.
--  * the divisions (lag2_liga): a ladder, division 1 at the top, twenty lags in each. A lag enters the first week it has points, in the
--    lowest division with room (Jonas' choice L2, 07.12.2026): a lag that is only founded takes no place.
--  * the season is closed once (lag2_liga_close), behind a lock: the three best of each division go up and the three last go down,
--    nothing else is lost. Holes left by lags that are gone are filled from below (upwards only). The same points: most agreements
--    filled, then the oldest lag. It is closed by whoever asks first and by a job each hour (pg_cron), so also with no game open.
--  * the prize (Jonas' choice L1, 07.12.2026): the members of the three best lags of each division get 2, 1 and 0.5 hours of what their
--    boat earns (the missions' curve, as the week's prize), in step with their own points in the season (400 give all of it, under 20
--    nothing). It is a row of lag2_pay (liga: the season), so it is fetched in two steps, has no time limit, follows her out of the
--    lag, and the check of the kroner knows it already (saves_cheat_check sums all of lag2_pay, 20261208010000_lag2_coop.sql).
--  * each member's points of a closed week are kept (lag2_uke_p), and the season's prize is counted from them: one who gave the lag
--    points in a week that is closed and left it (or was taken out) before the season was over has her prize for those weeks all the
--    same (the independent control 07.12.2026); the points of a week that still runs follow the membership, as the week's own prize does. The prize is by the hold of the week she gave most points in.
--  * a division with few lags has fewer prizes (lag2_liga_prizes: one for each three lags, three at the most), so the lowest division
--    with one or two lags in it gives none (the control; a choice of the session, to be changed in one function).
--  * when a week is closed, every lag's agreements of that week are settled first (until now only when a member looked at them), so
--    the agreements filled and the league points stand for a lag nobody opened too.
--
-- Only additions: columns on lag2_uke and lag2_pay, two tables, an index, a kind of news, new functions, and new bodies with the same
-- signature and the same answer plus new fields for lag2_uke_count, lag2_uke_close, lag2_avtale_close, lag2_avtale_get, lag2_of,
-- lag2_top, lag2_mottak_top and admin_lag2_avtale. Nothing of Fiskarlag 2 is released to main yet (07.12.2026).

alter table public.lag2_uke add column if not exists lp int not null default 0;   -- the league points of the week
alter table public.lag2_pay add column if not exists liga int;                    -- the season, for a prize of the league (step 0)
alter table public.lag2_pay add column if not exists div int;
alter table public.lag2_pay add column if not exists plass int;
create unique index if not exists lag2_pay_liga on public.lag2_pay (player_id, liga) where liga is not null;

-- a season that is closed
create table if not exists public.lag2_liga_s (s int primary key, done_at timestamptz);
alter table public.lag2_liga_s enable row level security;
revoke all on public.lag2_liga_s from anon, authenticated;

-- a lag's season: its division, and when the season is closed the result (pts, fyl, place) and whether it goes up (1) or down (-1)
create table if not exists public.lag2_liga (
  lag bigint not null references public.lag2(id) on delete cascade,
  s int not null,
  div int not null check (div >= 1),
  pts int not null default 0,
  fyl int not null default 0,
  place int,
  mv smallint not null default 0,
  at timestamptz not null default now(),
  primary key (lag, s)
);
create index if not exists lag2_liga_s_div on public.lag2_liga (s, div);
alter table public.lag2_liga enable row level security;
revoke all on public.lag2_liga from anon, authenticated;

-- a member's points of a closed week, in the lag she gave them to (written when the week is closed; the season's prize is counted from these)
create table if not exists public.lag2_uke_p (
  player_id text not null references public.players(id) on delete cascade,
  w int not null,
  lag bigint not null references public.lag2(id) on delete cascade,
  pts int not null,
  hold real not null,
  primary key (player_id, w)
);
create index if not exists lag2_uke_p_lag on public.lag2_uke_p (lag, w);
alter table public.lag2_uke_p enable row level security;
revoke all on public.lag2_uke_p from anon, authenticated;

-- Kystposten's kinds, with 'ligs' (the winner of a division)
alter table public.news drop constraint if exists news_kind_check;
alter table public.news add constraint news_kind_check check (kind in ('boat', 'name', 'aground', 'rescue', 'salv', 'foto', 'fish', 'fs', 'ach', 'as', 'tur', 'kvote', 'lag', 'kv', 'sos', 'lop', 'avt', 'lagu', 'ligs'));

-- ---------- the rule, the same numbers as LAG_LIGA in core/09r-lag.js ----------
create or replace function public.lag2_liga_s(w int) returns int language sql immutable set search_path = '' as $$
  select floor(w::numeric / 4)::int
$$;
-- the league points of a week: the ten best members' points (p_top, summed by the caller), 1 000 at the most, and each agreement filled by its size
create or replace function public.lag2_liga_pts(p_top int, p_a1 int, p_a2 int, p_a3 int) returns int language sql immutable set search_path = '' as $$
  select least(1000, greatest(coalesce(p_top, 0), 0)) + 100 * coalesce(p_a1, 0) + 200 * coalesce(p_a2, 0) + 300 * coalesce(p_a3, 0)
$$;
-- the hours of her boat's earnings a member with all the season's points gets for the lag's place in its division
create or replace function public.lag2_liga_hours(p_place int) returns numeric language sql immutable set search_path = '' as $$
  select case p_place when 1 then 2.0 when 2 then 1.0 when 3 then 0.5 else 0 end
$$;
-- the prize: what the boat earns in an hour (as lag2_uke_kr), times the place's hours, in step with the member's own points in the
-- season (400 give all of it); nothing under 20 points; to the nearest 100 kr
create or replace function public.lag2_liga_kr(p_hold numeric, p_place int, p_pts int) returns bigint language sql immutable set search_path = '' as $$
  select case when coalesce(p_pts, 0) < 20 then 0 else
    (round(9000 * power(greatest(100, coalesce(p_hold, 0))::double precision / 350, 0.6) * public.lag2_liga_hours(p_place)::double precision * least(p_pts, 400) / 400 / 100) * 100)::bigint end
$$;

-- how many places of a division give a prize: one for each three lags in it, three at the most
create or replace function public.lag2_liga_prizes(p_n int) returns int language sql immutable set search_path = '' as $$
  select least(3, greatest(coalesce(p_n, 0), 0) / 3)
$$;

-- a lag enters the league in season sn: the lowest division, or a new one under it when that has twenty. Not into a season that is
-- closed, and not while an earlier season with lags in it is over and not yet closed (its close writes this season's divisions; the
-- lag enters the next time it is counted). One at a time (the season's lock)
create or replace function public.lag2_liga_enter(l bigint, sn int) returns void language plpgsql security definer set search_path = public as $$
declare d int; n int;
begin
  if exists (select 1 from lag2_liga g where g.lag = l and g.s >= sn) then return; end if;
  if exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null) then return; end if;
  if exists (select 1 from lag2_liga g where g.s < sn and not exists (select 1 from lag2_liga_s q where q.s = g.s and q.done_at is not null)) then return; end if;
  perform pg_advisory_xact_lock(7203, sn);
  if exists (select 1 from lag2_liga g where g.lag = l and g.s >= sn) or exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null) then return; end if;
  select max(g.div) into d from lag2_liga g where g.s = sn;
  if d is null then d := 1; else
    select count(*) into n from lag2_liga g where g.s = sn and g.div = d;
    if n >= 20 then d := d + 1; end if;
  end if;
  insert into lag2_liga (lag, s, div) values (l, sn, d) on conflict (lag, s) do nothing;
end $$;

-- a lag's week (l null: every lag's) counted again (20261207235000_lag2_uke.sql), as it was, with the league points, and a lag that
-- has points and is not in the league yet enters it (the oldest lag first)
create or replace function public.lag2_uke_count(l bigint, wk int) returns void language plpgsql security definer set search_path = public as $$
declare r record;
begin
  insert into lag2_uke_m (player_id, w, hold)
    select m.player_id, wk, lag2_uke_hold(m.player_id) from lag2_members m
     where (l is null or m.lag = l) and not exists (select 1 from lag2_uke_m q where q.player_id = m.player_id and q.w = wk)
  on conflict (player_id, w) do nothing;
  insert into lag2_uke (lag, w, pts, n, act, fyl, step, lp, at)
    select x.lag, wk, x.pts, x.n, x.act, av.fyl, lag2_uke_step(x.pts), lag2_liga_pts(x.top, av.a1, av.a2, av.a3), now()
      from (select s.lag, coalesce(sum(s.pts) filter (where not s.ut), 0)::int as pts, count(*) filter (where s.pts >= 20 and not s.ut) as n, count(*) filter (where s.pts > 0 and not s.ut) as act,
                   coalesce(sum(s.pts) filter (where not s.ut and s.rn <= 10), 0)::int as top
              from (select q.*, row_number() over (partition by q.lag order by q.ut, q.pts desc, q.player_id) as rn from lag2_uke_sum(l, wk) q) s
              join lag2 g on g.id = s.lag group by s.lag) x
     cross join lateral (select count(*) as fyl, count(*) filter (where a.size = 1)::int as a1, count(*) filter (where a.size = 2)::int as a2, count(*) filter (where a.size = 3)::int as a3
                           from lag2_avtale a where a.lag = x.lag and a.w = wk and a.hit_at is not null) av
  on conflict (lag, w) do update set pts = excluded.pts, n = excluded.n, act = excluded.act, fyl = excluded.fyl, step = excluded.step, lp = excluded.lp, at = excluded.at
    where lag2_uke.done_at is null;
  for r in select u.lag from lag2_uke u join lag2 g on g.id = u.lag
            where u.w = wk and (l is null or u.lag = l) and not exists (select 1 from lag2_liga q where q.lag = u.lag and q.s >= lag2_liga_s(wk))
              and exists (select 1 from lag2_uke u2 where u2.lag = u.lag and u2.w between 4 * lag2_liga_s(wk) and 4 * lag2_liga_s(wk) + 3 and u2.lp > 0) order by g.at, g.id loop
    perform lag2_liga_enter(r.lag, lag2_liga_s(wk));
  end loop;
end $$;

-- one week closed, once (the body of lag2_uke_close in 20261207235000_lag2_uke.sql, with every lag's agreements of the week settled
-- first): true when it is closed now or was before; false when it is not over, or another is closing it and this one does not wait
create or replace function public.lag2_uke_close_w(wk int, p_wait boolean) returns boolean language plpgsql security definer set search_path = public as $$
declare r lag2_uke_w; g record; a record; f text; px real; py real;
begin
  if now() < lag2_w_to(wk) then return false; end if;
  if exists (select 1 from lag2_uke_w q where q.w = wk and q.done_at is not null) then return true; end if;
  insert into lag2_uke_w (w) values (wk) on conflict (w) do nothing;
  if p_wait then select * into r from lag2_uke_w q where q.w = wk for update;
  else select * into r from lag2_uke_w q where q.w = wk for update skip locked; end if;
  if not found then return false; end if;
  if r.done_at is not null then return true; end if;
  for a in select q.id from lag2_avtale q where q.w = wk and q.done_at is null order by q.w, q.id loop perform lag2_avtale_tick(a.id); end loop;
  perform lag2_uke_count(null, wk);
  update lag2_uke u set done_at = now() where u.w = wk and u.done_at is null;
  insert into lag2_uke_p (player_id, w, lag, pts, hold)
    select s.player_id, wk, s.lag, s.pts, s.hold from lag2_uke_sum(null, wk) s join lag2 g2 on g2.id = s.lag where s.pts > 0 and not s.ut
  on conflict (player_id, w) do nothing;
  insert into lag2_pay (avtale, player_id, kr, port, sp, w, pct, name, step)
    select null, s.player_id, lag2_uke_kr(s.hold::numeric, u.step, s.pts), '', '', wk, 0, g2.name, u.step
      from lag2_uke u join lag2 g2 on g2.id = u.lag cross join lateral lag2_uke_sum(u.lag, wk) s
     where u.w = wk and u.step >= 1 and not s.ut and s.pts >= 20 and lag2_uke_kr(s.hold::numeric, u.step, s.pts) > 0
  on conflict (player_id, w) where step > 0 do nothing;
  for g in select distinct on (g2.reg) g2.id, g2.name, g2.reg, u.pts, u.act, u.step from lag2_uke u join lag2 g2 on g2.id = u.lag
            where u.w = wk and u.step >= 1 and g2.reg in ('nord', 'midt', 'vest', 'sor') order by g2.reg, u.pts desc, u.fyl desc, g2.id loop
    px := null; py := null;
    select m.player_id into f from lag2_members m where m.lag = g.id order by m.rank desc, m.at limit 1;
    select a2.x, a2.y into px, py from lag2_avtale a2 where a2.lag = g.id and a2.x is not null and a2.y is not null order by a2.at desc limit 1;
    if px is null or py is null then
      select n.x, n.y into px, py from news n join lag2_members m on m.player_id = n.player_id where m.lag = g.id order by n.at desc limit 1;
    end if;
    if px is null or py is null then px := (lag2_uke_xy(g.reg))[1]; py := (lag2_uke_xy(g.reg))[2]; end if;
    if f is not null then
      insert into news (player_id, gh, kind, x, y, boat, company, d)
        values (f, world_gh(), 'lagu', px, py, '', '', jsonb_build_object('lag', g.name, 'reg', g.reg, 'pts', g.pts, 'n', g.act, 'step', g.step));
    end if;
  end loop;
  update lag2_uke_w q set done_at = now() where q.w = wk;
  return true;
end $$;

-- the weeks that are over are closed, once each (this week, and the three before it), as it was
create or replace function public.lag2_uke_close(p_wait boolean default true) returns void language plpgsql security definer set search_path = public as $$
declare wk int;
begin
  for wk in select v.x from generate_series(lag2_w() - 3, lag2_w()) v(x) loop perform lag2_uke_close_w(wk, p_wait); end loop;
end $$;

-- the table of a season (one division, or all): while it runs the points are the sum of the weeks' league points as last counted and
-- the place is by points, then agreements filled, then the oldest lag; once closed it is the result as it was fixed
create or replace function public.lag2_liga_tab(sn int, p_div int default null) returns table(lag bigint, div int, pts int, fyl int, place int, mv int)
language sql stable security definer set search_path = public as $$
  select x.lag, x.div, x.pts, x.fyl,
         (case when x.place is not null then x.place else row_number() over (partition by x.div order by x.pts desc, x.fyl desc, x.born, x.lag) end)::int, x.mv::int
    from (select g.lag, g.div, g.place, g.mv, l2.at as born,
                 case when g.place is not null then g.pts else coalesce((select sum(u.lp) from lag2_uke u where u.lag = g.lag and u.w between 4 * sn and 4 * sn + 3), 0)::int end as pts,
                 case when g.place is not null then g.fyl else coalesce((select sum(u.fyl) from lag2_uke u where u.lag = g.lag and u.w between 4 * sn and 4 * sn + 3), 0)::int end as fyl
            from lag2_liga g join lag2 l2 on l2.id = g.lag where g.s = sn and (p_div is null or g.div = p_div)) x
$$;

-- each member's season in a lag: her points (the weeks that are closed as they were kept, also for one who has left; the weeks that run
-- as they stand now) and the hold of the week she gave most points in (the latest of them)
create or replace function public.lag2_liga_m(l bigint, sn int) returns table(player_id text, pts int, hold real, ut boolean)
language sql stable security definer set search_path = public as $$
  select x.player_id, sum(x.pts)::int, (array_agg(x.hold order by x.pts desc, x.w desc))[1]::real, cheat_out_world(x.player_id)
    from (select p.player_id, p.w, p.pts, p.hold from lag2_uke_p p where p.lag = l and p.w between 4 * sn and 4 * sn + 3
          union all
          select s.player_id, v.w, s.pts, s.hold from generate_series(4 * sn, least(4 * sn + 3, lag2_w())) v(w) cross join lateral lag2_uke_sum(l, v.w) s
           where not s.ut and not exists (select 1 from lag2_uke_w q where q.w = v.w and q.done_at is not null)) x
   group by x.player_id
$$;

-- a lag's division and place now: {div, place, pts, s}, or null for a lag that is not in the league
create or replace function public.lag2_liga_place(l bigint) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('div', t.div, 'place', t.place, 'pts', t.pts, 's', g.s)
    from (select q.s, q.div from lag2_liga q where q.lag = l and q.s <= lag2_liga_s(lag2_w()) order by q.s desc limit 1) g
   cross join lateral lag2_liga_tab(g.s, g.div) t where t.lag = l
$$;

-- one season closed, once: its four weeks closed first, the result fixed, the three best of each division up and the three last down,
-- the prizes written down, the winners of the three highest divisions told to Kystposten, and the next season's divisions written
-- (holes filled from below). true when it is closed now or was before
create or replace function public.lag2_liga_close_s(sn int, p_wait boolean) returns boolean language plpgsql security definer set search_path = public as $$
declare wk int; nd int; g record; f text; px real; py real;
begin
  if now() < lag2_w_to(4 * sn + 3) then return false; end if;
  if exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null) then return true; end if;
  for wk in select v.x from generate_series(4 * sn, 4 * sn + 3) v(x) loop
    if not lag2_uke_close_w(wk, p_wait) then return false; end if;
  end loop;
  if p_wait then perform pg_advisory_xact_lock(7203, sn);
  elsif not pg_try_advisory_xact_lock(7203, sn) then return false; end if;
  if exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null) then return true; end if;
  update lag2_liga q set pts = t.pts, fyl = t.fyl, place = t.place from lag2_liga_tab(sn) t where q.lag = t.lag and q.s = sn and q.place is null;
  select max(q.div) into nd from lag2_liga q where q.s = sn;
  -- (up: a place among the three first, with points, not from the top division. Down: among the three last, not from the lowest
  -- division, and never one of the three first of a division that has become small)
  update lag2_liga q set mv = case when q.div > 1 and q.place <= 3 and q.pts > 0 then 1
                                   when q.div < nd and q.place > 3 and q.place > (select count(*) from lag2_liga z where z.s = sn and z.div = q.div) - 3 then -1 else 0 end
   where q.s = sn;
  insert into lag2_pay (avtale, player_id, kr, port, sp, w, pct, name, step, liga, div, plass)
    select null, m.player_id, lag2_liga_kr(m.hold::numeric, q.place, m.pts), '', '', 4 * sn + 3, 0, g2.name, 0, sn, q.div, q.place
      from lag2_liga q join lag2 g2 on g2.id = q.lag cross join lateral lag2_liga_m(q.lag, sn) m
     where q.s = sn and q.place <= lag2_liga_prizes((select count(*)::int from lag2_liga z where z.s = sn and z.div = q.div)) and q.pts > 0 and not m.ut and lag2_liga_kr(m.hold::numeric, q.place, m.pts) > 0
     order by lag2_liga_kr(m.hold::numeric, q.place, m.pts) desc
  on conflict (player_id, liga) where liga is not null do nothing;
  for g in select g2.id, g2.name, g2.reg, q.div, q.pts from lag2_liga q join lag2 g2 on g2.id = q.lag where q.s = sn and q.place = 1 and q.pts > 0 and q.div <= 3 order by q.div loop
    px := null; py := null;
    select m.player_id into f from lag2_members m where m.lag = g.id order by m.rank desc, m.at limit 1;
    select a.x, a.y into px, py from lag2_avtale a where a.lag = g.id and a.x is not null and a.y is not null order by a.at desc limit 1;
    if px is null or py is null then px := (lag2_uke_xy(g.reg))[1]; py := (lag2_uke_xy(g.reg))[2]; end if;
    if f is not null then
      insert into news (player_id, gh, kind, x, y, boat, company, d)
        values (f, world_gh(), 'ligs', px, py, '', '', jsonb_build_object('lag', g.name, 'div', g.div, 'pts', g.pts, 's', sn));
    end if;
  end loop;
  -- (the next season: each lag in its new division, and twenty in each from the top. Where a division has a hole the first of the one
  -- below move up: those sent down into it first, then those who stayed, by their place)
  insert into lag2_liga (lag, s, div)
    select q.lag, sn + 1, ceil(row_number() over (order by q.div - q.mv, q.div, q.place, q.lag) / 20.0)::int from lag2_liga q where q.s = sn
  on conflict (lag, s) do nothing;
  -- (up or down is what happened: one sent down who filled a hole in her own division stayed)
  update lag2_liga q set mv = sign(q.div - n.div)::smallint from lag2_liga n where q.s = sn and n.s = sn + 1 and n.lag = q.lag;
  insert into lag2_liga_s (s, done_at) values (sn, now()) on conflict (s) do update set done_at = now() where lag2_liga_s.done_at is null;
  return true;
end $$;

-- the weeks and the seasons that are over are closed: the weeks as before, then every season with lags in it that is over and not
-- closed, the oldest first. Each part by itself: a season that cannot be closed now never undoes the weeks' closing, and is said in
-- the server's log (the independent control 07.12.2026). For the game's calls (they do not wait: p_wait false) and the job each hour
create or replace function public.lag2_liga_close(p_wait boolean default true) returns void language plpgsql security definer set search_path = public as $$
declare sn int; i int := 0; okk boolean;
begin
  begin perform lag2_uke_close(p_wait); exception when others then raise warning 'lag2_uke_close: %', sqlerrm; end;
  loop
    select min(g.s) into sn from lag2_liga g
     where g.s >= lag2_liga_s(lag2_w()) - 13 and now() >= lag2_w_to(4 * g.s + 3) and not exists (select 1 from lag2_liga_s q where q.s = g.s and q.done_at is not null);
    exit when sn is null or i >= 13;
    begin okk := lag2_liga_close_s(sn, p_wait); exception when others then okk := false; raise warning 'lag2_liga_close_s(%): %', sn, sqlerrm; end;
    exit when not okk;
    i := i + 1;
  end loop;
end $$;

-- the lag's agreements whose week is over are closed, and the week itself (20261207235000_lag2_uke.sql), as it was: the week's closing
-- keeps her points (lag2_uke_p), so the season's prize finds one who leaves, and the season itself is not closed inside her call
create or replace function public.lag2_avtale_close(l bigint) returns void language plpgsql security definer set search_path = public as $$
declare a record;
begin
  for a in select q.id from lag2_avtale q where q.lag = l and q.done_at is null and now() >= lag2_w_to(q.w) order by q.w, q.id loop perform lag2_avtale_tick(a.id); end loop;
  begin perform lag2_uke_close(true); exception when others then null; end;
end $$;

-- my lag's agreements and my bonus to fetch (20261207235000_lag2_uke.sql), as it was, with the league: liga, div and place on a row of
-- due that is a prize of the league, and liga: {div, place, pts, s} for my lag when it is in the league
create or replace function public.lag2_avtale_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; wk int := lag2_w(); a record; due jsonb; uk jsonb; tot int; me jsonb; fx record;
begin
  if p is null then return null; end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is not null then   -- (her own lag first, the week after: the lag's lock before the week's, as when one leaves)
    for a in select q.id from lag2_avtale q where q.lag = l and q.w >= wk - 4 and q.done_at is null order by q.w, q.id loop perform lag2_avtale_tick(a.id); end loop;
    perform lag2_avtale_auto(l, now());
  end if;
  -- (the weeks and the seasons that are over, and every lag at most each fifth minute so the lag's place stands against the others';
  -- neither waits for another caller, and neither may stop this answer)
  begin perform lag2_liga_close(false); exception when others then null; end;
  begin perform lag2_uke_all(wk); if l is not null then perform lag2_uke_count(l, wk); end if; exception when others then null; end;
  due := coalesce((select jsonb_agg(jsonb_build_object('id', y.id, 'port', y.port, 'sp', y.sp, 'w', y.w, 'pct', y.pct, 'kr', y.kr, 'name', y.name, 'step', y.step)
                                    || case when y.liga is not null then jsonb_build_object('liga', y.liga, 'div', y.div, 'place', y.plass) else '{}'::jsonb end order by y.at)
    from (select * from lag2_pay z where z.player_id = p and z.got_at is null order by z.at limit 20) y), '[]'::jsonb);
  if l is null then return jsonb_build_object('lag', false, 'due', due); end if;
  -- (a marked account counts in no sum and shows 0 points to the others, as one who has not landed; she sees her own)
  select coalesce(sum(s.pts) filter (where not s.ut), 0)::int,
         coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || s.player_id), 10), 'pts', case when s.ut and s.player_id <> p then 0 else s.pts end)), '[]'::jsonb),
         (select jsonb_build_object('kg', round(s2.kg), 'hold', s2.hold, 'pts', s2.pts,
                   'kr', jsonb_build_array(lag2_uke_kr(s2.hold::numeric, 1, s2.pts), lag2_uke_kr(s2.hold::numeric, 2, s2.pts), lag2_uke_kr(s2.hold::numeric, 3, s2.pts)))
            from lag2_uke_sum(l, wk) s2 where s2.player_id = p)
    into tot, uk, me from lag2_uke_sum(l, wk) s;
  select u.pts, u.n, u.done_at into fx from lag2_uke u where u.lag = l and u.w = wk;
  if fx.done_at is not null then tot := fx.pts; end if;   -- (the week is over: the result as it was fixed)
  uk := jsonb_build_object('pts', tot, 'step', lag2_uke_step(tot), 'n', fx.n, 'done', fx.done_at is not null,
    'steps', jsonb_build_array(300, 800, 1500), 'min', 20, 'loads', 5, 'members', uk, 'me', me,
    'place', case when tot > 0 then (select 1 + count(*) from lag2_uke u where u.w = wk and u.pts > tot) end,
    'of', (select count(*) from lag2_uke u where u.w = wk and u.pts > 0),
    'prev', (select jsonb_build_object('pts', u.pts, 'step', u.step) from lag2_uke u where u.lag = l and u.w = wk - 1 and u.done_at is not null));
  return jsonb_build_object('lag', true, 'due', due, 'uke', uk, 'liga', lag2_liga_place(l), 'w', wk, 'from', round(extract(epoch from lag2_w_from(wk))), 'to', round(extract(epoch from lag2_w_to(wk))), 'now', round(extract(epoch from now())),
    'gh', extract(epoch from (lag2_w_from(wk) - timestamptz '2026-10-05 15:00:00+00')) * 6 / 3600,
    'rank', r, 'left', greatest(0, 3 - (select count(*) from lag2_avtale q where q.lag = l and q.w = wk)), 'open', now() < lag2_w_to(wk),
    'cur', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'port', q.port, 'sp', q.sp, 'size', q.size, 'kg', q.kg, 'pct', q.pct, 'min', lag2_avt_min(q.kg), 'auto', q.auto, 'hit', q.hit_at is not null,
        'got', coalesce(q.done_kg, (select round(coalesce(sum(s.kg), 0)) from lag2_avtale_sum(q.id) s)),
        'n', coalesce(q.done_n, (select count(*) from lag2_avtale_sum(q.id) s where s.kg >= lag2_avt_min(q.kg))),
        'me_kg', (select round(coalesce(sum(s.kg), 0)) from lag2_avtale_sum(q.id) s where s.player_id = p),
        'me_kr', (select round(coalesce(sum(s.kr), 0)) from lag2_avtale_sum(q.id) s where s.player_id = p)) order by q.at)
      from lag2_avtale q where q.lag = l and q.w = wk), '[]'::jsonb),
    'prev', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'port', q.port, 'sp', q.sp, 'size', q.size, 'kg', q.kg, 'pct', q.pct, 'got', q.done_kg, 'n', q.done_n,
        'f', lag2_avtale_f(q.done_kg, q.done_n, q.kg)) order by q.at)
      from lag2_avtale q where q.lag = l and q.w = wk - 1 and q.done_at is not null), '[]'::jsonb),
    'wishes', coalesce((select jsonb_agg(jsonb_build_object('port', v.port, 'sp', v.sp, 'size', v.size, 'n', v.n, 'mine', v.mine) order by v.n desc)
      from (select h.port, h.sp, h.size, count(*) as n, bool_or(h.player_id = p) as mine from lag2_wish h where h.lag = l and h.w = wk group by h.port, h.sp, h.size) v), '[]'::jsonb),
    'ports', coalesce((select jsonb_agg(jsonb_build_object('port', v.port, 'kg', round(v.kg)) order by v.kg desc)
      from (select d.port, sum(d.kg) as kg from landings d join lag2_members m on m.player_id = d.player_id
             where m.lag = l and d.at > now() - interval '14 days' and d.port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$' group by d.port order by 2 desc limit 6) v), '[]'::jsonb));
end $$;

-- the league, for anyone signed in: one division's table (p_div; else my lag's, else the first):
-- {s, w, wn (the week of the season, 1–4), from, to, now, open (the season runs), done (it is closed), divs (how many divisions),
--  div, n (lags in it), size:20, up:3, down:3, hours:[2, 1, 0.5], min:20, full:400, prizes (the places that give a prize: one for each three lags),
--  rows:[{place, id, name, col, pts, fyl, wk:[the league points of each week], mine, mv (1 up, -1 down, when closed)}],
--  my:{div, place, pts, prizes (the prize places of my own division)} (my lag, when it is in the league), me:{pts, hold, kr:[my prize at place 1, 2 and 3 with the points I have now]},
--  prev:{s, div, place, pts, mv} (my lag's last season, when closed)}. The lags' names only, no players
create or replace function public.lag2_liga_get(p_div int default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); wk int := lag2_w(); sn int := lag2_liga_s(lag2_w()); l bigint; my jsonb; d int; nd int; me jsonb;
begin
  if p is null then return null; end if;
  begin perform lag2_liga_close(false); exception when others then null; end;
  begin perform lag2_uke_all(wk); exception when others then null; end;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is not null then
    select jsonb_build_object('div', t.div, 'place', t.place, 'pts', t.pts, 'prizes', lag2_liga_prizes((select count(*)::int from lag2_liga z where z.s = sn and z.div = g.div))) into my from lag2_liga g cross join lateral lag2_liga_tab(sn, g.div) t where g.lag = l and g.s = sn and t.lag = l;
    select jsonb_build_object('pts', m.pts, 'hold', m.hold, 'kr', jsonb_build_array(lag2_liga_kr(m.hold::numeric, 1, m.pts), lag2_liga_kr(m.hold::numeric, 2, m.pts), lag2_liga_kr(m.hold::numeric, 3, m.pts)))
      into me from lag2_liga_m(l, sn) m where m.player_id = p;
  end if;
  select coalesce(max(g.div), 0) into nd from lag2_liga g where g.s = sn;
  d := least(greatest(coalesce(p_div, (my ->> 'div')::int, 1), 1), greatest(nd, 1));
  return jsonb_build_object('s', sn, 'w', wk, 'wn', wk - 4 * sn + 1, 'from', round(extract(epoch from lag2_w_from(4 * sn))), 'to', round(extract(epoch from lag2_w_to(4 * sn + 3))), 'now', round(extract(epoch from now())),
    'open', now() < lag2_w_to(4 * sn + 3), 'done', exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null),
    'divs', nd, 'div', d, 'n', (select count(*) from lag2_liga g where g.s = sn and g.div = d),
    'size', 20, 'up', 3, 'down', 3, 'hours', jsonb_build_array(2, 1, 0.5), 'min', 20, 'full', 400,
    'prizes', lag2_liga_prizes((select count(*)::int from lag2_liga g where g.s = sn and g.div = d)), 'my', my, 'me', me,
    'rows', coalesce((select jsonb_agg(jsonb_build_object('place', t.place, 'id', g.id, 'name', g.name, 'col', g.col, 'pts', t.pts, 'fyl', t.fyl, 'mv', t.mv, 'mine', coalesce(g.id = l, false),
                 'wk', (select jsonb_agg(coalesce((select u.lp from lag2_uke u where u.lag = g.id and u.w = v.w), 0) order by v.w) from generate_series(4 * sn, 4 * sn + 3) v(w))) order by t.place)
       from lag2_liga_tab(sn, d) t join lag2 g on g.id = t.lag), '[]'::jsonb),
    'prev', (select jsonb_build_object('s', q.s, 'div', q.div, 'place', q.place, 'pts', q.pts, 'mv', q.mv) from lag2_liga q where q.lag = l and q.s = sn - 1 and q.place is not null));
end $$;

-- the lag of each player asked for (20261207235000_lag2_uke.sql), as it was, with the lag's division and place in the league (liga)
create or replace function public.lag2_of(p_ids text[]) returns jsonb
language sql stable security definer set search_path = public as $$
  with q as (select left(md5('dsb' || m.player_id), 10) as h, g.id, g.name, g.col, g.mode,
                    (select 1 + (select count(*) from lag2_uke u2 where u2.w = u.w and u2.pts > u.pts) from lag2_uke u where u.lag = g.id and u.w = lag2_w() and u.pts > 0) as place
               from lag2_members m join lag2 g on g.id = m.lag
              where pid() is not null and left(md5('dsb' || m.player_id), 10) = any((coalesce(p_ids, '{}'::text[]))[1:50])),
       lg as (select d.id, lag2_liga_place(d.id) as liga from (select distinct q.id from q) d)   -- (once for each lag, not for each boat)
  select coalesce(jsonb_object_agg(q.h, jsonb_build_object('id', q.id, 'name', q.name, 'col', q.col, 'mode', q.mode, 'place', q.place, 'liga', lg.liga)), '{}'::jsonb)
    from q join lg on lg.id = q.id
$$;

-- the plant's board (20261207230000_lag2_avtale.sql), as it was, with each lag's division and place in the league (liga)
create or replace function public.lag2_mottak_top(p_port text) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', v.id, 'name', v.name, 'col', v.col, 'kg', round(v.kg), 'n', v.n, 'liga', lag2_liga_place(v.id),
           'mine', exists (select 1 from lag2_members m where m.player_id = pid() and m.lag = v.id)) order by v.kg desc), '[]'::jsonb)
    from (select g.id, g.name, g.col, sum(coalesce(l.kgc, least(l.kg, 60000))) as kg, count(distinct l.player_id) as n
            from landings l join lag2_members m on m.player_id = l.player_id and l.at >= m.at join lag2 g on g.id = m.lag
           where pid() is not null and l.port = p_port and l.at >= lag2_w_from(lag2_w()) and not cheat_out(l.player_id)
           group by g.id order by 4 desc limit 5) v
$$;

-- the leaderboard of the lags (20261207235000_lag2_uke.sql), as it was, with each lag's division (div) and the seasons closed first
create or replace function public.lag2_top(p_w int default 0, p_reg text default '') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); wk int := lag2_w() + case when p_w = -1 then -1 else 0 end; mine bigint;
  rg text := case when p_reg in ('nord', 'midt', 'vest', 'sor') then p_reg else '' end;
begin
  if p is null then return null; end if;
  begin perform lag2_liga_close(false); exception when others then null; end;
  begin if wk = lag2_w() then perform lag2_uke_all(wk); end if; exception when others then null; end;
  select m.lag into mine from lag2_members m where m.player_id = p;
  return jsonb_build_object('w', wk, 'reg', rg,
    'n', (select count(*) from lag2_uke u join lag2 g on g.id = u.lag where u.w = wk and u.pts > 0 and (rg = '' or g.reg = rg)),
    'rows', coalesce((select jsonb_agg(jsonb_build_object('place', x.place, 'id', x.id, 'name', x.name, 'col', x.col, 'reg', x.reg, 'pts', x.pts, 'm', x.act,
                                 'fyl', (select count(*) from lag2_avtale a where a.lag = x.id and a.w = wk and a.hit_at is not null),
                                 'div', (select q.div from lag2_liga q where q.lag = x.id and q.s <= lag2_liga_s(lag2_w()) order by q.s desc limit 1),
                                 'step', x.step, 'mine', coalesce(x.id = mine, false)) order by x.place, x.fyl desc, x.id)
      from (select g.id, g.name, g.col, g.reg, u.pts, u.act, u.fyl, u.step, rank() over (order by u.pts desc) as place, row_number() over (order by u.pts desc, u.fyl desc, g.id) as rn
              from lag2_uke u join lag2 g on g.id = u.lag where u.w = wk and u.pts > 0 and (rg = '' or g.reg = rg)) x
     where x.rn <= 30 or coalesce(x.id = mine, false)), '[]'::jsonb));
end $$;

-- the admin's weeks of the agreements (20261207235000_lag2_uke.sql), as it was, but the bonus is the agreements' own (step 0 and no
-- season): the prizes of the league stand in admin_lag2_liga
create or replace function public.admin_lag2_avtale(p_weeks int default 8) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare wk int := lag2_w();
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('w', g.w, 'from', lag2_w_from(g.w),
      'signed', (select count(*) from lag2_avtale a where a.w = g.w), 'auto', (select count(*) from lag2_avtale a where a.w = g.w and a.auto),
      'size', (select jsonb_build_array(count(*) filter (where a.size = 1), count(*) filter (where a.size = 2), count(*) filter (where a.size = 3)) from lag2_avtale a where a.w = g.w),
      'filled', (select count(*) from lag2_avtale a where a.w = g.w and (a.hit_at is not null or lag2_avtale_f(a.done_kg, a.done_n, a.kg) = 1)),
      'half', (select count(*) from lag2_avtale a where a.w = g.w and lag2_avtale_f(a.done_kg, a.done_n, a.kg) = 0.5),
      'lags', (select count(distinct a.lag) from lag2_avtale a where a.w = g.w),
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step = 0 and y.liga is null),
      'fetched', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step = 0 and y.liga is null and y.got_at is not null),
      'landed', (select round(coalesce(sum(l.kr), 0)) from landings l where l.at >= lag2_w_from(g.w) and l.at < lag2_w_from(g.w + 1))) order by g.w desc)
    from generate_series(wk - least(greatest(coalesce(p_weeks, 8), 1), 26) + 1, wk) g(w)), '[]'::jsonb);
end $$;

-- the admin: the seasons of the league: the lags and the divisions, the lags that had league points in all four weeks, those that went
-- up and down, and the prizes written down and fetched
create or replace function public.admin_lag2_liga(p_seasons int default 6) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare sn int := lag2_liga_s(lag2_w());
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('s', g.s, 'from', lag2_w_from(4 * g.s), 'done', exists (select 1 from lag2_liga_s q where q.s = g.s and q.done_at is not null),
      'late', now() >= lag2_w_to(4 * g.s + 3) + interval '2 hours' and exists (select 1 from lag2_liga q where q.s = g.s) and not exists (select 1 from lag2_liga_s q where q.s = g.s and q.done_at is not null),   -- (over, with lags in it, and not closed: the job has failed)
      'lags', (select count(*) from lag2_liga q where q.s = g.s), 'divs', (select coalesce(max(q.div), 0) from lag2_liga q where q.s = g.s),
      'all4', (select count(*) from lag2_liga q where q.s = g.s and (select count(*) from lag2_uke u where u.lag = q.lag and u.w between 4 * g.s and 4 * g.s + 3 and u.lp > 0) = 4),
      'up', (select count(*) from lag2_liga q where q.s = g.s and q.mv = 1), 'down', (select count(*) from lag2_liga q where q.s = g.s and q.mv = -1),
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.liga = g.s), 'fetched', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.liga = g.s and y.got_at is not null)) order by g.s desc)
    from generate_series(sn - least(greatest(coalesce(p_seasons, 6), 1), 13) + 1, sn) g(s)), '[]'::jsonb);
end $$;

revoke all on function public.lag2_liga_s(int), public.lag2_liga_pts(int, int, int, int), public.lag2_liga_hours(int), public.lag2_liga_kr(numeric, int, int), public.lag2_liga_prizes(int), public.lag2_liga_enter(bigint, int),
  public.lag2_uke_count(bigint, int), public.lag2_uke_close_w(int, boolean), public.lag2_uke_close(boolean), public.lag2_liga_tab(int, int), public.lag2_liga_m(bigint, int), public.lag2_liga_place(bigint),
  public.lag2_liga_close_s(int, boolean), public.lag2_liga_close(boolean), public.lag2_avtale_close(bigint) from public, anon, authenticated;
revoke all on function public.lag2_avtale_get(), public.lag2_liga_get(int), public.lag2_of(text[]), public.lag2_mottak_top(text), public.lag2_top(int, text), public.admin_lag2_avtale(int), public.admin_lag2_liga(int) from public, anon, authenticated;
grant execute on function public.lag2_avtale_get(), public.lag2_liga_get(int), public.lag2_of(text[]), public.lag2_mottak_top(text), public.lag2_top(int, text), public.admin_lag2_avtale(int), public.admin_lag2_liga(int) to authenticated;

-- ---------- closed with no game open: each hour (as the channel's job, 20261208000000_lag2_kanal.sql) ----------
do $$ begin
  create extension if not exists pg_cron;
  perform cron.unschedule('dsb-lag2-liga') where exists (select 1 from cron.job where jobname = 'dsb-lag2-liga');
  perform cron.schedule('dsb-lag2-liga', '7 * * * *', $c$ select public.lag2_liga_close(false); $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
