-- The findings from Discord in the cases and in the fix queue (23.12.2026; docs/planer/discord-lytting.md, fase 2b).
--
-- Jonas 22.12.2026: «Det skal fanges opp og sorteres på lik linje som tilbakemeldingssystemet i spillet, der skal det også settes en
-- alvorlighetsgrad og så skal claude kunne sette i gang autofix om det er aktuelt», and 23.12.2026, V4: «B: Helt likt spillet» (one
-- message is enough), and the same day: «Jeg stoler litt mer på tilbakemeldingene jeg får via discord fordi spillerne som er der virker
-- å være kjernespillerne som spiller mye, og de diskuterer ofte seg i mellom».
--
-- 1. A wish or balance finding goes into the same cases (fb_case) as the feedback from the game. The case shows each source by itself:
--    the players of the game and the writers on Discord are never added together, since nobody knows who is both.
-- 2. A technical finding stands in the fix queue (tools/triage/klynge.py), and what became of it is written on the finding: fixed in a
--    PR, given up, not a fault. klynge.py reads the PRs and the issues; no model writes an outcome except through its two commands.
-- 3. A finding has no player: nothing here writes a message, a grant or a push.
--
-- Only additions, safe to run twice (tools/ci/migsjekk.py: ok). Replaced with the same arguments, each as it was plus the findings:
-- admin_cases, admin_case_set, admin_case_merge, admin_case_drop, admin_case_reply, admin_inbox, agent_case_gh_set, agent_case_drafts,
-- admin_discord, admin_discord_set, agent_discord_rapport.

alter table public.discord_funn add column if not exists case_id bigint references public.fb_case(id) on delete set null;
alter table public.discord_funn add column if not exists case_skip boolean not null default false;   -- the admin took it out of a case: the agent does not put it in one again
alter table public.discord_funn add column if not exists case_seen_at timestamptz;                   -- when agent_discord_saker last showed it (as feedback.case_seen_at)
-- what became of it: pr (a PR for it is open, or merged and not out yet), rettet (that PR is with the players; without a number: a commit
-- had fixed it already), gitt_opp (an open issue trenger-jonas), ikke_feil (a wish or a design choice)
alter table public.discord_funn add column if not exists utfall text check (utfall is null or utfall in ('pr', 'rettet', 'gitt_opp', 'ikke_feil'));
alter table public.discord_funn add column if not exists utfall_nr int check (utfall_nr is null or utfall_nr >= 1);   -- the PR's number, or the issue's
alter table public.discord_funn add column if not exists utfall_notat text check (utfall_notat is null or char_length(utfall_notat) <= 200);
alter table public.discord_funn add column if not exists utfall_at timestamptz;
alter table public.discord_funn add column if not exists klynge text check (klynge is null or klynge ~ '^[0-9a-f]{8}$');   -- the error list shows the same (klynge.py)
create index if not exists discord_funn_case on public.discord_funn (case_id) where case_id is not null;

-- How much a finding weighs: as a report from a player with more than 20 hours (x 1.5, tools/triage/viktighet.py of_funn; the two must be
-- the same). The writers are the ones who took part in the talk about it, so a talk between several weighs more than one message.
create or replace function public.discord_vekt(alvor int, skrivere int) returns numeric language sql immutable set search_path = public as $$
  select round(discord_vekt.alvor * (1 + log(2, greatest(1, coalesce(discord_vekt.skrivere, 1))::numeric)) * 1.5, 1);
$$;

-- a finding the grouping step may put into a case: new, a wish or balance, not taken out by the admin, and in no case that is open (one
-- whose case is closed and that has got new messages since, is loose again)
create or replace function public.discord_loes(d public.discord_funn) returns boolean language sql stable security definer set search_path = public as $$
  select d.status = 'new' and d.type in ('ønske', 'balanse') and not d.case_skip
     and (d.case_id is null or exists (select 1 from fb_case c where c.id = d.case_id and c.status = 'closed'));
$$;

-- a finding the fix agent said is no fault stays a wish when more is written about it, whatever the reader calls it then
-- (agent_discord_put sets the type anew): a technical one with that outcome would be in no queue and in no case. The admin's «Ny» takes
-- the outcome away, and it is a fault again (admin_discord_set).
create or replace function public.discord_ikke_feil() returns trigger language plpgsql set search_path = public as $$
begin
  new.type := old.type;
  return new;
end $$;
drop trigger if exists discord_ikke_feil on public.discord_funn;
create trigger discord_ikke_feil before update on public.discord_funn for each row
  when (old.utfall = 'ikke_feil' and new.utfall = 'ikke_feil' and new.type = 'teknisk' and old.type <> 'teknisk') execute function public.discord_ikke_feil();

-- What the proposed issue text of a case was written from: its reports, and its findings with how many messages each has (more messages
-- on a finding are the same id with a new text and new counts). A case without a finding has the fingerprint it had before this file.
create or replace function public.fb_case_avtrykk(cid bigint) returns text language sql stable security definer set search_path = public as $$
  select md5(coalesce((select string_agg(f.id::text, ',' order by f.id) from feedback f where f.case_id = fb_case_avtrykk.cid), '')
          || coalesce((select ';d' || string_agg(d.id || ':' || d.meldinger, ',' order by d.id) from discord_funn d where d.case_id = fb_case_avtrykk.cid), ''));
