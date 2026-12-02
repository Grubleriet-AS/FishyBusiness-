-- The admin page's numbers, worked out ahead (Jonas 01.12.2026). admin_dashboard read events (800 000 rows, 250 MB) and perf
-- (350 000 rows) about fifteen times in one statement: 1.2 s when the tables were in memory, 5.9 s when they were not (measured in
-- production 01.12.2026), and over the 8 s that the API gives the authenticated role often enough that the page showed
-- «canceling statement due to statement timeout» (57014). An index does not help: the heavy part counts data->>'app' over 450 000
-- action events, and Postgres cannot answer that from an expression index without reading the rows.
--
-- Now pg_cron works the 30-day dashboard out every ten minutes (as postgres, with its longer timeout) into admin_dash_cache, and
-- admin_dashboard answers from it when it is younger than 15 minutes, with «spillere nå» counted live. Another window (or an empty
-- cache) is worked out as before. The page shows the time the numbers were made («Oppdatert», from `generated`).
-- Only additions; admin_dashboard keeps its signature and its answer.

create table if not exists public.admin_dash_cache (
  days int primary key,
  at timestamptz not null default now(),
  data jsonb not null
);
alter table public.admin_dash_cache enable row level security;   -- no policies: only the functions below (security definer) read it
revoke all on public.admin_dash_cache from public, anon, authenticated;

