-- Fiskarlag 2, FL7 (steg 205; docs/planer/fiskarlag-2.md, docs/planer/fiskarlag-2-be-laget.md; core/09r-lag.js LAG_HELP, ui/10x-lag.js):
-- «Be laget». A member asks her lag for one thing: ice, bait or the mending of nets. Up to three other members give one part each.
--
-- Jonas' choices 08.12.2026: one part is 200 kg of ice, 20 kg of bait or mending worth 600 kr («Det dobbelte»), and the one who asks
-- gets at most 4 000 kr of value in a day (measured in production the same day, numbers only: the median landing of the last thirty
-- days was 16 600 kr and 500 kg, so the ceiling is about a quarter of one landing); ice and bait come from the giver's own stock and
-- the mending is work that costs her nothing («Bare eget lager»); the giver's points count in the step of the lag's week, not in the
-- league («Bare ukas trinn»).
--
-- What moves is never kroner, gear, a boat or anything bought: no function here takes an amount, and the amounts and the values are
-- the server's own (lag2_help_qty, lag2_help_kr), never something the game sends. The game sends the kind (one of three) and, for
-- bait, which of the game's baits it is. The stocks lie in each player's own save, so the server cannot see that the giver had the
-- ice: the ceilings are the guard (three asks a day, three parts an ask, ten parts a day from one giver, 4 000 kr a day to one
-- member), and they hold here. Two accounts of one person can make no more than that. An account that is out of what is shared
-- (cheat_out_world), banned or a guest neither asks, gives nor gets.
--
-- The parts are written in a ledger and fetched by the one who asked in two steps, as the quota cooperation's (lag2_help_claim says
-- the rows, the same answer until lag2_help_done says they are in her save): an answer lost on the way loses nothing and doubles
-- nothing. The check of the kroner is not touched: ice, bait and the state of a net are not kroner.
--
-- The giver gets 2 points a part, 20 a week at the most, in the step of her lag's week (lag2_uke.gp, beside the points of what is
-- landed: the leaderboard of the lags and the league read pts and lp as before).
--
-- Moved here from FL2: a catch mark shared with the lag goes to the new lag (lag2_mark_share, lag2_marks_get; the old harbour club's
-- mark_share and marks_get are as they were), and the open asks for a tow from members of my lag (lag2_tows).
--
-- Only additions, safe to run twice: two tables, a column with a default, new functions, and new bodies with the same signature and
-- the same answer plus new fields for lag2_uke_count and lag2_avtale_get (both from 20261208060000_lag2_rep.sql, the newest).

create table if not exists public.lag2_help (
  id bigserial primary key,
  lag bigint references public.lag2(id) on delete set null,   -- (kept when the lag ends: her asks of the day still count, and the parts given to them are still known)
  player_id text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('is', 'agn', 'bot')),
  n int not null default 0 check (n between 0 and 3),   -- the parts given
  at timestamptz not null default now()
);
create index if not exists lag2_help_lag on public.lag2_help (lag, at desc);
create index if not exists lag2_help_player on public.lag2_help (player_id, at desc);
alter table public.lag2_help enable row level security;
revoke all on public.lag2_help from anon, authenticated;

-- one row per part given. qty: kilos of ice or bait, or the kroner the mending is worth; kr: the value counted against the ceiling of
-- the one who gets it; sub: the bait; w: the lag's week it was given in; got_at: her game has it in the save; thanked_at: «Takk»
create table if not exists public.lag2_help_ledger (
  id bigserial primary key,
  help bigint references public.lag2_help(id) on delete set null,
  lag bigint references public.lag2(id) on delete set null,
  giver text references public.players(id) on delete set null,
  taker text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('is', 'agn', 'bot')),
  sub text not null default '' check (sub ~ '^[a-z]{0,16}$'),
  qty int not null check (qty > 0 and qty <= 2000),
  kr int not null check (kr > 0 and kr <= 2000),
  w int not null,
  at timestamptz not null default now(),
  got_at timestamptz,
  thanked_at timestamptz
);
create unique index if not exists lag2_help_ledger_one on public.lag2_help_ledger (help, giver) where help is not null and giver is not null;
create index if not exists lag2_help_ledger_taker on public.lag2_help_ledger (taker, at desc);
create index if not exists lag2_help_ledger_due on public.lag2_help_ledger (taker) where got_at is null;
create index if not exists lag2_help_ledger_giver on public.lag2_help_ledger (giver, at desc);
create index if not exists lag2_help_ledger_lag on public.lag2_help_ledger (lag, w);
alter table public.lag2_help_ledger enable row level security;
revoke all on public.lag2_help_ledger from anon, authenticated;

