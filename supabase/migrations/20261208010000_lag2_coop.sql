-- Fiskarlag 2, FL4b part B (steg 202; docs/planer/fiskarlag-2-kvotesamarbeid.md; core/03d-quota.js COOP, ui/10x-lag.js): quota
-- cooperation between two members of a lag. The rule is the game's own from before (the cooperation with an NPC owner): the regulation
-- of the fishery for cod, haddock and saithe north of 62° N in 2026, § 31, read 07.12.2026 in J-209-2026 (fiskeridir.no; § 31 as in
-- J-187-2026): two boats with different owners in the closed group, both with a quota length under 11 m; the passive boat neither
-- fishes nor lands while it lasts; one cooperation per boat per quota year. Jonas 07.12.2026: the owner counts as signed on with the
-- one who fishes and gets her half also with the game closed; the reduced overregulation (§ 31 f) and the activity demand (§ 31 c)
-- stand as simplifications; either of the two can end it at any time, and neither can enter a new one that year. Only additions,
-- safe to run twice; nothing a released game calls is changed (the check of the kroner is the same trigger function, with two more
-- terms).
--  * the owner offers the quota of her right to her lag (lag2_coop_offer). The kilos lent are hers for the year as the game says
--    them, held to twice the 2026 quota of the quota length (lag2_coop_cap), less the cod she herself has landed in the closed group
--    that year as the server has it (landings), and less what she lands before a member takes it.
--  * a member of the same lag takes it (lag2_coop_take), with what is left of her own quota then. One row per account per quota
--    year, as owner or as the one who fishes (the two unique indexes and the checks).
--  * what goes on the owner's quota (lag2_coop_tick): the game says with each landing of cod in the closed group how many of its kilos
--    went on the partner's quota (landings.kgq, which the closed group did not use before: core/03-simulation.js wshLand; the game's
--    rule is the one it takes the owner's half by, ui/08-actions.js sell: the cod counted on the vessel quota beyond her own, for the
--    boat with the cooperation only). Here they count in the order they came, from the moment she took it, in the quota year, never
--    more than the landing's cod and up to the kilos lent. Half the value of those kilos is the owner's (the split is the game's
--    assumption, as with the NPC owner). The first build worked the kilos out here from all her cod, which was not what the game took
--    the half of (the fresh-fish scheme, a second boat: the kontroll 07.12.2026).
--  * the hole closed (kap. «Hullet» of the plan): both sides are written in one ledger row per landing, in one statement: the owner's
--    half, which she fetches in two steps (lag2_coop_claim says the kroner, the same answer until lag2_coop_done says they are
--    booked: an answer lost on the way loses nothing and doubles nothing), and the same kroner off what the landing explains for the
--    one who fishes in the check of the kroner (saves_cheat_check at the end: land less her rows, and the owner's rows explained as
--    the lag's bonus is). The value counted is held to what the check allows for the kilos (twice cheat_sp's price), so the two
--    together are not explained more kroner for a landing than it was before this file, once the owner's game has said the row is
--    booked (until then her row explains at each save, as a bonus not yet fetched does, lag2_pay). The game takes the same half off the one who
--    fishes when she lands (ui/08-actions.js sell); a game that does not, stands with kroner the check does not explain.
--  * ending (lag2_coop_end): either of the two, at any time; an offer nobody has taken is taken back and does not use the year. The
--    row of an ended one stands, so neither enters a new one that year. What is in the ledger stays the owner's, with no time limit,
--    also after she has left the lag or the lag has ended.

create table if not exists public.lag2_coop (
  id bigserial primary key,
  y smallint not null check (y between 2026 and 2400),
  owner text not null references public.players(id) on delete cascade,
  fisher text references public.players(id) on delete cascade,
  lag bigint references public.lag2(id) on delete set null,
  hj text not null check (hj in ('u7', 'h7', 'h8', 'h9', 'h10')),
  q_kg int not null check (q_kg > 0 and q_kg <= 100000),
  fhj text,
  own_left int not null default 0 check (own_left >= 0),
  used_kg numeric not null default 0,
  at timestamptz not null default now(),
  took_at timestamptz,
  ended_at timestamptz,
  ended_by text
);
create unique index if not exists lag2_coop_owner on public.lag2_coop (owner, y);
create unique index if not exists lag2_coop_fisher on public.lag2_coop (fisher, y) where fisher is not null;
create index if not exists lag2_coop_lag on public.lag2_coop (lag) where fisher is null;
alter table public.lag2_coop enable row level security;
revoke all on public.lag2_coop from anon, authenticated;