-- the old body of admin_dashboard, word for word, without the admin check: only postgres (cron) and admin_dashboard call it
create or replace function public.admin_dashboard_calc(days int default 30) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare since timestamptz := now() - make_interval(days => greatest(1, least(days, 400))); zone text := 'Europe/Oslo'; out jsonb;
begin
  with s as (select * from sessions where started_at >= since),
       days_per as (select player_id, count(distinct (started_at at time zone zone)::date) d from s group by player_id),
       last as (select player_id, max(last_beat) lb from sessions group by player_id),
       wk as (select player_id,
                     sum(active_s) filter (where started_at >= now() - interval '7 days') a7,
                     sum(active_s) filter (where started_at < now() - interval '7 days' and started_at >= now() - interval '14 days') a14
              from sessions where started_at >= now() - interval '14 days' group by player_id),
       pay as (select * from purchases where created_at >= since)
  select jsonb_build_object(
    'generated', now(), 'days', days,
    'overview', jsonb_build_object(
      'players', (select count(*) from players),
      'consented', (select count(*) from players where consent),
      'active_window', (select count(distinct player_id) from s),
      'dau', (select count(distinct player_id) from sessions where last_beat >= now() - interval '1 day'),
      'wau', (select count(distinct player_id) from sessions where last_beat >= now() - interval '7 days'),
      'mau', (select count(distinct player_id) from sessions where last_beat >= now() - interval '30 days'),
      'active_now', (select count(distinct player_id) from sessions where last_beat >= now() - interval '2 minutes' and ended_at is null),
      'play_total_h', (select round(coalesce(sum(active_s), 0) / 3600.0, 1) from sessions),
      'sessions', (select count(*) from s), 'sessions_ended', (select count(*) from s where ended_at is not null),
      'avg_min', (select round(avg(active_s) / 60.0, 1) from s where active_s > 0),
      'median_min', (select round((percentile_cont(0.5) within group (order by active_s) / 60.0)::numeric, 1) from s where active_s > 0),
      'return_ratio', (select round(avg(case when d >= 2 then 1.0 else 0 end), 3) from days_per),
      'streak_avg', (select round(avg(streak), 1) from players where streak is not null),
      'pwa_share', (select round(avg(case when pwa then 1.0 else 0 end), 3) from players where pwa is not null)),
    'daily', coalesce((select jsonb_agg(x order by x ->> 'day') from (
        select jsonb_build_object('day', d, 'hours', round(sum(active_s) / 3600.0, 2), 'sessions', count(*), 'players', count(distinct player_id),
               'browsers', (select jsonb_object_agg(b, c) from (select coalesce(browser, '?') b, count(*) c from s s2 where (s2.started_at at time zone zone)::date = q.d group by 1) bb)) x
        from (select *, (started_at at time zone zone)::date d from s) q group by d) t), '[]'),
    'heatmap', coalesce((select jsonb_agg(jsonb_build_object('dow', dw, 'hour', hr, 'sessions', c, 'hours', h)) from (
        select extract(isodow from started_at at time zone zone)::int dw, extract(hour from started_at at time zone zone)::int hr, count(*) c, round(sum(active_s) / 3600.0, 2) h
        from s group by 1, 2) t), '[]'),
    'months', coalesce((select jsonb_object_agg(m, h) from (select to_char(started_at at time zone zone, 'YYYY-MM') m, round(sum(active_s) / 3600.0, 1) h from sessions group by 1) t), '{}'),
    'churn', coalesce((select jsonb_agg(x order by (x ->> 'index')::int desc) from (
        select jsonb_build_object('player', left(l.player_id, 14), 'days_since', round(extract(epoch from now() - l.lb) / 86400.0, 1),
               'min_7d', round(coalesce(w.a7, 0) / 60.0), 'min_prev_7d', round(coalesce(w.a14, 0) / 60.0),
               'index', least(100, round(100 * (0.6 * least(1, extract(epoch from now() - l.lb) / 86400.0 / 14)
                                     + 0.4 * case when coalesce(w.a14, 0) > 0 then greatest(0, 1 - coalesce(w.a7, 0)::numeric / w.a14) else 0 end)))) x
        from last l left join wk w using (player_id) order by l.lb desc limit 200) t), '[]'),
    'rage', jsonb_build_object(
      'share', (select round(avg(case when end_reason = 'rage' then 1.0 else 0 end), 3) from s where ended_at is not null),
      'after', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select data ->> 'after' k, count(*) c from events where kind = 'rage' and ts >= since group by 1) t), '{}'),
      'where', coalesce((select jsonb_agg(jsonb_build_object('x', round((data ->> 'x')::numeric), 'y', round((data ->> 'y')::numeric), 'n', c)) from (
          select data, count(*) over (partition by round((data ->> 'x')::numeric), round((data ->> 'y')::numeric)) c from events where kind = 'rage' and ts >= since limit 500) t), '[]')),
    'features', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select coalesce(data ->> 'app', kind) k, count(*) c from events where ts >= since and kind in ('app', 'action') group by 1 order by 2 desc limit 40) t), '{}'),
    'gear', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select data ->> 'gear' k, count(*) c from events where ts >= since and kind = 'gear' group by 1) t), '{}'),
    'boats', coalesce((select jsonb_object_agg(coalesce(boat, '?'), c) from (select boat, count(*) c from players group by 1) t), '{}'),
    'groundings', jsonb_build_object(
      'count', (select count(*) from events where ts >= since and kind = 'aground'),
      'by_boat', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select data ->> 'boat' k, count(*) c from events where ts >= since and kind = 'aground' group by 1) t), '{}'),
      'where', coalesce((select jsonb_agg(jsonb_build_object('x', data ->> 'x', 'y', data ->> 'y', 'v', data ->> 'v')) from (select data from events where ts >= since and kind = 'aground' order by ts desc limit 300) t), '[]')),
    'trips', jsonb_build_object(
      'count', (select count(*) from events where ts >= since and kind = 'sale'),
      'avg_trip_min', (select round(avg((data ->> 'tripMin')::numeric)) from events where ts >= since and kind = 'sale'),
      'avg_kr', (select round(avg((data ->> 'kr')::numeric)) from events where ts >= since and kind = 'sale'),
      'ports', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select data ->> 'port' k, count(*) c from events where ts >= since and kind = 'sale' group by 1 order by 2 desc limit 20) t), '{}'),
      'fields', coalesce((select jsonb_object_agg(coalesce(k, '?'), c) from (select data ->> 'field' k, count(*) c from events where ts >= since and kind = 'sale' group by 1 order by 2 desc limit 20) t), '{}')),
    'economy', jsonb_build_object(
      'gini_cash', (select gini(array_agg(cash::numeric)) from players where cash is not null),
      'gini_fleet', (select gini(array_agg(fleet_value::numeric)) from players where fleet_value is not null),
      'cash_p50', (select percentile_cont(0.5) within group (order by cash) from players where cash is not null),
      'cash_p90', (select percentile_cont(0.9) within group (order by cash) from players where cash is not null)),
    'money', jsonb_build_object(
      'revenue_nok', (select coalesce(sum(amount_nok), 0) from pay where status = 'paid'),
      'payers', (select count(distinct player_id) from pay where status = 'paid'),
      'arpu', (select round(coalesce(sum(amount_nok), 0)::numeric / nullif((select count(distinct player_id) from s), 0), 2) from pay where status = 'paid'),
      'conversion', (select round(count(distinct player_id)::numeric / nullif((select count(distinct player_id) from s), 0), 4) from pay where status = 'paid'),
      'repurchase', (select round(avg(case when c >= 2 then 1.0 else 0 end), 3) from (select player_id, count(*) c from purchases where status = 'paid' group by 1) t),
      'ttfp_days', (select round((percentile_cont(0.5) within group (order by extract(epoch from f.first - p.created_at) / 86400.0))::numeric, 1)
                    from (select player_id, min(paid_at) first from purchases where status = 'paid' group by 1) f join players p on p.id = f.player_id),
      'refund_rate', (select round(avg(case when status = 'refunded' then 1.0 else 0 end), 4) from pay where status in ('paid', 'refunded')),
      'abandon_rate', (select round(avg(case when status in ('open', 'expired') then 1.0 else 0 end), 4) from pay),
      'boosters', coalesce((select jsonb_object_agg(pr.id, c) from (select product_id, count(*) c from pay where status = 'paid' group by 1) t join products pr on pr.id = t.product_id where pr.kind = 'booster'), '{}'),
      'log', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'player', left(player_id, 14), 'product', product_id, 'nok', amount_nok, 'status', status, 'at', created_at) order by created_at desc) from (select * from purchases order by created_at desc limit 50) t), '[]')),
    'tech', jsonb_build_object(
      'errors', coalesce((select jsonb_agg(x) from (select jsonb_build_object('msg', msg, 'n', count(*), 'last', max(ts), 'versions', array_agg(distinct version)) x from errors where ts >= since group by msg order by count(*) desc limit 30) t), '[]'),
      'fps', coalesce((select jsonb_agg(x) from (select jsonb_build_object('platform', platform, 'quality', quality, 'fps', round(avg(fps)::numeric, 1), 'low', round(avg(low)::numeric, 1), 'drops', round(avg(drops)::numeric, 1), 'n', count(*)) x from perf where ts >= since group by platform, quality) t), '[]'),
      'browsers', coalesce((select jsonb_object_agg(coalesce(browser, '?'), c) from (select browser, count(*) c from s group by 1) t), '{}'),
      'platforms', coalesce((select jsonb_object_agg(coalesce(platform, '?'), c) from (select platform, count(*) c from s group by 1) t), '{}')),
    'geo', jsonb_build_object(
      'countries', coalesce((select jsonb_object_agg(coalesce(country, '?'), c) from (select country, count(*) c from players group by 1) t), '{}'),
      'timezones', coalesce((select jsonb_object_agg(coalesce(tz, '?'), c) from (select tz, count(*) c from players group by 1 order by 2 desc limit 20) t), '{}'),
      'homes', coalesce((select jsonb_object_agg(coalesce(home, '?'), c) from (select home, count(*) c from players group by 1 order by 2 desc limit 30) t), '{}'))
  ) into out;
  return out;
