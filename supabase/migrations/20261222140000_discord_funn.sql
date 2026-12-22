-- The findings from the game's Discord server as rows (22.12.2026; docs/planer/discord-lytting.md, fase 2a).
--
-- Jonas 22.12.2026: «Claude burde jo kunne ta alle nye meldinger, analysere dem og kjøre det inn i systemet vårt», and «Det skal
-- fanges opp og sorteres på lik linje som tilbakemeldingssystemet i spillet, der skal det også settes en alvorlighetsgrad».
--
-- Until now a finding was a line in a report's text (agent_runs). Here it is a row with the same fields as a note on a feedback from
-- the game (tools/feedback/notatskjema.py; fb_meta_ok checks them), so it can be counted, sorted and, from fase 2b, stand in a case.
--
-- What is NOT kept: the text of a message, a Discord name, a user id. A finding is the agent's own words, the channel, when, how many
-- messages and writers it builds on, and the id of the first message (the link back to Discord, where the text stays). The count of
-- writers is per reading and has no identity behind it (V5 A): the same person may be counted again another day.
--
-- Only additions, safe to run twice (tools/ci/migsjekk.py: ok). The agent's door is the Edge Function discord-agent (service_role);
-- the admin reads with admin_discord.

create table if not exists public.discord_funn (
  id bigint generated always as identity primary key,
  ts timestamptz not null default now(),          -- when the first message it builds on was written
  siste timestamptz not null default now(),       -- when the latest message counted was written
  server text not null check (server ~ '^[0-9]{5,25}$'),
  kanal_id text not null check (kanal_id ~ '^[0-9]{5,25}$'),
  kanal text not null check (char_length(kanal) between 1 and 100),
  msg_id text not null check (msg_id ~ '^[0-9]{5,25}$'),   -- the first message: https://discord.com/channels/<server>/<kanal_id>/<msg_id>
  type text not null,
  omraade text not null,
  alvor smallint not null check (alvor between 1 and 5),
  kort text not null check (char_length(kort) between 3 and 200),
  dok text not null default 'svak' check (dok in ('sterk', 'middels', 'svak')),   -- how well it is documented, never who said it
  meldinger int not null default 1 check (meldinger >= 1),
  skrivere int not null default 1 check (skrivere >= 1),
  enige int not null default 0 check (enige >= 0),          -- reactions on the messages
  status text not null default 'new' check (status in ('new', 'seen', 'fixed', 'planned', 'no')),
  handled_at timestamptz
);
create index if not exists discord_funn_siste on public.discord_funn (siste desc);
alter table public.discord_funn enable row level security;
revoke all on public.discord_funn from anon, authenticated;

-- how far each channel is read: the id of the last message fetched. The agent moves it in the same call that stores the findings.
create table if not exists public.discord_les (
  kanal_id text primary key check (kanal_id ~ '^[0-9]{5,25}$'),
  kanal text not null check (char_length(kanal) between 1 and 100),
  sist text not null check (sist ~ '^[0-9]{5,25}$'),
  at timestamptz not null default now()
);
alter table public.discord_les enable row level security;
revoke all on public.discord_les from anon, authenticated;

-- what each storing added to a finding, never changed afterwards: the morning's report is the findings stored into in a day (Codex on
-- PR 946: «siste» on the finding is overwritten when it grows, so a report read from it lost a finding that grew after the day's end)
create table if not exists public.discord_vekst (
  id bigint generated always as identity primary key,
  funn_id bigint not null references public.discord_funn(id) on delete cascade,
  at timestamptz not null default now(),          -- when it was stored (the database's clock), not when the messages were written
  ny boolean not null default false,              -- the storing that made the finding
  meldinger int not null check (meldinger >= 1),
  skrivere int not null check (skrivere >= 1),
  enige int not null default 0 check (enige >= 0)
);
create index if not exists discord_vekst_at on public.discord_vekst (at);
alter table public.discord_vekst enable row level security;
revoke all on public.discord_vekst from anon, authenticated;

-- ---------- the agent (service_role, through the Edge Function discord-agent) ----------
create or replace function public.agent_discord_les() returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(kanal_id, sist), '{}'::jsonb) from discord_les;
$$;