alter table public.lag2_uke add column if not exists gp int not null default 0;   -- the givers' points of the week (in the step, not in pts)

-- the numbers, the same as LAG_HELP in core/09r-lag.js (tests/unit/lag.test.mjs reads these functions and holds the two together).
-- One part: kilos of ice, kilos of bait, or the kroner of mending at the net loft's price
create or replace function public.lag2_help_qty(p_kind text) returns int language sql immutable set search_path = '' as $$
  select case p_kind when 'is' then 200 when 'agn' then 20 when 'bot' then 600 end
$$;
-- what a part counts against the ceiling, in kroner: the ice at the chute's 1.5 kr a kilo, the bait at 20 kr a kilo whatever bait it is, the mending as it is
create or replace function public.lag2_help_kr(p_kind text) returns int language sql immutable set search_path = '' as $$
  select case p_kind when 'is' then 300 when 'agn' then 400 when 'bot' then 600 end
$$;
-- the ceilings: 'cap' the kroner of value a member gets in a day, 'asks' her asks a day, 'per' the parts an ask takes, 'gifts' the
-- parts a member gives in a day, 'pts' the points a part gives the giver, and 'ptsmax' the most in a week
create or replace function public.lag2_help_max(p_what text) returns int language sql immutable set search_path = '' as $$
  select case p_what when 'cap' then 4000 when 'asks' then 3 when 'per' then 3 when 'gifts' then 10 when 'pts' then 2 when 'ptsmax' then 20 end
$$;
create or replace function public.lag2_help_pts(p_n int) returns int language sql immutable set search_path = '' as $$
  select least(public.lag2_help_max('ptsmax'), public.lag2_help_max('pts') * greatest(coalesce(p_n, 0), 0))
$$;
-- the game's baits (BAITS in core/10-gear.js)
create or replace function public.lag2_help_bait(p_sub text) returns boolean language sql immutable set search_path = '' as $$
  select coalesce(p_sub in ('makrell', 'krabbe', 'reke', 'sei', 'krill', 'sild', 'blekksprut', 'saury'), false)
$$;
-- may this account ask, give and get: signed up, not banned, and not out of what is shared
create or replace function public.lag2_help_ok(p text) returns boolean language sql stable security definer set search_path = public as $$
  select p is not null and exists (select 1 from players pl where pl.id = p and not pl.guest) and not lag2_banned(p) and not cheat_out_world(p)
$$;

-- a member's points for what she has given in a week in a lag, and the lag's: the sum over those who are members now and not out of
-- what is shared. The ceiling of the week is hers, not the lag's: her first ten parts of the week count, in the lag each was given in,
-- so one who changes lag gives no more than 20 points in all (the independent control 08.12.2026)
create or replace function public.lag2_help_gp_of(p text, l bigint, wk int) returns int language sql stable security definer set search_path = public as $$
  select lag2_help_pts((select count(*)::int from (select g.lag, row_number() over (order by g.id) as rn from lag2_help_ledger g where g.giver = p and g.w = wk) x
                         where x.lag = l and x.rn <= lag2_help_max('ptsmax') / lag2_help_max('pts')))
$$;
create or replace function public.lag2_help_gp(l bigint, wk int) returns int language sql stable security definer set search_path = public as $$
  select coalesce(sum(lag2_help_gp_of(m.player_id, l, wk)), 0)::int from lag2_members m where m.lag = l and not cheat_out_world(m.player_id)
$$;

