-- The marks' reach in what is shared (steg 159, 29.–30.11.2026, Jonas' økt; docs/systemer/skyen-og-felles-verden.md, «Juksesjekken, det
-- som deles»). Jonas' choices 29.11.2026, after steg 158:
--
--   1. «Taket følger båten nå». The list counted at most 10 t (open group) or 60 t of a row (land_cap), whatever the vessel: an ocean
--      vessel landing 400 t of one species stood with 60 t. The cap of a row is now twice the hold of the account's largest vessel
--      (twice covers the yard's largest hold, 1.7 times, and the tubs), never under land_cap and never over 2 500 t. The vessels are
--      the types in the save's summary when it can be read (cheat_sum_ok: the summary the check of the kroner stands on, where a
--      vessel that comes counts her list price); the type the game reports with its position (presence, a free word) and a summary
--      from before HS5b raise nothing. The kilos that count are stored with the row (landings.kgc; kg is as before, at most 100 t,
--      for the prices and the quota), and the row's kr is the share for them, as in 20261129220000_cheat_top.sql. The bucket of
--      the landings (cheat_land) is told of the kilos the list counts, never less than before, so a row cannot count for more on
--      the list than in the check. A row whose kilos are no number (NaN, Infinity) is left out; before, it was stored as 100 t.
--      top_list and guest_merge (the total counted again when a guest becomes an account) read kgc where a row has it; a row from
--      before is counted as before. The week's card (world_top), the villages (bygde_top), the season's lists (ev_top) and the
--      week's push still count at most 60 t of a row (10 t in the open group).
--        land_capp(p, acc)      the kilos of one row the list counts for this account
--        land_put(...)          as it stands in the database, with kgc and the cap above
--        top_list(...)          as it stands, reading kgc
--        guest_merge(...)       as it stands, reading kgc
--   2. «Merkede kontoer ute av prisene». With the switch cheat_on, the landings of an account with an open mark do not count in the
--      prices the others see at a plant (world_get mkt), nor its catch in the cells they see: as its kilos already do not count in the
--      open group's quota and the lists. The account itself sees what it saw.
--        world_get(...)         as it stands, with the marked accounts out of mkt and cells
--   3. «Ute av listene til oppdatert, fra 6.12». A summary from a game before HS5b (no accounts, loans or types) is not checked for
--      kroner. From 6 December 2026 a save with such a summary (one that has a cash) gives the account an open mark of its own kind,
--      'old': with the switch on it is out of the lists for the others, as with any mark. The first save that can be read takes the
--      mark away. The admin is not told of it (cheat_alert), and an account that has not saved since before the date is not touched.
--      The lists only: its kilos still count in the fiskarlag's goal (lag_get) and the open group's sum (world_agg_get), and its
--      landings in the prices and the cells (world_get), so an honest player on a game not yet updated costs the others nothing.
--        cheat_old_from()       the date
--        cheat_out_world(q)     is the account out of what is shared and is no list (any open mark but 'old')
--        saves_cheat_check()    as it stands, with the mark for an old game and its removal
--        cheat_alert()          as it stands, without the kind 'old'
--        world_agg_get(yy), lag_get(...)   as they stand, keeping the kind 'old' in
--        admin_cheat_list(lim)  as it stands, the count of marked accounts without the kind 'old'
--
-- Only additions and bodies: one column, a wider check on cheat_flags.kind, three new functions, the bodies of nine (no signature
-- changed; the functions are written as pg_get_functiondef gives them). Safe to run again.

-- ---------- 1. the cap of a row follows the vessel ----------
alter table public.landings add column if not exists kgc real;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'landings_kgc_check') then
    alter table public.landings add constraint landings_kgc_check check (kgc is null or (kgc >= 0 and kgc <= 2500000));
  end if;
end $$;

create or replace function public.land_capp(p text, acc text) returns real language sql stable set search_path = public as $$
  select least(greatest(land_cap(land_capp.acc), 2 * coalesce((
    select max(v.hold) from cheat_vt v where v.vtype in (
      select left(e, 16) from saves s, jsonb_array_elements_text(case when cheat_sum_ok(s.summary) then s.summary -> 'types' else '[]'::jsonb end) e
       where s.player_id = land_capp.p)), 0)), 2500000)::real $$;
