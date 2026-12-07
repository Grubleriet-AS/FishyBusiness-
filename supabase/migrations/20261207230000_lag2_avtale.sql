-- Fiskarlag 2, FL3 (steg 200; docs/planer/fiskarlag-2.md; Jonas 07.12.2026: «Det viktige er at å delta i et aktivt og bra fiskarlag kan
-- være lønnsomt om alle drar i samme retning», and the agreements «hos de forskjellige fiskemottakene», not in a home harbour;
-- core/09r-lag.js, ui/10x-lag.js). A lag signs agreements (avtaler) with fish plants: one species to one plant within the week, in one
-- of three sizes. When the lag fills it, each member gets a bonus (tillegg) in per cent of what she herself landed on it. Only
-- additions, safe to run twice; nothing a released game calls is changed.
--  * the week: a real week, Monday 06:00 to Sunday 20:00 Norwegian time (lag2_w, lag2_w_from, lag2_w_to; week 0 began Monday
--    05.01.2026). What is landed from Sunday 20:00 to Monday 06:00 counts on no agreement.
--  * the sizes and the bonus (lag2_avt_kg, lag2_avt_pct; the game has the same table in core/09r-lag.js, and tests/unit/lag.test.mjs
--    reads this file and holds the two together): 3, 10 and 30 tonnes of cod with 4, 7 and 10 %, and the other species by their price
--    (saithe twice the kilos, halibut half). Measured in production 07.12.2026: a player landed 0.7 tonnes a week at her best plant of
--    one species in the median, 11.5 tonnes at the 90th percentile.
--  * who signs: the formann or the board, three agreements a week at the most, and a signed one stands the week out. A member can wish
--    for one (one wish a week), and the board sees the wishes. A lag with no agreement 24 hours into the week gets the middle one
--    by itself, at the plant and for the species its members landed most the week before (when a member next looks).
--  * what fills it: what the members land of the species at the plant inside the week, from the moment each joined the lag, read
--    from landings (60 tonnes a landing at the most). Guests and the marked accounts do not count (cheat_out_world, as the old
--    harbour club's goal: an account marked only for a game not yet updated still counts; the plant's board is a list and uses cheat_out).
--  * the bonus: when the week is over the result is fixed (done_kg, done_n). Filled, with three members or more who landed on it: the
--    whole per cent of the value (landings.kr) each landed on it; 60 % filled: half of it; less, or fewer than three: nothing, and
--    nothing is lost. A member fetches hers once (lag2_avtale_claim, lag2_pay), within four weeks, while she is in the lag. The game
--    books the kroner; they are at most a seventh of the landings they come from, so the check of the kroner (cheat_cash) has room.
--  * the plant's board (lag2_mottak_top): the lags by what their members have landed there this week, for anyone signed in.
--  * Kystposten: a large agreement filled is a story (the news kind 'avt'), with the lag's name, at the plant's place.

create table if not exists public.lag2_avtale (
  id bigserial primary key,
  lag bigint not null references public.lag2(id) on delete cascade,
  w int not null,
  port text not null check (port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$'),
  sp text not null check (sp ~ '^[a-z0-9_]{1,16}$'),
  size smallint not null check (size between 1 and 3),
  kg int not null check (kg > 0),
  pct numeric(4,1) not null check (pct > 0 and pct <= 20),
  x real, y real,                                            -- the plant's place (the game's frame), for Kystposten
  by text references public.players(id) on delete set null,  -- who signed; null: the lag got it by itself
  auto boolean not null default false,
  at timestamptz not null default now(),
  hit_at timestamptz,                                        -- first seen filled
  done_kg int, done_n int, done_at timestamptz,              -- the result, fixed when the week is over
  unique (lag, w, port, sp)
);
create index if not exists lag2_avtale_port on public.lag2_avtale (port, w);
alter table public.lag2_avtale enable row level security;
revoke all on public.lag2_avtale from anon, authenticated;

create table if not exists public.lag2_pay (
  avtale bigint not null references public.lag2_avtale(id) on delete cascade,
  player_id text not null references public.players(id) on delete cascade,
  kr bigint not null check (kr >= 0),
  at timestamptz not null default now(),
  primary key (avtale, player_id)
);
alter table public.lag2_pay enable row level security;
revoke all on public.lag2_pay from anon, authenticated;

