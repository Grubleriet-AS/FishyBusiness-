-- The leaderboard holds what the server can stand for (29.11.2026, Jonas' økt; docs/systemer/skyen-og-felles-verden.md, «Topplista
-- tåler en redigert lagring»).
--
-- A player wrote to Jonas 29.11.2026 that he had used the browser's console to give himself money, upgrades and cargo, and stood first
-- on «Norges beste fiskere, totalt» with 180 500 kg, 19 762 011 kr (110 kr a kilo) and a company worth 1 182 862 639 kr. Jonas the same
-- day: «Start fiks av alt som må fikses asap». The save and the money are the game's own (valg 29 V4 A stands); what others see is not.
-- Three things let it show, and this file closes them:
--
--   1. The value of a landing was the game's word up to 1 000 kr a kilo, and it counted in full for a row whose kilos did not: the
--      list counts at most 10 t (open group) or 60 t of a row (land_cap), so one row of 100 t at 40 kr a kilo stood as 10 t at 400 kr
--      a kilo. A row's kr is now the share for the kilos the list counts, and at most twice the highest price the species can get
--      for those kilos (cheat_sp, the table the check of the kroner already reads, and the same «twice» as there; a species the
--      table does not have counts as the cheapest one in it). That is what is stored in landings.kr, so everything that sums it
--      (top_list, player_tot, guest_merge) follows. Of 31 877 rows in production 29.11.2026 none had more kilos than the list
--      counts, and the highest price was 1.13 times the table (pollack at 31.6 kr); the game's own highest, with every bonus at
--      its top, is 1.85 times (pollack over 2.8 kg). Rows already stored are left as they are.
--        land_krcap(sp)         kr a kilo a row of that species can count for
--        land_put(...)          as in 20261116120000_lansering.sql with the calendar of 20261117000000_kalender_2026.sql (the function as
--                               it stands in the database), with each row's kr as above
--   2. The company's worth on the list and on the profile was what prof_put was sent, up to 100 billion: one call from the console,
--      and no mark. It is now read with a ceiling the server works out from the account's save (saves.summary, the figures the check
--      of the kroner stands on): cash and accounts less loans, each vessel at her list price (the game counts 70 % of it), the rights'
--      value and a million. The rights' value is the game's word and a rise in it marks nothing, so it counts for at most 30 million
--      and three times the fleet's list price (the highest in production 29.11.2026 was 18.7 million). A summary from a game before
--      HS5b has no accounts, loans or types (194 of 403 profiles 29.11.2026, most of them accounts not played since): there the
--      ceiling is the bound vessel's list price, at most ten million, for at most three vessels, and ten million; the cash counts for
--      at most ten million more. What is stored is as it was sent; the ceiling is put on when it is read, so a profile sent a moment
--      before the save is right again with the next save.
--        cheat_value_cap(q)     the ceiling of the fleet's value
--        cheat_worth_cap(q)     the ceiling of the company's worth
--        top_list(...)          as in 20261116220000_toplist_lang.sql, with worth under the ceiling
--        profile_get(hid)       as in 20261116210000_profil_ferdigheter.sql, with value and worth under the ceilings
--   3. A new mark was seen only when the admin opened the tab Juks. cheat_alert(), every ten minutes from pg_cron, sends the admin
--      (players.game_admin, with a push subscription; the way err_alert does, 20261102150000_err_alert.sql) one push when there are
--      marks since the last look: how many, of which kind and the largest. Nothing about who. With no admin to tell, the cursor
--      waits.
--        cheat_alert()          the marks since push_state 'cheat_alert_id'; the push; the cursor moved. Returns the pushes queued.
--
-- The switch cheat_on was put on in production 29.11.2026 by this session at Jonas' word, after the 13 open marks from the rule before
-- HS5b were taken away (none had come since HS5b). It is data, not part of this file.
-- Only additions and bodies: four new functions, the bodies of three the game calls (no signature changed). Safe to run again.