-- ask my lag for one thing: 'ok', 'bad' (no such thing), 'lag' (in no lag), 'open' (an ask of mine for the same stands), 'max' (three
-- asks the last day), or 'no'. An ask stands for a day, or until three have given
create or replace function public.lag2_help_ask(p_kind text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null or is_guest() or not lag2_help_ok(p) then return 'no'; end if;
  if lag2_help_qty(p_kind) is null then return 'bad'; end if;
  perform pg_advisory_xact_lock(hashtextextended('lag2_help:' || p, 0));   -- (one call at a time per account)
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return 'lag'; end if;
  if exists (select 1 from lag2_help h where h.player_id = p and h.kind = p_kind and h.n < lag2_help_max('per') and h.at > now() - interval '1 day') then return 'open'; end if;
  if (select count(*) from lag2_help h where h.player_id = p and h.at > now() - interval '1 day') >= lag2_help_max('asks') then return 'max'; end if;
  insert into lag2_help (lag, player_id, kind) values (l, p, p_kind);
  delete from lag2_help h where h.at < now() - interval '30 days';
  return 'ok';
end $$;

-- give one part to an ask of another member of my lag (p_sub: the bait, for an ask for bait): 'ok', 'gone' (no such ask, a day old,
-- or she is not in the lag now), 'self', 'full' (three have given), 'again' (I have given to it), 'max' (ten parts from me the last
-- day), 'cap' (she has got the day's value), 'bad' (not one of the game's baits), or 'no'. The amount and the value are the server's
create or replace function public.lag2_help_give(p_id bigint, p_sub text default '') returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); h lag2_help; sb text := '';
begin
  if p is null or is_guest() or not lag2_help_ok(p) then return 'no'; end if;
  perform pg_advisory_xact_lock(hashtextextended('lag2_help:' || p, 0));          -- (the giver: her ten a day)
  perform pg_advisory_xact_lock(7196, (coalesce(p_id, 0) % 2000000000)::int);    -- (the ask: its three parts)
  select * into h from lag2_help where id = p_id;
  if h.id is null or h.at <= now() - interval '1 day' then return 'gone'; end if;
  if h.player_id = p then return 'self'; end if;
  perform pg_advisory_xact_lock(7195, hashtext(h.player_id));                     -- (the one who gets it: her value of the day)
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = h.lag) then return 'no'; end if;
  if not exists (select 1 from lag2_members m where m.player_id = h.player_id and m.lag = h.lag) or not lag2_help_ok(h.player_id) then return 'gone'; end if;
  if h.n >= lag2_help_max('per') then return 'full'; end if;
  if exists (select 1 from lag2_help_ledger g where g.help = h.id and g.giver = p) then return 'again'; end if;
  if (select count(*) from lag2_help_ledger g where g.giver = p and g.at > now() - interval '1 day') >= lag2_help_max('gifts') then return 'max'; end if;
  if coalesce((select sum(g.kr) from lag2_help_ledger g where g.taker = h.player_id and g.at > now() - interval '1 day'), 0) + lag2_help_kr(h.kind) > lag2_help_max('cap') then return 'cap'; end if;
  if h.kind = 'agn' then
    if not lag2_help_bait(p_sub) then return 'bad'; end if;
    sb := p_sub;
  end if;
  insert into lag2_help_ledger (help, lag, giver, taker, kind, sub, qty, kr, w) values (h.id, h.lag, p, h.player_id, h.kind, sb, lag2_help_qty(h.kind), lag2_help_kr(h.kind), lag2_w());
  update lag2_help set n = n + 1 where id = h.id;
  return 'ok';
exception when unique_violation then return 'again';
end $$;

-- the parts given to me that are not in my save: {ok:true, upto, rows:[{id, kind, sub, qty, user}]}: the rows after p_after (the last
-- row my game has; 0 for none) that are not said to be had, forty at the most, oldest first. The same answer comes for the same rows
-- until the game has said so (lag2_help_done). {ok:false} when there is nothing
create or replace function public.lag2_help_claim(p_after bigint default 0) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); r jsonb; u bigint;
begin
  -- (an account that is banned or out of what is shared gets nothing while it is so; the rows wait)
  if p is null or not lag2_help_ok(p) then return jsonb_build_object('ok', false); end if;
  select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'sub', x.sub, 'qty', x.qty,
           'user', coalesce((select nm.name from names nm where nm.player_id = x.giver and nm.removed_at is null), '')) order by x.id), max(x.id) into r, u
    from (select g.* from lag2_help_ledger g where g.taker = p and g.got_at is null and g.id > coalesce(p_after, 0) order by g.id limit 40) x;
  if r is null then return jsonb_build_object('ok', false); end if;
  return jsonb_build_object('ok', true, 'upto', u, 'rows', r);
