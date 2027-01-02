-- The week's numbers with one more: the crashes per session on iPhone and iPad for each version (28.12.2026; tools/triage/ukesrapport.py).
-- The crash in the chart on iPhone (klynge:730786ec) had two fixes out and still stood on 27.12.2026, and nothing said whether either had
-- helped: the error list counts crashes, and a version more people play has more of them. The key «ios» is new: the versions of the last
-- 14 days with at least 50 sessions on iOS, newest first, with the sessions and those that ended in a crash (players with consent: only
-- they have sessions; the crash is reported by the next page with the session of the one that stopped). Counts only, never who.
-- agent_uke is called only by the Edge Function feedback-agent (op 'uke'), never by the game. The other keys are as they were
-- (20261118220000_agent_uke.sql). Idempotent.
create or replace function public.agent_uke() returns jsonb
language sql stable security definer set search_path = public as $$
  with win as (
    select 'denne' k, now() - interval '7 days' fra, now() til
    union all select 'forrige', now() - interval '14 days', now() - interval '7 days'),
  sx as (
    select win.k, s.id from win join sessions s on s.started_at >= win.fra and s.started_at < win.til),
  e as (
    select win.k, er.session_id,
           (er.src = 'crash' or er.msg like 'Krasj%') krasj,
           (er.src = 'hang' or er.msg like 'Heng%') heng,
           (er.msg like '3D svart skjerm%' or er.msg like '3D bildet er én farge%' or er.msg like '%NaN i kameraet%' or er.msg like '%NaN i egen båt%') alvorlig3d
      from win join errors er on er.ts >= win.fra and er.ts < win.til),
  per as (
    select win.k,
           (select count(*) from sx where sx.k = win.k) okter,
           (select count(distinct sx.id) from sx join e on e.k = sx.k and e.session_id = sx.id where sx.k = win.k and (e.krasj or e.heng or e.alvorlig3d)) okter_med_feil,
           (select count(*) from e where e.k = win.k and e.krasj) krasj,
           (select count(*) from e where e.k = win.k and e.heng) heng,
           (select count(*) from e where e.k = win.k and e.alvorlig3d) alvorlig3d,
           (select count(*) from e where e.k = win.k and (e.krasj or e.heng or e.alvorlig3d) and e.session_id is null) uten_okt
      from win),
  ios as (
    select s.version v, min(s.started_at) forst, count(*) okter,
           count(*) filter (where exists (select 1 from errors er where er.session_id = s.id and (er.src = 'crash' or er.msg like 'Krasj%'))) krasj
      from sessions s where s.platform = 'ios' and s.version is not null and s.started_at >= now() - interval '14 days'
     group by s.version having count(*) >= 50 order by 2 desc limit 8)
  select jsonb_object_agg(per.k, jsonb_build_object('okter', per.okter, 'okter_med_feil', per.okter_med_feil,
           'feilfrie', case when per.okter > 0 then round(1 - per.okter_med_feil::numeric / per.okter, 4) end,
           'krasj', per.krasj, 'heng', per.heng, 'alvorlig3d', per.alvorlig3d, 'uten_okt', per.uten_okt))
         || jsonb_build_object('ios', (select coalesce(jsonb_agg(jsonb_build_object('versjon', v, 'okter', okter, 'krasj', krasj) order by forst desc), '[]'::jsonb) from ios))
    from per
$$;
revoke all on function public.agent_uke() from public, anon, authenticated;
grant execute on function public.agent_uke() to service_role;
