-- The players' share of Autonav 2.0 (steg 146, docs/planer/start/146.md, 02.01.2027): 0, 10, 50 or 100 % of the players have it, and the number is changed
-- here, from /admin, with no new build. It is 0 until Jonas sets another. Additions only.
--   autonav_cfg          the share now (one row), and autonav_cfg_log every change of it, by whom
--   autonav_place(text)  a player's place, 0 to 99, by the account's id: in the new one where the place is under the share (core/17c-plan.js planShare)
--   autonav_share()      what the game asks for: {p: the share, b: the caller's place}. For those with an account, and a guest has one: anon runs no more functions than it did
--   admin_autonav_set(int), admin_autonav(int)   the switch and the numbers in /admin, admins with the second factor only
create table if not exists public.autonav_cfg (
  one boolean primary key default true check (one),
  share int not null default 0 check (share in (0, 10, 50, 100)),
  at timestamptz not null default now());
create table if not exists public.autonav_cfg_log (at timestamptz primary key default clock_timestamp(), share int not null, by_ text);
alter table public.autonav_cfg enable row level security;
alter table public.autonav_cfg_log enable row level security;
insert into public.autonav_cfg (one) values (true) on conflict (one) do nothing;
revoke all on public.autonav_cfg, public.autonav_cfg_log from public, anon, authenticated;

create or replace function public.autonav_place(who text) returns int language sql immutable set search_path = public as $$
  select (('x' || substr(md5('autonav2:' || who), 1, 7))::bit(28)::int) % 100 $$;
create or replace function public.autonav_share() returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('p', coalesce((select share from autonav_cfg), 0),
    'b', case when coalesce(auth.jwt() ->> 'sub', '') <> '' then autonav_place(auth.jwt() ->> 'sub') end) $$;

create or replace function public.admin_autonav_set(share_ int) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  if admin_autonav_set.share_ is null or admin_autonav_set.share_ not in (0, 10, 50, 100) then raise exception 'bad value'; end if;
  update autonav_cfg set share = admin_autonav_set.share_, at = now() where one;
  insert into autonav_cfg_log (share, by_) values (admin_autonav_set.share_, auth.jwt() ->> 'sub');
  return jsonb_build_object('p', admin_autonav_set.share_);
end $$;

-- The two Autonavs beside each other, the last days_ days and never from before the share was last changed (then the groups were others):
--   motor   by which Autonav steered (the catch, core/16e-anvtreff.js, only from players who share usage statistics): the trips it had (a trip the other
--           one took over, ph 'bytte', counts for both), and what the hulls touched by kind
--   grp     by the group the player is in, inn (the place under the share) and ut: the players seen in the time, those who bought a hop, the hops, the
--           kroner, and the sum of the squares of each player's kroner (for how much can be chance: the page works it out). Sums only, never who. Everyone's
--           purchases count here, for the group is worked out from the account's id. And of the players who share usage statistics alone: the trips
--           over 3 nm a hop is sold on (every route but the operations plan's, core/06j-hopp.js hopWhy; also the ones the player drew, for the new Autonav lays them on ways of its
--           own and tells them as its routes), their hops, and the groundings
-- The events are read by their index (kind, ts), at most 14 days of them
create or replace function public.admin_autonav(days_ int default 14) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare sh int; ch timestamptz; t0 timestamptz;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  select share, at into sh, ch from autonav_cfg;
  t0 := greatest(now() - make_interval(days => greatest(1, least(coalesce(admin_autonav.days_, 14), 14))), case when sh > 0 then ch end);
  return (with
    tr as materialized (select coalesce(data ->> 'a', 'gml') a, autonav_place(player_id) < sh inn, count(*) n,
          count(*) filter (where data ->> 'ph' = 'start' and data ->> 'how' <> 'drift' and data -> 'nm' > '3'::jsonb and jsonb_typeof(data -> 'nm') = 'number') n3
        from events where kind = 'anv_trip' and ts >= t0 and data ->> 'ph' in ('start', 'bytte') group by 1, 2),
    hi as materialized (select coalesce(data ->> 'a', 'gml') a, coalesce(data ->> 'w', '?') w, count(*) n from events where kind = 'anv_hit' and ts >= t0 group by 1, 2),
    ag as materialized (select autonav_place(player_id) < sh inn, count(*) n from events where kind = 'aground' and ts >= t0 group by 1),
    pl as materialized (select id, autonav_place(id) < sh inn, coalesce(consent, false) del from players where last_seen >= t0),
    bu as materialized (select pl.inn, pl.del, u.player_id, count(*) n, sum(u.amount_nok)::bigint kr from purchases u join pl on pl.id = u.player_id
        where u.product_id = 'hopp' and u.status = 'paid' and u.paid_at >= t0 group by 1, 2, 3)
    select jsonb_build_object('share', sh, 'at', ch, 'from', t0,
      'log', (select coalesce(jsonb_agg(jsonb_build_object('at', l.at, 'p', l.share) order by l.at desc), '[]') from (select * from autonav_cfg_log order by at desc limit 12) l),
      'motor', (select jsonb_object_agg(m.a, jsonb_build_object('trips', (select coalesce(sum(n), 0) from tr where tr.a = m.a),
          'hits', (select coalesce(jsonb_object_agg(hi.w, hi.n), '{}') from hi where hi.a = m.a))) from (values ('ny'), ('gml')) m(a)),
      'grp', (select jsonb_object_agg(case when g.inn then 'inn' else 'ut' end, jsonb_build_object('players', (select count(*) from pl where pl.inn = g.inn),
          'aground', coalesce((select n from ag where ag.inn = g.inn), 0), 'over3', (select coalesce(sum(n3), 0) from tr where tr.inn = g.inn),
          'hopp_del', (select coalesce(sum(n), 0) from bu where bu.inn = g.inn and bu.del),
          'buyers', (select count(*) from bu where bu.inn = g.inn), 'hopp', (select coalesce(sum(n), 0) from bu where bu.inn = g.inn),
          'kr', (select coalesce(sum(kr), 0) from bu where bu.inn = g.inn), 'kr2', (select coalesce(sum(kr * kr), 0) from bu where bu.inn = g.inn))) from (values (true), (false)) g(inn))));
end $$;
revoke all on function public.autonav_place(text), public.autonav_share(), public.admin_autonav_set(int), public.admin_autonav(int) from public, anon, authenticated;
grant execute on function public.autonav_share() to authenticated;
grant execute on function public.admin_autonav_set(int), public.admin_autonav(int) to authenticated;
