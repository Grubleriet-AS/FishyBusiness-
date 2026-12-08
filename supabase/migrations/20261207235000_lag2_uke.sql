-- Fiskarlag 2, FL4 (steg 201; docs/planer/fiskarlag-2.md): the lag's week and the leaderboard of the lags.
--
-- Each member gives the lag points for what she lands in the week (Monday 06:00 to Sunday 20:00, lag2_w), anywhere on the coast,
-- measured against her own boat: 1 point for each per cent of five full holds, at most 100 a member. A small boat and a trawler
-- that both land five full holds give the same. The lag's points are the sum, and there are three steps (300, 800 and 1 500). No
-- member pulls the lag down: one who has not landed gives 0.
--
-- Measured first (production, the last seven days, 07.12.2026, numbers only): 838 players with landings; in holds of their own boat
-- the quartiles were 1.0, 1.4 and 5.7 (p90 11.5), and 226 landed five holds or more. A typical member gives about 50 points, so three
-- fully active members reach the first step, about sixteen typical ones the second, and a full lag of thirty the third.
--
-- When the week is over the lag's result is fixed, and each member with 20 points or more gets a prize for the step the lag reached:
-- a share of what her boat earns in an hour (the missions' curve, TUR.rate0 and turCapOf in core/09g-turer.js), in step with her own
-- points. It is written down in lag2_pay (step > 0), so it is fetched in two steps, has no time limit, follows her out of the lag and
-- is known to the check of the kroner exactly as the bonus of an agreement is (20261207230000_lag2_avtale.sql).
--
-- Only additions: a column and an index on lag2_pay, three tables, new functions, a kind of news, and new bodies with the same
-- signature and the same answer plus new fields for lag2_avtale_get (uke, and step on each row of due), lag2_avtale_close (closes the
-- week too) and lag2_of (the lag's place this week). Nothing a released game calls is taken away.

alter table public.lag2_pay add column if not exists step int not null default 0;   -- 0: the bonus of an agreement; 1–3: the prize of the lag's week
create unique index if not exists lag2_pay_uke on public.lag2_pay (player_id, w) where step > 0;

-- a lag's week: the points as last counted (at), and fixed when the week is over (done_at)
create table if not exists public.lag2_uke (
  lag bigint not null references public.lag2(id) on delete cascade,
  w int not null,
  pts int not null default 0,       -- the members' points, at most 100 each
  n int not null default 0,         -- members with 20 points or more (they get the prize)
  act int not null default 0,       -- members who have landed
  fyl int not null default 0,       -- agreements filled
  step int not null default 0,
  at timestamptz not null default now(),
  done_at timestamptz,
  primary key (lag, w)
);
create index if not exists lag2_uke_w_pts on public.lag2_uke (w, pts desc);
alter table public.lag2_uke enable row level security;
revoke all on public.lag2_uke from anon, authenticated;

-- a week: when every lag was last counted (for the leaderboard), and when the week was closed (the prizes written, Kystposten told)
create table if not exists public.lag2_uke_w (w int primary key, all_at timestamptz, done_at timestamptz);
alter table public.lag2_uke_w enable row level security;
revoke all on public.lag2_uke_w from anon, authenticated;

-- Kystposten's kinds, with 'lagu' (the fiskarlag of the week in a part of the coast)
alter table public.news drop constraint if exists news_kind_check;
alter table public.news add constraint news_kind_check check (kind in ('boat', 'name', 'aground', 'rescue', 'salv', 'foto', 'fish', 'fs', 'ach', 'as', 'tur', 'kvote', 'lag', 'kv', 'sos', 'lop', 'avt', 'lagu'));

-- the rule, the same numbers as LAG_UKE in core/09r-lag.js (tests/unit/lag.test.mjs reads the four functions below).
-- Points: 1 for each per cent of 5 holds, at most 100; a hold counts as 500 kg at the least
create or replace function public.lag2_uke_pts(p_kg numeric, p_hold numeric) returns int language sql immutable set search_path = '' as $$
  select least(100, floor(greatest(coalesce(p_kg, 0), 0) * 100 / (5 * greatest(coalesce(p_hold, 0), 500))))::int
$$;
create or replace function public.lag2_uke_step(p_pts int) returns int language sql immutable set search_path = '' as $$
  select case when p_pts >= 1500 then 3 when p_pts >= 800 then 2 when p_pts >= 300 then 1 else 0 end
$$;
-- the hours of her boat's earnings a member with 100 points gets for the step the lag reached
create or replace function public.lag2_uke_hours(p_step int) returns numeric language sql immutable set search_path = '' as $$
  select case p_step when 1 then 0.25 when 2 then 0.5 when 3 then 1.0 else 0 end
$$;
-- the prize: what the boat earns in an hour (9000 kr at 350 kg of hold, to the power of 0.6), times the step's hours, in step with the
-- member's own points; nothing under 20 points; to the nearest 100 kr
create or replace function public.lag2_uke_kr(p_hold numeric, p_step int, p_pts int) returns bigint language sql immutable set search_path = '' as $$
  select case when coalesce(p_pts, 0) < 20 then 0 else
    (round(9000 * power(greatest(100, coalesce(p_hold, 0))::double precision / 350, 0.6) * public.lag2_uke_hours(p_step)::double precision * least(p_pts, 100) / 100 / 100) * 100)::bigint end
$$;

-- the hold a member is measured against: the largest of the boats her company has (as the cap of a landing follows the boat,
-- land_capp in 20261130120000_cheat_shared.sql), 500 kg at the least
create or replace function public.lag2_uke_hold(p text) returns real language sql stable security definer set search_path = public as $$
  select greatest(coalesce((select max(v.hold) from cheat_vt v where v.vtype in (
    select left(e, 16) from saves s, jsonb_array_elements_text(case when cheat_sum_ok(s.summary) then s.summary -> 'types' else '[]'::jsonb end) e
     where s.player_id = lag2_uke_hold.p)), 0), 500)::real
$$;

-- the hold a member is measured against in a week, fixed the first time she is counted in it: a larger boat bought in the middle of
-- the week does not lower the points she has given (the independent control 07.12.2026)
create table if not exists public.lag2_uke_m (
  player_id text not null references public.players(id) on delete cascade,
  w int not null,
  hold real not null,
  primary key (player_id, w)
);
alter table public.lag2_uke_m enable row level security;
revoke all on public.lag2_uke_m from anon, authenticated;

-- each member's week, of one lag or (l null) of every lag: the kilos she has landed inside the week and after she joined the lag (as
-- the leaderboards count them), her hold and her points. Guests are not in it; ut marks an account that is out of what is shared
-- (cheat_out_world): it counts in no sum, but she sees her own points as before
create or replace function public.lag2_uke_sum(l bigint, wk int) returns table(lag bigint, player_id text, kg numeric, hold real, pts int, ut boolean)
language sql stable security definer set search_path = public as $$
  select m.lag, m.player_id, k.kg, h.hold, lag2_uke_pts(k.kg, h.hold::numeric), cheat_out_world(m.player_id)
    from lag2_members m join players pl on pl.id = m.player_id and not pl.guest
   cross join lateral (select coalesce(sum(coalesce(d.kgc, least(d.kg, 60000))), 0)::numeric as kg from landings d
                        where d.player_id = m.player_id and d.at >= greatest(lag2_w_from(wk), m.at) and d.at < lag2_w_to(wk)) k
   cross join lateral (select coalesce((select q.hold from lag2_uke_m q where q.player_id = m.player_id and q.w = wk), lag2_uke_hold(m.player_id)) as hold) h
   where (l is null or m.lag = l)
$$;

-- a lag's week (l null: every lag's, in one statement) counted again: the members' holds fixed for the week where they are not, and
-- the sums kept. Nothing changes once the week is fixed
create or replace function public.lag2_uke_count(l bigint, wk int) returns void language plpgsql security definer set search_path = public as $$
begin
  insert into lag2_uke_m (player_id, w, hold)
    select m.player_id, wk, lag2_uke_hold(m.player_id) from lag2_members m
     where (l is null or m.lag = l) and not exists (select 1 from lag2_uke_m q where q.player_id = m.player_id and q.w = wk)
  on conflict (player_id, w) do nothing;
  insert into lag2_uke (lag, w, pts, n, act, fyl, step, at)
    select s.lag, wk, coalesce(sum(s.pts) filter (where not s.ut), 0)::int, count(*) filter (where s.pts >= 20 and not s.ut), count(*) filter (where s.pts > 0 and not s.ut),
           (select count(*) from lag2_avtale a where a.lag = s.lag and a.w = wk and a.hit_at is not null), lag2_uke_step(coalesce(sum(s.pts) filter (where not s.ut), 0)::int), now()
      from lag2_uke_sum(l, wk) s join lag2 g on g.id = s.lag group by s.lag
  on conflict (lag, w) do update set pts = excluded.pts, n = excluded.n, act = excluded.act, fyl = excluded.fyl, step = excluded.step, at = excluded.at
    where lag2_uke.done_at is null;