$$;

-- ---------- the agent (service_role, through the Edge Function discord-agent) ----------

-- What klynge.py needs: every technical finding that waits for a fix (new, and not said to be no fault), the ones with an outcome that
-- may change (a PR, an issue), the ones that follow a cluster, and the ones named in a PR or an issue (ogsaa). Never cut by the wishes.
-- And what waits for the cases, so the hour has something to do while there is any: how many wishes and balance findings are loose (one
-- becomes a wish after the grouping step has run, when the fix agent says it is no fault), and how many open cases with a finding need a
-- new issue text (one that grew).
create or replace function public.agent_discord_koe(ogsaa bigint[] default '{}') returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('loese', (select count(*) from discord_funn l where discord_loes(l)),
    'utkast', (select count(*) from fb_case c where c.status = 'open' and c.gh_num is null and c.issue_draft_of is distinct from fb_case_avtrykk(c.id)
                 and exists (select 1 from discord_funn l where l.case_id = c.id)),
    'funn', (select coalesce(jsonb_agg(jsonb_build_object('id', r.id, 'ts', r.ts, 'siste', r.siste, 'type', r.type, 'omraade', r.omraade, 'alvor', r.alvor, 'kort', r.kort, 'dok', r.dok,
           'meldinger', r.meldinger, 'skrivere', r.skrivere, 'enige', r.enige, 'status', r.status, 'utfall', r.utfall, 'utfall_nr', r.utfall_nr, 'utfall_at', r.utfall_at,
           'klynge', r.klynge) order by r.alvor desc, r.siste desc), '[]'::jsonb)
    from (select * from discord_funn d
           where (d.type = 'teknisk' and d.status = 'new' and d.utfall is distinct from 'ikke_feil')
              or d.utfall in ('pr', 'gitt_opp') or (d.klynge is not null and d.status in ('new', 'seen', 'planned'))
              or d.id = any(coalesce(agent_discord_koe.ogsaa, '{}'))
           order by d.alvor desc, d.siste desc limit 1000) r));
$$;

-- What became of a finding. True when this call changed it; asked again with the same, nothing changes, so klynge.py may say it every hour.
--   klynge     kl: the error list shows the same. The documentation is then «sterk».
--   pr         nr: the PR for it. An open finding is «Kommer».
--   rettet     nr, ute: that PR's change is with the players, and since when. «Fikset», unless somebody wrote about it after that
--              (or after the PR was said to have fixed it): then it is open again. The same PR closes a finding once: one that is opened
--              again by new messages is not closed by it again. Without nr (notat: the commit and what it did): it was fixed already.
--   gitt_opp   nr: the open issue. The finding stays open, and out of the queue while the issue is.
--   ikke_feil  notat: what the player wants. It is a wish from now on: the grouping step takes it, the queue does not.
--   ingen      the PR was closed without being merged, or the issue is closed: as if nothing had been tried.
-- One the admin has set to «Ikke nå» is never touched.
create or replace function public.agent_discord_utfall(fid bigint, hva text, nr int default null, notat text default null, ute timestamptz default null, kl text default null) returns boolean
language plpgsql security definer set search_path = public as $$
declare nt text := left(nullif(btrim(coalesce(agent_discord_utfall.notat, '')), ''), 200); n int := agent_discord_utfall.nr; f bigint := agent_discord_utfall.fid; u timestamptz := agent_discord_utfall.ute;
begin
  if not exists (select 1 from discord_funn where id = f) then raise exception 'no finding %', f; end if;
  if agent_discord_utfall.hva in ('pr', 'gitt_opp') and n is null then raise exception '% needs the number', agent_discord_utfall.hva; end if;
  if agent_discord_utfall.hva = 'klynge' then
    if agent_discord_utfall.kl is null then raise exception 'klynge needs the cluster'; end if;
    update discord_funn d set klynge = agent_discord_utfall.kl, dok = 'sterk'
     where d.id = f and d.status <> 'no' and (d.klynge is distinct from agent_discord_utfall.kl or d.dok <> 'sterk');
  elsif agent_discord_utfall.hva = 'pr' then
    update discord_funn d set utfall = 'pr', utfall_nr = n, utfall_notat = nt, utfall_at = now(), handled_at = now(), status = 'planned'
     where d.id = f and d.status in ('new', 'seen', 'planned') and (d.utfall_nr is distinct from n or d.utfall not in ('pr', 'rettet'));
  elsif agent_discord_utfall.hva = 'rettet' and n is not null then
    if u is null then raise exception 'rettet by a PR needs since when it is with the players'; end if;
    update discord_funn d set utfall = 'rettet', utfall_nr = n, utfall_at = now(), handled_at = case when d.status = 'fixed' then d.handled_at else now() end,
           status = case when d.status <> 'fixed' and d.siste > greatest(u, case when d.utfall = 'pr' and d.utfall_nr = n then d.utfall_at end) then 'new' else 'fixed' end
     where d.id = f and d.status <> 'no' and not (d.utfall is not distinct from 'rettet' and d.utfall_nr is not distinct from n);
  elsif agent_discord_utfall.hva = 'rettet' then
    if nt is null then raise exception 'rettet without a PR needs the note: the commit and what it did'; end if;
    update discord_funn d set utfall = 'rettet', utfall_nr = null, utfall_notat = nt, utfall_at = now(), handled_at = now(), status = 'fixed'
     where d.id = f and d.status in ('new', 'seen', 'planned');
  elsif agent_discord_utfall.hva = 'gitt_opp' then
    update discord_funn d set utfall = 'gitt_opp', utfall_nr = n, utfall_notat = nt, utfall_at = now(), status = case when d.utfall = 'pr' and d.status = 'planned' then 'new' else d.status end
     where d.id = f and d.status in ('new', 'seen', 'planned') and (d.utfall is distinct from 'gitt_opp' or d.utfall_nr is distinct from n);
  elsif agent_discord_utfall.hva = 'ikke_feil' then
    if nt is null then raise exception 'ikke_feil needs the note: what the player wants'; end if;
    update discord_funn d set utfall = 'ikke_feil', utfall_nr = null, utfall_notat = nt, utfall_at = now(), type = 'ønske', status = case when d.utfall = 'pr' and d.status = 'planned' then 'new' else d.status end
     where d.id = f and d.status in ('new', 'seen', 'planned');
  elsif agent_discord_utfall.hva = 'ingen' then
    update discord_funn d set utfall = null, utfall_nr = null, utfall_notat = null, utfall_at = null, status = case when d.utfall = 'pr' and d.status = 'planned' then 'new' else d.status end
     where d.id = f and d.utfall in ('pr', 'gitt_opp') and (n is null or d.utfall_nr = n);
  else raise exception 'bad outcome %', coalesce(agent_discord_utfall.hva, '(null)');
  end if;
  return found;