-- one row per landing that put cod on the owner's quota: kg the kilos of it that did, kr the owner's half of their value (and the same
-- kroner off what the landing explains for the one who fishes). l_at: when it was landed. got_at: the owner's game has booked it
create table if not exists public.lag2_coop_ledger (
  id bigserial primary key,
  coop bigint references public.lag2_coop(id) on delete set null,
  landing bigint not null unique,
  owner text not null references public.players(id) on delete cascade,
  fisher text references public.players(id) on delete set null,
  kg numeric not null check (kg > 0),
  kr bigint not null check (kr >= 0),
  l_at timestamptz not null,
  at timestamptz not null default now(),
  got_at timestamptz
);
create index if not exists lag2_coop_ledger_owner on public.lag2_coop_ledger (owner) where got_at is null;
create index if not exists lag2_coop_ledger_fisher on public.lag2_coop_ledger (fisher, l_at desc);
create index if not exists lag2_coop_ledger_coop on public.lag2_coop_ledger (coop);
alter table public.lag2_coop_ledger enable row level security;
revoke all on public.lag2_coop_ledger from anon, authenticated;

-- the most a quota length under 11 m can lend, in kilos: twice its cod quota in 2026 (§ 16: the quota factor times 8.4172 tonnes; the
-- game has the same factors in HJ, core/03d-quota.js, and tests/unit/ holds the two together). Null for every other quota length:
-- the open group and 11 m and over have no cooperation (§ 31)
create or replace function public.lag2_coop_cap(p_hj text) returns int language sql immutable set search_path = '' as $$
  select round(2 * 8417.2 * case p_hj when 'u7' then 1.2623 when 'h7' then 1.4918 when 'h8' then 1.7734 when 'h9' then 2.1698 when 'h10' then 2.3471 end)::int
$$;
-- the quota year now: the game's calendar year on the shared clock (as world_land works it out, 20261130120000_cheat_shared.sql)
create or replace function public.lag2_coop_y() returns int language sql stable set search_path = public as $$
  select extract(year from timestamp '2025-04-21 06:00' + make_interval(secs => world_gh() * 3600))::int
$$;
-- the share of the value the owner takes (COOP.share in the game)
create or replace function public.lag2_coop_share() returns numeric language sql immutable set search_path = '' as $$ select 0.5 $$;

-- a cooperation looked at: the landings that put cod on the owner's quota since last time are written in the ledger, once each
create or replace function public.lag2_coop_tick(c_id bigint) returns void language plpgsql security definer set search_path = public as $$
declare c lag2_coop; pmax numeric;
begin
  perform pg_advisory_xact_lock(7198, (coalesce(c_id, 0) % 2000000000)::int);
  select * into c from lag2_coop where id = c_id;
  if c.id is null or c.fisher is null or c.took_at is null then return; end if;
  select 2 * coalesce((select s.kr from cheat_sp s where s.sp = 'torsk'), 150) into pmax;
  insert into lag2_coop_ledger (coop, landing, owner, fisher, kg, kr, l_at)
    select c.id, r.id, c.owner, c.fisher, r.cnt, round(lag2_coop_share() * least(r.kr, r.kg * pmax) * r.cnt / r.kg), r.at
      from (select d.id, d.at, d.kg::numeric as kg, greatest(coalesce(d.kr, 0), 0)::numeric as kr,
                   greatest(0, least(sum(least(d.kgq, d.kg)::numeric) over w, c.q_kg) - (sum(least(d.kgq, d.kg)::numeric) over w - least(d.kgq, d.kg)::numeric)) as cnt
              from landings d
             -- (an hour after the end: a landing made before it that waited in the game's queue)
             where d.player_id = c.fisher and d.y = c.y and d.sp = 'torsk' and d.acc = 'lukket' and d.kgq > 0 and d.at >= c.took_at and (c.ended_at is null or d.at < c.ended_at + interval '1 hour')
            window w as (order by d.at, d.id)) r
     where r.cnt > 0 and r.kg > 0
    on conflict (landing) do nothing;
  update lag2_coop q set used_kg = coalesce((select sum(g.kg) from lag2_coop_ledger g where g.coop = q.id), 0) where q.id = c.id;
end $$;

-- the owner offers her right's quota for the year to her lag: 'ok', 'grp' (not a quota length under 11 m, § 31), 'have' (a
-- cooperation this quota year already), 'empty' (under 500 kg left to lend), 'bad' (no such year), 'no'
create or replace function public.lag2_coop_offer(p_hj text, p_y int, p_q int) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; cap int := lag2_coop_cap(p_hj); landed numeric; q int; sm jsonb;
begin
  if p is null then return 'no'; end if;
  if cap is null then return 'grp'; end if;
  if p_y is distinct from lag2_coop_y() then return 'bad'; end if;
  perform pg_advisory_xact_lock(7199, hashtext(p));   -- (one at a time per account: an offer and a take of hers cannot both get through)
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null or lag2_banned(p) or coalesce((select pl.guest from players pl where pl.id = p), true) then return 'no'; end if;
  select s.summary into sm from saves s where s.player_id = p;
  if sm ? 'hj' and jsonb_typeof(sm -> 'hj') = 'array' and not (sm -> 'hj') ? p_hj then return 'grp'; end if;
  if exists (select 1 from lag2_coop c where c.y = p_y and (c.owner = p or c.fisher = p)) then return 'have'; end if;
  select coalesce(sum(d.kg), 0) into landed from landings d where d.player_id = p and d.y = p_y and d.sp = 'torsk' and d.acc = 'lukket';
  q := least(greatest(coalesce(p_q, 0), 0), cap) - round(landed);
  if q < 500 then return 'empty'; end if;
  insert into lag2_coop (y, owner, lag, hj, q_kg) values (p_y, p, l, p_hj, q) on conflict do nothing;
  if not found then return 'have'; end if;
  return 'ok';
