-- Fiskarlag 2, FL6 (steg 204; docs/planer/fiskarlag-2.md): the lag's standing (omdømme) with each fish plant, and «Fast leverandør».
--
--  * the standing (Jonas' choices 08.12.2026): a lag has a level from 1 to 5 with each plant, by the agreements it has filled there
--    (lag2_avtale.hit_at, ever; two a week at the most count, lag2_rep_n): 3, 8, 15 and 25 filled give level 2, 3, 4 and 5 (lag2_rep_at, lag2_rep_lvl). It is counted from the
--    agreements themselves, so nothing is stored that can sink: a lag that is away keeps its level, and an agreement that is not
--    filled takes nothing away. The size of the lag does not enter: three members or thirty get the same terms on the same level.
--  * the terms: one percentage point more bonus for each level from level 2, +4 at the most (lag2_rep_add), written on the agreement
--    when it is signed (lag2_avtale.pct), by the formann, the board or by itself: an agreement already signed is never changed.
--  * «Hovedleverandør»: a fourth size from level 3 at the plant, 60 tonnes of cod with 12 % (the other species by their price, as the
--    three first), 400 league points when filled (lag2_liga_pts4). Signing it under level 3 answers 'lvl'.
--  * «Fast leverandør»: the lag that filled most agreements with a plant in a season of the league (four weeks), in three of the
--    four weeks or more (the same number: most kilos on them, then the oldest lag), is the plant's fast leverandør the whole next
--    season (lag2_fast). It is written once for each closed season, by the job that closes the seasons with no game open
--    (lag2_liga_close, lag2_fast_close; lag2_liga_s.fast_at), and stands first on the plant's board (lag2_mottak_top: fast), for anyone.
--  * the game has the same numbers (LAG_REP and LAG_AVT in core/09r-lag.js; tests/unit/lag.test.mjs reads this file and holds the two
--    together).
--
-- Only additions: a column, a table, two checks widened (size 1–4 where it was 1–3), new functions, and new bodies with the same
-- signature and the same answer plus new fields for lag2_avt_kg, lag2_avt_pct, lag2_avtale_tick, lag2_avtale_sign_as, lag2_avtale_auto,
-- lag2_uke_count, lag2_liga_close, lag2_avtale_get and lag2_mottak_top (built on the bodies of 20261207230000_lag2_avtale.sql and
-- 20261208030000_lag2_liga.sql, the newest of each). Nothing of Fiskarlag 2 is released to main yet (08.12.2026).

alter table public.lag2_avtale drop constraint if exists lag2_avtale_size_check;
alter table public.lag2_avtale add constraint lag2_avtale_size_check check (size between 1 and 4);
alter table public.lag2_wish drop constraint if exists lag2_wish_size_check;
alter table public.lag2_wish add constraint lag2_wish_size_check check (size between 1 and 4);
alter table public.lag2_liga_s add column if not exists fast_at timestamptz;   -- the season's fast leverandør are written
create index if not exists lag2_avtale_lag_port on public.lag2_avtale (lag, port) where hit_at is not null;

-- the fast leverandør of a plant, earned in season s and standing through season s + 1
create table if not exists public.lag2_fast (
  port text not null,
  s int not null,
  lag bigint not null references public.lag2(id) on delete cascade,
  n int not null,        -- the agreements filled there in the season
  weeks int not null,    -- in how many of its weeks
  kg bigint not null default 0,
  at timestamptz not null default now(),
  primary key (port, s)
);
alter table public.lag2_fast enable row level security;
revoke all on public.lag2_fast from anon, authenticated;

-- ---------- the sizes, with the fourth («Hovedleverandør»), as LAG_AVT in core/09r-lag.js ----------
create or replace function public.lag2_avt_kg(p_sp text, p_size int) returns int language sql immutable set search_path = '' as $$
  select (b.kg * f.f)::int
    from (values (1, 3000), (2, 10000), (3, 30000), (4, 60000)) b(size, kg),
         (values ('torsk', 1.0), ('hyse', 1.5), ('sei', 2.0), ('lyr', 2.0), ('lange', 2.5), ('brosme', 2.5), ('uer', 2.0), ('kveite', 0.5), ('breiflabb', 1.0), ('makrell', 2.0), ('krabbe', 0.1), ('taskekrabbe', 2.0), ('sjokreps', 0.2), ('hummer', 0.1)) f(sp, f)
   where b.size = p_size and f.sp = p_sp
$$;
create or replace function public.lag2_avt_pct(p_size int) returns numeric language sql immutable set search_path = '' as $$
  select case p_size when 1 then 4.0 when 2 then 7.0 when 3 then 10.0 when 4 then 12.0 end
$$;

-- ---------- the standing, as LAG_REP in core/09r-lag.js ----------
-- the agreements filled that the levels 2 to 5 take
create or replace function public.lag2_rep_at() returns int[] language sql immutable set search_path = '' as $$
  select array[3, 8, 15, 25]
$$;
create or replace function public.lag2_rep_lvl(p_n int) returns int language sql immutable set search_path = '' as $$
  select 1 + (select count(*) from unnest(public.lag2_rep_at()) t(n) where coalesce(p_n, 0) >= t.n)::int
$$;
-- how many filled the next level takes; null at the top
create or replace function public.lag2_rep_next(p_n int) returns int language sql immutable set search_path = '' as $$
  select min(t.n) from unnest(public.lag2_rep_at()) t(n) where t.n > coalesce(p_n, 0)
$$;
-- the percentage points a level adds to the bonus: one for each level from level 2, four at the most
create or replace function public.lag2_rep_add(p_lvl int) returns numeric language sql immutable set search_path = '' as $$
  select least(4, greatest(coalesce(p_lvl, 1), 1) - 1)::numeric
$$;
-- the agreements a lag has filled with a plant, ever: two a week at the most, which is what a plant offers a week (LAG_AVT.pick in
-- core/09r-lag.js; the server does not know the plants' offers, so a call past the app could sign three small ones of other species
-- at the same plant each week: they give their bonus, but not a faster standing; the independent control 08.12.2026)
create or replace function public.lag2_rep_n(l bigint, p_port text) returns int language sql stable security definer set search_path = public as $$
  select coalesce(sum(least(2, v.n)), 0)::int from (select count(*) as n from lag2_avtale a where a.lag = l and a.port = p_port and a.hit_at is not null group by a.w) v
$$;
-- a lag's standing, plant by plant (forty at the most, the best first): [{port, n, lvl, add, next, fast}]
create or replace function public.lag2_rep_of(l bigint) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('port', v.port, 'n', v.n, 'lvl', lag2_rep_lvl(v.n), 'add', lag2_rep_add(lag2_rep_lvl(v.n)), 'next', lag2_rep_next(v.n),
           'fast', exists (select 1 from lag2_fast f where f.port = v.port and f.lag = l and f.s = lag2_liga_s(lag2_w()) - 1)) order by v.n desc, v.port), '[]'::jsonb)
    from (select x.port, sum(least(2, x.n))::int as n from (select a.port, a.w, count(*) filter (where a.hit_at is not null) as n from lag2_avtale a where a.lag = l group by a.port, a.w) x group by x.port order by 2 desc, 1 limit 40) v