end $$;

-- every lag counted for the leaderboard, at most every five minutes. One caller counts; the others do not wait for her, they read
-- what stands (skip locked). A lag that ends while it is counted is left for the next time
create or replace function public.lag2_uke_all(wk int, force boolean default false) returns void language plpgsql security definer set search_path = public as $$
declare r lag2_uke_w;
begin
  insert into lag2_uke_w (w) values (wk) on conflict (w) do nothing;
  select * into r from lag2_uke_w q where q.w = wk for update skip locked;
  if not found or r.done_at is not null or (not force and r.all_at is not null and r.all_at > now() - interval '5 minutes') then return; end if;
  begin perform lag2_uke_count(null, wk); exception when foreign_key_violation then return; end;
  update lag2_uke_w q set all_at = now() where q.w = wk;
end $$;

-- where Kystposten puts the story of a part of the coast when the lag has no place of its own (the game's frame, km: Tromsø,
-- Trondheim, Bergen, Kristiansand)
create or replace function public.lag2_uke_xy(p_reg text) returns real[] language sql immutable set search_path = '' as $$
  select case p_reg when 'nord' then array[903, 319]::real[] when 'midt' then array[521, 1009]::real[] when 'vest' then array[218, 1320]::real[] else array[339, 1585]::real[] end