end $$;

-- a member of the owner's lag takes the offer, with her own quota length and what is left of her own cod quota (kept, not counted by): 'ok', 'grp', 'have',
-- 'taken' (another member took it), 'gone' (taken back, or the owner has landed it herself), 'no'
create or replace function public.lag2_coop_take(p_id bigint, p_hj text, p_own_left int) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); c lag2_coop; cap int := lag2_coop_cap(p_hj); sm jsonb; landed numeric; q int;
begin
  if p is null then return 'no'; end if;
  if cap is null then return 'grp'; end if;
  perform pg_advisory_xact_lock(7199, hashtext(p));
  perform pg_advisory_xact_lock(7198, (coalesce(p_id, 0) % 2000000000)::int);
  select * into c from lag2_coop where id = p_id;
  if c.id is null or c.y <> lag2_coop_y() then return 'gone'; end if;
  if c.owner = p or lag2_banned(p) or coalesce((select pl.guest from players pl where pl.id = p), true) then return 'no'; end if;
  if c.fisher is not null then return 'taken'; end if;
  if not exists (select 1 from lag2_members a join lag2_members b on b.lag = a.lag where a.player_id = p and b.player_id = c.owner) then return 'no'; end if;
  select s.summary into sm from saves s where s.player_id = p;
  if sm ? 'hj' and jsonb_typeof(sm -> 'hj') = 'array' and not (sm -> 'hj') ? p_hj then return 'grp'; end if;
  if exists (select 1 from lag2_coop x where x.y = c.y and (x.owner = p or x.fisher = p)) then return 'have'; end if;
  -- (what the owner landed herself after she offered it, is not lent)
  select coalesce(sum(d.kg), 0) into landed from landings d where d.player_id = c.owner and d.y = c.y and d.sp = 'torsk' and d.acc = 'lukket' and d.at >= c.at;
  q := c.q_kg - round(landed);
  if q < 500 then delete from lag2_coop where id = c.id and fisher is null; return 'gone'; end if;
  update lag2_coop set fisher = p, fhj = p_hj, q_kg = q, own_left = least(greatest(coalesce(p_own_left, 0), 0), 4 * cap), took_at = now() where id = c.id and fisher is null;
  if not found then return 'taken'; end if;
  return 'ok';
exception when unique_violation then return 'have';
end $$;