end $$;
-- my game has the rows up to p_upto: 'ok' (also when it was said before), or 'no'
create or replace function public.lag2_help_done(p_upto bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or p_upto is null then return 'no'; end if;
  update lag2_help_ledger g set got_at = now() where g.taker = p and g.got_at is null and g.id <= p_upto;
  return 'ok';
end $$;

-- «Takk» for a part given to me, a fixed gesture: 'ok' (also when it was said before), or 'no'
create or replace function public.lag2_help_thank(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or p_id is null or not exists (select 1 from lag2_help_ledger g where g.id = p_id and g.taker = p) then return 'no'; end if;
  update lag2_help_ledger g set thanked_at = now() where g.id = p_id and g.taker = p and g.thanked_at is null;
  return 'ok';
end $$;

-- «Be laget» for me: {lag:true, w, asks:[{id, kind, n, per, user, from (the public id), me, mine (I have given to it), age (s)}] (the
-- lag's open asks, mine first), left:{asks, gifts, kr} (what I have left the last day: asks, parts to give, value to get),
-- due:{n, upto} (parts to fetch), gave:[the asks I have given to the last thirty days] (so a game that was cut off knows whether its part
-- went through; also in the answer without a lag), got:[{id, kind, sub, qty, user, thanked, age}] (the parts I got the last two days, twelve at the most),
-- thanks:[{id, user, kind, age}] (my parts she has thanked for, the last two days), members:[{id, gitt, fatt}] (this week, in this lag),
-- gp (my points of the week for what I have given), qty, kr, max (the numbers)}. In no lag: {lag:false, due, gave}. Null when not signed in
create or replace function public.lag2_help_get() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); l bigint; wk int := lag2_w(); due jsonb; gave jsonb;
begin
  if p is null then return null; end if;
  select jsonb_build_object('n', count(*), 'upto', coalesce(max(g.id), 0)) into due from lag2_help_ledger g where g.taker = p and g.got_at is null and lag2_help_ok(p);
  gave := coalesce((select jsonb_agg(x.help) from (select g.help from lag2_help_ledger g where g.giver = p and g.help is not null and g.at > now() - interval '30 days' order by g.id desc limit 400) x), '[]'::jsonb);
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return jsonb_build_object('lag', false, 'due', due, 'gave', gave); end if;
  return jsonb_build_object('lag', true, 'w', wk, 'due', due,
    'asks', coalesce((select jsonb_agg(jsonb_build_object('id', h.id, 'kind', h.kind, 'n', h.n, 'per', lag2_help_max('per'),
        'user', coalesce((select nm.name from names nm where nm.player_id = h.player_id and nm.removed_at is null), ''), 'from', left(md5('dsb' || h.player_id), 10),
        'me', h.player_id = p, 'mine', exists (select 1 from lag2_help_ledger g where g.help = h.id and g.giver = p),
        'age', round(extract(epoch from (now() - h.at))::numeric)) order by (h.player_id = p) desc, h.at)
      from (select z.* from lag2_help z join lag2_members m on m.player_id = z.player_id and m.lag = z.lag
             where z.lag = l and z.n < lag2_help_max('per') and z.at > now() - interval '1 day' and (z.player_id = p or lag2_help_ok(z.player_id)) order by z.at limit 40) h), '[]'::jsonb),
    'left', jsonb_build_object(
      'asks', greatest(0, lag2_help_max('asks') - (select count(*) from lag2_help h where h.player_id = p and h.at > now() - interval '1 day'))::int,
      'gifts', greatest(0, lag2_help_max('gifts') - (select count(*) from lag2_help_ledger g where g.giver = p and g.at > now() - interval '1 day'))::int,
      'kr', greatest(0, lag2_help_max('cap') - coalesce((select sum(g.kr) from lag2_help_ledger g where g.taker = p and g.at > now() - interval '1 day'), 0))::int),
    'gave', gave,
    'got', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'sub', x.sub, 'qty', x.qty, 'thanked', x.thanked_at is not null,
        'user', coalesce((select nm.name from names nm where nm.player_id = x.giver and nm.removed_at is null), ''), 'age', round(extract(epoch from (now() - x.at))::numeric)) order by x.id desc)
      from (select g.* from lag2_help_ledger g where g.taker = p and g.at > now() - interval '2 days' order by g.id desc limit 12) x), '[]'::jsonb),
    'thanks', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind,
        'user', coalesce((select nm.name from names nm where nm.player_id = x.taker and nm.removed_at is null), ''), 'age', round(extract(epoch from (now() - x.thanked_at))::numeric)) order by x.thanked_at desc)
      from (select g.* from lag2_help_ledger g where g.giver = p and g.thanked_at > now() - interval '2 days' order by g.thanked_at desc limit 12) x), '[]'::jsonb),
    'members', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || m.player_id), 10),
        'gitt', (select count(*) from lag2_help_ledger g where g.giver = m.player_id and g.lag = l and g.w = wk),
        'fatt', (select count(*) from lag2_help_ledger g where g.taker = m.player_id and g.lag = l and g.w = wk)))
      from lag2_members m where m.lag = l), '[]'::jsonb),
    'gp', lag2_help_gp_of(p, l, wk),
    'qty', jsonb_build_object('is', lag2_help_qty('is'), 'agn', lag2_help_qty('agn'), 'bot', lag2_help_qty('bot')),
    'kr', jsonb_build_object('is', lag2_help_kr('is'), 'agn', lag2_help_kr('agn'), 'bot', lag2_help_kr('bot')),
    'max', jsonb_build_object('cap', lag2_help_max('cap'), 'asks', lag2_help_max('asks'), 'per', lag2_help_max('per'), 'gifts', lag2_help_max('gifts'), 'pts', lag2_help_max('pts'), 'ptsmax', lag2_help_max('ptsmax')));