revoke all on function public.land_capp(text, text) from public, anon, authenticated;

CREATE OR REPLACE FUNCTION public.land_put(gh double precision, y integer, port text, acc text, items jsonb, boat text DEFAULT ''::text, company text DEFAULT ''::text, ev text DEFAULT ''::text, reg text DEFAULT ''::text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); r jsonb; e text := left(regexp_replace(coalesce(land_put.ev, ''), '[^a-z0-9_]', '', 'g'), 16);
  rg text := case when land_put.reg in ('nord', 'midt', 'vest', 'sor') then land_put.reg else '' end;
  pt text := left(regexp_replace(coalesce(land_put.port, ''), '[^A-Za-z0-9ÆØÅæøå_-]', '', 'g'), 40); yy int; tot double precision; any_ boolean := false;
  a_ text := case when land_put.acc in ('open', 'lukket') then land_put.acc else 'none' end; kg_ real; kr_ real; sp_ text; capkg real; raw_ real; kgc_ real; tkg double precision := 0; tkr double precision := 0;
begin
  if p is null then raise exception 'not signed in'; end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  if gh is null or gh <> gh or abs(gh) > 1e7 then raise exception 'bad time'; end if;
  if gh > world_gh() + 24 then raise exception 'ahead of the clock'; end if;
  yy := extract(year from timestamp '2025-04-21 06:00' + make_interval(secs => gh * 3600))::int;
  if yy < 2025 or yy > 2200 then raise exception 'bad time'; end if;
  if jsonb_typeof(items) is distinct from 'array' or jsonb_array_length(items) > 24 then raise exception 'bad rows'; end if;
  if (select count(*) from landings where player_id = p and at > now() - interval '1 hour') > 400 then raise exception 'too many'; end if;
  -- the kilos of a row the list counts: twice the hold of the account's largest vessel, never under land_cap (nor may this stop a landing)
  begin capkg := land_capp(p, a_); exception when others then capkg := land_cap(a_); end;
  begin
    -- (the bucket is told of the kilos the list counts, never less than before; a row that is no number, NaN or Infinity, is left out)
    select sum(least((i ->> 'kg')::real, greatest(100000, capkg))) into tot from jsonb_array_elements(items) i
     where coalesce((i ->> 'kg')::real, 0) > 0 and (i ->> 'kg')::real < 'Infinity'::real;
    perform cheat_land(p, tot);
  exception when others then null;   -- a check must never stop a landing
  end;
  for r in select * from jsonb_array_elements(items) loop
    if coalesce((r ->> 'kg')::real, 0) > 0 and (r ->> 'kg')::real < 'Infinity'::real then
      any_ := true;
      sp_ := left(regexp_replace(coalesce(r ->> 'sp', ''), '[^a-z0-9_]', '', 'g'), 16);
      -- (the kroner that count: the row's share for the kilos the list counts, kgc_, and at most twice the highest price the
      -- species can get for those kilos, land_krcap; a broken number counts as nothing)
      raw_ := (r ->> 'kg')::real; kgc_ := least(raw_, capkg);
      kr_ := least(greatest(coalesce(case when jsonb_typeof(r -> 'kr') = 'number' then (r ->> 'kr')::real end, 0), 0)::double precision * kgc_ / raw_,
                   kgc_::double precision * land_krcap(sp_), 100000000);
      tkg := tkg + kgc_; tkr := tkr + kr_;
      insert into landings (player_id, gh, y, port, sp, acc, kg, kgq, boat, company, ev, reg, kr, kgc)
        values (p, land_put.gh, yy, pt, sp_,
                case when land_put.acc in ('open', 'lukket') then land_put.acc else 'none' end,
                least((r ->> 'kg')::real, 100000), least(greatest(coalesce((r ->> 'kgq')::real, 0), 0), 100000),
                left(btrim(regexp_replace(coalesce(land_put.boat, ''), '[<>&"''`\\]', '', 'g')), 24),
                left(btrim(regexp_replace(coalesce(land_put.company, ''), '[<>&"''`\\]', '', 'g')), 40), e, rg, kr_, kgc_);
    end if;
  end loop;
  if any_ then
    begin   -- the totals (nor may they stop the landing)
      insert into player_tot (player_id, kg, kr, ports) values (p, tkg, tkr, 1)
        on conflict (player_id) do update set kg = player_tot.kg + excluded.kg, kr = player_tot.kr + excluded.kr,
          ports = (select count(distinct x.port) from landings x where x.player_id = p);
    exception when others then null; end;
    begin perform founder_take(p); exception when others then null; end;   -- (nor may the badge)
  end if;