-- the findings whose latest message is newer than days: what the model matches the new messages against
create or replace function public.agent_discord_list(days int default 14, lim int default 200) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'ts', ts, 'siste', siste, 'server', server, 'kanal_id', kanal_id, 'kanal', kanal, 'msg_id', msg_id,
           'type', type, 'omraade', omraade, 'alvor', alvor, 'kort', kort, 'dok', dok, 'meldinger', meldinger, 'skrivere', skrivere, 'enige', enige,
           'status', status) order by siste desc), '[]'::jsonb)
    from (select * from discord_funn where siste > now() - make_interval(days => greatest(1, least(coalesce(days, 14), 90)))
          order by siste desc limit greatest(1, least(coalesce(lim, 200), 500))) r;
$$;

-- the findings stored into from fra up to til, with what those storings added (dag): what the morning's report is made of
-- (agent_discord_rapport, below, and by hand). A window that is over gives the same answer whenever it is asked for.
create or replace function public.agent_discord_dag(fra timestamptz, til timestamptz) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if fra is null or til is null or til <= fra or til - fra > interval '8 days' then raise exception 'the window must be from fra up to til, 8 days or less'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', d.id, 'ts', d.ts, 'siste', d.siste, 'server', d.server, 'kanal_id', d.kanal_id, 'kanal', d.kanal,
             'msg_id', d.msg_id, 'type', d.type, 'omraade', d.omraade, 'alvor', d.alvor, 'kort', d.kort, 'dok', d.dok, 'meldinger', d.meldinger,
             'skrivere', d.skrivere, 'enige', d.enige, 'status', d.status,
             'dag', jsonb_build_object('ny', v.ny, 'meldinger', v.meldinger, 'skrivere', v.skrivere, 'enige', v.enige)) order by d.id), '[]'::jsonb)
    from (select funn_id, bool_or(ny) as ny, sum(meldinger) as meldinger, sum(skrivere) as skrivere, sum(enige) as enige
            from discord_vekst where at >= fra and at < til group by funn_id) v
    join discord_funn d on d.id = v.funn_id);
end $$;

-- which time the morning's reports have covered up to: one row, moved only when a report is acknowledged as sent. The routine asks
-- every hour for the day that is over (agent_discord_rapport: a read) and gets everything stored since the last acknowledged report
-- (a morning that was missed is in the next one, at most eight days back), sends it to /admin, and then acknowledges it
-- (agent_discord_kvitter). A report that was not sent, or whose answer was lost on the way, is given out again the next hour; one
-- that is acknowledged is never given out again. So no day is left out, whatever minute the runs start in and whatever fails.
create table if not exists public.discord_rapport (
  en boolean primary key default true check (en),
  til timestamptz not null,
  at timestamptz not null default now()
);
alter table public.discord_rapport enable row level security;
revoke all on public.discord_rapport from anon, authenticated;