end $$;

-- the loose wishes and balance findings for the grouping step, the least recently shown first (as agent_cases), and how much of each open
-- case comes from Discord
create or replace function public.agent_discord_saker(lim int default 60) returns jsonb
language plpgsql security definer set search_path = public as $$
declare ids bigint[];
begin
  select coalesce(array_agg(s.id), '{}') into ids from (select d.id from discord_funn d where discord_loes(d)
    order by d.case_seen_at nulls first, d.siste desc limit greatest(1, least(coalesce(agent_discord_saker.lim, 60), 200))) s;
  update discord_funn set case_seen_at = now() where id = any(ids);
  return jsonb_build_object(
    'loose', (select coalesce(jsonb_agg(jsonb_build_object('id', d.id, 'siste', d.siste, 'type', d.type, 'omraade', d.omraade, 'alvor', d.alvor, 'kort', d.kort, 'notat', d.utfall_notat,
                'meldinger', d.meldinger, 'skrivere', d.skrivere) order by d.siste desc), '[]'::jsonb) from discord_funn d where d.id = any(ids)),
    'left', (select count(*) from discord_funn d where discord_loes(d)),
    'cases', (select coalesce(jsonb_object_agg(x.case_id::text, x.o), '{}'::jsonb) from (
                select d.case_id, jsonb_build_object('funn', count(*), 'meldinger', sum(d.meldinger), 'skrivere', sum(d.skrivere)) o
                  from discord_funn d join fb_case c on c.id = d.case_id and c.status = 'open' group by d.case_id) x));
end $$;