end $function$;

CREATE OR REPLACE FUNCTION public.top_list(kind text, w integer DEFAULT 0, grp text DEFAULT 'all'::text, off integer DEFAULT 0, n integer DEFAULT 20, h0 double precision DEFAULT NULL::double precision, h1 double precision DEFAULT NULL::double precision)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); k text := case when top_list.kind in ('kr', 'tot', 'tkg', 'fs') then top_list.kind else 'kg' end;
  mo boolean := top_list.h0 is not null and top_list.h1 is not null;
  g text := case when top_list.grp in ('open', 'lukket') then top_list.grp else 'all' end; co boolean := cheat_on();
begin
  if p is null then raise exception 'not signed in'; end if;
  off := least(greatest(coalesce(top_list.off, 0), 0), 100000); n := least(greatest(coalesce(top_list.n, 20), 1), 100);
  if mo and k in ('kg', 'kr') and (h0 <> h0 or h1 <> h1 or abs(h0) > 1e7 or h1 <= h0 or h1 - h0 > 32 * 24) then raise exception 'bad month'; end if;
  if k in ('kg', 'kr') and not mo and (w is null or w < 0 or w > 100000) then raise exception 'bad week'; end if;
  -- 'fs': the registered players by the server's sea time (players.fs, capped in pos_put), the level in years as fsOf counts it. Only the
  -- level: the skills are the player's own, and haill is never in it. A guest sees only themselves (rank among the registered), as above.
  if k = 'fs' then
    return (
      with ok as (select pl.id, pl.fs from players pl where pl.id = p or (not pl.guest and not (co and exists (select 1 from cheat_flags cf where cf.player_id = pl.id and cf.cleared_at is null)))),
      r as (select ok.id player_id, ok.fs, rank() over (order by ok.fs desc) rk from ok where ok.fs > 0 or ok.id = p)
      select jsonb_build_object(
        'kind', k, 'grp', 'all',
        'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'y', fs_years(a.fs), 'me', player_id = p,
                            'boat', coalesce((select x.boat from landings x where x.player_id = a.player_id order by x.id desc limit 1), ''),
                            'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                            'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), '')) order by rk, a.player_id)
                          from (select * from r where fs > 0 order by rk, player_id offset off limit n) a), '[]'::jsonb),
        'off', off,
        'mine', (select jsonb_build_object('rank', rk, 'y', fs_years(fs)) from r where player_id = p and fs > 0),
        'n', (select count(*) from r where fs > 0)));
  end if;
  return (
    with ok as (select pl.id from players pl where pl.id = p or (not pl.guest and not (co and exists (select 1 from cheat_flags cf where cf.player_id = pl.id and cf.cleared_at is null)))),
    l as (select x.* from landings x where k in ('kg', 'kr') and (g = 'all' or x.acc = g) and x.player_id in (select id from ok)
            and (case when mo then x.gh >= top_list.h0 and x.gh < top_list.h1 else x.gh >= top_list.w * 168.0 and x.gh < (top_list.w + 1) * 168.0 end)),
    t as (select l.player_id, sum(coalesce(l.kgc, least(l.kg, land_cap(l.acc)))) kg, sum(case when l.kgc is null then least(l.kr, land_cap(l.acc) * 1000) else l.kr end) kr,
                 (array_agg(l.boat order by l.id desc))[1] boat, (array_agg(l.company order by l.id desc) filter (where l.company <> ''))[1] company from l group by l.player_id
          union all
          select pt.player_id, pt.kg, pt.kr,
                 (select x.boat from landings x where x.player_id = pt.player_id order by x.id desc limit 1),
                 (select x.company from landings x where x.player_id = pt.player_id and x.company <> '' order by x.id desc limit 1)
            from player_tot pt where k in ('tot', 'tkg') and pt.player_id in (select id from ok)),
    pt as (select distinct on (player_id) player_id, port from (select l.player_id, l.port, sum(l.kg) s from l group by l.player_id, l.port) a order by player_id, s desc),
    r as (select t.*, pt.port, rank() over (order by case when k in ('kg', 'tkg') then t.kg else t.kr end desc) rk from t left join pt using (player_id))
    select jsonb_build_object(
      'kind', k, 'grp', g,
      'rows', coalesce((select jsonb_agg((jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'boat', coalesce(boat, ''),
                          'company', coalesce(company, ''), 'port', port,
                          'kg', round(kg::numeric), 'kr', round(kr::numeric), 'me', player_id = p,
                          'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                          'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), ''))
                          || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = a.player_id)) else '{}'::jsonb end) order by rk, a.player_id)
                        from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
      'off', off,
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric), 'kr', round(kr::numeric))
                     || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = p)) else '{}'::jsonb end from r where player_id = p),
      'n', (select count(*) from t)));