-- the report that waits: {fra, til, funn} for the time from the last acknowledged report up to slutt, or null when the reports
-- have come that far. Whole milliseconds (the Edge Function's times are), so what is given out can be acknowledged exactly.
create or replace function public.agent_discord_rapport(slutt timestamptz) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare forrige timestamptz; fra timestamptz; t timestamptz := date_trunc('milliseconds', slutt);
begin
  if t is null or slutt > now() then raise exception 'the day to report must be over'; end if;
  select r.til into forrige from discord_rapport r where r.en;
  if forrige >= t then return null; end if;
  -- (the first report ever: one day. greatest() skips a null, so the two cases are told apart here)
  fra := case when forrige is null then t - interval '1 day' else greatest(forrige, t - interval '8 days') end;
  return jsonb_build_object('fra', fra, 'til', t, 'funn', agent_discord_dag(fra, t));
end $$;

-- the report for fra up to til is sent: the reports have come to til. True when this call moved them; false when they no longer
-- stood where the report began (another run acknowledged the same one), and nothing is changed then.
create or replace function public.agent_discord_kvitter(fra timestamptz, til timestamptz) returns boolean
language plpgsql security definer set search_path = public as $$
declare forrige timestamptz; t timestamptz := date_trunc('milliseconds', til);
begin
  if fra is null or t is null or t <= fra or til > now() then raise exception 'the report must be for a time that is over'; end if;
  insert into discord_rapport (en, til) values (true, t) on conflict (en) do nothing;
  if found then return true; end if;   -- (the first report ever)
  select r.til into forrige from discord_rapport r where r.en for update;   -- (two runs at once: the second waits here and sees the first's)
  if forrige >= t or fra < forrige then return false; end if;
  update discord_rapport set til = t, at = now() where en;
  return true;
end $$;

-- funn: [{…new: server, kanal_id, kanal, msg_id, ts, siste, type, omraade, alvor, kort, dok, meldinger, skrivere, enige}
--        | {id, …the same fields without server, kanal_id, kanal, msg_id, ts}]: with an id the open finding grows (the counts are
--        added, the severity and the documentation never sink, the description is the new one; a fixed one is open again).
-- les:  {"<kanal_id>": {"kanal", "fra", "til"}}: the bookmark is moved from fra to til only when it still stands at fra (null: no
--        row yet). Otherwise another run has read the same messages, and nothing is stored: the same message is never counted twice.
create or replace function public.agent_discord_put(funn jsonb, les jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f jsonb; k text; v jsonb; fid bigint; nye int := 0; vokst int := 0; moved int; rank jsonb := '{"svak": 1, "middels": 2, "sterk": 3}';
begin
  if funn is null or jsonb_typeof(funn) <> 'array' then raise exception 'funn must be an array'; end if;
  -- (one reading is up to 150 messages in each of four channels, and each can be a finding of its own: PUT_MAX in discord.py)
  if jsonb_array_length(funn) > 1000 then raise exception 'more than 1000 findings in one call'; end if;
  if les is null or jsonb_typeof(les) <> 'object' then raise exception 'les must be an object'; end if;
  for k, v in select * from jsonb_each(les) loop
    if k !~ '^[0-9]{5,25}$' or coalesce(v->>'til', '') !~ '^[0-9]{5,25}$' or (v->>'fra' is not null and v->>'fra' !~ '^[0-9]{5,25}$') then
      raise exception 'les: the ids must be digits (%)', k;
    end if;
    if v->>'fra' is not null and (v->>'til')::numeric < (v->>'fra')::numeric then raise exception 'les: til is before fra (%)', k; end if;
    -- compare and set in one statement, also for a channel with no row yet: of two runs at once the second waits for the first and
    -- then moves nothing (the insert meets the first one's row, the update no longer finds the bookmark at fra), and is refused
    if v->>'fra' is null then
      insert into discord_les (kanal_id, kanal, sist) values (k, left(coalesce(nullif(v->>'kanal', ''), '?'), 100), v->>'til') on conflict (kanal_id) do nothing;
    else
      update discord_les set sist = v->>'til', kanal = left(coalesce(nullif(v->>'kanal', ''), '?'), 100), at = now() where kanal_id = k and sist = v->>'fra';
    end if;
    get diagnostics moved = row_count;
    if moved = 0 then raise exception 'the bookmark of % has moved: read again', k; end if;
  end loop;
  for f in select * from jsonb_array_elements(funn) loop
    if not fb_meta_ok(jsonb_build_object('type', f->'type', 'omraade', f->'omraade', 'alvor', f->'alvor', 'penger', false, 'kort', f->'kort')) then
      raise exception 'a finding does not hold the schema (tools/feedback/notatskjema.py)';
    end if;
    if coalesce(f->>'dok', 'svak') not in ('sterk', 'middels', 'svak') then raise exception 'dok must be sterk, middels or svak'; end if;
    if coalesce((f->>'meldinger')::int, 0) < 1 or coalesce((f->>'skrivere')::int, 0) < 1 or coalesce((f->>'enige')::int, 0) < 0 then
      raise exception 'the counts of a finding must be 1 or more (enige: 0 or more)';
    end if;
    if f ? 'id' and f->>'id' is not null then
      update discord_funn d set meldinger = d.meldinger + (f->>'meldinger')::int, skrivere = d.skrivere + (f->>'skrivere')::int,
             enige = d.enige + (f->>'enige')::int, siste = greatest(d.siste, coalesce((f->>'siste')::timestamptz, now())),
             alvor = greatest(d.alvor, (f->>'alvor')::smallint), kort = btrim(f->>'kort'), type = f->>'type', omraade = f->>'omraade',
             dok = case when (rank->>coalesce(f->>'dok', 'svak'))::int > (rank->>d.dok)::int then f->>'dok' else d.dok end,
             -- new messages on a finding set to «Fikset» open it again (handled_at stays: when it was closed); one set to «Ikke nå»
             -- counts on as it stands
             status = case when d.status = 'fixed' then 'new' else d.status end
       where d.id = (f->>'id')::bigint returning d.id into fid;
      if fid is null then raise exception 'no finding %', f->>'id'; end if;
      insert into discord_vekst (funn_id, ny, meldinger, skrivere, enige) values (fid, false, (f->>'meldinger')::int, (f->>'skrivere')::int, (f->>'enige')::int);
      vokst := vokst + 1;
    else
      insert into discord_funn (ts, siste, server, kanal_id, kanal, msg_id, type, omraade, alvor, kort, dok, meldinger, skrivere, enige)
      values (coalesce((f->>'ts')::timestamptz, now()), coalesce((f->>'siste')::timestamptz, now()), f->>'server', f->>'kanal_id', left(f->>'kanal', 100),
              f->>'msg_id', f->>'type', f->>'omraade', (f->>'alvor')::smallint, btrim(f->>'kort'), coalesce(f->>'dok', 'svak'),
              (f->>'meldinger')::int, (f->>'skrivere')::int, (f->>'enige')::int) returning id into fid;
      insert into discord_vekst (funn_id, ny, meldinger, skrivere, enige) values (fid, true, (f->>'meldinger')::int, (f->>'skrivere')::int, (f->>'enige')::int);
      nye := nye + 1;
    end if;
  end loop;
  delete from discord_funn where siste < now() - interval '2 years';   -- as the feedback from the game: two years
  return jsonb_build_object('nye', nye, 'vokst', vokst);
end $$;

-- ---------- the admin (/admin, the tab Discord) ----------
create or replace function public.admin_discord(lim int default 300) returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'ts', ts, 'siste', siste, 'server', server, 'kanal_id', kanal_id, 'kanal', kanal,
               'msg_id', msg_id, 'type', type, 'omraade', omraade, 'alvor', alvor, 'kort', kort, 'dok', dok, 'meldinger', meldinger, 'skrivere', skrivere,
               'enige', enige, 'status', status, 'handled_at', handled_at) order by siste desc), '[]'::jsonb)
             -- every open finding, the worst first should there ever be more than the cap, and the newest lim of the closed ones:
             -- an open finding is never cut away by newer closed ones (the tab's list and «Stopper spillet» are made of these rows)
             from ((select * from discord_funn where status in ('new', 'seen', 'planned') order by alvor desc, siste desc limit 2000)
                   union all
                   (select * from discord_funn where status not in ('new', 'seen', 'planned') order by siste desc limit greatest(1, least(coalesce(lim, 300), 1000)))) r),
    -- the counts are of every finding, not of the rows given
    'tall', (select jsonb_build_object('aapne', count(*) filter (where status in ('new', 'seen', 'planned')),
                                       'stopper', count(*) filter (where status in ('new', 'seen', 'planned') and alvor >= 4), 'alle', count(*)) from discord_funn),
    'les', (select coalesce(jsonb_agg(jsonb_build_object('kanal', kanal, 'at', at) order by kanal), '[]'::jsonb) from discord_les));
end $$;

create or replace function public.admin_discord_set(fid bigint, st text) returns void language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update discord_funn set status = st, handled_at = now() where id = fid;
end $$;

revoke all on function public.agent_discord_les(), public.agent_discord_list(int, int), public.agent_discord_put(jsonb, jsonb),
  public.agent_discord_dag(timestamptz, timestamptz), public.agent_discord_rapport(timestamptz), public.agent_discord_kvitter(timestamptz, timestamptz),
  public.admin_discord(int), public.admin_discord_set(bigint, text) from public, anon, authenticated;
grant execute on function public.agent_discord_les(), public.agent_discord_list(int, int), public.agent_discord_put(jsonb, jsonb),
  public.agent_discord_dag(timestamptz, timestamptz), public.agent_discord_rapport(timestamptz),
  public.agent_discord_kvitter(timestamptz, timestamptz) to service_role;
grant execute on function public.admin_discord(int), public.admin_discord_set(bigint, text) to authenticated;
revoke all on all sequences in schema public from anon, authenticated;