end $$;

-- the admin's days of «Be laget» (counts only): [{d, asks, parts, is, agn, bot, askers, givers, hour (asks with a part within an hour), fetched}]
create or replace function public.admin_lag2_help(p_days int default 14) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('d', v.d,
      'asks', (select count(*) from lag2_help h where h.at >= v.d and h.at < v.d + interval '1 day'),
      'askers', (select count(distinct h.player_id) from lag2_help h where h.at >= v.d and h.at < v.d + interval '1 day'),
      'hour', (select count(*) from lag2_help h where h.at >= v.d and h.at < v.d + interval '1 day'
                and exists (select 1 from lag2_help_ledger g where g.help = h.id and g.at < h.at + interval '1 hour')),
      'parts', (select count(*) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day'),
      'is', (select count(*) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day' and g.kind = 'is'),
      'agn', (select count(*) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day' and g.kind = 'agn'),
      'bot', (select count(*) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day' and g.kind = 'bot'),
      'givers', (select count(distinct g.giver) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day'),
      'fetched', (select count(*) from lag2_help_ledger g where g.at >= v.d and g.at < v.d + interval '1 day' and g.got_at is not null)) order by v.d desc)
    from (select generate_series(date_trunc('day', now()) - (least(greatest(coalesce(p_days, 14), 1), 60) - 1) * interval '1 day', date_trunc('day', now()), interval '1 day') as d) v), '[]'::jsonb);
end $$;

-- ---------- the catch marks to the new lag (moved here from FL2) ----------
-- share a mark with my fiskarlag: 'ok', 'max' (5 in 4 hours, counted with the marks shared with friends), 'nolag' or 'no'. The lag
-- stands in shared_marks.lag as 'l2-<id>' (the old harbour clubs' are the harbour's id)
create or replace function public.lag2_mark_share(x real, y real, kgph int, g text, kgu real, soak int, q real) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null or is_guest() or not exists (select 1 from players where id = p and not guest) or lag2_banned(p) then return 'no'; end if;
  if lag2_mark_share.x is null or lag2_mark_share.y is null or lag2_mark_share.x <> lag2_mark_share.x or lag2_mark_share.y <> lag2_mark_share.y
     or abs(lag2_mark_share.x) > 5000 or abs(lag2_mark_share.y) > 5000 then return 'no'; end if;
  if coalesce(lag2_mark_share.g, '') not in ('', 'line', 'garn', 'teine') then return 'no'; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return 'nolag'; end if;
  perform pg_advisory_xact_lock(hashtextextended('lag2_mark:' || p, 0));
  if (select count(*) from shared_marks s where s.from_id = p and s.at > now() - interval '4 hours') >= 5 then return 'max'; end if;
  insert into shared_marks (from_id, scope, lag, x, y, kgph, g, kgu, soak, q)
  values (p, 'l', 'l2-' || l, lag2_mark_share.x, lag2_mark_share.y, greatest(0, least(coalesce(lag2_mark_share.kgph, 0), 5000)), coalesce(lag2_mark_share.g, ''),
          case when lag2_mark_share.kgu is null then null else greatest(0, least(lag2_mark_share.kgu, 1000)) end,
          case when lag2_mark_share.soak is null then null else greatest(0, least(lag2_mark_share.soak, 500)) end,
          case when lag2_mark_share.q is null then null else greatest(0, least(lag2_mark_share.q, 20)) end);
  delete from shared_marks where at < now() - interval '1 day';
  return 'ok';
end $$;
-- the marks shared with me in the last 4 hours (marks_get, 20261009200000_shared_marks.sql, with the new lag for the old harbour
-- club): by a friend to her friends, or by one who is a member of my lag now to the lag; never my own, and not from one out of what is shared
create or replace function public.lag2_marks_get() returns jsonb
language sql stable security definer set search_path = public as $$
  with me as (select pid() as p),
       fr as (select case when f.a = (select p from me) then f.b else f.a end as id from friends f where f.a = (select p from me) or f.b = (select p from me)),
       lg as (select 'l2-' || m.lag as k, m.lag from lag2_members m where m.player_id = (select p from me))
  select coalesce(jsonb_agg(jsonb_build_object('id', m.id, 'from', coalesce(nm.name, ''), 'scope', m.scope, 'x', m.x, 'y', m.y, 'kgph', m.kgph, 'g', m.g,
           'kgu', m.kgu, 'soak', m.soak, 'q', m.q, 'age', round(extract(epoch from (now() - m.at))::numeric)) order by m.at desc), '[]'::jsonb)
    from (select * from shared_marks s where s.at > now() - interval '4 hours' and s.from_id <> (select p from me)
            and ((s.scope = 'f' and s.from_id in (select id from fr))
              or (s.scope = 'l' and s.lag is not null and s.lag = (select k from lg)
                  and exists (select 1 from lag2_members m2 where m2.player_id = s.from_id and m2.lag = (select lag from lg)) and not cheat_out_world(s.from_id)))
          order by s.at desc limit 100) m
    left join names nm on nm.player_id = m.from_id and nm.removed_at is null
$$;

-- ---------- a call for a tow from a member of my lag (moved here from FL2) ----------
-- the open asks for a tow (tows, 20261009260000_tows.sql) from the other members of my lag, wherever they lie: [{id, user, boat, age}].
-- The game marks them «Fra laget» in the chart (among the asks tow_open gave it) and says them in the lag's channel
create or replace function public.lag2_tows() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'user', coalesce(nm.name, ''), 'boat', coalesce(pr.boat, ''),
           'age', round(extract(epoch from (now() - t.at))::numeric)) order by t.at desc), '[]'::jsonb)
    from tows t join lag2_members a on a.player_id = t.needer join lag2_members b on b.lag = a.lag and b.player_id = pid()
    left join names nm on nm.player_id = t.needer and nm.removed_at is null left join presence pr on pr.player_id = t.needer
   where t.st = 'ask' and t.needer is distinct from pid() and t.at > now() - interval '20 minutes'