create table if not exists public.lag2_wish (
  lag bigint not null references public.lag2(id) on delete cascade,
  w int not null,
  player_id text not null references public.players(id) on delete cascade,
  port text not null check (port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$'),
  sp text not null check (sp ~ '^[a-z0-9_]{1,16}$'),
  size smallint not null check (size between 1 and 3),
  at timestamptz not null default now(),
  primary key (lag, w, player_id)
);
alter table public.lag2_wish enable row level security;
revoke all on public.lag2_wish from anon, authenticated;

-- the plant's board reads the landings by plant and time
create index if not exists landings_port_at on public.landings (port, at desc);

-- Kystposten's kinds, with 'avt' (a lag filled a large agreement)
alter table public.news drop constraint if exists news_kind_check;
alter table public.news add constraint news_kind_check check (kind in ('boat', 'name', 'aground', 'rescue', 'salv', 'foto', 'fish', 'fs', 'ach', 'as', 'tur', 'kvote', 'lag', 'kv', 'sos', 'lop', 'avt'));

-- the week: whole weeks since Monday 05.01.2026 06:00 Norwegian time; where it begins, and where it ends for the agreements (Sunday 20:00)
create or replace function public.lag2_w(t timestamptz default now()) returns int language sql stable set search_path = '' as $$
  select floor(extract(epoch from ((t at time zone 'Europe/Oslo') - timestamp '2026-01-05 06:00')) / 604800)::int
$$;
create or replace function public.lag2_w_from(w int) returns timestamptz language sql stable set search_path = '' as $$
  select (timestamp '2026-01-05 06:00' + w * interval '7 days') at time zone 'Europe/Oslo'
$$;
create or replace function public.lag2_w_to(w int) returns timestamptz language sql stable set search_path = '' as $$
  select (timestamp '2026-01-05 06:00' + w * interval '7 days' + interval '6 days 14 hours') at time zone 'Europe/Oslo'
$$;

-- the kilos of an agreement by species and size (1 small, 2 middle, 3 large), null for a species or a size without one; and the bonus
-- in per cent by size. The same numbers as LAG_AVT in core/09r-lag.js (tests/unit/lag.test.mjs reads the two lines below)
create or replace function public.lag2_avt_kg(p_sp text, p_size int) returns int language sql immutable set search_path = '' as $$
  select (b.kg * f.f)::int
    from (values (1, 3000), (2, 10000), (3, 30000)) b(size, kg),
         (values ('torsk', 1.0), ('hyse', 1.5), ('sei', 2.0), ('lyr', 2.0), ('lange', 2.5), ('brosme', 2.5), ('uer', 2.0), ('kveite', 0.5), ('breiflabb', 1.0), ('makrell', 2.0), ('krabbe', 0.1), ('taskekrabbe', 2.0), ('sjokreps', 0.2), ('hummer', 0.1)) f(sp, f)
   where b.size = p_size and f.sp = p_sp
$$;
create or replace function public.lag2_avt_pct(p_size int) returns numeric language sql immutable set search_path = '' as $$
  select case p_size when 1 then 4.0 when 2 then 7.0 when 3 then 10.0 end
$$;

-- what each member has landed on an agreement: the species at the plant, inside the week and after she joined the lag
create or replace function public.lag2_avtale_sum(a_id bigint) returns table(player_id text, kg numeric, kr numeric)
language sql stable security definer set search_path = public as $$
  select l.player_id, sum(least(l.kg, 60000))::numeric, sum(greatest(coalesce(l.kr, 0), 0))::numeric
    from lag2_avtale a join lag2_members m on m.lag = a.lag join players pl on pl.id = m.player_id and not pl.guest
    join landings l on l.player_id = m.player_id
   where a.id = a_id and l.port = a.port and l.sp = a.sp and l.at >= greatest(lag2_w_from(a.w), m.at) and l.at < lag2_w_to(a.w)
     and not cheat_out_world(l.player_id)
   group by l.player_id
$$;

-- an agreement looked at: first seen filled (and Kystposten's story for a large one), and the result fixed when the week is over
create or replace function public.lag2_avtale_tick(a_id bigint) returns void language plpgsql security definer set search_path = public as $$
declare a lag2_avtale; k numeric; n int; f text;
begin
  select * into a from lag2_avtale where id = a_id;
  if a.id is null or a.done_at is not null then return; end if;
  select coalesce(sum(s.kg), 0), count(*) into k, n from lag2_avtale_sum(a_id) s where s.kg > 0;
  if a.hit_at is null and k >= a.kg and n >= 3 then
    update lag2_avtale set hit_at = now() where id = a_id and hit_at is null;
    if found and a.size = 3 and a.x is not null and a.y is not null then
      select m.player_id into f from lag2_members m where m.lag = a.lag order by m.rank desc, m.at limit 1;
      if f is not null then
        insert into news (player_id, gh, kind, x, y, boat, company, d)
          values (f, world_gh(), 'avt', a.x, a.y, '', '', jsonb_build_object('lag', (select name from lag2 where id = a.lag), 'port', a.port, 'sp', a.sp, 'kg', a.kg, 'n', n));
      end if;
    end if;
  end if;
  if now() >= lag2_w_to(a.w) then
    update lag2_avtale set done_kg = round(k), done_n = n, done_at = now() where id = a_id and done_at is null;
  end if;
end $$;

-- how much of the per cent a finished agreement gives: all of it when filled, half from 60 %, with three members or more who landed
create or replace function public.lag2_avtale_f(done_kg int, done_n int, kg int) returns numeric language sql immutable set search_path = '' as $$
  select case when done_kg is null or coalesce(done_n, 0) < 3 then 0 when done_kg >= kg then 1 when done_kg >= 0.6 * kg then 0.5 else 0 end
$$;

-- the formann or the board signs an agreement for this week: 'ok', 'have' (the lag has that one), 'full' (three this week), 'late'
-- (the week's agreements are closed, from Sunday 20:00), 'bad' (no such species or size) or 'no'. p_x, p_y: the plant's place.
-- lag2_avtale_sign_as does the work for a player at a time (tests/sqltest.py asks it what happens after Sunday 20:00); the game calls
-- lag2_avtale_sign, which is that for the one signed in, now
create or replace function public.lag2_avtale_sign_as(p text, p_port text, p_sp text, p_size int, p_x real, p_y real, t timestamptz) returns text
language plpgsql security definer set search_path = public as $$
declare l bigint; wk int := lag2_w(t); k int := lag2_avt_kg(p_sp, p_size); xy boolean;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  if k is null or p_port is null or p_port !~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$' then return 'bad'; end if;
  if t >= lag2_w_to(wk) then return 'late'; end if;
  perform lag2_lock(l);
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l and m.rank >= 1) then return 'no'; end if;
  if exists (select 1 from lag2_avtale where lag = l and w = wk and port = p_port and sp = p_sp) then return 'have'; end if;
  if (select count(*) from lag2_avtale a where a.lag = l and a.w = wk) >= 3 then return 'full'; end if;
  xy := p_x is not null and p_y is not null and p_x = p_x and p_y = p_y and abs(p_x) <= 5000 and abs(p_y) <= 5000;
  insert into lag2_avtale (lag, w, port, sp, size, kg, pct, x, y, by)
    values (l, wk, p_port, p_sp, p_size, k, lag2_avt_pct(p_size), case when xy then p_x end, case when xy then p_y end, p);
  delete from lag2_wish where lag = l and w = wk and port = p_port and sp = p_sp;
  return 'ok';
exception when unique_violation then return 'have';
end $$;
create or replace function public.lag2_avtale_sign(p_port text, p_sp text, p_size int, p_x real default null, p_y real default null) returns text
language sql security definer set search_path = public as $$
  select case when pid() is null then 'no' else lag2_avtale_sign_as(pid(), p_port, p_sp, p_size, p_x, p_y, now()) end
$$;

-- a lag with no agreement 24 hours into the week (and before the week's agreements close) gets the middle one by itself, at the plant
-- and for the species its members landed most the week before. t: the time it is (now, when lag2_avtale_get looks)
create or replace function public.lag2_avtale_auto(l bigint, t timestamptz default now()) returns void
language plpgsql security definer set search_path = public as $$
declare wk int := lag2_w(t); tp text; ts text;
begin
  if t < lag2_w_from(wk) + interval '24 hours' or t >= lag2_w_to(wk) or exists (select 1 from lag2_avtale where lag = l and w = wk) then return; end if;
  perform lag2_lock(l);
  if exists (select 1 from lag2_avtale where lag = l and w = wk) then return; end if;
  select d.port, d.sp into tp, ts from landings d join lag2_members m on m.player_id = d.player_id
   where m.lag = l and d.at >= lag2_w_from(wk - 1) and d.at < lag2_w_from(wk) and lag2_avt_kg(d.sp, 2) is not null and d.port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$'
   group by d.port, d.sp order by sum(d.kg) desc limit 1;
  if tp is not null then
    insert into lag2_avtale (lag, w, port, sp, size, kg, pct, auto) values (l, wk, tp, ts, 2, lag2_avt_kg(ts, 2), lag2_avt_pct(2), true) on conflict do nothing;
  end if;
end $$;

-- a member wishes for an agreement this week (one wish; a new one takes the old one's place; a null port takes it away): 'ok', 'bad' or 'no'
create or replace function public.lag2_avtale_wish(p_port text, p_sp text default null, p_size int default null) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; wk int := lag2_w();
begin
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null or lag2_banned(p) then return 'no'; end if;
  if p_port is null then delete from lag2_wish where lag = l and w = wk and player_id = p; return 'ok'; end if;
  if lag2_avt_kg(p_sp, p_size) is null or p_port !~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$' then return 'bad'; end if;
  insert into lag2_wish (lag, w, player_id, port, sp, size) values (l, wk, p, p_port, p_sp, p_size)
    on conflict (lag, w, player_id) do update set port = excluded.port, sp = excluded.sp, size = excluded.size, at = now();
  return 'ok';
end $$;

-- my lag's agreements: {w, from, to, now (seconds), gh (the game's hour when the week began), rank, left (how many more can be signed),
-- open (can be signed now), cur:[{id, port, sp, size, kg, pct, auto, got, n, me_kg, me_kr, hit}], prev:[{id, w, port, sp, size, kg, pct,
-- got, n, f, me_kr, kr, paid}] (the last four weeks' finished ones: f is the share of the per cent, kr my bonus), wishes:[{port, sp,
-- size, n, mine}], ports:[{port, kg}] (where the members landed most the last 14 days)}. Null without a lag. A lag with no agreement 24
-- hours into the week gets the middle one where its members landed most the week before
create or replace function public.lag2_avtale_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; wk int := lag2_w(); a record;
begin
  if p is null then return null; end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is null then return null; end if;
  for a in select id from lag2_avtale where lag = l and w >= wk - 4 and done_at is null loop perform lag2_avtale_tick(a.id); end loop;
  perform lag2_avtale_auto(l, now());
  return jsonb_build_object('w', wk, 'from', round(extract(epoch from lag2_w_from(wk))), 'to', round(extract(epoch from lag2_w_to(wk))), 'now', round(extract(epoch from now())),
    'gh', extract(epoch from (lag2_w_from(wk) - timestamptz '2026-10-05 15:00:00+00')) * 6 / 3600,
    'rank', r, 'left', greatest(0, 3 - (select count(*) from lag2_avtale q where q.lag = l and q.w = wk)), 'open', now() < lag2_w_to(wk),
    'cur', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'port', q.port, 'sp', q.sp, 'size', q.size, 'kg', q.kg, 'pct', q.pct, 'auto', q.auto, 'hit', q.hit_at is not null,
        'got', coalesce(q.done_kg, (select round(coalesce(sum(s.kg), 0)) from lag2_avtale_sum(q.id) s)),
        'n', coalesce(q.done_n, (select count(*) from lag2_avtale_sum(q.id) s where s.kg > 0)),
        'me_kg', (select round(coalesce(sum(s.kg), 0)) from lag2_avtale_sum(q.id) s where s.player_id = p),
        'me_kr', (select round(coalesce(sum(s.kr), 0)) from lag2_avtale_sum(q.id) s where s.player_id = p)) order by q.at)
      from lag2_avtale q where q.lag = l and q.w = wk), '[]'::jsonb),
    'prev', coalesce((select jsonb_agg(jsonb_build_object('id', q.id, 'w', q.w, 'port', q.port, 'sp', q.sp, 'size', q.size, 'kg', q.kg, 'pct', q.pct, 'got', q.done_kg, 'n', q.done_n,
        'f', lag2_avtale_f(q.done_kg, q.done_n, q.kg), 'me_kr', k.kr,
        'kr', round(k.kr * q.pct / 100 * lag2_avtale_f(q.done_kg, q.done_n, q.kg)),
        'paid', exists (select 1 from lag2_pay y where y.avtale = q.id and y.player_id = p)) order by q.w desc, q.at)
      from lag2_avtale q, lateral (select round(coalesce(sum(s.kr), 0)) as kr from lag2_avtale_sum(q.id) s where s.player_id = p) k
      where q.lag = l and q.w < wk and q.w >= wk - 4 and q.done_at is not null), '[]'::jsonb),
    'wishes', coalesce((select jsonb_agg(jsonb_build_object('port', v.port, 'sp', v.sp, 'size', v.size, 'n', v.n, 'mine', v.mine) order by v.n desc)
      from (select h.port, h.sp, h.size, count(*) as n, bool_or(h.player_id = p) as mine from lag2_wish h where h.lag = l and h.w = wk group by h.port, h.sp, h.size) v), '[]'::jsonb),
    'ports', coalesce((select jsonb_agg(jsonb_build_object('port', v.port, 'kg', round(v.kg)) order by v.kg desc)
      from (select d.port, sum(d.kg) as kg from landings d join lag2_members m on m.player_id = d.player_id
             where m.lag = l and d.at > now() - interval '14 days' and d.port ~ '^[A-Za-z0-9ÆØÅæøå_-]{1,40}$' group by d.port order by 2 desc limit 6) v), '[]'::jsonb));
