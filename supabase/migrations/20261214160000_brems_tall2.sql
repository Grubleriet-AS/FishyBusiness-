-- The emergency brake's numbers, with a crash counted for the edition that died (14.12.2026).
--
-- A page that crashes cannot tell of it: it leaves a note in the browser, and the next page that opens sends «Krasj: siden stoppet
-- mens den var på skjermen» (aliveCheck in src/js/ui/10f-cloud.js). The error row's version is the page that tells, and brems_tall
-- (20261118210000_brems_tall.sql) counted by that. Right after a release every session of the new edition is a player coming back
-- with the notes of the editions before: on 14.12.2026 the release 28556250819f was pulled after eight minutes for 7 crashes in 20
-- sessions, and all 7 were pages of older editions, up to eight days old. The crash's own text (errors.stack) starts with the
-- version of the page that died, so brems_tall2 reads that for a crash and keeps the row's version for everything else (a crash
-- from a page too old to say it, too). Everything else is as in brems_tall: counts only, the same windows, the same rights.
--
-- Expand only: a new function beside brems_tall, which the brake on the server calls until its script is renewed
-- (tools/server/vakt/brems.py asks for brems_tall2 and falls back). Idempotent.
create or replace function public.brems_tall2(ny text, gml text, siden timestamptz, gml_fra timestamptz) returns jsonb
language sql stable security definer set search_path = public as $$
  with w as (
    select greatest(least(brems_tall2.siden, now()), now() - interval '3 hours') s,
           greatest(least(brems_tall2.gml_fra, brems_tall2.siden, now()), now() - interval '48 hours') g),
  win as (
    select brems_tall2.ny v, w.s fra, now() til from w
    union all select brems_tall2.gml, w.g, w.s from w),
  sev as (
    select e.id, e.ts, e.session_id, e.msg,
           case when e.src = 'crash' or e.msg like 'Krasj%'
                then coalesce(substring(e.stack from '^\{"version":"([^"]{1,64})"'), e.version) else e.version end v
      from errors e, w
     where e.ts >= w.g
       and (e.src = 'crash' or e.msg like 'Krasj%' or e.msg like '3D svart skjerm%' or e.msg like '3D bildet er én farge%'
            or e.msg like '%NaN i kameraet%' or e.msg like '%NaN i egen båt%')),
  bad as (
    select win.v, coalesce(e.session_id::text, 'e' || e.id) k, left(regexp_replace(e.msg, '\m[0-9]+([.,][0-9]+)?\M', '#', 'g'), 120) m
      from win join sev e on e.v = win.v and e.ts >= win.fra and e.ts < win.til),
  per as (
    select win.v,
           (select count(*) from sessions s where s.version = win.v and s.started_at >= win.fra and s.started_at < win.til) okter,
           (select count(distinct b.k) from bad b where b.v = win.v) alvorlige,
           (select coalesce(jsonb_agg(jsonb_build_object('melding', x.m, 'okter', x.n) order by x.n desc), '[]'::jsonb)
              from (select b.m, count(distinct b.k) n from bad b where b.v = win.v group by b.m order by 2 desc limit 10) x) signaturer
      from win)
  select jsonb_build_object(
    'ny', (select jsonb_build_object('versjon', v, 'okter', okter, 'alvorlige', alvorlige, 'signaturer', signaturer) from per where v = brems_tall2.ny limit 1),
    'gml', (select jsonb_build_object('versjon', v, 'okter', okter, 'alvorlige', alvorlige, 'signaturer', signaturer) from per where v = brems_tall2.gml limit 1),
    'fra', (select s from w), 'gml_fra', (select g from w))
$$;
revoke all on function public.brems_tall2(text, text, timestamptz, timestamptz) from public;
grant execute on function public.brems_tall2(text, text, timestamptz, timestamptz) to anon, authenticated, service_role;