end $function$;

CREATE OR REPLACE FUNCTION public.guest_merge(code text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); g text; gp players; moved boolean := false;
begin
  if p is null or is_guest() then raise exception 'not signed in'; end if;
  select guest_id into g from guest_links l where l.code = guest_merge.code and l.created_at > now() - interval '7 days';
  if g is null then return jsonb_build_object('merged', false); end if;
  delete from guest_links where guest_id = g;
  if g = p then return jsonb_build_object('merged', false); end if;
  insert into players (id, last_seen) values (p, now()) on conflict (id) do update set last_seen = now();
  select * into gp from players where id = g;
  update players set consent = gp.consent, consent_at = gp.consent_at, birth_year = gp.birth_year where id = p and consent is null and gp.consent is not null;
  if not exists (select 1 from saves where player_id = p) then update saves set player_id = p where player_id = g; moved := found; end if;
  delete from saves where player_id = g;
  update save_hist set player_id = p where player_id = g;
  update sessions set player_id = p where player_id = g;
  update events set player_id = p where player_id = g;
  update errors set player_id = p where player_id = g;
  update feedback set player_id = p where player_id = g;
  update feedback_media set player_id = p where player_id = g;
  -- the guest's landings were the guest's alone (world_year_add): with the account they count in the shared world
  delete from world_year where player_id = g;
  insert into world_year (y, acc, sp, player_id, kg, kgq, last)
    select l.y, l.acc, l.sp, p, sum(l.kg), sum(l.kgq), max(l.at) from landings l where l.player_id = g group by l.y, l.acc, l.sp
    on conflict (y, acc, sp, player_id) do update set kg = world_year.kg + excluded.kg, kgq = world_year.kgq + excluded.kgq, last = greatest(world_year.last, excluded.last);
  update landings set player_id = p where player_id = g;
  -- the all-time total follows the landings (17.11.2026, 20261117020000_gjest_totalt.sql): counted again for the account, once
  insert into player_tot (player_id, kg, kr, ports)
    select l.player_id, sum(coalesce(l.kgc, least(l.kg, land_cap(l.acc)))), sum(case when l.kgc is null then least(l.kr, land_cap(l.acc) * 1000) else l.kr end), count(distinct l.port) from landings l where l.player_id = p group by l.player_id
    on conflict (player_id) do update set kg = excluded.kg, kr = excluded.kr, ports = excluded.ports;
  update catches set player_id = p where player_id = g;
  update push_subs set player_id = p where player_id = g;
  update push_queue set player_id = p where player_id = g;
  update grants set player_id = p where player_id = g;
  delete from presence where player_id = g;
  delete from players where id = g;
  return jsonb_build_object('merged', true, 'save', moved);
end $function$;

