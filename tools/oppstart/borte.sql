-- How long the players wait while the time away is played (D4-1c, docs/planer/driftsplan-4-maaling.md): first3d's t3d.vis, the
-- milliseconds from the 3D view was built to the loading screen gone, by how long the player had been away (from the last beat of the
-- session before to this one's start), the last 7 days, saved games only and only starts where the page was not hidden. What was played
-- before the 3D view was ready is not in it: total (seconds from the address to the first picture) shows that too. Read-only:
--   supabase db query --remote=<ref> --read-only --output-format json "$(grep -v '^--' tools/oppstart/borte.sql)"
with s as (
  select id, player_id, platform, started_at, lag(greatest(last_beat, started_at)) over (partition by player_id order by started_at) prev
  from public.sessions where started_at > now() - interval '21 days'
), q as (
  select session_id, (data->'t3d'->>'vis')::numeric v, (data->>'total_s')::numeric tot from public.events
  where kind = 'first3d' and ts > now() - interval '7 days' and data->>'letter_s' is null
    and jsonb_typeof(data->'t3d') = 'object' and coalesce((data->>'hid_s')::numeric, 0) = 0
), r as (
  select case when s.platform in ('ios', 'android') then s.platform else 'pc' end plattform, extract(epoch from (s.started_at - s.prev)) / 3600 h, v, tot
  from q join s on s.id = q.session_id where s.prev is not null
)
select plattform, case when h < 2 then '0-2 t' when h < 6 then '2-6 t' when h < 12 then '6-12 t' when h < 30 then '12-30 t' else 'over 30 t' end borte, count(*) n,
       round(percentile_cont(0.5) within group (order by v)) vent_p50, round(percentile_cont(0.9) within group (order by v)) vent_p90,
       round((percentile_cont(0.5) within group (order by tot))::numeric, 1) total_p50, round((percentile_cont(0.9) within group (order by tot))::numeric, 1) total_p90
from r group by 1, 2 order by 1, min(h);