$$;

-- the weeks that are over are closed, once each (this week, and the three before it if nobody asked in them): every lag counted a last
-- time and fixed, each member's prize written down, and the best lag of each part of the coast told to Kystposten (at the plant of its
-- latest agreement, where a member last made the news, or the part's own town). p_wait: wait for another who is closing (one who
-- leaves the lag must have her prize written first); else go on and read what stands
create or replace function public.lag2_uke_close(p_wait boolean default true) returns void language plpgsql security definer set search_path = public as $$
declare wk int; r lag2_uke_w; g record; f text; px real; py real;
begin
  for wk in select v.x from generate_series(lag2_w() - 3, lag2_w()) v(x) loop
    continue when now() < lag2_w_to(wk);
    continue when exists (select 1 from lag2_uke_w q where q.w = wk and q.done_at is not null);
    insert into lag2_uke_w (w) values (wk) on conflict (w) do nothing;
    if p_wait then select * into r from lag2_uke_w q where q.w = wk for update;
    else select * into r from lag2_uke_w q where q.w = wk for update skip locked; end if;
    continue when not found or r.done_at is not null;
    perform lag2_uke_count(null, wk);
    update lag2_uke u set done_at = now() where u.w = wk and u.done_at is null;
    insert into lag2_pay (avtale, player_id, kr, port, sp, w, pct, name, step)
      select null, s.player_id, lag2_uke_kr(s.hold::numeric, u.step, s.pts), '', '', wk, 0, g2.name, u.step
        from lag2_uke u join lag2 g2 on g2.id = u.lag cross join lateral lag2_uke_sum(u.lag, wk) s
       where u.w = wk and u.step >= 1 and not s.ut and s.pts >= 20 and lag2_uke_kr(s.hold::numeric, u.step, s.pts) > 0
    on conflict (player_id, w) where step > 0 do nothing;
    for g in select distinct on (g2.reg) g2.id, g2.name, g2.reg, u.pts, u.act, u.step from lag2_uke u join lag2 g2 on g2.id = u.lag
              where u.w = wk and u.step >= 1 and g2.reg in ('nord', 'midt', 'vest', 'sor') order by g2.reg, u.pts desc, u.fyl desc, g2.id loop
      px := null; py := null;
      select m.player_id into f from lag2_members m where m.lag = g.id order by m.rank desc, m.at limit 1;
      select a.x, a.y into px, py from lag2_avtale a where a.lag = g.id and a.x is not null and a.y is not null order by a.at desc limit 1;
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
  end loop;