-- those of the findings that are loose into the open wish or balance case cid, or into a new one (as agent_case_put; the case is the
-- agent's proposal until the admin accepts it)
create or replace function public.agent_discord_sak(fids bigint[], cid bigint default null, title text default null, kind text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c bigint := agent_discord_sak.cid; n int;
begin
  if coalesce(array_length(agent_discord_sak.fids, 1), 0) > 200 then raise exception 'at most 200 at a time'; end if;
  if c is not null then
    perform 1 from fb_case where id = c and status = 'open' and fb_case.kind in ('ønske', 'balanse') for update;
    if not found then raise exception 'no open wish or balance case %', c; end if;
  elsif not exists (select 1 from discord_funn d where d.id = any(coalesce(agent_discord_sak.fids, '{}')) and discord_loes(d)) then
    return jsonb_build_object('cid', null, 'n', 0);
  else
    if coalesce(agent_discord_sak.kind, '') not in ('ønske', 'balanse') then raise exception 'kind must be ønske or balanse'; end if;
    if char_length(btrim(coalesce(agent_discord_sak.title, ''))) not between 1 and 120 then raise exception 'title of 1 to 120 characters'; end if;
    insert into fb_case (title, kind, created_by) values (btrim(agent_discord_sak.title), agent_discord_sak.kind, 'agent') returning id into c;
  end if;
  update discord_funn d set case_id = c where d.id = any(coalesce(agent_discord_sak.fids, '{}')) and discord_loes(d);
  get diagnostics n = row_count;
  if n = 0 and agent_discord_sak.cid is null then delete from fb_case where id = c; return jsonb_build_object('cid', null, 'n', 0); end if;
  update fb_case set updated_at = now() where id = c;
  return jsonb_build_object('cid', c, 'n', n);
end $$;

-- the report that waits (20261222140000_discord_funn.sql), now also with the findings that were set to «Fikset» in its time («rettet»):
-- the ones whose fix is with the players, and the ones the admin closed by hand. Not one a commit had fixed already, which may not be out.
create or replace function public.agent_discord_rapport(slutt timestamptz) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare forrige timestamptz; fra timestamptz; t timestamptz := date_trunc('milliseconds', slutt);
begin
  if t is null or slutt > now() then raise exception 'the day to report must be over'; end if;
  select r.til into forrige from discord_rapport r where r.en;
  if forrige >= t then return null; end if;
  -- (the first report ever: one day. greatest() skips a null, so the two cases are told apart here)
  fra := case when forrige is null then t - interval '1 day' else greatest(forrige, t - interval '8 days') end;
  return jsonb_build_object('fra', fra, 'til', t, 'funn', agent_discord_dag(fra, t),
    'rettet', (select coalesce(jsonb_agg(jsonb_build_object('id', d.id, 'ts', d.ts, 'server', d.server, 'kanal_id', d.kanal_id, 'kanal', d.kanal, 'msg_id', d.msg_id,
                 'type', d.type, 'omraade', d.omraade, 'alvor', d.alvor, 'kort', d.kort, 'pr', case when d.utfall = 'rettet' then d.utfall_nr end) order by d.alvor desc, d.id), '[]'::jsonb)
               from discord_funn d where d.status = 'fixed' and d.handled_at >= fra and d.handled_at < t and (d.utfall is distinct from 'rettet' or d.utfall_nr is not null)));
end $$;

-- the cases the proposed issue text is missing for (20261209240000_fb_case_texts.sql): also a case with findings only, each case with its
-- findings (the assistant's own words), and one whose findings have grown since the text was written (fb_case_avtrykk).
create or replace function public.agent_case_drafts(lim int default 10) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(x.o order by x.last desc), '[]'::jsonb) from (
    select k.last, jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'players', g.players, 'n', g.n, 'last', k.last, 'had', c.issue_draft is not null, 'of', k.of_,
             'rows', coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'topic', r.topic, 'rating', r.rating, 'body', agent_scrub(left(r.body, 1500))) order by r.ts desc)
                        from (select * from feedback f2 where f2.case_id = c.id order by f2.ts desc limit 40) r), '[]'::jsonb),
             'discord', coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'omraade', r.omraade, 'kort', r.kort, 'meldinger', r.meldinger, 'skrivere', r.skrivere) order by r.siste desc)
                        from (select * from discord_funn d2 where d2.case_id = c.id order by d2.siste desc limit 40) r), '[]'::jsonb)) o
      from fb_case c
      cross join lateral (select count(*) n, count(distinct f.player_id) players, max(f.ts) last from feedback f where f.case_id = c.id) g
      cross join lateral (select count(*) n, max(d.siste) last from discord_funn d where d.case_id = c.id) dc
      cross join lateral (select fb_case_avtrykk(c.id) of_, greatest(g.last, dc.last) last) k
     where c.status = 'open' and c.gh_num is null and g.n + dc.n > 0 and c.issue_draft_of is distinct from k.of_
     order by k.last desc
     limit greatest(1, least(coalesce(agent_case_drafts.lim, 10), 20))) x;
$$;