-- ---------- 2. a marked account out of the prices and the cells the others see ----------
CREATE OR REPLACE FUNCTION public.world_get(since bigint, y integer, gh double precision)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); g double precision := coalesce(world_get.gh, 0); on_ boolean; A jsonb; mine jsonb; myopen double precision; me boolean; bad text[] := '{}';
begin
  if p is null then raise exception 'not signed in'; end if;
  if g <> g or abs(g) > 1e7 then raise exception 'bad time'; end if;
  if world_get.y is null or world_get.y < 2025 or world_get.y > 2200 then raise exception 'bad year'; end if;
  on_ := coalesce((select (v #>> '{}')::boolean from world_cfg where k = 'stock_server'), false);
  -- (the accounts with an open mark, with the switch on; not the kind 'old', a game not yet updated, which is out of the lists only)
  if cheat_on() then select coalesce(array_agg(distinct cf.player_id), '{}') into bad from cheat_flags cf where cf.cleared_at is null and cf.kind <> 'old'; end if;
  A := world_agg_get(world_get.y);
  select coalesce(jsonb_object_agg(w.acc || ':' || w.sp, round(least(w.kg, 60000)::numeric)), '{}'::jsonb), coalesce(sum(least(w.kgq, 60000)) filter (where w.acc = 'open' and w.sp = 'torsk'), 0), count(*) > 0
    into mine, myopen, me from world_year w where w.y = world_get.y and w.player_id = p;
  return jsonb_build_object(
    'open', round(greatest(0, (A ->> 'open')::double precision - myopen)::numeric, 1),
    'boats', greatest(0, (A ->> 'boats')::int - case when me then 1 else 0 end),
    'open_boats', (A ->> 'open_boats')::int,
    'reg', A -> 'reg',
    'grp', (select coalesce(jsonb_object_agg(e.key, greatest(0, e.value::numeric - coalesce((mine ->> e.key)::numeric, 0))), '{}'::jsonb) from jsonb_each_text(A -> 'grp') e),
    'stock', case when on_ then (select coalesce(jsonb_agg(jsonb_build_array(s.sp, s.y, s.ssb, s.tac, s.adv)), '[]'::jsonb) from world_stock s) else null end,
    'mkt', (select coalesce(jsonb_agg(jsonb_build_array(port, sp, round(k::numeric, 1))), '[]'::jsonb) from (
              select port, sp, sum(k) k from (
                select l.port, l.sp, least(sum(l.kg * power(0.97, least(greatest(g - l.gh, 0), 400))), 40000) k from landings l
                 where l.at > now() - interval '1 day' and l.player_id <> p
                   and not exists (select 1 from players gp where gp.id = l.player_id and gp.guest)
                   and not (l.player_id = any(bad))
                 group by l.port, l.sp, l.player_id) a
               group by port, sp having sum(k) >= 1) b),
    'cells', (select coalesce(jsonb_agg(jsonb_build_array(cell, round(k::numeric, 1))), '[]'::jsonb) from (
               select cell, sum(k) k from (
                 select c.cell, least(sum(c.kg * power(0.996, least(greatest(g - c.gh, 0), 2000))), 5000) k from catches c
                  where c.id > coalesce(world_get.since, 0) and c.at > now() - interval '3 days' and c.player_id <> p
                    and not exists (select 1 from players gp where gp.id = c.player_id and gp.guest)
                    and not (c.player_id = any(bad))
                  group by c.cell, c.player_id) a
                group by cell having sum(k) >= 0.5 order by sum(k) desc limit 4000) b),
    'cur', (select coalesce(max(id), 0) from catches));
end $function$;

-- ---------- 3. a game from before HS5b out of the lists until it is updated ----------
alter table public.cheat_flags drop constraint if exists cheat_flags_kind_check;
alter table public.cheat_flags add constraint cheat_flags_kind_check check (kind in ('cash', 'land', 'lop', 'old'));
create or replace function public.cheat_old_from() returns timestamptz language sql immutable set search_path = '' as $$
  select timestamptz '2026-12-06 00:00:00+01' $$;
revoke all on function public.cheat_old_from() from public, anon, authenticated;

-- (what is shared and is no list, the fiskarlag's goal and the open group's sum, keeps an account with a game not yet updated)
create or replace function public.cheat_out_world(q text) returns boolean language sql stable set search_path = public as $$
  select cheat_on() and exists (select 1 from cheat_flags f where f.player_id = q and f.cleared_at is null and f.kind <> 'old') $$;
revoke all on function public.cheat_out_world(text) from public, anon, authenticated;

CREATE OR REPLACE FUNCTION public.saves_cheat_check()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare first boolean := (tg_op = 'INSERT'); osum jsonb; pl players; cc cheat_cash; since timestamptz; mkt jsonb; b record; st record; prior boolean;
  rise bigint; ain bigint := 0; aout bigint := 0; bsum jsonb; bkind text; hrs double precision; rate double precision; cap double precision;
  land double precision := 0; led bigint := 0; rest double precision; tok double precision; used double precision; u double precision; acc double precision;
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
  rest := rise - (land + led + cap);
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
      'in', ain, 'out', aout, 'rise', rise, 'hours', round(hrs::numeric, 2), 'land', round(land), 'ledger', led, 'cap', round(cap), 'bucket', round(used),
      'unexplained', round(u), 'day', round(acc), 'first', first, 'market', jsonb_array_length(mkt) > 0,
      'types0', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(bsum -> 'types') e), ''), 200),
      'types1', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(new.summary -> 'types') e), ''), 200)));
  end if;
  return null;
