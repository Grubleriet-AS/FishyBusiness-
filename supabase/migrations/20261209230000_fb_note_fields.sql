-- The note on a feedback after a fixed schema (AT3, docs/planer/admin-tilbakemeldinger.md; Magnus 09.12.2026). Only additions.
--
-- feedback.ai_meta: {type, omraade, alvor 1-5, penger, gjentakbar, kort, svar, kilde}. The lists are the ones in
--   tools/feedback/notatskjema.py, which checks the fields first; fb_meta_ok checks them again here, so nothing else is ever saved.
--   kilde is «modell» (the light model's note, agent_note2) or «regler» (klynge.py's rules for a message the model has not noted,
--   agent_meta). The model's note goes before the rules: agent_meta never writes over it.
-- agent_note2 is agent_note with the fields; agent_note stays as it is (feedback-agent v13 calls it).

alter table public.feedback add column if not exists ai_meta jsonb;

create or replace function public.fb_meta_ok(m jsonb) returns boolean
language sql immutable set search_path = public as $$
  select m is not null and jsonb_typeof(m) = 'object'
     and (m->>'type') in ('teknisk', 'ønske', 'balanse', 'ros', 'grunnstøting', 'uklar')
     and (m->>'omraade') in ('navigasjon', 'grunnstøting', 'fiske', 'båt og utstyr', 'handel og økonomi', 'kart og verden',
                             'grafikk og ytelse', 'knapper og skjerm', 'veiledning', 'lagring og konto', 'kjøp', 'annet')
     and jsonb_typeof(m->'alvor') = 'number' and (m->>'alvor') in ('1', '2', '3', '4', '5')
     and jsonb_typeof(m->'penger') = 'boolean'
     and coalesce(jsonb_typeof(m->'gjentakbar'), 'null') in ('boolean', 'null')
     and jsonb_typeof(m->'kort') = 'string' and length(btrim(m->>'kort')) between 3 and 200
     and coalesce(jsonb_typeof(m->'svar'), 'null') in ('string', 'null') and coalesce(length(m->>'svar'), 0) <= 600
     and coalesce(m->>'kilde', 'modell') in ('modell', 'regler')
     and not exists (select 1 from jsonb_object_keys(m) k where k not in ('type', 'omraade', 'alvor', 'penger', 'gjentakbar', 'kort', 'svar', 'kilde'));
$$;

create or replace function public.agent_note2(fid bigint, note text, score real, st text, reply text, meta jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare m jsonb := agent_note2.meta || jsonb_build_object('kilde', 'modell');
begin
  if agent_note2.st is not null and agent_note2.st not in ('new', 'seen', 'fixed', 'planned', 'no') then raise exception 'bad status'; end if;
  if not fb_meta_ok(m) then raise exception 'the fields do not hold the schema (tools/feedback/notatskjema.py)'; end if;
  update feedback set ai_note = left(nullif(btrim(agent_note2.note), ''), 4000), ai_score = agent_note2.score, ai_status = agent_note2.st,
         ai_reply = left(nullif(btrim(agent_note2.reply), ''), 2000), ai_meta = m, ai_at = now() where id = agent_note2.fid;
  if not found then raise exception 'no feedback %', fid; end if;
end $$;

-- items: [{fid, meta}] from klynge.py; a row the model has noted (kilde modell) is left. Returns how many were written.
create or replace function public.agent_meta(items jsonb) returns int
language plpgsql security definer set search_path = public as $$
declare it jsonb; m jsonb; n int := 0; k int;
begin
  if items is null or jsonb_typeof(items) <> 'array' then raise exception 'items must be an array'; end if;
  if jsonb_array_length(items) > 500 then raise exception 'at most 500 at a time'; end if;
  for it in select * from jsonb_array_elements(items) loop
    m := (it->'meta') || jsonb_build_object('kilde', 'regler');
    if not fb_meta_ok(m) then raise exception 'the fields for % do not hold the schema', it->>'fid'; end if;
    update feedback set ai_meta = m where id = (it->>'fid')::bigint and (ai_meta is null or ai_meta->>'kilde' = 'regler');
    get diagnostics k = row_count; n := n + k;
  end loop;
  return n;
end $$;

revoke all on function public.agent_note2(bigint, text, real, text, text, jsonb), public.agent_meta(jsonb), public.fb_meta_ok(jsonb) from public, anon, authenticated;
grant execute on function public.agent_note2(bigint, text, real, text, text, jsonb), public.agent_meta(jsonb) to service_role;