$$;
-- the league points of a week with the fourth size: 400 for each «Hovedleverandør» filled
create or replace function public.lag2_liga_pts4(p_top int, p_a1 int, p_a2 int, p_a3 int, p_a4 int) returns int language sql immutable set search_path = '' as $$
  select public.lag2_liga_pts(p_top, p_a1, p_a2, p_a3) + 400 * coalesce(p_a4, 0)
$$;

-- ---------- the fast leverandør ----------
-- written for a closed season, once: for each plant the lag with most agreements filled there in the season's four weeks, in three of
-- them or more; the same number: most kilos on them, then the oldest lag
create or replace function public.lag2_fast_close(sn int) returns void language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from lag2_liga_s q where q.s = sn and q.done_at is not null and q.fast_at is null) then return; end if;
  insert into lag2_fast (port, s, lag, n, weeks, kg)
    select distinct on (v.port) v.port, sn, v.lag, v.n, v.weeks, v.kg
      from (select a.port, a.lag, count(*)::int as n, count(distinct a.w)::int as weeks, coalesce(sum(a.done_kg), 0)::bigint as kg, min(g.at) as born
              from lag2_avtale a join lag2 g on g.id = a.lag
             where a.w between 4 * sn and 4 * sn + 3 and a.hit_at is not null group by a.port, a.lag having count(distinct a.w) >= 3) v
     order by v.port, v.n desc, v.kg desc, v.born, v.lag
  on conflict (port, s) do nothing;
  update lag2_liga_s q set fast_at = now() where q.s = sn and q.fast_at is null;