exception when others then return null;   -- a check must never stop a save
end $function$;

CREATE OR REPLACE FUNCTION public.cheat_alert()
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare cur bigint; top bigint; nc int; nl int; nx int; mc bigint; ml bigint; body text; n int := 0;
begin
  select coalesce(max(id), 0) into top from cheat_flags;   -- (0 with no mark yet: the first one ever is told of too)
  select v into cur from push_state where k = 'cheat_alert_id';
  if cur is null then insert into push_state values ('cheat_alert_id', top) on conflict (k) do nothing; return 0; end if;   -- (the first look starts now)
  if top <= cur then return 0; end if;
  -- (nobody to tell: the cursor waits, so the marks are told of when the admin has a subscription)
  if not exists (select 1 from players p where p.game_admin and exists (select 1 from push_subs s where s.player_id = p.id)) then return 0; end if;
  select count(*) filter (where f.kind = 'cash'), count(*) filter (where f.kind = 'land'), count(*) filter (where f.kind not in ('cash', 'land')),
         max(f.over) filter (where f.kind = 'cash'), max(f.over) filter (where f.kind = 'land')
    into nc, nl, nx, mc, ml
    from cheat_flags f where f.id > cur and f.id <= top and f.cleared_at is null and f.kind <> 'old';
  update push_state set v = top where k = 'cheat_alert_id';
  if nc + nl + nx = 0 then return 0; end if;
  body := concat_ws(E'\n',
    case when nc > 0 then nc || case when nc = 1 then ' konto' else ' kontoer' end || ' på kronene, størst ' || regexp_replace(mc::text, '(\d)(?=(\d{3})+$)', '\1 ', 'g') || ' kr over' end,
    case when nl > 0 then nl || case when nl = 1 then ' konto' else ' kontoer' end || ' på landingene, størst ' || regexp_replace(ml::text, '(\d)(?=(\d{3})+$)', '\1 ', 'g') || ' kg over' end,
    case when nx > 0 then nx || ' av annet slag' end,
    'Se fanen Juks i admin.');
  insert into push_queue (player_id, send_at, tag, title, body, kind, expires_at)
    select p.id, now(), 'dsb-juks', 'Nytt juksemerke', left(body, 240), 'srv', now() + interval '12 hours'
      from players p where p.game_admin and exists (select 1 from push_subs s where s.player_id = p.id);
  get diagnostics n = row_count;
  return n;
end $function$;

