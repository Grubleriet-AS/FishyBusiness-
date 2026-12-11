-- A save error never falls outside the triage (steg 227, 11.12.2026).
--
-- tech_view (20261006160000_device_data.sql) puts the errors together by message and cuts the list at the 40 most frequent kinds. A
-- save error with few hits was never on it over seven days: «Lagringen feilet: QuotaExceededError» (the source save, one player's
-- device with no room for the save, 17 sessions on 09.-10.12.2026) was seen only by the day's report, which reads one day, and
-- tools/triage/klynge.py, which decides what is fixed, reads seven. A lost save is the first of the priorities whatever its count.
--
-- tech_save(days) is the save errors by themselves, in the same shape as tech_view's rows: the source save (ui/02-format-state.js save
-- and saveJson), and the messages about the save, the account's put and the save's key, whatever their count; with the size of the save
-- and of the device's storage (kb, store: the largest reported), which the game sends as JSON in the stack. agent_tech2(days) is
-- agent_tech's answer with them added («save»); the Edge Function feedback-agent has it as the op tech2, and tools/feedback/agent.py
-- reads it (tech_list). Only additions: tech_view, agent_tech and admin_devices are as they were. Never who: counts, as tech_view.

create or replace function public.tech_save(days int) returns jsonb language sql stable security definer set search_path = public as $$
  with e as (select * from errors where ts >= now() - make_interval(days => greatest(1, least(days, 90)))
               and (src = 'save' or msg ilike 'Lagringen feilet%' or msg ilike '%save\_put%' or msg ilike '%kystfiske\_v2%'))
  select coalesce((select jsonb_agg(x order by (x ->> 'n')::int desc) from (
      select jsonb_build_object('msg', msg, 'src', max(src), 'n', count(*), 'sessions', count(distinct session_id), 'players', count(distinct player_id),
        'first', min(ts), 'last', max(ts), 'versions', (select jsonb_agg(distinct v) from unnest(array_agg(version)) v),
        'platforms', (select jsonb_object_agg(k, c) from (select coalesce(platform, '?') k, count(*) c from e e2 where e2.msg = e.msg group by 1) z),
        'browsers', (select jsonb_object_agg(k, c) from (select coalesce(browser, '?') k, count(*) c from e e2 where e2.msg = e.msg group by 1) z),
        'kb', max(case when src = 'save' then substring(stack from '"kb":([0-9]{1,9})')::int end),
        'store', max(case when src = 'save' then substring(stack from '"store":([0-9]{1,9})')::int end),
        'stack', left(max(stack), 1500)) x
      from e group by msg order by count(*) desc limit 200) q), '[]'::jsonb)
$$;

create or replace function public.agent_tech2(days int default 7) returns jsonb language sql stable security definer set search_path = public as $$
  select tech_view(days) || jsonb_build_object('save', tech_save(days))
$$;

revoke all on function public.tech_save(int), public.agent_tech2(int) from public, anon, authenticated;
grant execute on function public.agent_tech2(int) to service_role;