end $$;

-- ---------- the bodies carried on ----------
-- an agreement looked at (20261207230000_lag2_avtale.sql), as it was; Kystposten's story is for the fourth size too
create or replace function public.lag2_avtale_tick(a_id bigint) returns void language plpgsql security definer set search_path = public as $$
declare a lag2_avtale; k numeric; n int; f text; hit boolean; fx numeric;
begin
  select * into a from lag2_avtale where id = a_id;
  if a.id is null or a.done_at is not null then return; end if;
  select coalesce(sum(s.kg), 0), count(*) filter (where s.kg >= lag2_avt_min(a.kg)) into k, n from lag2_avtale_sum(a_id) s where s.kg > 0;
  hit := a.hit_at is not null;
  if not hit and k >= a.kg and n >= 3 then
    update lag2_avtale set hit_at = now() where id = a_id and hit_at is null;
    if found and a.size >= 3 and a.x is not null and a.y is not null then
      select m.player_id into f from lag2_members m where m.lag = a.lag order by m.rank desc, m.at limit 1;
      if f is not null then
        insert into news (player_id, gh, kind, x, y, boat, company, d)
          values (f, world_gh(), 'avt', a.x, a.y, '', '', jsonb_build_object('lag', (select name from lag2 where id = a.lag), 'port', a.port, 'sp', a.sp, 'kg', a.kg, 'n', n));
      end if;
    end if;
    hit := true;
  end if;
  if now() >= lag2_w_to(a.w) then
    update lag2_avtale q set done_kg = case when hit then greatest(round(k), q.kg) else round(k) end, done_n = case when hit then greatest(n, 3) else n end, done_at = now()
     where q.id = a_id and q.done_at is null returning lag2_avtale_f(q.done_kg, q.done_n, q.kg) into fx;
    if found and fx > 0 then
      insert into lag2_pay (avtale, player_id, kr, port, sp, w, pct, name)
        select a_id, s.player_id, round(s.kr * a.pct / 100 * fx), a.port, a.sp, a.w, a.pct, coalesce((select g.name from lag2 g where g.id = a.lag), '')
          from lag2_avtale_sum(a_id) s where round(s.kr * a.pct / 100 * fx) > 0
        on conflict (avtale, player_id) do nothing;
    end if;
  end if;
end $$;

