-- The answers that go by themselves (G3 of docs/planer/grunnmuren.md, 11.12.2026). Jonas' choice 2 A: «svarene sendes av seg selv,
-- unntatt de som lover noe eller gjelder penger eller konto», and 3 B: the old reports are read into the cases, those older than 30
-- days are closed without an answer (a fault that is really fixed still gets «rettet» through agent_fixed, as before), the younger
-- are answered. Only additions; nothing a released page or game calls is changed (admin_switches_get is replaced with the same
-- arguments and one more key in its answer).
--
-- feedback.auto_at, auto_kind: when and as what the agent answered or closed the report by itself («besvart»): ros, ønske, balanse,
--   grunnstøting, faq, or gammel (older than AUTO_OLD days, closed with no answer). The player sees the status «Lest» (seen) and the
--   answer, as when the admin answers: the status list the released game and the admin page know is not widened. A report with
--   auto_at is out of the queue of faults (klynge.py's waiting reads status new) and out of the noted window (agent_feedback2).
-- The switch auto_svar in admin_switches (admin_switch_set, «Automatiske svar» in /admin): off, nothing is answered or closed whatever
--   the routine does. No deploy is needed to turn it. It starts off; Jonas turns it on when he has seen a dry run.
--
-- What is never sent by itself is checked here, not only in the routine's instructions:
--   fb_money(t): the text is about real money, a purchase or the account (haill, payment, refund, subscription, buying, login,
--     password, deleting, e-mail). Such a report is never answered or closed by the agent; it stays new for Jonas.
--   fb_reply_why(t): why an answer may not go by itself, or null: it promises something (kommer, snart, vi skal, will, soon …), it is
--     about money or the account, it asks for personal details, it has a link, or it is not 1–600 characters.
--   The lists are the ones in tools/feedback/notatskjema.py (PROMISE, MONEY, PERSONAL): change both together (tests/sqltest.py runs
--   the same texts through both).
-- The answers for praise, wishes, balance and groundings are fixed texts written here, in the report's language (meta.lang, then
--   players.lang, then the push subscription's); only an answer from the FAQ (docs/spill-faq.md) is the model's text, and it passes
--   fb_reply_why first.
--
-- The type is the one the model's note begins with (fb_note_kind: every note since AT3 is «<type>: …», and most of the older free
--   notes too; the ~900 old reports have no ai_meta). The rules never write a note, only ai_meta, so a report only the rules have
--   seen is not touched: they are a poor judge of the type. The game's own «[Grunnstøting] …» report is known by its text.
-- agent_auto_run(lim, dry) (service_role, feedback-agent op auto): up to lim reports, the oldest first, that the light model has
--   noted, that are new, unanswered, not about money or the account, with no PR in the note and no suggested status but «seen»:
--     older than 30 days: closed without an answer (ros, grunnstøting, uklar, a wish or balance report that is in a case, a technical
--       one that weighs under 3 and so never was in the queue). A wish not yet in a case waits for the grouping, so its vote is kept.
--     younger: ros (no question in it, weighing under 3) and a grounding the player wrote about get their text; a wish or balance
--       report in an open case with no fix on its way gets «notert, samles i én sak». The game's own «[Grunnstøting]» report is
--       marked read with no text. uklar and teknisk are left for the FAQ answer, the fix queue or Jonas.
--   dry: nothing is written, the answer says what would have been sent. No takk-haill and no push: they belong to «Kommer» and «Fikset».
-- agent_auto_reply(fid, reply, faq) (op svar): the model's answer from the FAQ paragraph faq to a question: only a report noted by
--   the model as uklar, ønske or balanse, or as teknisk with the schema's severity 1–2 (a real fault is never answered from the FAQ),
--   younger than 30 days, and only when the answer passes fb_reply_why and the report fb_money.
-- agent_feedback2(lim) (op list2): agent_feedback with the schema's fields on each noted row (type, omraade, alvor, gjentakbar,
--   penger, kilde; klynge.py --oppgave gives the area and gjentakbar to the fix agent), the report's language, and a noted window
--   (150, the heaviest first) without praise, groundings and what the agent has answered itself, which filled it before.
--   agent_feedback stays as it is (the deployed feedback-agent calls it).

alter table public.feedback add column if not exists auto_at timestamptz;
alter table public.feedback add column if not exists auto_kind text;
alter table public.feedback drop constraint if exists feedback_auto_kind_check;
alter table public.feedback add constraint feedback_auto_kind_check check (auto_kind is null or auto_kind in ('ros', 'ønske', 'balanse', 'grunnstøting', 'faq', 'gammel'));
create index if not exists feedback_auto_wait on public.feedback (ts) where status = 'new' and auto_at is null;

