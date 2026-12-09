-- AT6, the issue from a case (09.12.2026, docs/planer/admin-tilbakemeldinger.md; supabase/functions/admin-github): two additions.
--
-- admin_case_texts(cid): the players' whole texts in a case, for the admin. admin_cases cuts each at 600 characters, and the check that
--   a title or summary going to the public repo repeats none of the players' words must see all of them (the independent check of AT6).
--   «clean» is the text through agent_scrub (e-mail addresses and phone numbers hidden): what a model may read.
--
-- The proposed issue text (Magnus 09.12.2026: «have an LLM look through each feedback that the case will consist of, and autogenerate a
--   proposed issue text for me», both from the routine and on demand). fb_case.issue_draft: the routine's proposal, written in the
--   model's own words, never the players'; admin opens the form with it.
--   agent_case_drafts(lim) (op drafts): the open cases without an issue whose proposal is missing or older than their newest report,
--     with the texts through agent_scrub, never who; the newest first, at most 20.
--   agent_case_draft(cid, draft) (op draft): saves the proposal on an open case without an issue (10 to 3000 characters).
--   admin_case_drafts(): {case id: {text, at}} for the admin.
-- Only additions, safe to run twice.

alter table public.fb_case add column if not exists issue_draft text;
alter table public.fb_case add column if not exists issue_draft_at timestamptz;

create or replace function public.admin_case_texts(cid bigint) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', f.id, 'body', f.body, 'clean', agent_scrub(f.body), 'topic', f.topic, 'rating', f.rating) order by f.ts desc), '[]'::jsonb)
            from feedback f where f.case_id = admin_case_texts.cid);
end $$;

create or replace function public.admin_case_drafts() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select coalesce(jsonb_object_agg(c.id::text, jsonb_build_object('text', c.issue_draft, 'at', c.issue_draft_at)), '{}'::jsonb)
            from fb_case c where c.status = 'open' and c.gh_num is null and c.issue_draft is not null);
end $$;

create or replace function public.agent_case_drafts(lim int default 10) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(x.o order by x.last desc), '[]'::jsonb) from (
    select max(f.ts) last, jsonb_build_object('id', c.id, 'title', c.title, 'kind', c.kind, 'players', count(distinct f.player_id), 'last', max(f.ts), 'had', c.issue_draft is not null,
             'rows', jsonb_agg(jsonb_build_object('id', f.id, 'topic', f.topic, 'rating', f.rating, 'body', agent_scrub(f.body)) order by f.ts desc)) o
      from fb_case c join feedback f on f.case_id = c.id
     where c.status = 'open' and c.gh_num is null
     group by c.id
    having c.issue_draft_at is null or max(f.ts) > c.issue_draft_at
     order by max(f.ts) desc
     limit greatest(1, least(coalesce(agent_case_drafts.lim, 10), 20))) x;
$$;

create or replace function public.agent_case_draft(cid bigint, draft text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if length(btrim(coalesce(agent_case_draft.draft, ''))) not between 10 and 3000 then raise exception 'the draft is 10 to 3000 characters'; end if;
  update fb_case set issue_draft = btrim(agent_case_draft.draft), issue_draft_at = now(), updated_at = now()
   where id = agent_case_draft.cid and status = 'open' and gh_num is null;
  if not found then raise exception 'no open case % without an issue', agent_case_draft.cid; end if;
end $$;

revoke all on function public.admin_case_texts(bigint), public.admin_case_drafts(), public.agent_case_drafts(int), public.agent_case_draft(bigint, text) from public, anon, authenticated;
grant execute on function public.admin_case_texts(bigint), public.admin_case_drafts() to authenticated;
grant execute on function public.agent_case_drafts(int), public.agent_case_draft(bigint, text) to service_role;