-- the formann or the board signs (20261207230000_lag2_avtale.sql), as it was, with the lag's standing at the plant: the per cent
-- written on the agreement is the size's plus the level's, and the fourth size takes level 3 ('lvl' under it)
create or replace function public.lag2_avtale_sign_as(p text, p_port text, p_sp text, p_size int, p_x real, p_y real, t timestamptz) returns text
language plpgsql security definer set search_path = public as $$
declare l bigint; wk int := lag2_w(t); k int := lag2_avt_kg(p_sp, p_size); xy boolean; lv int;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  if k is null or p_port is null or p_port !~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$' then return 'bad'; end if;
  if p_size = 4 and lag2_rep_lvl(lag2_rep_n(l, p_port)) < 3 then return 'lvl'; end if;   -- («Hovedleverandør» from level 3 at the plant)
  if t >= lag2_w_to(wk) then return 'late'; end if;
  perform lag2_lock(l);
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l and m.rank >= 1) then return 'no'; end if;
  if exists (select 1 from lag2_avtale where lag = l and w = wk and port = p_port and sp = p_sp) then return 'have'; end if;
  if (select count(*) from lag2_avtale a where a.lag = l and a.w = wk) >= 3 then return 'full'; end if;
  lv := lag2_rep_lvl(lag2_rep_n(l, p_port));
  if p_size = 4 and lv < 3 then return 'lvl'; end if;
  xy := p_x is not null and p_y is not null and p_x = p_x and p_y = p_y and abs(p_x) <= 5000 and abs(p_y) <= 5000;
  insert into lag2_avtale (lag, w, port, sp, size, kg, pct, x, y, by)
    values (l, wk, p_port, p_sp, p_size, k, lag2_avt_pct(p_size) + lag2_rep_add(lv), case when xy then p_x end, case when xy then p_y end, p);
  delete from lag2_wish where lag = l and w = wk and port = p_port and sp = p_sp;
  return 'ok';
exception when unique_violation then return 'have';
end $$;

-- a lag with no agreement gets the middle one by itself (20261207230000_lag2_avtale.sql), as it was, on the terms of its standing there
create or replace function public.lag2_avtale_auto(l bigint, t timestamptz default now()) returns void
language plpgsql security definer set search_path = public as $$
declare wk int := lag2_w(t); tp text; ts text;
begin
  if t < lag2_w_from(wk) + interval '24 hours' or t >= lag2_w_to(wk) or exists (select 1 from lag2_avtale where lag = l and w = wk) then return; end if;
  if exists (select 1 from lag2 g where g.id = l and g.at > t - interval '24 hours') then return; end if;   -- (a lag just founded chooses its first itself)
  perform lag2_lock(l);
  if exists (select 1 from lag2_avtale where lag = l and w = wk) then return; end if;
  select d.port, d.sp into tp, ts from landings d join lag2_members m on m.player_id = d.player_id
   where m.lag = l and d.at >= lag2_w_from(wk - 1) and d.at < lag2_w_from(wk) and lag2_avt_kg(d.sp, 2) is not null and d.port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$'
   group by d.port, d.sp order by sum(d.kg) desc limit 1;
  if tp is not null then
    insert into lag2_avtale (lag, w, port, sp, size, kg, pct, auto) values (l, wk, tp, ts, 2, lag2_avt_kg(ts, 2), lag2_avt_pct(2) + lag2_rep_add(lag2_rep_lvl(lag2_rep_n(l, tp))), true) on conflict do nothing;
  end if;
end $$;

