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
--    from landings: the kilos the leaderboards count (kgc, held to the account's largest hold; else 60 tonnes a landing at the most).
--    Guests and the marked accounts do not count (cheat_out_world, as the old harbour club's goal: an account marked only for a game not
--    yet updated still counts; the plant's board is a list and uses cheat_out).
--  * three members: an agreement is filled when the kilos are there and three members or more have each landed their share of it
--    (lag2_avt_min: 5 % of the agreement, 500 kg at the most), so one boat and two empty accounts do not fill it.
--  * the bonus is for the agreed kilos: the landings count in the order they came, until the agreement is full; what is landed after
--    that fills nothing more and gives no bonus. A larger agreement is more to fill and more bonus; a lag cannot turn a small one into
--    ten per cent on everything it lands.
--  * when the week is over the result is fixed (done_kg, done_n), and each member's bonus is written down (lag2_pay): filled, the whole
--    per cent of the value (landings.kr) of her kilos that counted; 60 % filled: half of it; less: nothing, and nothing is lost. An
--    agreement once seen filled stays filled, also when a member leaves afterwards. The bonus waits for her: it does not run out, and it
--    is hers also when she has left the lag or the lag has ended after the week was over (one who leaves before the week is over has
--    none from that week). She fetches it (lag2_avtale_claim), the game books the kroner and says so (lag2_avtale_done); until it has,
--    the same answer comes again, so a bonus is never lost on a bad line. The check of the kroner (saves_cheat_check, at the end of this
--    file) counts the bonus as explained, as it does the broker's payments.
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

-- a member's bonus of a finished agreement, written when the week is over. It stands by itself (the plant, the species and the week
-- are copied), so it outlives the agreement and the lag. got_at: the game has booked it
create table if not exists public.lag2_pay (
  id bigserial primary key,
  avtale bigint references public.lag2_avtale(id) on delete set null,
  player_id text not null references public.players(id) on delete cascade,
  kr bigint not null check (kr >= 0),
  port text not null default '', sp text not null default '', w int not null default 0, pct numeric(4,1) not null default 0, name text not null default '',
  at timestamptz not null default now(),
  got_at timestamptz,
  unique (avtale, player_id)
);
create index if not exists lag2_pay_player on public.lag2_pay (player_id) where got_at is null;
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

-- what a member must have landed herself to count as one of the three: 5 % of the agreement, 500 kg at the most (LAG_AVT.share and
-- shareMax in core/09r-lag.js)
create or replace function public.lag2_avt_min(p_kg int) returns int language sql immutable set search_path = '' as $$
  select least(500, round(p_kg * 0.05))::int
$$;

-- what each member has landed on an agreement: the species at the plant, inside the week and after she joined the lag. kg: her kilos
-- (as the leaderboards count them); kr: the value of the kilos that counted towards the agreement, in the order the landings came,
-- until it was full
create or replace function public.lag2_avtale_sum(a_id bigint) returns table(player_id text, kg numeric, kr numeric)
language sql stable security definer set search_path = public as $$
  with a as (select * from lag2_avtale where id = a_id),
       r as (select l.player_id, l.at, l.id, coalesce(l.kgc, least(l.kg, 60000))::numeric as kg, greatest(coalesce(l.kr, 0), 0)::numeric as kr
               from a join lag2_members m on m.lag = a.lag join players pl on pl.id = m.player_id and not pl.guest
               join landings l on l.player_id = m.player_id
              where l.port = a.port and l.sp = a.sp and l.at >= greatest(lag2_w_from(a.w), m.at) and l.at < lag2_w_to(a.w)
                and not cheat_out_world(l.player_id)),
       c as (select r.*, sum(r.kg) over (order by r.at, r.id) as cum from r)
  select c.player_id, sum(c.kg), sum(case when c.kg > 0 then c.kr * greatest(0, least(c.kg, (select a.kg from a) - (c.cum - c.kg))) / c.kg else 0 end)
    from c group by c.player_id
$$;

-- an agreement looked at: first seen filled (and Kystposten's story for a large one), and when the week is over the result fixed and
-- each member's bonus written down. Once seen filled it stays filled
create or replace function public.lag2_avtale_tick(a_id bigint) returns void language plpgsql security definer set search_path = public as $$
declare a lag2_avtale; k numeric; n int; f text; hit boolean; fx numeric;
begin
  select * into a from lag2_avtale where id = a_id;
  if a.id is null or a.done_at is not null then return; end if;
  select coalesce(sum(s.kg), 0), count(*) filter (where s.kg >= lag2_avt_min(a.kg)) into k, n from lag2_avtale_sum(a_id) s where s.kg > 0;
  hit := a.hit_at is not null;
  if not hit and k >= a.kg and n >= 3 then
    update lag2_avtale set hit_at = now() where id = a_id and hit_at is null;
    if found and a.size = 3 and a.x is not null and a.y is not null then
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

-- the lag's agreements whose week is over are closed (before a member leaves or is taken out: her bonus is written down first)
create or replace function public.lag2_avtale_close(l bigint) returns void language plpgsql security definer set search_path = public as $$
declare a record;
begin
  for a in select q.id from lag2_avtale q where q.lag = l and q.done_at is null and now() >= lag2_w_to(q.w) loop perform lag2_avtale_tick(a.id); end loop;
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
-- and for the species its members landed most the week before. Not a lag founded the last 24 hours. t: the time it is (now, when lag2_avtale_get looks)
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

-- my lag's agreements, and my bonus to fetch: {w, from, to, now (seconds), gh (the game's hour when the week began), rank, left (how many
-- more can be signed), open (can be signed now), cur:[{id, port, sp, size, kg, pct, min, auto, got, n, me_kg, me_kr, hit}], prev:[{id, port,
-- sp, size, kg, pct, got, n, f}] (last week's finished ones: f is the share of the per cent), wishes:[{port, sp, size, n, mine}],
-- ports:[{port, kg}] (where the members landed most the last 14 days), due:[{id, port, sp, w, pct, kr, name}] (my bonus not yet booked)}.
-- me_kr is the value of my kilos that count towards the agreement. Without a lag: {lag:false, due:[…]}. Null when not signed in
create or replace function public.lag2_avtale_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; wk int := lag2_w(); a record; due jsonb;
begin
  if p is null then return null; end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is not null then
    for a in select q.id from lag2_avtale q where q.lag = l and q.w >= wk - 4 and q.done_at is null loop perform lag2_avtale_tick(a.id); end loop;
    perform lag2_avtale_auto(l, now());
  end if;
  due := coalesce((select jsonb_agg(jsonb_build_object('id', y.id, 'port', y.port, 'sp', y.sp, 'w', y.w, 'pct', y.pct, 'kr', y.kr, 'name', y.name) order by y.at)
    from (select * from lag2_pay z where z.player_id = p and z.got_at is null order by z.at limit 20) y), '[]'::jsonb);
  if l is null then return jsonb_build_object('lag', false, 'due', due); end if;
  return jsonb_build_object('lag', true, 'due', due, 'w', wk, 'from', round(extract(epoch from lag2_w_from(wk))), 'to', round(extract(epoch from lag2_w_to(wk))), 'now', round(extract(epoch from now())),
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

-- my bonus (a row of due): the kroner to book, {ok:true, kr}. The same answer comes until the game has said that it is booked
-- (lag2_avtale_done), so an answer lost on the way loses nothing. {ok:false, why: 'paid' | 'no'} after that, or for no such row
create or replace function public.lag2_avtale_claim(p_id bigint) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); y lag2_pay;
begin
  select * into y from lag2_pay z where z.id = p_id and z.player_id = p;
  if p is null or y.id is null then return jsonb_build_object('ok', false, 'why', 'no'); end if;
  if y.got_at is not null then return jsonb_build_object('ok', false, 'why', 'paid'); end if;
  return jsonb_build_object('ok', true, 'kr', y.kr);
end $$;
-- the game has booked the bonus: 'ok' (also when it was said before), or 'no'
create or replace function public.lag2_avtale_done(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or not exists (select 1 from lag2_pay z where z.id = p_id and z.player_id = p) then return 'no'; end if;
  update lag2_pay z set got_at = now() where z.id = p_id and z.player_id = p and z.got_at is null;
  return 'ok';
end $$;

-- the plant's board: the lags by what their members have landed there this week (every species), five at the most:
-- [{id, name, col, kg, n, mine}], for anyone signed in
create or replace function public.lag2_mottak_top(p_port text) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', v.id, 'name', v.name, 'col', v.col, 'kg', round(v.kg), 'n', v.n,
           'mine', exists (select 1 from lag2_members m where m.player_id = pid() and m.lag = v.id)) order by v.kg desc), '[]'::jsonb)
    from (select g.id, g.name, g.col, sum(coalesce(l.kgc, least(l.kg, 60000))) as kg, count(distinct l.player_id) as n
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
      'paid', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w), 'fetched', (select coalesce(sum(y.kr), 0) from lag2_pay y where y.w = g.w and y.got_at is not null),
      'landed', (select round(coalesce(sum(l.kr), 0)) from landings l where l.at >= lag2_w_from(g.w) and l.at < lag2_w_from(g.w + 1))) order by g.w desc)
    from generate_series(wk - least(greatest(coalesce(p_weeks, 8), 1), 26) + 1, wk) g(w)), '[]'::jsonb);