alter table public.admin_switches drop constraint if exists admin_switches_name_check;
alter table public.admin_switches add constraint admin_switches_name_check check (name in ('gh_sync', 'auto_svar'));
-- (off from the start: the migration runs in the night's release, and nothing is answered before Jonas has seen a dry run and turned
-- the switch on in /admin. Run again, the row stands as it is)
insert into public.admin_switches (name, on_, by_) values ('auto_svar', false, 'migrering') on conflict (name) do nothing;

create or replace function public.admin_switches_get() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select jsonb_object_agg(n, coalesce((select jsonb_build_object('on', s.on_, 'at', s.at, 'by', s.by_) from admin_switches s where s.name = n),
                                              jsonb_build_object('on', true, 'at', null, 'by', null)))
          from unnest(array['gh_sync', 'auto_svar']) n);
end $$;

create or replace function public.fb_money(t text) returns boolean
language sql immutable set search_path = public as $$
  select coalesce(t, '') ~* ('haill|\mluck\M|\mhail|\mhell(en)?\M|💎|\mbetal(e|a|ar|te|t|ing\w*)\M|\mpay|billed|stripe|vipps|refund|refusjon|kompens|compensat|ab+on+e?ment|subscri|premium|si(er)? (jeg |meg |eg )?opp|oppsig|cancel|kvittering|receipt|ekte penger|real money|my money|penge\w* .{0,12}tilbake|money back'
            || '|kj[øo][pb]|köp|\mhandlet\M|\mbuy|bought|purchase|belast|charged|\mkortet\M|bankkort|\mcard\M|trukket (to|2|flere|dobbelt|for mye|penger|fra|på kort)'
            || '|\mkonto|account|bruker(en|navn|konto)|\muser(name)?\M|logg\w* (inn|på)|innlogg|pålogg|log ?in\M|logged in|sign ?in\M|signed in|passord|password|registrer|slett\w* (meg|bruker|konto|data|alt)|fjern\w* (meg|bruker|konto)|delete my|e-?post|e-?mail|\mmail|gdpr|personvern|privacy'
            || '|fremgang|framgang|progress|mistet? (alt|all)|lost (my|all|everything)|lagring\w* .{0,12}(borte|tapt|forsvunnet|vekk)');
$$;