-- ---------- 1. the value of a landing ----------
create or replace function public.land_krcap(sp text) returns real language sql stable set search_path = public as $$
  select (2 * coalesce((select s.kr from cheat_sp s where s.sp = land_krcap.sp), (select min(s.kr) from cheat_sp s), 0))::real $$;
revoke all on function public.land_krcap(text) from public, anon, authenticated;

create or replace function public.land_put(gh double precision, y int, port text, acc text, items jsonb, boat text default '', company text default '', ev text default '', reg text default '') returns void
language plpgsql security definer set search_path = public as $$
declare p text := pid(); r jsonb; e text := left(regexp_replace(coalesce(land_put.ev, ''), '[^a-z0-9_]', '', 'g'), 16);
  rg text := case when land_put.reg in ('nord', 'midt', 'vest', 'sor') then land_put.reg else '' end;
  pt text := left(regexp_replace(coalesce(land_put.port, ''), '[^A-Za-z0-9ÆØÅæøå_-]', '', 'g'), 40); yy int; tot double precision; any_ boolean := false;
  a_ text := case when land_put.acc in ('open', 'lukket') then land_put.acc else 'none' end; kg_ real; kr_ real; sp_ text; tkg double precision := 0; tkr double precision := 0;
begin
  if p is null then raise exception 'not signed in'; end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  if gh is null or gh <> gh or abs(gh) > 1e7 then raise exception 'bad time'; end if;
  if gh > world_gh() + 24 then raise exception 'ahead of the clock'; end if;
  yy := extract(year from timestamp '2025-04-21 06:00' + make_interval(secs => gh * 3600))::int;
  if yy < 2025 or yy > 2200 then raise exception 'bad time'; end if;
  if jsonb_typeof(items) is distinct from 'array' or jsonb_array_length(items) > 24 then raise exception 'bad rows'; end if;
  if (select count(*) from landings where player_id = p and at > now() - interval '1 hour') > 400 then raise exception 'too many'; end if;
  begin
    select sum(least((i ->> 'kg')::real, 100000)) into tot from jsonb_array_elements(items) i where coalesce((i ->> 'kg')::real, 0) > 0;
    perform cheat_land(p, tot);
  exception when others then null;   -- a check must never stop a landing
  end;
  for r in select * from jsonb_array_elements(items) loop
    if coalesce((r ->> 'kg')::real, 0) > 0 then
      any_ := true;
      kg_ := least((r ->> 'kg')::real, 100000);
      sp_ := left(regexp_replace(coalesce(r ->> 'sp', ''), '[^a-z0-9_]', '', 'g'), 16);
      -- (the kroner that count: the row's share for the kilos the list counts, land_cap, and at most twice the highest price the
      -- species can get for those kilos, land_krcap; a broken number counts as nothing)
      kr_ := least(greatest(coalesce(case when jsonb_typeof(r -> 'kr') = 'number' then (r ->> 'kr')::real end, 0), 0)::double precision
                     * least((r ->> 'kg')::real, land_cap(a_)) / (r ->> 'kg')::real,
                   least(kg_, land_cap(a_))::double precision * land_krcap(sp_));
      tkg := tkg + least(kg_, land_cap(a_)); tkr := tkr + least(kr_, land_cap(a_) * 1000);
      insert into landings (player_id, gh, y, port, sp, acc, kg, kgq, boat, company, ev, reg, kr)
        values (p, land_put.gh, yy, pt, sp_,
                case when land_put.acc in ('open', 'lukket') then land_put.acc else 'none' end,
                least((r ->> 'kg')::real, 100000), least(greatest(coalesce((r ->> 'kgq')::real, 0), 0), 100000),
                left(btrim(regexp_replace(coalesce(land_put.boat, ''), '[<>&"''`\\]', '', 'g')), 24),
                left(btrim(regexp_replace(coalesce(land_put.company, ''), '[<>&"''`\\]', '', 'g')), 40), e, rg, kr_);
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
end $$;