-- a lag's week counted (20261208030000_lag2_liga.sql), as it was, with the league points of the fourth size
create or replace function public.lag2_uke_count(l bigint, wk int) returns void language plpgsql security definer set search_path = public as $$
declare r record;
begin
  insert into lag2_uke_m (player_id, w, hold)
    select m.player_id, wk, lag2_uke_hold(m.player_id) from lag2_members m
     where (l is null or m.lag = l) and not exists (select 1 from lag2_uke_m q where q.player_id = m.player_id and q.w = wk)
  on conflict (player_id, w) do nothing;
  insert into lag2_uke (lag, w, pts, n, act, fyl, step, lp, at)
    select x.lag, wk, x.pts, x.n, x.act, av.fyl, lag2_uke_step(x.pts), lag2_liga_pts4(x.top, av.a1, av.a2, av.a3, av.a4), now()
      from (select s.lag, coalesce(sum(s.pts) filter (where not s.ut), 0)::int as pts, count(*) filter (where s.pts >= 20 and not s.ut) as n, count(*) filter (where s.pts > 0 and not s.ut) as act,
                   coalesce(sum(s.pts) filter (where not s.ut and s.rn <= 10), 0)::int as top
              from (select q.*, row_number() over (partition by q.lag order by q.ut, q.pts desc, q.player_id) as rn from lag2_uke_sum(l, wk) q) s
              join lag2 g on g.id = s.lag group by s.lag) x
     cross join lateral (select count(*) as fyl, count(*) filter (where a.size = 1)::int as a1, count(*) filter (where a.size = 2)::int as a2, count(*) filter (where a.size = 3)::int as a3, count(*) filter (where a.size = 4)::int as a4
                           from lag2_avtale a where a.lag = x.lag and a.w = wk and a.hit_at is not null) av
  on conflict (lag, w) do update set pts = excluded.pts, n = excluded.n, act = excluded.act, fyl = excluded.fyl, step = excluded.step, lp = excluded.lp, at = excluded.at
    where lag2_uke.done_at is null;
  for r in select u.lag from lag2_uke u join lag2 g on g.id = u.lag
            where u.w = wk and (l is null or u.lag = l) and not exists (select 1 from lag2_liga q where q.lag = u.lag and q.s >= lag2_liga_s(wk))
              and exists (select 1 from lag2_uke u2 where u2.lag = u.lag and u2.w between 4 * lag2_liga_s(wk) and 4 * lag2_liga_s(wk) + 3 and u2.lp > 0) order by g.at, g.id loop
    perform lag2_liga_enter(r.lag, lag2_liga_s(wk));
  end loop;
end $$;