-- either of the two ends it: 'ok' (also when it was ended before), or 'no'. An offer nobody has taken is taken back by the owner and
-- does not use the year; one that was taken stands as ended, so neither enters a new one that quota year (§ 31)
create or replace function public.lag2_coop_end(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); c lag2_coop;
begin
  if p is null then return 'no'; end if;
  perform pg_advisory_xact_lock(7198, (coalesce(p_id, 0) % 2000000000)::int);
  select * into c from lag2_coop where id = p_id;
  if c.id is null or (c.owner <> p and c.fisher is distinct from p) then return 'no'; end if;
  if c.fisher is null then delete from lag2_coop where id = c.id and fisher is null; return 'ok'; end if;
  if c.ended_at is not null then return 'ok'; end if;
  perform lag2_coop_tick(c.id);
  update lag2_coop set ended_at = now(), ended_by = case when c.owner = p then 'owner' else 'fisher' end where id = c.id and ended_at is null;
  return 'ok';
end $$;

-- mine and my lag's: {mine:[{id, y, role ('owner' | 'fisher'), hj, q, used, own_left, taken, ended, by, user (the other's name)}] (the
-- four newest), offers:[{id, y, hj, q, user}] (what the other members of my lag offer, not taken), due:{kr, kg, n, upto} (the owner's
-- half not yet booked)}. Null when not signed in
create or replace function public.lag2_coop_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; x record;
begin
  if p is null then return null; end if;
  for x in select c.id from lag2_coop c where (c.owner = p or c.fisher = p) and c.fisher is not null
              and (c.ended_at is null or c.ended_at > now() - interval '1 day') order by c.id desc limit 4
  loop perform lag2_coop_tick(x.id); end loop;
  select m.lag into l from lag2_members m where m.player_id = p;
  return jsonb_build_object(
    'mine', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'y', c.y, 'role', case when c.owner = p then 'owner' else 'fisher' end, 'hj', c.hj, 'q', c.q_kg, 'used', round(c.used_kg),
        'own_left', c.own_left, 'taken', c.fisher is not null, 'ended', c.ended_at is not null, 'by', coalesce(c.ended_by, ''),
        'user', coalesce((select nm.name from names nm where nm.player_id = case when c.owner = p then c.fisher else c.owner end and nm.removed_at is null), '')) order by c.y desc, c.id desc)
      from (select * from lag2_coop z where z.owner = p or z.fisher = p order by z.y desc, z.id desc limit 4) c), '[]'::jsonb),
    'offers', case when l is null then '[]'::jsonb else coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'y', c.y, 'hj', c.hj, 'q', c.q_kg,
        'user', coalesce((select nm.name from names nm where nm.player_id = c.owner and nm.removed_at is null), '')) order by c.at)
      from (select z.* from lag2_coop z join lag2_members m on m.player_id = z.owner where m.lag = l and z.fisher is null and z.owner <> p order by z.at limit 20) c), '[]'::jsonb) end,
    'due', (select jsonb_build_object('kr', coalesce(sum(g.kr), 0), 'kg', round(coalesce(sum(g.kg), 0)), 'n', count(*), 'upto', coalesce(max(g.id), 0))
              from lag2_coop_ledger g where g.owner = p and g.got_at is null));
end $$;

-- the owner's half to book: {ok:true, kr, kg, upto}: the rows after p_after (the last row the game has booked; 0 for none) that are
-- not said to be booked. The same answer comes for the same rows until the game has said so (lag2_coop_done), so an answer lost on
-- the way loses nothing. {ok:false} when there is nothing
create or replace function public.lag2_coop_claim(p_after bigint default 0) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); r record;
begin
  if p is null then return jsonb_build_object('ok', false); end if;
  select coalesce(sum(g.kr), 0) as kr, round(coalesce(sum(g.kg), 0)) as kg, coalesce(max(g.id), 0) as upto, count(*) as n into r
    from lag2_coop_ledger g where g.owner = p and g.got_at is null and g.id > coalesce(p_after, 0);
  if r.n = 0 then return jsonb_build_object('ok', false); end if;
  return jsonb_build_object('ok', true, 'kr', r.kr, 'kg', r.kg, 'upto', r.upto);