end $$;

-- fetch my bonus of a finished agreement, once: {ok:true, kr} or {ok:false, why: 'no' | 'early' (the week is not over) | 'late' (more
-- than four weeks ago) | 'empty' (not filled, or I landed nothing on it) | 'paid'}
create or replace function public.lag2_avtale_claim(p_id bigint) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); a lag2_avtale; f numeric; k numeric; kr bigint;
begin
  select * into a from lag2_avtale where id = p_id;
  if p is null or a.id is null or not exists (select 1 from lag2_members m where m.player_id = p and m.lag = a.lag) then return jsonb_build_object('ok', false, 'why', 'no'); end if;
  if now() < lag2_w_to(a.w) then return jsonb_build_object('ok', false, 'why', 'early'); end if;
  if now() > lag2_w_to(a.w) + interval '28 days' then return jsonb_build_object('ok', false, 'why', 'late'); end if;
  perform lag2_avtale_tick(p_id);
  select * into a from lag2_avtale where id = p_id;
  f := lag2_avtale_f(a.done_kg, a.done_n, a.kg);
  select coalesce(sum(s.kr), 0) into k from lag2_avtale_sum(p_id) s where s.player_id = p;
  kr := round(k * a.pct / 100 * f);
  if f = 0 or kr <= 0 then return jsonb_build_object('ok', false, 'why', 'empty'); end if;
  insert into lag2_pay (avtale, player_id, kr) values (p_id, p, kr) on conflict do nothing;
  if not found then return jsonb_build_object('ok', false, 'why', 'paid'); end if;
  return jsonb_build_object('ok', true, 'kr', kr);