-- the weeks and the seasons that are over are closed (20261208030000_lag2_liga.sql), as it was, and then the fast leverandør of each
-- closed season are written
create or replace function public.lag2_liga_close(p_wait boolean default true) returns void language plpgsql security definer set search_path = public as $$
declare sn int; i int := 0; okk boolean; fs int;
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
  -- (the fast leverandør of each plant, once for each season that is closed; by itself, so it never undoes the season's closing)
  for fs in select q.s from lag2_liga_s q where q.done_at is not null and q.fast_at is null and q.s >= lag2_liga_s(lag2_w()) - 13 order by q.s loop
    begin perform lag2_fast_close(fs); exception when others then raise warning 'lag2_fast_close(%): %', fs, sqlerrm; end;
  end loop;
end $$;

-- my lag's agreements (20261208030000_lag2_liga.sql), as it was, with the lag's standing: rep:[{port, n, lvl, add, next, fast}],
-- rep_at (the agreements filled that the levels 2 to 5 take), rep_max (the most a level adds) and rep_hoved (the level of the fourth size)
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
  return jsonb_build_object('lag', true, 'due', due, 'uke', uk, 'liga', lag2_liga_place(l), 'rep', lag2_rep_of(l), 'rep_at', to_jsonb(lag2_rep_at()), 'rep_max', 4, 'rep_hoved', 3, 'w', wk, 'from', round(extract(epoch from lag2_w_from(wk))), 'to', round(extract(epoch from lag2_w_to(wk))), 'now', round(extract(epoch from now())),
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

-- the plant's board (20261208030000_lag2_liga.sql), as it was, with the plant's fast leverandør first (fast: true), also when it has
-- not landed there this week (kg 0), and then the five lags with most kilos
create or replace function public.lag2_mottak_top(p_port text) returns jsonb
language sql stable security definer set search_path = public as $$
  with f as (select q.lag as id from lag2_fast q where pid() is not null and q.port = p_port and q.s = lag2_liga_s(lag2_w()) - 1),
       k as (select m.lag as id, sum(coalesce(l.kgc, least(l.kg, 60000))) as kg, count(distinct l.player_id) as n
               from landings l join lag2_members m on m.player_id = l.player_id and l.at >= m.at
              where pid() is not null and l.port = p_port and l.at >= lag2_w_from(lag2_w()) and not cheat_out(l.player_id)
              group by m.lag),
       v as (select g.id, g.name, g.col, coalesce(k.kg, 0) as kg, coalesce(k.n, 0) as n, g.id in (select f.id from f) as fast
               from lag2 g left join k on k.id = g.id
              where g.id in (select f.id from f) or g.id in (select k2.id from k k2 order by k2.kg desc, k2.id limit 5))
  select coalesce(jsonb_agg(jsonb_build_object('id', v.id, 'name', v.name, 'col', v.col, 'kg', round(v.kg), 'n', v.n, 'liga', lag2_liga_place(v.id), 'fast', v.fast,
           'mine', exists (select 1 from lag2_members m where m.player_id = pid() and m.lag = v.id)) order by v.fast desc, v.kg desc, v.id), '[]'::jsonb)
    from v
$$;

-- the admin: the standing and the fast leverandør: {lvl:[the pairs of lag and plant on level 2, 3, 4 and 5], lag3 (lags on level 3
-- or higher somewhere), fast (plants with a fast leverandør now), hoved (the fourth size signed this season), weeks:[{w, kr, add}]
-- (the bonus written down the last eight weeks, and how much of it the standing's points gave)}
create or replace function public.admin_lag2_rep() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare wk int := lag2_w(); sn int := lag2_liga_s(lag2_w());
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'lvl', (select jsonb_build_array(count(*) filter (where v.lv = 2), count(*) filter (where v.lv = 3), count(*) filter (where v.lv = 4), count(*) filter (where v.lv = 5))
              from (select lag2_rep_lvl(lag2_rep_n(a.lag, a.port)) as lv from lag2_avtale a where a.hit_at is not null group by a.lag, a.port) v),
    'lag3', (select count(distinct v.lag) from (select a.lag, lag2_rep_lvl(lag2_rep_n(a.lag, a.port)) as lv from lag2_avtale a where a.hit_at is not null group by a.lag, a.port) v where v.lv >= 3),
    'fast', (select count(*) from lag2_fast f where f.s = sn - 1),
    'hoved', (select count(*) from lag2_avtale a where a.size = 4 and a.w between 4 * sn and 4 * sn + 3),
    'weeks', coalesce((select jsonb_agg(jsonb_build_object('w', g.w,
        'kr', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.step = 0 and y.liga is null),
        'add', (select coalesce(round(sum(y.kr * (a.pct - lag2_avt_pct(a.size)) / a.pct)), 0) from lag2_pay y join lag2_avtale a on a.id = y.avtale where y.w = g.w and a.pct > lag2_avt_pct(a.size))) order by g.w desc)
      from generate_series(wk - 7, wk) g(w)), '[]'::jsonb));
end $$;

revoke all on function public.lag2_avt_kg(text, int), public.lag2_avt_pct(int), public.lag2_rep_at(), public.lag2_rep_lvl(int), public.lag2_rep_next(int), public.lag2_rep_add(int), public.lag2_rep_n(bigint, text), public.lag2_rep_of(bigint),
  public.lag2_liga_pts4(int, int, int, int, int), public.lag2_fast_close(int), public.lag2_avtale_tick(bigint), public.lag2_avtale_sign_as(text, text, text, int, real, real, timestamptz),
  public.lag2_avtale_auto(bigint, timestamptz), public.lag2_uke_count(bigint, int), public.lag2_liga_close(boolean) from public, anon, authenticated;
revoke all on function public.lag2_avtale_get(), public.lag2_mottak_top(text), public.admin_lag2_rep() from public, anon, authenticated;
grant execute on function public.lag2_avtale_get(), public.lag2_mottak_top(text), public.admin_lag2_rep() to authenticated;
