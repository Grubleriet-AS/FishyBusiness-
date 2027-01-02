-- The last things that happened in the game reach the fix routine (28.12.2026; Codex on PR #1108). ui/06e-feedback.js sends them with a
-- feedback as meta.spor, [[seconds ago, code], …], but agent_feedback2 gives out only the keys of meta it names, and spor was not one.
--   fb_spor(meta): {"spor": …} with only what has the shape of the game's own codes (src/js/errtrap.js), the last twenty; else {}. It is
--   sent by the player's device, so nothing else of it comes along. tools/feedback/notatskjema.py reads each code again.
-- agent_feedback2 is otherwise as in 20261211120000_fb_auto.sql. Called only by the Edge Function feedback-agent (op 'list2'), never by
-- the game. Idempotent.
create or replace function public.fb_spor(meta jsonb) returns jsonb language sql immutable set search_path = public as $$
  select case when count(*) = 0 then '{}'::jsonb else jsonb_build_object('spor', jsonb_agg(jsonb_build_array(x.v -> 0, x.v -> 1) order by x.n)) end
    from (select e.v, e.n from jsonb_array_elements(case when jsonb_typeof(fb_spor.meta -> 'spor') = 'array' then fb_spor.meta -> 'spor' else '[]'::jsonb end) with ordinality e(v, n)
           where case when jsonb_typeof(e.v) = 'array' then jsonb_typeof(e.v -> 0) = 'number' and jsonb_typeof(e.v -> 1) = 'string' and (e.v ->> 1) ~ '^[a-z0-9-]{1,24}(:[A-Za-z][A-Za-z0-9_+-]{0,23})?$' else false end
           order by e.n desc limit 20) x
$$;

create or replace function public.agent_feedback2(lim int default 40) returns jsonb language plpgsql security definer set search_path = public as $$
declare s text := md5(random()::text || clock_timestamp()::text);
begin
  return jsonb_build_object(
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('id', f.id, 'ts', f.ts, 'topic', f.topic, 'rating', f.rating, 'body', agent_scrub(f.body),
               'who', left(md5(f.player_id || s), 6),
               'played', (select case when h is null then null when h < 1 then '<1 t' when h < 5 then '1-5 t' when h < 20 then '5-20 t' when h < 100 then '20-100 t' else '100+ t' end
                          from (select sum(x.active_s) / 3600.0 h from sessions x where x.player_id = f.player_id) q),
               'earlier', (select count(*) from feedback g where g.player_id = f.player_id and g.ts < f.ts),
               'nimg', (f.img is not null)::int + (select count(*) from feedback_img i where i.fid = f.id),
               'nvid', (select count(*) from feedback_media m where m.fid = f.id and m.done),
               'meta', (select coalesce(jsonb_object_agg(k, v), '{}'::jsonb) || fb_spor(f.meta) from jsonb_each(f.meta) e(k, v)
                        where k in ('version', 'platform', 'browser', 'pwa', 'quality', 'w', 'h', 'dpr', 'view', 'lvl', 'fps', 'boat', 'st', 'port', 'pos', 't', 'tut', 'energy', 'ag', 'lang')),
               'lang', fb_lang(f), 'status', f.status, 'replied', f.reply is not null) order by f.ts), '[]'::jsonb)
             from (select * from feedback where ai_at is null order by ts limit greatest(1, least(lim, 100))) f),
    'left', (select count(*) from feedback where ai_at is null),
    'noted', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'ts', ts, 'topic', topic, 'note', ai_note, 'score', ai_score, 'status', status, 'case', case_id,
               'meta', (select jsonb_object_agg(k, v) from jsonb_each(ai_meta) e(k, v) where k in ('type', 'omraade', 'alvor', 'gjentakbar', 'penger', 'kilde')))
               order by ai_score desc nulls last), '[]'::jsonb)
             from (select * from feedback where ai_at is not null and ts > now() - interval '60 days' and status not in ('fixed', 'no') and auto_at is null
                     and coalesce(ai_meta->>'type', '') not in ('ros', 'grunnstøting') and coalesce(ai_note, '') !~* '^\s*(ros|(teknisk\W+)?(automatisk\s+)?grunnst[øo]ting)'
                   order by ai_score desc nulls last limit 150) n),
    'auto', jsonb_build_object('on', switch_on('auto_svar'),
              'venter', (select count(*) from feedback where status = 'new' and reply is null and auto_at is null and ai_at is not null),
              'uten_svar_24t', (select count(*) from feedback where status = 'new' and reply is null and auto_at is null and ts < now() - interval '24 hours')),
    'last_run', (select jsonb_build_object('ts', ts, 'report', left(report, 6000)) from agent_runs order by ts desc limit 1));
end $$;

revoke all on function public.fb_spor(jsonb), public.agent_feedback2(int) from public, anon, authenticated;
grant execute on function public.agent_feedback2(int) to service_role;