end $$;
revoke all on function public.admin_dashboard_calc(int) from public, anon, authenticated;

create or replace function public.admin_dash_refresh() returns void language plpgsql security definer set search_path = public as $$
begin
  insert into admin_dash_cache (days, at, data) values (30, now(), admin_dashboard_calc(30))
  on conflict (days) do update set at = excluded.at, data = excluded.data;
end $$;
revoke all on function public.admin_dash_refresh() from public, anon, authenticated;

create or replace function public.admin_dashboard(days int default 30) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare c record;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  select d.data, d.at into c from admin_dash_cache d where d.days = admin_dashboard.days and d.at > now() - interval '15 minutes';
  if not found then return admin_dashboard_calc(days); end if;
  return jsonb_set(c.data, '{overview,active_now}', to_jsonb((select count(distinct player_id) from sessions
                   where last_beat >= now() - interval '2 minutes' and ended_at is null)));
end $$;
revoke all on function public.admin_dashboard(int) from public, anon;
grant execute on function public.admin_dashboard(int) to authenticated;

do $$ begin
  perform cron.unschedule('dsb-admin-dash') where exists (select 1 from cron.job where jobname = 'dsb-admin-dash');
  perform cron.schedule('dsb-admin-dash', '*/10 * * * *', $c$ select public.admin_dash_refresh(); $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