end $$;

-- the lag's agreements whose week is over are closed (20261207230000_lag2_avtale.sql), as it was, and the week itself: one who leaves
-- after the week is over has her prize written down first. (The lag's lock is taken before the week's, here and in lag2_avtale_get.
-- A week that cannot be closed now never stops her from leaving: the next who asks closes it)
create or replace function public.lag2_avtale_close(l bigint) returns void language plpgsql security definer set search_path = public as $$
declare a record;
begin
  for a in select q.id from lag2_avtale q where q.lag = l and q.done_at is null and now() >= lag2_w_to(q.w) loop perform lag2_avtale_tick(a.id); end loop;
  begin perform lag2_uke_close(true); exception when others then null; end;
end $$;

-- my lag's agreements and my bonus to fetch (20261207230000_lag2_avtale.sql), as it was, with the lag's week:
-- uke: {pts, step, n (members with 20 points or more), done (the week is over and the result fixed), steps:[300, 800, 1500], min:20, loads:5, place, of (the lags with points this
-- week), me:{kg, hold, pts, kr:[my prize at each step with the points I have now]}, members:[{id (the public one), pts}],
-- prev:{pts, step} (last week, when fixed)}, and step on each row of due (0: an agreement; 1–3: the prize of the lag's week)
create or replace function public.lag2_avtale_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; wk int := lag2_w(); a record; due jsonb; uk jsonb; tot int; me jsonb; fx record;
begin
  if p is null then return null; end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is not null then   -- (her own lag first, the week after: the lag's lock before the week's, as when one leaves)
    for a in select q.id from lag2_avtale q where q.lag = l and q.w >= wk - 4 and q.done_at is null loop perform lag2_avtale_tick(a.id); end loop;
    perform lag2_avtale_auto(l, now());
  end if;
  -- (the weeks that are over, and every lag at most each fifth minute so the lag's place stands against the others'; neither waits
  -- for another caller, and neither may stop this answer)
  begin perform lag2_uke_close(false); perform lag2_uke_all(wk); if l is not null then perform lag2_uke_count(l, wk); end if; exception when others then null; end;
  due := coalesce((select jsonb_agg(jsonb_build_object('id', y.id, 'port', y.port, 'sp', y.sp, 'w', y.w, 'pct', y.pct, 'kr', y.kr, 'name', y.name, 'step', y.step) order by y.at)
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
  return jsonb_build_object('lag', true, 'due', due, 'uke', uk, 'w', wk, 'from', round(extract(epoch from lag2_w_from(wk))), 'to', round(extract(epoch from lag2_w_to(wk))), 'now', round(extract(epoch from now())),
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

-- the leaderboard of the lags: this week (p_w 0) or the last (p_w -1), the whole coast or one part of it (nord, midt, vest, sor):
-- {w, reg, n (the lags with points), rows:[{place, id, name, col, reg, pts, m (members who landed), fyl (agreements filled), step,
-- mine}]}: the thirty first and my own; lags with the same points share a place, as on the lag's own card. For anyone signed in; the
-- lags' names only, no players
create or replace function public.lag2_top(p_w int default 0, p_reg text default '') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); wk int := lag2_w() + case when p_w = -1 then -1 else 0 end; mine bigint;
  rg text := case when p_reg in ('nord', 'midt', 'vest', 'sor') then p_reg else '' end;
begin
  if p is null then return null; end if;
  begin perform lag2_uke_close(false); if wk = lag2_w() then perform lag2_uke_all(wk); end if; exception when others then null; end;
  select m.lag into mine from lag2_members m where m.player_id = p;
  return jsonb_build_object('w', wk, 'reg', rg,
    'n', (select count(*) from lag2_uke u join lag2 g on g.id = u.lag where u.w = wk and u.pts > 0 and (rg = '' or g.reg = rg)),
    'rows', coalesce((select jsonb_agg(jsonb_build_object('place', x.place, 'id', x.id, 'name', x.name, 'col', x.col, 'reg', x.reg, 'pts', x.pts, 'm', x.act,
                                 'fyl', (select count(*) from lag2_avtale a where a.lag = x.id and a.w = wk and a.hit_at is not null),
                                 'step', x.step, 'mine', coalesce(x.id = mine, false)) order by x.place, x.fyl desc, x.id)
      from (select g.id, g.name, g.col, g.reg, u.pts, u.act, u.fyl, u.step, rank() over (order by u.pts desc) as place, row_number() over (order by u.pts desc, u.fyl desc, g.id) as rn
              from lag2_uke u join lag2 g on g.id = u.lag where u.w = wk and u.pts > 0 and (rg = '' or g.reg = rg)) x
     where x.rn <= 30 or coalesce(x.id = mine, false)), '[]'::jsonb));
end $$;

-- the lag of each player asked for (20261207200000_lag2.sql), as it was, with the lag's place this week (when it has points)
create or replace function public.lag2_of(p_ids text[]) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(q.h, jsonb_build_object('id', q.id, 'name', q.name, 'col', q.col, 'mode', q.mode, 'place', q.place)), '{}'::jsonb)
    from (select left(md5('dsb' || m.player_id), 10) as h, g.id, g.name, g.col, g.mode,
                 (select 1 + (select count(*) from lag2_uke u2 where u2.w = u.w and u2.pts > u.pts) from lag2_uke u where u.lag = g.id and u.w = lag2_w() and u.pts > 0) as place
            from lag2_members m join lag2 g on g.id = m.lag
           where pid() is not null and left(md5('dsb' || m.player_id), 10) = any((coalesce(p_ids, '{}'::text[]))[1:50])) q
$$;

-- the admin's weeks of the agreements (20261207230000_lag2_avtale.sql), as it was, but the bonus is the agreements' own (step 0):
-- the prizes of the lag's week stand in admin_lag2_uke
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
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step = 0), 'fetched', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step = 0 and y.got_at is not null),
      'landed', (select round(coalesce(sum(l.kr), 0)) from landings l where l.at >= lag2_w_from(g.w) and l.at < lag2_w_from(g.w + 1))) order by g.w desc)
    from generate_series(wk - least(greatest(coalesce(p_weeks, 8), 1), 26) + 1, wk) g(w)), '[]'::jsonb);