-- ---------- 2. the company's worth ----------
create or replace function public.cheat_value_cap(q text) returns bigint language sql stable set search_path = public as $$
  select case
    when s.summary is null then 10000000
    when cheat_sum_ok(s.summary) then
      f.price + least(greatest(coalesce(cheat_num(s.summary, 'licv'), 0), 0), 30000000 + 3 * f.price) + 1000000
    else least(coalesce((select v.price from cheat_vt v where v.vtype = left(s.summary ->> 'type', 16)), 0), 10000000)
           * least(greatest(coalesce(cheat_num(s.summary, 'fleet'), 1), 1), 3) + 10000000 end
  from (select (select sv.summary from saves sv where sv.player_id = q) summary) s,
       lateral (select coalesce(sum(coalesce((select v.price from cheat_vt v where v.vtype = left(e, 16)), 0)), 0)::bigint price
                  from jsonb_array_elements_text(case when jsonb_typeof(s.summary -> 'types') = 'array' then s.summary -> 'types' else '[]'::jsonb end) e) f $$;
create or replace function public.cheat_worth_cap(q text) returns bigint language sql stable set search_path = public as $$
  select cheat_value_cap(q) + case
    when s.summary is null then 0
    when cheat_sum_ok(s.summary) then cheat_w(s.summary)
    else least(greatest(coalesce(cheat_kr(s.summary), 0), 0), 10000000) end
  from (select (select sv.summary from saves sv where sv.player_id = q) summary) s $$;
revoke all on function public.cheat_value_cap(text), public.cheat_worth_cap(text) from public, anon, authenticated;

create or replace function public.top_list(kind text, w int default 0, grp text default 'all', off int default 0, n int default 20,
  h0 double precision default null, h1 double precision default null) returns jsonb
language plpgsql stable security definer set search_path = public as $$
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
    t as (select l.player_id, sum(least(l.kg, land_cap(l.acc))) kg, sum(least(l.kr, land_cap(l.acc) * 1000)) kr,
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
end $$;
revoke all on function public.top_list(text, int, text, int, int, double precision, double precision) from public, anon, authenticated;
grant execute on function public.top_list(text, int, text, int, int, double precision, double precision) to authenticated;

create or replace function public.profile_get(hid text) returns jsonb language plpgsql stable security definer set search_path = public as $$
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
      'boat', (select pr.boat from presence pr where pr.player_id = q), 'vtype', (select pr.vtype from presence pr where pr.player_id = q),
      'prof', (select jsonb_build_object('fleet', pf.fleet, 'value', least(pf.value, cheat_value_cap(pf.player_id)), 'worth', least(pf.worth, cheat_worth_cap(pf.player_id)), 'company', pf.company, 'form', pf.form, 'ach', pf.ach,
                                         'boats', pf.boats, 'recs', pf.recs, 'sk', pf.sk, 'at', pf.at) from profiles pf where pf.player_id = q),
      'kg', (select round(coalesce(kg, 0)::numeric) from mine), 'kr', (select round(coalesce(kr, 0)::numeric) from mine), 'ports', (select ports from mine),
      'rank', (select r from rk where player_id = q), 'n', (select count(*) from tot)));
end $$;
revoke all on function public.profile_get(text) from public, anon, authenticated;
grant execute on function public.profile_get(text) to authenticated;

-- ---------- 3. the admin told of a new mark ----------
create or replace function public.cheat_alert() returns int
language plpgsql security definer set search_path = public as $$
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
    from cheat_flags f where f.id > cur and f.id <= top and f.cleared_at is null;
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
end $$;
revoke all on function public.cheat_alert() from public, anon, authenticated;

do $$ begin
  perform cron.unschedule('dsb-cheat-alert') where exists (select 1 from cron.job where jobname = 'dsb-cheat-alert');
  perform cron.schedule('dsb-cheat-alert', '*/10 * * * *', $c$ select public.cheat_alert(); $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