-- ---------- a case that is closed takes its findings with it ----------
-- As the feedback in it, in the two functions that close a case, but with no message and no grant: a finding has no player.
-- From GitHub (20261209220000_fb_case_gh.sql): fixed when the PR is with the players, «Ikke nå» when the issue is not planned. since: when
-- the players got it; what was written after that is not answered by it (Codex on PR 974).
create or replace function public.agent_case_gh_set(cid bigint, state text, pr int default null, out_ boolean default false, since timestamptz default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare c fb_case; r record; lg text; n int := 0; players int := 0; given int := 0; m int;
begin
  if agent_case_gh_set.state not in ('open', 'completed', 'not_planned') then raise exception 'bad state %', agent_case_gh_set.state; end if;
  if not switch_on('gh_sync') then raise exception 'the GitHub sync is off (admin_switches)'; end if;
  select * into c from fb_case where id = agent_case_gh_set.cid for update;
  if not found or c.gh_num is null then raise exception 'no case % with an issue', agent_case_gh_set.cid; end if;
  if c.fixed_at is not null or c.status <> 'open' then return jsonb_build_object('done', false, 'why', 'answered or closed'); end if;
  update fb_case set gh_state = agent_case_gh_set.state, gh_pr = agent_case_gh_set.pr, gh_at = now(), updated_at = now() where id = c.id;
  if agent_case_gh_set.state = 'not_planned' then
    update feedback set status = 'no', handled_at = now() where case_id = c.id and status in ('new', 'seen');
    get diagnostics n = row_count;
    update discord_funn set status = 'no', handled_at = now() where case_id = c.id and status in ('new', 'seen');
    get diagnostics m = row_count;
    update fb_case set status = 'closed' where id = c.id;
    return jsonb_build_object('done', true, 'n', n, 'players', 0, 'rewarded', 0) || case when m > 0 then jsonb_build_object('discord', m) else '{}' end;
  end if;
  if agent_case_gh_set.state <> 'completed' or not coalesce(agent_case_gh_set.out_, false) then return jsonb_build_object('done', false, 'why', 'not out yet'); end if;
  -- out with the players: everyone in the case answered in their language (as agent_fixed, 20261118200000_agent_fixed.sql), the
  -- takk-haill on each player's newest report when none of theirs in the case has had it
  for r in select y.* from (select x.id, x.player_id, x.status, x.ts, x.meta->>'lang' mlang,
                  row_number() over (partition by x.player_id order by (x.status not in ('no', 'fixed') and (agent_case_gh_set.since is null or x.ts <= agent_case_gh_set.since)) desc, x.ts desc) k,
                  bool_or(x.rewarded_at is not null) over (partition by x.player_id) had
             from feedback x where x.case_id = c.id) y
            where y.status not in ('no', 'fixed') and (agent_case_gh_set.since is null or y.ts <= agent_case_gh_set.since) order by y.ts desc loop
    lg := coalesce(r.mlang, (select p.lang from players p where p.id = r.player_id), (select max(s.lang) from push_subs s where s.player_id = r.player_id), 'no');
    update feedback set status = 'fixed', handled_at = now(), ai_status = 'fixed',
           reply = case when lg like 'en%'
             then case c.kind when 'ønske' then 'Thank you! What you asked for is in the game now.' when 'balanse' then 'Thank you! We have adjusted what you told us about.' else 'Thank you! The fault you reported is fixed in the game now.' end
                  || case when r.k = 1 and not r.had then ' 12 hours of full luck are waiting for you in the Luck app.' else '' end
             else case c.kind when 'ønske' then 'Takk! Det du ønsket deg, er i spillet nå.' when 'balanse' then 'Takk! Vi har justert det du meldte om.' else 'Takk! Feilen du meldte, er rettet i spillet nå.' end
                  || case when r.k = 1 and not r.had then ' 12 timer med fullt haill venter på deg i Haill-appen.' else '' end end,
           ai_note = left(coalesce(ai_note || ' · ', '') || 'Sluppet med sak #' || c.id || ', issue #' || c.gh_num || coalesce(', PR #' || agent_case_gh_set.pr, ''), 4000)
     where id = r.id;
    n := n + 1;
    if r.k = 1 then
      players := players + 1;
      if not r.had then
        insert into grants (player_id, product_id, data) values (r.player_id, 'fb_haill', '{"give":"haill","type":"takk","reward":true}'::jsonb || jsonb_build_object('fid', r.id));
        update feedback set rewarded_at = now() where id = r.id;
        given := given + 1;
        if exists (select 1 from push_subs s where s.player_id = r.player_id) then
          insert into push_queue (player_id, send_at, tag, title, body, kind, expires_at) values (r.player_id, now(), 'dsb-takk-' || r.id,
            case when lg like 'en%' then 'Fixed in the game' else 'Rettet i spillet' end,
            case when lg like 'en%' then 'Thank you for telling us. 12 hours of full luck are waiting in the Luck app.'
                 else 'Takk for at du sa fra. 12 timer med fullt haill venter i Haill-appen.' end, 'srv', now() + interval '24 hours');
        end if;
      end if;
    end if;
  end loop;
  -- its findings from Discord: fixed, unless somebody wrote about it after that was out: then it is open again, and loose for a new case
  update discord_funn d set utfall = 'rettet', utfall_nr = agent_case_gh_set.pr, utfall_at = now(), utfall_notat = 'sak #' || c.id, handled_at = now(),
         status = case when d.siste > agent_case_gh_set.since then 'new' else 'fixed' end
   where d.case_id = c.id and d.status in ('new', 'seen', 'planned');
  get diagnostics m = row_count;
  update fb_case set fixed_at = now(), status = 'closed' where id = c.id;
  return jsonb_build_object('done', true, 'n', n, 'players', players, 'rewarded', given) || case when m > 0 then jsonb_build_object('discord', m) else '{}' end;
end $$;

-- by hand (20261209120000_fb_case.sql): the new ones are read
create or replace function public.admin_case_set(cid bigint, title text default null, kind text default null, note text default null, status text default null) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update fb_case set title = coalesce(btrim(admin_case_set.title), fb_case.title), kind = coalesce(admin_case_set.kind, fb_case.kind),
         note = coalesce(admin_case_set.note, fb_case.note), status = coalesce(admin_case_set.status, fb_case.status), updated_at = now()
   where id = admin_case_set.cid;
  if not found then raise exception 'no case %', admin_case_set.cid; end if;
  if admin_case_set.status = 'closed' then
    update feedback set status = 'seen', handled_at = now() where case_id = admin_case_set.cid and feedback.status = 'new';
    update discord_funn set status = 'seen', handled_at = now() where case_id = admin_case_set.cid and discord_funn.status = 'new';
  end if;
end $$;

-- ---------- the admin ----------
create or replace function public.admin_cases(closed boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'note', c.note, 'status', c.status,
            'gh_num', c.gh_num, 'gh_state', c.gh_state, 'gh_at', c.gh_at, 'gh_pr', c.gh_pr, 'fixed_at', c.fixed_at, 'by', c.created_by, 'at', c.created_at, 'ok_at', c.ok_at,
            'fids', coalesce(f.fids, '[]'::jsonb), 'players', coalesce(f.players, 0), 'last', f.last, 'rows', coalesce(f.rows, '[]'::jsonb),
            -- (Discord by itself: its counts are messages and writers per reading, never added to the players)
            'discord', jsonb_build_object('n', coalesce(d.n, 0), 'meldinger', coalesce(d.meldinger, 0), 'skrivere', coalesce(d.skrivere, 0), 'last', d.last, 'rows', coalesce(d.rows, '[]'::jsonb)))
            order by coalesce(greatest(f.last, d.last), c.created_at) desc), '[]'::jsonb)
          from fb_case c
          left join lateral (select jsonb_agg(x.id order by x.ts desc) fids, count(distinct x.player_id) players, max(x.ts) last,
                                    jsonb_agg(jsonb_build_object('id', x.id, 'ts', x.ts, 'status', x.status, 'topic', x.topic, 'rating', x.rating, 'body', left(x.body, 600), 'reply', x.reply,
                                      'lang', x.meta->>'lang', 'nk', substring(lower(x.ai_note) from '^\s*([a-zæøå]+)')) order by x.ts desc) rows
                             from feedback x where x.case_id = c.id) f on true
          left join lateral (select count(*) n, sum(y.meldinger) meldinger, sum(y.skrivere) skrivere, max(y.siste) last,
                                    jsonb_agg(jsonb_build_object('id', y.id, 'siste', y.siste, 'kanal', y.kanal, 'server', y.server, 'kanal_id', y.kanal_id, 'msg_id', y.msg_id, 'omraade', y.omraade,
                                      'alvor', y.alvor, 'kort', y.kort, 'meldinger', y.meldinger, 'skrivere', y.skrivere, 'enige', y.enige, 'status', y.status) order by y.siste desc) rows
                             from discord_funn y where y.case_id = c.id) d on true
          where c.status = 'open' or coalesce(admin_cases.closed, false));