create or replace function public.fb_reply_why(t text) returns text
language sql immutable set search_path = public as $$
  select case
    when t is null or char_length(btrim(t, E' \t\n\r')) not between 1 and 600 then 'the answer is 1 to 600 characters'
    when replace(t, '’', '''') ~* ('\m(snart|lover|love|lovet|planlagt|planlegger|rettes|fikses|løses|ordnes|jobbes)\M|neste (versjon|oppdatering|utgave|slipp)|\mvi (skal|vil|kommer|retter|fikser|ordner|løser|ser på|jobber|legger|endrer|har planer)\M'
            || '|\m(skal|vil|kommer|retter|fikser|ordner|løser) vi\M|kommer (snart|til å|i en|i neste|i morgen|i løpet|senere|etter|i (januar|februar|mars|april|mai|juni|juli|august|september|oktober|november|desember))|det kommer|\m(nye|flere) \w+ kommer\M|blir (rettet|fikset|lagt|endret|ordnet|bedre)|skal bli|fikset i|på vei|på lista|under arbeid|i løpet av'
            || '|\m(will|soon|shortly|coming|planned|roadmap|fixing|promise\w*|guarantee\w*)\M|we''ll|we are (working|looking|going)|we''re (working|looking|going)|we plan|plan to|working on|our list|next (version|update|release)|on (its|the) way')
      then 'the answer promises something'
    -- (an answer may name buying in the game and the bank account there; what it never names is real money and the login)
    when t ~* ('haill|\mluck\M|💎|stripe|vipps|refund|refusjon|kompens|erstatning|compensat|ab+on+e?ment|subscri|premium|kvittering|receipt|ekte penger|real money|penge\w* .{0,12}tilbake|money back|belast|charged|\d ?(kr|kroner|nok)\M'
            || '|passord|password|slett\w* (meg|bruker|konto|data|alt)|delete my|e-?post|e-?mail|gdpr|personvern|privacy') then 'the answer is about money, a purchase or the account'
    when t ~* ('telefonnummer|phone number|mobilnummer|nummeret ditt|your number|adresse|address|personnummer|fødselsdato|date of birth|fullt navn|full name|hva heter du|your name|hvor gammel|how old|send (oss|us|meg|me)|kontakt oss|contact us|ring oss|call us') then 'the answer asks for personal details or contact'
    when t ~* ('https?://|www\.|\m[a-z0-9-]+\.(no|com|net|org|io|app|dev|se|dk|eu|me|co|info|xyz|gg)\M') then 'the answer has a link'
    else null end;
$$;

create or replace function public.fb_note_kind(note text) returns text
language sql immutable set search_path = public as $$
  select case when note ~* '^\s*(teknisk\W+)?(automatisk\s+)?grunnst[øo]ting' then 'grunnstøting'
              else (select case w when 'onske' then 'ønske' else w end from (select lower(substring(note from '^\s*([[:alpha:]øæåØÆÅ]+)')) w) q
                    where w in ('teknisk', 'ønske', 'onske', 'balanse', 'ros', 'uklar')) end;
$$;

-- (the report's language: its own, then the player's, then the push subscription's; as agent_case_gh_set)
create or replace function public.fb_lang(f public.feedback) returns text
language sql stable security definer set search_path = public as $$
  select case when coalesce(nullif(f.meta->>'lang', ''), (select p.lang from players p where p.id = f.player_id),
                            (select max(s.lang) from push_subs s where s.player_id = f.player_id), 'no') like 'en%' then 'en' else 'no' end;
$$;

-- the fixed answers. No case number in them: a proposal the admin dissolves or merges would leave the player with a number that is gone
create or replace function public.fb_auto_text(kind text, lang text) returns text
language sql immutable set search_path = public as $$
  select case kind
    when 'ros' then case when lang = 'en' then 'Thank you for the kind words! It means a lot to those of us who make the game.'
                         else 'Takk for de hyggelige ordene! Det betyr mye for oss som lager spillet.' end
    when 'grunnstøting' then case when lang = 'en' then 'Thank you for the report. We collect grounding reports by location to find out where and why they happen.'
                                  else 'Takk for rapporten. Grunnstøtingene samles per sted, så vi finner ut hvor og hvorfor de skjer.' end
    when 'ønske' then case when lang = 'en' then 'Thank you for the idea! It is noted, and other reports about the same thing are collected in one case. We cannot say whether or when it gets built, but every report counts when we choose.'
                           else 'Takk for innspillet! Det er notert, og meldinger om det samme samles i én sak. Vi kan ikke si om eller når det blir bygd, men hver melding teller når vi velger.' end
    when 'balanse' then case when lang = 'en' then 'Thank you for telling us! It is noted, and other reports about the same thing are collected in one case. We cannot say whether or when the numbers change, but every report counts when we adjust.'
                             else 'Takk for at du sa fra! Det er notert, og meldinger om det samme samles i én sak. Vi kan ikke si om eller når tallene endres, men hver melding teller når vi justerer.' end
    else null end;
$$;

create or replace function public.agent_auto_run(lim int default 100, dry boolean default false) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f feedback; typ text; old boolean; kind text; ans text; lg text; wait_case int := 0; rows jsonb := '[]'::jsonb;
        n jsonb := '{"ros":0,"ønske":0,"balanse":0,"grunnstøting":0,"gammel":0}'::jsonb; k int := 0;
        top int := greatest(1, least(coalesce(agent_auto_run.lim, 100), 100));
begin
  if not coalesce(agent_auto_run.dry, false) and not switch_on('auto_svar') then return jsonb_build_object('on', false, 'n', n, 'rows', rows); end if;
  for f in select x.* from feedback x
            where x.status = 'new' and x.reply is null and x.auto_at is null and (x.ai_at is not null or x.body like '[Grunnstøting]%')
              and coalesce(x.ai_status, 'seen') = 'seen' and coalesce(x.ai_note, '') !~* '/pull/\d|^\s*rettet'
              and not coalesce((x.ai_meta->>'penger')::boolean, false) and coalesce(x.ai_meta->>'omraade', '') not in ('kjøp', 'lagring og konto')
              and not fb_money(x.body)
            order by x.ts for update skip locked loop
    exit when k >= top;
    -- (the rules are a poor judge of the type: only the model's note counts, but the game's own grounding report is known by its text)
    typ := case when f.body like '[Grunnstøting]%' then 'grunnstøting' else fb_note_kind(f.ai_note) end;
    old := f.ts < now() - interval '30 days'; kind := null; ans := null;
    if typ is null then continue; end if;
    -- (when the fields are there, they and the note must agree on the type; and what weighs 3 or more is never praise to thank for)
    if f.ai_meta is not null and coalesce(f.ai_meta->>'kilde', 'modell') = 'modell' and (f.ai_meta->>'type') is distinct from typ and f.body not like '[Grunnstøting]%' then continue; end if;
    -- (a wish in a case whose fix is on its way is answered by agent_case_gh_set when it is out, not with «we cannot say»)
    if typ in ('ønske', 'balanse') and (f.case_id is null or not exists (select 1 from fb_case c where c.id = f.case_id and c.status = 'open' and c.gh_pr is null and coalesce(c.gh_state, 'open') = 'open')) then
      if f.case_id is null and not f.case_skip then wait_case := wait_case + 1; end if;
      continue;
    end if;
    if old then
      if typ in ('ros', 'grunnstøting', 'uklar', 'ønske', 'balanse') or (typ = 'teknisk' and coalesce(f.ai_score, 0) < 3) then kind := 'gammel'; end if;
    elsif typ = 'ros' and f.body !~ '\?' and coalesce(f.ai_score, 0) < 3 then kind := 'ros';
    elsif typ in ('grunnstøting', 'ønske', 'balanse') then kind := typ;
    end if;
    if kind is null then continue; end if;
    lg := null;
    -- (the game's own grounding report is an event the player did not write: marked read with no text, as the admin's «Merk alle lest»)
    if kind <> 'gammel' and not (kind = 'grunnstøting' and f.body like '[Grunnstøting]%') then
      lg := fb_lang(f); ans := fb_auto_text(kind, lg);
      if ans is null or fb_reply_why(ans) is not null then raise exception 'the fixed answer for % does not pass its own check: %', kind, fb_reply_why(ans); end if;
    end if;
    if not coalesce(agent_auto_run.dry, false) then
      update feedback set status = 'seen', reply = ans, handled_at = now(), auto_at = now(), auto_kind = kind,
             ai_note = left(coalesce(ai_note, '') || case when kind = 'gammel' then ' · lukket av seg selv uten svar (eldre enn 30 dager)' else ' · besvart av seg selv (' || kind || ')' end, 4000)
       where id = f.id;
    end if;
    k := k + 1; n := jsonb_set(n, array[kind], to_jsonb((n->>kind)::int + 1));
    rows := rows || jsonb_build_object('id', f.id, 'kind', kind, 'lang', lg, 'reply', ans, 'cid', f.case_id, 'ts', f.ts);
  end loop;
  return jsonb_build_object('on', switch_on('auto_svar'), 'dry', coalesce(agent_auto_run.dry, false), 'n', n, 'sent', k, 'venter_sak', wait_case, 'rows', rows);
end $$;

create or replace function public.agent_auto_reply(fid bigint, reply text, faq text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f feedback; why text; typ text; no_ constant jsonb := '{"ok":false}'::jsonb;
begin
  if not switch_on('auto_svar') then return no_ || jsonb_build_object('why', 'the answers are switched off in admin (auto_svar)'); end if;
  select * into f from feedback where id = agent_auto_reply.fid for update;
  if not found then raise exception 'no feedback %', fid; end if;
  if char_length(btrim(coalesce(agent_auto_reply.faq, ''))) not between 3 and 200 then return no_ || jsonb_build_object('why', 'name the FAQ paragraph the answer is from'); end if;
  typ := fb_note_kind(f.ai_note);
  why := case
    when f.status <> 'new' or f.reply is not null or f.auto_at is not null then 'answered or handled already'
    when f.ai_at is null or f.ai_note is null then 'not noted by the model'
    when coalesce(f.ai_status, 'seen') <> 'seen' or f.ai_note ~* '/pull/\d|^\s*rettet' then 'a fix or another status is on its way for it'
    when typ is null or typ not in ('uklar', 'ønske', 'balanse', 'teknisk') or coalesce((f.ai_meta->>'alvor')::int, case when typ = 'teknisk' then 3 else 1 end) > 2
      then 'only a question (uklar, ønske, balanse or teknisk with severity 1-2) is answered from the FAQ'
    when typ = 'teknisk' and coalesce(f.ai_score, 0) >= 3 then 'it waits in the queue of faults: a fix answers it'
    when coalesce((f.ai_meta->>'penger')::boolean, false) or coalesce(f.ai_meta->>'omraade', '') in ('kjøp', 'lagring og konto') or fb_money(f.body) then 'the report is about money, a purchase or the account: Jonas answers it'
    when f.ts < now() - interval '30 days' then 'older than 30 days: no answer'
    else fb_reply_why(agent_auto_reply.reply) end;
  if why is not null then return no_ || jsonb_build_object('why', why); end if;
  update feedback set status = 'seen', reply = btrim(agent_auto_reply.reply), handled_at = now(), auto_at = now(), auto_kind = 'faq',
         ai_note = left(coalesce(ai_note, '') || ' · besvart av seg selv fra FAQ-en: ' || btrim(agent_auto_reply.faq), 4000)
   where id = f.id;
  return jsonb_build_object('ok', true, 'lang', fb_lang(f));
end $$;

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
               'meta', (select coalesce(jsonb_object_agg(k, v), '{}'::jsonb) from jsonb_each(f.meta) e(k, v)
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

revoke all on function public.fb_money(text), public.fb_reply_why(text), public.fb_note_kind(text), public.fb_lang(public.feedback), public.fb_auto_text(text, text),
  public.agent_auto_run(int, boolean), public.agent_auto_reply(bigint, text, text), public.agent_feedback2(int) from public, anon, authenticated;
grant execute on function public.agent_auto_run(int, boolean), public.agent_auto_reply(bigint, text, text), public.agent_feedback2(int) to service_role;