$$;

-- ---------- the points of what is given, in the step of the lag's week ----------
-- a lag's week counted (20261208060000_lag2_rep.sql), as it was, with the givers' points: kept beside the points (gp) and counted in
-- the step. pts, the place on the leaderboard and the league points (lp) are what is landed, as before
create or replace function public.lag2_uke_count(l bigint, wk int) returns void language plpgsql security definer set search_path = public as $$
declare r record;
begin
  insert into lag2_uke_m (player_id, w, hold)
    select m.player_id, wk, lag2_uke_hold(m.player_id) from lag2_members m
     where (l is null or m.lag = l) and not exists (select 1 from lag2_uke_m q where q.player_id = m.player_id and q.w = wk)
  on conflict (player_id, w) do nothing;
  insert into lag2_uke (lag, w, pts, n, act, fyl, step, lp, gp, at)
    select x.lag, wk, x.pts, x.n, x.act, av.fyl, lag2_uke_step(x.pts + lag2_help_gp(x.lag, wk)), lag2_liga_pts4(x.top, av.a1, av.a2, av.a3, av.a4), lag2_help_gp(x.lag, wk), now()
      from (select s.lag, coalesce(sum(s.pts) filter (where not s.ut), 0)::int as pts, count(*) filter (where s.pts >= 20 and not s.ut) as n, count(*) filter (where s.pts > 0 and not s.ut) as act,
                   coalesce(sum(s.pts) filter (where not s.ut and s.rn <= 10), 0)::int as top
              from (select q.*, row_number() over (partition by q.lag order by q.ut, q.pts desc, q.player_id) as rn from lag2_uke_sum(l, wk) q) s
              join lag2 g on g.id = s.lag group by s.lag) x
     cross join lateral (select count(*) as fyl, count(*) filter (where a.size = 1)::int as a1, count(*) filter (where a.size = 2)::int as a2, count(*) filter (where a.size = 3)::int as a3, count(*) filter (where a.size = 4)::int as a4
                           from lag2_avtale a where a.lag = x.lag and a.w = wk and a.hit_at is not null) av
  on conflict (lag, w) do update set pts = excluded.pts, n = excluded.n, act = excluded.act, fyl = excluded.fyl, step = excluded.step, lp = excluded.lp, gp = excluded.gp, at = excluded.at
    where lag2_uke.done_at is null;
  for r in select u.lag from lag2_uke u join lag2 g on g.id = u.lag
            where u.w = wk and (l is null or u.lag = l) and not exists (select 1 from lag2_liga q where q.lag = u.lag and q.s >= lag2_liga_s(wk))
              and exists (select 1 from lag2_uke u2 where u2.lag = u.lag and u2.w between 4 * lag2_liga_s(wk) and 4 * lag2_liga_s(wk) + 3 and u2.lp > 0) order by g.at, g.id loop
    perform lag2_liga_enter(r.lag, lag2_liga_s(wk));
  end loop;