CREATE OR REPLACE FUNCTION public.world_agg_get(yy integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_agg; co boolean := cheat_on();
begin
  select * into r from world_agg a where a.y = yy;
  if found and r.at > now() - interval '1 minute' then return r.d; end if;
  insert into world_agg (y, at, d) values (yy, now(), jsonb_build_object(
    'open', (select coalesce(sum(least(w.kgq, 60000)), 0) from world_year w where w.y = yy and w.acc = 'open' and w.sp = 'torsk' and not (co and exists (select 1 from cheat_flags cf where cf.player_id = w.player_id and cf.cleared_at is null and cf.kind <> 'old'))),
    'boats', (select count(distinct w.player_id) from world_year w where w.y = yy),
    'open_boats', (select count(distinct w.player_id) from world_year w where w.y = yy and w.acc = 'open' and w.last > now() - interval '90 days' and not (co and exists (select 1 from cheat_flags cf where cf.player_id = w.player_id and cf.cleared_at is null and cf.kind <> 'old'))),
    'grp', (select coalesce(jsonb_object_agg(k, kg), '{}'::jsonb) from (select w.acc || ':' || w.sp k, round(sum(least(w.kg, 60000))::numeric) kg from world_year w
              where w.y = yy and w.acc in ('open', 'lukket') and w.sp in ('torsk', 'hyse', 'sei') and not (co and exists (select 1 from cheat_flags cf where cf.player_id = w.player_id and cf.cleared_at is null and cf.kind <> 'old')) group by w.acc, w.sp) g),
    'reg', reg_free_counts()))
  on conflict (y) do update set at = excluded.at, d = excluded.d
  returning d into r.d;
  return r.d;
end $function$;

CREATE OR REPLACE FUNCTION public.lag_get(w integer, x real DEFAULT NULL::real, y real DEFAULT NULL::real)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare p text := pid(); pt text; mem jsonb; tot numeric := 0; act integer := 0; nmem integer := 0; goal integer; hit lag_hits; ctot numeric := 0; cact integer := 0;
begin
  if p is null then raise exception 'not signed in'; end if;
  select m.port into pt from lag_members m where m.player_id = p;
  if pt is null then return jsonb_build_object('port', null); end if;
  with memb as (select m.player_id from lag_members m join players pl on pl.id = m.player_id where m.port = pt and not pl.guest),
       kg as (select l.player_id, sum(l.kg) as kg from landings l where l.player_id in (select player_id from memb)
                and l.gh >= lag_get.w * 168.0 and l.gh < (lag_get.w + 1) * 168.0 group by l.player_id),
       mm as (select m.player_id, case when bad.b and m.player_id <> p then 0 else coalesce(k.kg, 0) end as kg, case when bad.b then 0 else coalesce(k.kg, 0) end as ckg
                from (select * from memb limit 60) m left join kg k on k.player_id = m.player_id, lateral (select cheat_out_world(m.player_id) b) bad)
  select count(*), coalesce(sum(m.kg), 0), count(*) filter (where m.kg > 0), coalesce(sum(m.ckg), 0), count(*) filter (where m.ckg > 0),
         coalesce(jsonb_agg(jsonb_build_object('user', coalesce(nm.name, ''), 'kg', round(m.kg::numeric), 'me', m.player_id = p) order by m.kg desc), '[]'::jsonb)
    into nmem, tot, act, ctot, cact, mem
    from mm m left join names nm on nm.player_id = m.player_id and nm.removed_at is null;
  goal := 1500 * greatest(1, act);
  select * into hit from lag_hits h where h.port = pt and h.w = lag_get.w;
  if hit.port is null and ctot >= 1500 * greatest(1, cact) then
    insert into lag_hits (port, w, kg, n) values (pt, lag_get.w, round(ctot), cact) on conflict do nothing;
    select * into hit from lag_hits h where h.port = pt and h.w = lag_get.w;
    if x is not null and y is not null and abs(x) <= 5000 and abs(y) <= 5000 then
      insert into news (player_id, gh, kind, x, y, boat, company, d) values (p, lag_get.w * 168.0 + 167.0, 'lag', x, y, '', '', jsonb_build_object('port', pt, 'kg', round(ctot), 'n', cact));
    end if;
  end if;
  return jsonb_build_object('port', pt, 'n', nmem, 'goal', goal, 'kg', round(tot), 'active', act, 'hit', hit.port is not null,
    'hitAt', case when hit.port is null then null else round(extract(epoch from hit.at))::bigint end, 'members', mem);
end $function$;

CREATE OR REPLACE FUNCTION public.admin_cheat_list(lim integer DEFAULT 200)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return jsonb_build_object('on', cheat_on(),
    'open', (select count(distinct f.player_id) from cheat_flags f where f.cleared_at is null and f.kind <> 'old'),
    'rows', coalesce((select jsonb_agg(jsonb_build_object('id', f.id, 'who', left(md5('dsb' || f.player_id), 10),
        'name', coalesce((select nm.name from names nm where nm.player_id = f.player_id and nm.removed_at is null), ''),
        'boat', coalesce((select pr.boat from presence pr where pr.player_id = f.player_id), ''),
        'guest', coalesce((select pl.guest from players pl where pl.id = f.player_id), false),
        'kind', f.kind, 'over', f.over, 'n', f.n, 'at', f.at, 'last', f.last_at, 'cleared', f.cleared_at, 'kept', f.kept_at, 'data', f.data) order by (f.cleared_at is not null), f.last_at desc)
      from (select * from cheat_flags order by (cleared_at is not null), last_at desc limit least(greatest(coalesce(lim, 200), 1), 1000)) f), '[]'::jsonb));
end $function$;