end $$;

-- the admin: the lags' weeks: how many lags had points, how many stood on each step, the members who landed and who had 20 points
-- or more, and the prizes written down and fetched
create or replace function public.admin_lag2_uke(p_weeks int default 8) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare wk int := lag2_w();
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('w', g.w, 'from', lag2_w_from(g.w), 'done', exists (select 1 from lag2_uke_w q where q.w = g.w and q.done_at is not null),
      'lags', (select count(*) from lag2_uke u where u.w = g.w and u.pts > 0),
      'steps', (select jsonb_build_array(count(*) filter (where u.step = 1), count(*) filter (where u.step = 2), count(*) filter (where u.step = 3)) from lag2_uke u where u.w = g.w),
      'act', (select coalesce(sum(u.act), 0) from lag2_uke u where u.w = g.w), 'n20', (select coalesce(sum(u.n), 0) from lag2_uke u where u.w = g.w),
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step > 0),
      'fetched', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step > 0 and y.got_at is not null)) order by g.w desc)
    from generate_series(wk - least(greatest(coalesce(p_weeks, 8), 1), 26) + 1, wk) g(w)), '[]'::jsonb);
end $$;

revoke all on function public.lag2_uke_pts(numeric, numeric), public.lag2_uke_step(int), public.lag2_uke_hours(int), public.lag2_uke_kr(numeric, int, int), public.lag2_uke_hold(text),
  public.lag2_uke_sum(bigint, int), public.lag2_uke_count(bigint, int), public.lag2_uke_all(int, boolean), public.lag2_uke_close(boolean), public.lag2_uke_xy(text), public.lag2_avtale_close(bigint) from public, anon, authenticated;
revoke all on function public.lag2_avtale_get(), public.lag2_top(int, text), public.lag2_of(text[]), public.admin_lag2_uke(int), public.admin_lag2_avtale(int) from public, anon, authenticated;
grant execute on function public.lag2_avtale_get(), public.lag2_top(int, text), public.lag2_of(text[]), public.admin_lag2_uke(int), public.admin_lag2_avtale(int) to authenticated;