end $$;

-- the plant's board: the lags by what their members have landed there this week (every species), five at the most:
-- [{id, name, col, kg, n, mine}], for anyone signed in
create or replace function public.lag2_mottak_top(p_port text) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', v.id, 'name', v.name, 'col', v.col, 'kg', round(v.kg), 'n', v.n,
           'mine', exists (select 1 from lag2_members m where m.player_id = pid() and m.lag = v.id)) order by v.kg desc), '[]'::jsonb)
    from (select g.id, g.name, g.col, sum(least(l.kg, 60000)) as kg, count(distinct l.player_id) as n
            from landings l join lag2_members m on m.player_id = l.player_id and l.at >= m.at join lag2 g on g.id = m.lag
           where pid() is not null and l.port = p_port and l.at >= lag2_w_from(lag2_w()) and not cheat_out(l.player_id)
           group by g.id order by 4 desc limit 5) v
$$;

-- the admin: the agreements week by week: how many were signed (by size, and by themselves), how many were filled, the bonus fetched,
-- and what was landed in all that week, so the bonus can be held against it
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
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y join lag2_avtale a on a.id = y.avtale where a.w = g.w),
      'landed', (select round(coalesce(sum(l.kr), 0)) from landings l where l.at >= lag2_w_from(g.w) and l.at < lag2_w_from(g.w + 1))) order by g.w desc)
    from generate_series(wk - least(greatest(coalesce(p_weeks, 8), 1), 26) + 1, wk) g(w)), '[]'::jsonb);
end $$;

revoke all on function public.lag2_w(timestamptz), public.lag2_w_from(int), public.lag2_w_to(int), public.lag2_avt_kg(text, int), public.lag2_avt_pct(int),
  public.lag2_avtale_sum(bigint), public.lag2_avtale_tick(bigint), public.lag2_avtale_f(int, int, int),
  public.lag2_avtale_sign_as(text, text, text, int, real, real, timestamptz), public.lag2_avtale_auto(bigint, timestamptz) from public, anon, authenticated;
revoke all on function public.lag2_avtale_sign(text, text, int, real, real), public.lag2_avtale_wish(text, text, int), public.lag2_avtale_get(), public.lag2_avtale_claim(bigint),
  public.lag2_mottak_top(text), public.admin_lag2_avtale(int) from public, anon, authenticated;
grant execute on function public.lag2_avtale_sign(text, text, int, real, real), public.lag2_avtale_wish(text, text, int), public.lag2_avtale_get(), public.lag2_avtale_claim(bigint),
  public.lag2_mottak_top(text), public.admin_lag2_avtale(int) to authenticated;