end $$;

-- leaving the lag and taking a member out (20261207200000_lag2.sql), as they were, but the lag's finished weeks are closed first, so
-- the bonus of one who leaves after the week is over is written down
create or replace function public.lag2_leave() returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null then return 'no'; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return 'no'; end if;
  perform lag2_lock(l);
  perform lag2_avtale_close(l);
  delete from lag2_members where player_id = p and lag = l;
  if not found then return 'no'; end if;
  if not exists (select 1 from lag2_members where lag = l) then delete from lag2 where id = l; return 'ok'; end if;
  perform lag2_heir(l);
  return 'ok';
end $$;
create or replace function public.lag2_kick(p_target text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; t text;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  perform lag2_lock(l);
  select m.rank into r from lag2_members m where m.player_id = p and m.lag = l;
  if r is null or r < 1 then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or t = p then return 'no'; end if;
  perform lag2_avtale_close(l);
  delete from lag2_members where lag = l and player_id = t and rank < r;
  if not found then return 'no'; end if;
  return 'ok';
end $$;

-- the check of the kroner at each save (the newest before this: 20261205100000_poker_bord.sql), as it was, with one thing more that
-- explains a rise: the bonus of the fiskarlag's agreements a member has to fetch or has fetched since the last save (lgb), as the
-- broker's payments (led). Whoever changes this function next starts from this one
CREATE OR REPLACE FUNCTION public.saves_cheat_check()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare first boolean := (tg_op = 'INSERT'); osum jsonb; pl players; cc cheat_cash; since timestamptz; mkt jsonb; b record; st record; prior boolean;
  rise bigint; ain bigint := 0; aout bigint := 0; bsum jsonb; bkind text; hrs double precision; rate double precision; cap double precision;
  land double precision := 0; led bigint := 0; pok double precision := 0; rest double precision; tok double precision; used double precision; u double precision; acc double precision;
  pko double precision := 0; pku double precision := 0; pkx double precision := 0; pkb bigint := 0; lgb double precision := 0;
begin
  if first then osum := null; else
    if new.player_id is distinct from old.player_id then return null; end if;
    osum := old.summary;
  end if;
  if not cheat_sum_ok(new.summary) then   -- not readable: keep the last one that was, so the next has something to stand against
    if cheat_sum_ok(osum) then
      insert into cheat_cash (player_id, base) values (new.player_id, osum || jsonb_build_object('_at', extract(epoch from coalesce(old.updated_at, now()))))
        on conflict (player_id) do update set base = excluded.base;
    end if;
    -- a game from before HS5b, from cheat_old_from() on: out of the lists until it has saved with an updated game (a mark of its own
    -- kind, taken away below by the first save that can be read; the admin is not told of it)
    if now() >= cheat_old_from() and cheat_kr(new.summary) is not null
       and not coalesce((select q.game_admin from players q where q.id = new.player_id), false) then
      perform cheat_flag(new.player_id, 'old', 0, jsonb_build_object('why', 'old'));
    end if;
    return null;
  end if;
  update cheat_flags set cleared_at = now() where player_id = new.player_id and kind = 'old' and cleared_at is null;
  select * into pl from players where id = new.player_id;
  if coalesce(pl.game_admin, false) then return null; end if;
  select * into cc from cheat_cash c where c.player_id = new.player_id;
  since := case when first then coalesce(pl.created_at, now()) else coalesce(old.updated_at, now()) end;
  -- (the save before could not be read: the time runs from the last one that could, cheat_cash.base)
  if not first and not cheat_sum_ok(osum) and cheat_sum_ok(cc.base) and (cc.base ->> '_at') ~ '^[0-9]{1,12}(\.[0-9]+)?$' then
    since := least(since, to_timestamp((cc.base ->> '_at')::double precision));
  end if;
  if exists (select 1 from fixes f where f.player_id = new.player_id and f.revoked_at is null and (f.done_at is null or f.done_at > since - interval '15 minutes')) then return null; end if;
  -- (a boat handed over is in the game before broker_done says so: every row not yet done, and the ones done since the save before)
  select coalesce(jsonb_agg(g.data ->> 'type'), '[]'::jsonb) into mkt from broker_ledger g where g.player_id = new.player_id and g.kind = 'boat'
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  prior := cheat_sum_ok(osum) or cheat_sum_ok(cc.base) or exists (select 1 from save_hist h where h.player_id = new.player_id and cheat_sum_ok(h.summary));
  for b in
    select 'prev'::text k, osum s where cheat_sum_ok(osum)
    union all select 'kept', cc.base where not cheat_sum_ok(osum) and cheat_sum_ok(cc.base)
    union all select 'start', new.summary || jsonb_build_object('cash', 15000, 'bank', 0, 'debt', 0) where first
    -- (a new game as it is, for an account the check has read before: «Start på nytt» is never a rise)
    union all select 'new', jsonb_build_object('cash', 15000, 'bank', 0, 'debt', 0, 'types', jsonb_build_array('trebat'), 'licv', 0) where not first and prior
    union all select 'hist', h.summary from save_hist h where h.player_id = new.player_id and cheat_sum_ok(h.summary)
  loop
    select * into st from cheat_step(b.s, new.summary, mkt, b.k = 'new');
    if rise is null or st.rise < rise then rise := st.rise; ain := st.a_in; aout := st.a_out; bsum := b.s; bkind := b.k; end if;
  end loop;
  -- the table between players: a buy-in the game applied since the save before (pk_done, no slack) is money that must have been there,
  -- so it counts back on the rise; else money written in could hide behind a buy-in and come out explained as the payout (kontrollen 05.12.2026)
  if rise is not null then
    select coalesce(sum(-g.kr), 0) into pkb from pk_ledger g where g.player_id = new.player_id and g.kind = 'buy' and g.done_at > since and g.done_at <= now();
    rise := rise + pkb;
  end if;
  if rise is null or rise <= 0 then return null; end if;   -- (null: the first readable save of an account that has saved before)
  hrs := least(greatest(extract(epoch from (now() - since)) / 3600.0, 0), 21 * 24);
  select coalesce(sum(greatest(coalesce((select v.hold from cheat_vt v where v.vtype = left(e, 16)), 0), 500)), 500) * 30.0 into rate
    from jsonb_array_elements_text(new.summary -> 'types') e;
  cap := rate * hrs;
  if rise <= cap then return null; end if;
  select coalesce(sum(l.kg * 2 * coalesce((select s.kr from cheat_sp s where s.sp = l.sp), 150)), 0) into land
    from landings l where l.player_id = new.player_id and l.at > since - interval '15 minutes';
  select coalesce(sum(g.kr), 0) into led from broker_ledger g where g.player_id = new.player_id and g.kr > 0
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  -- the card table in the pub (20261204100000_poker_ledger.sql): what she won from the bygd's card players at each pub, at most what
  -- the three there can have lost (POKER_PORT a pub in two hours; what is over stands unexplained, as before)
  -- (pk_now and pk_before: not b, which is the loop's record above)
  select coalesce(sum(least(pk_now.kr, greatest(0, poker_port() - coalesce(pk_before.kr, 0)))), 0) into pok
    from (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0 and x.at > since - interval '15 minutes' group by x.port) pk_now
    left join (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0
                 and x.at <= since - interval '15 minutes' and x.at > since - interval '15 minutes' - interval '2 hours' group by x.port) pk_before on pk_before.port = pk_now.port;
  -- the table between players (20261205100000_poker_bord.sql): what the ledger paid out, less the unusual (Jonas «Nettostrøm per par»)
  -- (the unusual is worked out for each sitting when she gets up, pk_payout: pk_ledger.odd)
  select coalesce(sum(g.kr), 0), coalesce(sum(g.odd), 0) into pko, pku from pk_ledger g where g.player_id = new.player_id and g.kind = 'out'
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  pkx := greatest(0, pko - pku);
  -- the fiskarlag's agreements (20261207230000_lag2_avtale.sql): the bonus a member has to fetch, or has fetched since the last save
  select coalesce(sum(y.kr), 0) into lgb from lag2_pay y where y.player_id = new.player_id and (y.got_at is null or y.got_at > since - interval '15 minutes');
  rest := rise - (land + led + pok + pkx + lgb + cap);
  if rest <= 0 then return null; end if;
  -- the bucket: one hour of the fleet's hold at 30 kr a kg, full at the start, for what comes in one piece
  tok := least(rate, coalesce(cc.tok, rate) + rate * greatest(extract(epoch from (now() - coalesce(cc.tok_at, now()))) / 3600.0, 0));
  used := least(tok, rest); u := rest - used;
  acc := greatest(coalesce(cc.kr, 0) - 300000.0 * greatest(extract(epoch from (now() - coalesce(cc.at, now()))) / 86400.0, 0), 0) + u;
  insert into cheat_cash (player_id, kr, at, tok, tok_at) values (new.player_id, acc, now(), tok - used, now())
    on conflict (player_id) do update set kr = excluded.kr, at = excluded.at, tok = excluded.tok, tok_at = excluded.tok_at;
  if acc > 300000 then
    perform cheat_flag(new.player_id, 'cash', round(acc - 300000)::bigint, jsonb_build_object('v', 2, 'base', bkind,
      'cash0', cheat_kr(bsum), 'cash1', cheat_kr(new.summary), 'bank0', cheat_num(bsum, 'bank'), 'bank1', cheat_num(new.summary, 'bank'),
      'debt0', cheat_num(bsum, 'debt'), 'debt1', cheat_num(new.summary, 'debt'), 'w0', cheat_w(bsum), 'w1', cheat_w(new.summary),
      'in', ain, 'out', aout, 'rise', rise, 'hours', round(hrs::numeric, 2), 'land', round(land), 'ledger', led, 'poker', round(pok),
      'table', round(pkx), 'unusual', round(pku), 'buyin', pkb, 'lag', round(lgb), 'cap', round(cap), 'bucket', round(used),
      'unexplained', round(u), 'day', round(acc), 'first', first, 'market', jsonb_array_length(mkt) > 0,
      'types0', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(bsum -> 'types') e), ''), 200),
      'types1', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(new.summary -> 'types') e), ''), 200)));
  end if;
  return null;
