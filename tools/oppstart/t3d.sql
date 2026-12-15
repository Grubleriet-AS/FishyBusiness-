-- Where the players' 3D start goes (O6 in docs/planer/oppstart.md): median and p90 in ms of every part of first3d's t3d
-- (view3d/18-setup.js init, ui/11-boot.js boot3dParts), per platform, cold or warm (warm: the service worker had the files) and
-- with or without Father's letter (brev: a new game, where the shaders may be prepared while it is read; uten: a saved game, the
-- 3D view starts as soon as the game is built), the last 7 days, only starts where the page was not hidden (hid_s 0), so the parts
-- add up to wait_s. Read-only:
--   supabase db query --remote=<ref> --read-only --output-format json "$(grep -v '^--' tools/oppstart/t3d.sql)"
with r as (
  select coalesce(s.platform, '?') platform, case when (e.data->>'warm')::boolean then 'varm' else 'kald' end start,
         case when e.data->>'read_s' is null then 'uten' else 'brev' end brev,
         k part, v::numeric ms
  from public.events e
  left join public.sessions s on s.id = e.session_id
  cross join lateral jsonb_each_text(e.data->'t3d') as t(k, v)
  where e.kind = 'first3d' and e.ts > now() - interval '7 days'
    and jsonb_typeof(e.data->'t3d') = 'object' and coalesce((e.data->>'hid_s')::numeric, 0) = 0
)
select platform, start, brev, part, count(*) n,
       round(percentile_cont(0.5) within group (order by ms)) p50,
       round(percentile_cont(0.9) within group (order by ms)) p90
from r group by platform, start, brev, part
having count(*) >= 20
order by platform, start, brev, p50 desc;