end $$;

-- a finding out of the case it is in; the agent does not put it into one again (as admin_case_take for a feedback)
create or replace function public.admin_discord_ut(fid bigint) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update discord_funn set case_id = null, case_skip = true where id = admin_discord_ut.fid and case_id is not null;
  return found;
end $$;

-- and into an open one by hand (the way back from «Ta ut»; as admin_case_add for a feedback)
create or replace function public.admin_discord_inn(fid bigint, cid bigint) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  perform 1 from fb_case where id = admin_discord_inn.cid and status = 'open' for update;
  if not found then raise exception 'no open case %', admin_discord_inn.cid; end if;
  update discord_funn set case_id = admin_discord_inn.cid, case_skip = false where id = admin_discord_inn.fid;
  if not found then raise exception 'no finding %', admin_discord_inn.fid; end if;
  update fb_case set updated_at = now() where id = admin_discord_inn.cid;
  return true;
end $$;

create or replace function public.admin_case_drop(cid bigint) returns int
language plpgsql security definer set search_path = public as $$
declare n int; m int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  perform 1 from fb_case where id = admin_case_drop.cid for update;
  if not found then raise exception 'no case %', admin_case_drop.cid; end if;
  update feedback set case_id = null, case_skip = true where case_id = admin_case_drop.cid;
  get diagnostics n = row_count;
  update discord_funn set case_id = null, case_skip = true where case_id = admin_case_drop.cid;
  get diagnostics m = row_count;
  delete from fb_case where id = admin_case_drop.cid;
  return n + m;
end $$;

create or replace function public.admin_case_merge(into_id bigint, from_id bigint) returns int
language plpgsql security definer set search_path = public as $$
declare n int; m int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_case_merge.into_id = admin_case_merge.from_id then raise exception 'same case'; end if;
  perform 1 from fb_case where id in (admin_case_merge.into_id, admin_case_merge.from_id) order by id for update;
  if not exists (select 1 from fb_case where id = admin_case_merge.into_id and status = 'open') then raise exception 'no open case %', admin_case_merge.into_id; end if;
  if not exists (select 1 from fb_case where id = admin_case_merge.from_id) then raise exception 'no case %', admin_case_merge.from_id; end if;
  if exists (select 1 from fb_case where id = admin_case_merge.from_id and gh_num is not null) then raise exception 'case % has a GitHub issue: merge into it instead', admin_case_merge.from_id; end if;
  update fb_case t set note = left(concat_ws(E'\n', nullif(t.note, ''), nullif(f.note, '')), 4000) from fb_case f where t.id = admin_case_merge.into_id and f.id = admin_case_merge.from_id;
  update feedback set case_id = admin_case_merge.into_id where case_id = admin_case_merge.from_id;
  get diagnostics n = row_count;
  update discord_funn set case_id = admin_case_merge.into_id where case_id = admin_case_merge.from_id;
  get diagnostics m = row_count;
  -- (the admin merged into it: the case is the admin's from now on, not a proposal)
  update fb_case set ok_at = coalesce(ok_at, now()), updated_at = now() where id = admin_case_merge.into_id;
  delete from fb_case where id = admin_case_merge.from_id;
  return n + m;
end $$;

-- the answer to every report in the case (20261209180000_fb_case_agent.sql). The case's findings get the same status, and nobody a message
-- for them: whoever wrote on Discord is answered there, by hand.
create or replace function public.admin_case_reply(cid bigint, st text, nb text, en text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r record; n int := 0; players int := 0; ans text; m int;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if admin_case_reply.st not in ('seen', 'planned', 'fixed', 'no') then raise exception 'bad status %', admin_case_reply.st; end if;
  if char_length(btrim(coalesce(admin_case_reply.nb, ''))) not between 1 and 2000 or char_length(coalesce(admin_case_reply.en, '')) > 2000 then raise exception 'the answer is 1 to 2000 characters'; end if;
  if not exists (select 1 from fb_case where id = admin_case_reply.cid) then raise exception 'no case %', admin_case_reply.cid; end if;
  for r in select x.id, x.player_id, x.meta->>'lang' lang, row_number() over (partition by x.player_id order by x.ts desc) k
             from feedback x where x.case_id = admin_case_reply.cid and x.status <> 'no' order by x.ts desc loop
    ans := case when r.lang like 'en%' and nullif(btrim(admin_case_reply.en), '') is not null then admin_case_reply.en else admin_case_reply.nb end;
    if r.k = 1 then perform admin_feedback_set(r.id, admin_case_reply.st, ans); players := players + 1;
    else update feedback set status = admin_case_reply.st, reply = nullif(btrim(ans), ''), handled_at = now() where id = r.id; end if;
    n := n + 1;
  end loop;
  update discord_funn set status = admin_case_reply.st, handled_at = now() where case_id = admin_case_reply.cid and status <> 'no' and status <> admin_case_reply.st;
  get diagnostics m = row_count;
  update fb_case set updated_at = now() where id = admin_case_reply.cid;
  return jsonb_build_object('n', n, 'players', players, 'discord', m);
end $$;

create or replace function public.admin_discord(lim int default 300) returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'ts', ts, 'siste', siste, 'server', server, 'kanal_id', kanal_id, 'kanal', kanal,
               'msg_id', msg_id, 'type', type, 'omraade', omraade, 'alvor', alvor, 'kort', kort, 'dok', dok, 'meldinger', meldinger, 'skrivere', skrivere,
               'enige', enige, 'status', status, 'handled_at', handled_at,
               'case', case_id, 'utfall', utfall, 'utfall_nr', utfall_nr, 'utfall_notat', utfall_notat, 'utfall_at', utfall_at, 'klynge', klynge) order by siste desc), '[]'::jsonb)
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

