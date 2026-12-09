-- AT5, the inbox in admin (09.12.2026, docs/planer/admin-tilbakemeldinger.md; Magnus: «There are around 1000 reports now»). One addition.
--
-- admin_inbox(...): the open cases and the reports in no open case, in one list sorted by importance, a page at a time, for the admin
--   with two factors. Importance is the weight halved for every seventh day since the newest report (tools/triage/viktighet.py,
--   AT2): a report's weight is its ai_score (the routine writes it from the note), 2 until it is noted; a case has the weight of its
--   heaviest report (Magnus 09.12.2026). Filters, all optional: the report's topic, the type (the note's field, or the word the note
--   begins with; a case's kind), the area (the note's field; a case where one report has it), the status (a case where one report
--   has it), GitHub (none, open, pr, fixed: only cases have an issue, so a report is «none»), «Til Jonas» (ønske and balanse), the
--   batches left out (noted praise and the game's grounding reports, which admin handles many at a time), and a search in the text,
--   the title and the note, where «#123» is report or case 123. The answer: the total, the page, and the items in order, each with
--   its weight and importance; a report's row has the shape admin_feedback2 gives, so admin draws it with the same card.

create or replace function public.admin_inbox(q text default null, topic_f text default null, kind_f text default null, area_f text default null,
  status_f text default null, gh_f text default null, jonas boolean default false, batches boolean default true, pg int default 0, per int default 50) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare n int; lim int := greatest(1, least(coalesce(admin_inbox.per, 50), 100)); off int := greatest(0, coalesce(admin_inbox.pg, 0)) * greatest(1, least(coalesce(admin_inbox.per, 50), 100));
  qq text := nullif(btrim(coalesce(admin_inbox.q, '')), ''); qid bigint; res jsonb;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if qq ~ '^#[0-9]{1,18}$' then qid := substr(qq, 2)::bigint; qq := null; end if;
  with fb as (
    select f.*, coalesce(f.ai_score, 2)::float8 w,
           coalesce(f.ai_meta->>'type', case lower(substring(coalesce(f.ai_note, '') from '^\s*([[:alpha:]]+)')) when 'onske' then 'ønske' when 'grunnstoting' then 'grunnstøting'
             else lower(substring(coalesce(f.ai_note, '') from '^\s*([[:alpha:]]+)')) end) kind, f.ai_meta->>'omraade' area,
           (c.id is not null) incase
      from feedback f left join fb_case c on c.id = f.case_id and c.status = 'open'),
  ok as (   -- the reports the filters let through, in a case or not
    select * from fb x
     where (admin_inbox.topic_f is null or x.topic = admin_inbox.topic_f) and (admin_inbox.area_f is null or x.area = admin_inbox.area_f)
       and (admin_inbox.status_f is null or x.status = admin_inbox.status_f)),
  items as (
    select 'case' t, c.id, max(o.w) w, max(o.ts) last
      from fb_case c join fb o on o.case_id = c.id
     where c.status = 'open'
       and exists (select 1 from ok where ok.case_id = c.id)
       and (admin_inbox.kind_f is null or c.kind = admin_inbox.kind_f) and (not coalesce(admin_inbox.jonas, false) or c.kind in ('ønske', 'balanse'))
       and (admin_inbox.gh_f is null or case admin_inbox.gh_f when 'none' then c.gh_num is null when 'open' then c.gh_num is not null and c.gh_pr is null and c.fixed_at is null
              when 'pr' then c.gh_pr is not null and c.fixed_at is null when 'fixed' then c.fixed_at is not null else false end)
       and (qid is null or c.id = qid or exists (select 1 from fb z where z.case_id = c.id and z.id = qid))
       and (qq is null or c.title ilike '%' || qq || '%' or coalesce(c.note, '') ilike '%' || qq || '%'
              or exists (select 1 from fb z where z.case_id = c.id and (z.body ilike '%' || qq || '%' or coalesce(z.ai_note, '') ilike '%' || qq || '%')))
     group by c.id
    union all
    select 'fb', x.id, x.w, x.ts from ok x
     where not x.incase
       and (admin_inbox.kind_f is null or x.kind = admin_inbox.kind_f) and (not coalesce(admin_inbox.jonas, false) or x.kind in ('ønske', 'balanse'))
       and (admin_inbox.gh_f is null or admin_inbox.gh_f = 'none')
       and (coalesce(admin_inbox.batches, true) or not (coalesce(x.kind in ('ros', 'grunnstøting'), false) or x.body ~ '^\s*\[Grunnstøting\]'))   -- (a report without a note has no type: it stays)
       and (qid is null or x.id = qid)
       and (qq is null or x.body ilike '%' || qq || '%' or coalesce(x.ai_note, '') ilike '%' || qq || '%')),
  ranked as (select i.*, i.w * power(0.5, extract(epoch from now() - i.last) / 86400.0 / 7) imp from items i)
  select count(*)::int, coalesce(jsonb_agg(p.o order by p.imp desc, p.last desc, p.id desc) filter (where p.rn > off and p.rn <= off + lim), '[]'::jsonb)
    into n, res
    from (select r.*, row_number() over (order by r.imp desc, r.last desc, r.id desc) rn,
                 jsonb_build_object('t', r.t, 'id', r.id, 'w', round(r.w::numeric, 1), 'imp', round(r.imp::numeric, 2), 'last', r.last) o from ranked r) p;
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

revoke all on function public.admin_inbox(text, text, text, text, text, text, boolean, boolean, int, int) from public, anon;
grant execute on function public.admin_inbox(text, text, text, text, text, text, boolean, boolean, int, int) to authenticated;