exception when others then return null;   -- a check must never stop a save
end $function$;


revoke all on function public.lag2_w(timestamptz), public.lag2_w_from(int), public.lag2_w_to(int), public.lag2_avt_kg(text, int), public.lag2_avt_pct(int), public.lag2_avt_min(int),
  public.lag2_avtale_sum(bigint), public.lag2_avtale_tick(bigint), public.lag2_avtale_close(bigint), public.lag2_avtale_f(int, int, int),
  public.lag2_avtale_sign_as(text, text, text, int, real, real, timestamptz), public.lag2_avtale_auto(bigint, timestamptz) from public, anon, authenticated;
revoke all on function public.lag2_avtale_sign(text, text, int, real, real), public.lag2_avtale_wish(text, text, int), public.lag2_avtale_get(), public.lag2_avtale_claim(bigint),
  public.lag2_avtale_done(bigint), public.lag2_mottak_top(text), public.admin_lag2_avtale(int), public.lag2_leave(), public.lag2_kick(text) from public, anon, authenticated;
grant execute on function public.lag2_avtale_sign(text, text, int, real, real), public.lag2_avtale_wish(text, text, int), public.lag2_avtale_get(), public.lag2_avtale_claim(bigint),
  public.lag2_avtale_done(bigint), public.lag2_mottak_top(text), public.admin_lag2_avtale(int), public.lag2_leave(), public.lag2_kick(text) to authenticated;