-- «Ny» on a finding the fix agent said was no fault: the admin says it is one, and it is a technical finding in the queue again
create or replace function public.admin_discord_set(fid bigint, st text) returns void language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update discord_funn d set status = admin_discord_set.st, handled_at = now(),
         type = case when admin_discord_set.st = 'new' and d.utfall = 'ikke_feil' then 'teknisk' else d.type end,
         case_id = case when admin_discord_set.st = 'new' and d.utfall = 'ikke_feil' then null else d.case_id end,
         utfall_notat = case when admin_discord_set.st = 'new' and d.utfall = 'ikke_feil' then null else d.utfall_notat end,
         utfall = case when admin_discord_set.st = 'new' and d.utfall = 'ikke_feil' then null else d.utfall end
   where d.id = admin_discord_set.fid;
end $$;

-- the inbox (20261209250000_fb_inbox.sql): a case weighs as its heaviest report or finding, and its time is the newest of both; the area,
-- the status and the search find a case by its findings too. A loose finding is not in it: it has its own tab.
create or replace function public.admin_inbox(q text default null, topic_f text default null, kind_f text default null, area_f text default null,
  status_f text default null, gh_f text default null, jonas boolean default false, skip bigint[] default null, pg int default 0, per int default 50) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare n int; lim int := greatest(1, least(coalesce(admin_inbox.per, 50), 200)); off int := least(greatest(0, coalesce(admin_inbox.pg, 0)), 10000) * greatest(1, least(coalesce(admin_inbox.per, 50), 200));
  qq text := nullif(btrim(coalesce(admin_inbox.q, '')), ''); qid bigint; res jsonb; pat text;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if qq ~ '^#[0-9]{1,18}$' then
    -- («#123» asks for one thing by its number: the filters do not hide it)
    qid := substr(qq, 2)::bigint; qq := null;
    topic_f := null; kind_f := null; area_f := null; status_f := null; gh_f := null; jonas := false; skip := null;
  end if;
  -- (the search is text: % and _ are themselves, not wildcards)
  pat := '%' || replace(replace(replace(qq, '\', '\\'), '%', '\%'), '_', '\_') || '%';
  with fb as (
    select f.*, coalesce(f.ai_score, 2)::float8 w,
           coalesce(f.ai_meta->>'type', case lower(substring(coalesce(f.ai_note, '') from '^\s*([[:alpha:]æøåÆØÅ]+)')) when 'onske' then 'ønske' when 'grunnstoting' then 'grunnstøting'
             else lower(substring(coalesce(f.ai_note, '') from '^\s*([[:alpha:]æøåÆØÅ]+)')) end) kind, f.ai_meta->>'omraade' area,
           (c.id is not null) incase
      from feedback f left join fb_case c on c.id = f.case_id and c.status = 'open'),
  ok as (   -- the loose reports the filters let through
    select * from fb x
     where (admin_inbox.topic_f is null or x.topic = admin_inbox.topic_f) and (admin_inbox.area_f is null or x.area = admin_inbox.area_f)
       and (admin_inbox.status_f is null or x.status = admin_inbox.status_f)),
  items as (
    select 'case' t, c.id, coalesce(greatest(max(o.w), max(dc.w)), 2) w, coalesce(greatest(max(o.ts), max(dc.last)), c.created_at) last, (c.created_by = 'agent' and c.ok_at is null) prop
      from fb_case c left join fb o on o.case_id = c.id
      left join lateral (select max(discord_vekt(d.alvor, d.skrivere))::float8 w, max(d.siste) last from discord_funn d where d.case_id = c.id and d.status <> 'no') dc on true
     where c.status = 'open'
       -- (an open case is work not done: «Ny» shows every one, an empty one too; another status, a topic or an area shows a case
       -- where one report has it)
       and (admin_inbox.topic_f is null or exists (select 1 from fb z where z.case_id = c.id and z.topic = admin_inbox.topic_f))
       and (admin_inbox.area_f is null or exists (select 1 from fb z where z.case_id = c.id and z.area = admin_inbox.area_f)
              or exists (select 1 from discord_funn d where d.case_id = c.id and d.omraade = admin_inbox.area_f))
       and (admin_inbox.status_f is null or admin_inbox.status_f = 'new' or exists (select 1 from fb z where z.case_id = c.id and z.status = admin_inbox.status_f)
              or exists (select 1 from discord_funn d where d.case_id = c.id and d.status = admin_inbox.status_f))
       and (admin_inbox.kind_f is null or c.kind = admin_inbox.kind_f) and (not coalesce(admin_inbox.jonas, false) or c.kind in ('ønske', 'balanse'))
       and (admin_inbox.gh_f is null or case admin_inbox.gh_f when 'none' then c.gh_num is null when 'open' then c.gh_num is not null and coalesce(c.gh_state, 'open') = 'open' and c.gh_pr is null and c.fixed_at is null
              when 'pr' then c.gh_pr is not null and c.fixed_at is null when 'fixed' then c.fixed_at is not null else false end)
       and (qid is null or c.id = qid or exists (select 1 from fb z where z.case_id = c.id and z.id = qid))
       and (qq is null or c.title ilike pat or coalesce(c.note, '') ilike pat
              or exists (select 1 from fb z where z.case_id = c.id and (z.body ilike pat or coalesce(z.ai_note, '') ilike pat))
              or exists (select 1 from discord_funn d where d.case_id = c.id and d.kort ilike pat))
     group by c.id, c.created_by, c.ok_at
    union all
    select 'fb', x.id, x.w, x.ts, false from ok x
     where not x.incase
       and (admin_inbox.kind_f is null or x.kind = admin_inbox.kind_f) and (not coalesce(admin_inbox.jonas, false) or x.kind in ('ønske', 'balanse'))
       and (admin_inbox.gh_f is null or admin_inbox.gh_f = 'none')
       and (admin_inbox.skip is null or x.id <> all(admin_inbox.skip))
       and (qid is null or x.id = qid)
       and (qq is null or x.body ilike pat or coalesce(x.ai_note, '') ilike pat)),
  ranked as (select i.*, i.w * power(0.5, extract(epoch from now() - i.last) / 86400.0 / 7) imp from items i)
  select count(*)::int, coalesce(jsonb_agg(p.o order by p.rn) filter (where p.rn > off and p.rn <= off + lim), '[]'::jsonb)
    into n, res
    from (select r.*, row_number() over (order by r.prop desc, r.imp desc, r.last desc, r.id desc) rn,
                 jsonb_build_object('t', r.t, 'id', r.id, 'w', round(r.w::numeric, 1), 'imp', round(r.imp::numeric, 2), 'last', r.last, 'prop', r.prop) o from ranked r) p;
  return jsonb_build_object('total', n, 'pg', off / lim, 'per', lim, 'items', res,
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('id', f.id, 'ts', f.ts, 'player', f.player_id, 'topic', f.topic, 'rating', f.rating, 'body', f.body,
               'img', f.img is not null, 'kb', coalesce(char_length(f.img), 0) / 1365,
               'nimg', (f.img is not null)::int + (select count(*) from feedback_img i where i.fid = f.id),
               'vids', (select coalesce(jsonb_agg(jsonb_build_object('path', m.path, 'mime', m.mime, 'mb', round(m.bytes / 1048576.0, 1), 'secs', round(m.secs::numeric), 'done', m.done) order by m.id), '[]'::jsonb)
                        from feedback_media m where m.fid = f.id),
               'meta', f.meta, 'status', f.status, 'reply', f.reply, 'rewarded', f.rewarded_at is not null, 'case', f.case_id, 'kind', f.ai_meta->>'type', 'area', f.ai_meta->>'omraade',
               'ai', case when f.ai_at is null then null else jsonb_build_object('note', f.ai_note, 'score', f.ai_score, 'status', f.ai_status, 'reply', f.ai_reply, 'at', f.ai_at) end)), '[]'::jsonb)
             from feedback f where f.id in (select (e->>'id')::bigint from jsonb_array_elements(res) e where e->>'t' = 'fb')));
end $$;

revoke all on function public.discord_vekt(int, int), public.discord_loes(public.discord_funn), public.discord_ikke_feil(), public.fb_case_avtrykk(bigint), public.agent_discord_koe(bigint[]),
  public.agent_discord_utfall(bigint, text, int, text, timestamptz, text), public.agent_discord_saker(int), public.agent_discord_sak(bigint[], bigint, text, text),
  public.admin_discord_ut(bigint), public.admin_discord_inn(bigint, bigint) from public, anon, authenticated;
grant execute on function public.agent_discord_koe(bigint[]), public.agent_discord_utfall(bigint, text, int, text, timestamptz, text),
  public.agent_discord_saker(int), public.agent_discord_sak(bigint[], bigint, text, text) to service_role;
grant execute on function public.admin_discord_ut(bigint), public.admin_discord_inn(bigint, bigint) to authenticated;