end $$;

-- my lag's agreements and week (20261208060000_lag2_rep.sql), as it was, with the givers' points in uke: gp (the lag's), gp_me (mine),
-- and step counted with them
create or replace function public.lag2_avtale_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; wk int := lag2_w(); a record; due jsonb; uk jsonb; tot int; me jsonb; fx record; gp int := 0;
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
  select u.pts, u.n, u.done_at, u.gp into fx from lag2_uke u where u.lag = l and u.w = wk;
  gp := lag2_help_gp(l, wk);
  if fx.done_at is not null then tot := fx.pts; gp := fx.gp; end if;   -- (the week is over: the result as it was fixed)
  uk := jsonb_build_object('pts', tot, 'gp', gp, 'gp_me', lag2_help_gp_of(p, l, wk), 'step', lag2_uke_step(tot + gp), 'n', fx.n, 'done', fx.done_at is not null,
    'steps', jsonb_build_array(300, 800, 1500), 'min', 20, 'loads', 5, 'members', uk, 'me', me,
    'place', case when tot > 0 then (select 1 + count(*) from lag2_uke u where u.w = wk and u.pts > tot) end,
    'of', (select count(*) from lag2_uke u where u.w = wk and u.pts > 0),
    'prev', (select jsonb_build_object('pts', u.pts, 'gp', u.gp, 'step', u.step) from lag2_uke u where u.lag = l and u.w = wk - 1 and u.done_at is not null));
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

revoke all on function public.lag2_help_qty(text), public.lag2_help_kr(text), public.lag2_help_max(text), public.lag2_help_pts(int), public.lag2_help_bait(text), public.lag2_help_ok(text),
  public.lag2_help_gp_of(text, bigint, int), public.lag2_help_gp(bigint, int), public.lag2_uke_count(bigint, int) from public, anon, authenticated;
revoke all on function public.lag2_help_ask(text), public.lag2_help_give(bigint, text), public.lag2_help_claim(bigint), public.lag2_help_done(bigint), public.lag2_help_thank(bigint),
  public.lag2_help_get(), public.admin_lag2_help(int), public.lag2_mark_share(real, real, int, text, real, int, real), public.lag2_marks_get(), public.lag2_tows(),
  public.lag2_avtale_get() from public, anon, authenticated;
grant execute on function public.lag2_help_ask(text), public.lag2_help_give(bigint, text), public.lag2_help_claim(bigint), public.lag2_help_done(bigint), public.lag2_help_thank(bigint),
  public.lag2_help_get(), public.admin_lag2_help(int), public.lag2_mark_share(real, real, int, text, real, int, real), public.lag2_marks_get(), public.lag2_tows(),
  public.lag2_avtale_get() to authenticated;