end $$;
-- the game has booked the rows up to p_upto: 'ok' (also when it was said before), or 'no'
create or replace function public.lag2_coop_done(p_upto bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or p_upto is null then return 'no'; end if;
  update lag2_coop_ledger g set got_at = now() where g.owner = p and g.got_at is null and g.id <= p_upto;
  return 'ok';
end $$;

-- the admin's sums per quota year: [{y, offers (not taken), taken, active, ended, kg (on another's quota), kr (to owners), fetched}]
create or replace function public.admin_lag2_coop() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('y', v.y, 'offers', v.offers, 'taken', v.taken, 'active', v.active, 'ended', v.ended,
      'kg', (select round(coalesce(sum(g.kg), 0)) from lag2_coop_ledger g join lag2_coop c on c.id = g.coop where c.y = v.y),
      'kr', (select coalesce(sum(g.kr), 0) from lag2_coop_ledger g join lag2_coop c on c.id = g.coop where c.y = v.y),
      'fetched', (select coalesce(sum(g.kr), 0) from lag2_coop_ledger g join lag2_coop c on c.id = g.coop where c.y = v.y and g.got_at is not null)) order by v.y desc)
    from (select c.y, count(*) filter (where c.fisher is null) as offers, count(*) filter (where c.fisher is not null) as taken,
                 count(*) filter (where c.fisher is not null and c.ended_at is null) as active, count(*) filter (where c.ended_at is not null) as ended
            from lag2_coop c group by c.y order by c.y desc limit 6) v), '[]'::jsonb);
end $$;

-- the check of the kroner at each save (the newest before this: 20261207230000_lag2_avtale.sql), as it was, with the quota
-- cooperation: the owner's half she has to fetch or has fetched since the last save explains a rise (cpo, as the lag's bonus), and the
-- same kroner come off what the landings explain for the one who fished (cpf). Her cooperation is looked at first, so the rows are
-- there when her save is read. Whoever changes this function next starts from this one
CREATE OR REPLACE FUNCTION public.saves_cheat_check()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare first boolean := (tg_op = 'INSERT'); osum jsonb; pl players; cc cheat_cash; since timestamptz; mkt jsonb; b record; st record; prior boolean;
  rise bigint; ain bigint := 0; aout bigint := 0; bsum jsonb; bkind text; hrs double precision; rate double precision; cap double precision;
  land double precision := 0; led bigint := 0; pok double precision := 0; rest double precision; tok double precision; used double precision; u double precision; acc double precision;
  pko double precision := 0; pku double precision := 0; pkx double precision := 0; pkb bigint := 0; lgb double precision := 0; cpo double precision := 0; cpf double precision := 0; cx record;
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
  for cx in select c.id from lag2_coop c where c.fisher = new.player_id and (c.ended_at is null or c.ended_at > now() - interval '1 day') loop perform lag2_coop_tick(cx.id); end loop;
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
  -- the quota cooperation (20261208010000_lag2_coop.sql): the owner's half is off what the landings explain for the one who fished,
  -- and explained for the owner
  select coalesce(sum(g.kr), 0) into cpf from lag2_coop_ledger g where g.fisher = new.player_id and g.l_at > since - interval '15 minutes';
  land := greatest(0, land - cpf);
  select coalesce(sum(g.kr), 0) into cpo from lag2_coop_ledger g where g.owner = new.player_id and (g.got_at is null or g.got_at > since - interval '15 minutes');
  rest := rise - (land + led + pok + pkx + lgb + cpo + cap);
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
      'table', round(pkx), 'unusual', round(pku), 'buyin', pkb, 'lag', round(lgb), 'coop', round(cpo), 'coopcut', round(cpf), 'cap', round(cap), 'bucket', round(used),
      'unexplained', round(u), 'day', round(acc), 'first', first, 'market', jsonb_array_length(mkt) > 0,
      'types0', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(bsum -> 'types') e), ''), 200),
      'types1', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(new.summary -> 'types') e), ''), 200)));
  end if;
  return null;
exception when others then return null;   -- a check must never stop a save
end $function$;


revoke all on function public.lag2_coop_cap(text), public.lag2_coop_share(), public.lag2_coop_y(), public.lag2_coop_tick(bigint) from public, anon, authenticated;
revoke all on function public.lag2_coop_offer(text, int, int), public.lag2_coop_take(bigint, text, int), public.lag2_coop_end(bigint), public.lag2_coop_get(),
  public.lag2_coop_claim(bigint), public.lag2_coop_done(bigint), public.admin_lag2_coop() from public, anon, authenticated;
grant execute on function public.lag2_coop_offer(text, int, int), public.lag2_coop_take(bigint, text, int), public.lag2_coop_end(bigint), public.lag2_coop_get(),
  public.lag2_coop_claim(bigint), public.lag2_coop_done(bigint), public.admin_lag2_coop() to authenticated;
