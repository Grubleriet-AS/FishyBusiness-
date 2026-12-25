-- The emergency brake's numbers, with a device that restarts over and over counted once (21.12.2026).
--
-- brems_tall2 (20261214160000_brems_tall2.sql) counts «sessions with a severe fault» as the distinct session ids of the severe error
-- rows, and a row with no session id as a session of its own. A row has no session id when the player has not consented to telemetry
-- (tm_error then stores neither the player nor the session), and such a player is not among the sessions the share is taken of either.
-- So one phone in a restart loop looks like many broken sessions: on 21.12.2026 the release 34c8998bac72 was pulled sixteen minutes
-- after it went out for «11 av 21 økter med alvorlig feil (52.4 %)», and all eleven crash rows came within four minutes from one
-- device (the same browser, screen and graphics chip, no session, no player), each page dying 0–35 seconds after it opened. The
-- edition's own 21 sessions ran as usual.
--
-- brems_tall3 counts **bouts** instead: the severe rows of one device with no more than ten minutes between them are one. The device
-- is the player when the row has one (a consenting player who restarts five times in five minutes is five sessions, and one bout),
-- else the session, else the device's description (platform, browser, graphics chip, screen: all the row has). A fault that hits
-- many players still counts once for each of them, and the same device counts again after ten quiet minutes. The price: players
-- without consent on the same phone model, crashing within the same ten minutes, are one. They were never in the share's
-- denominator, and the consenting players' rows carry the signal as before.
--
-- Replayed against the players' database (read only, 21.12.2026): the pull of 21.12 would have been 1 of 21 sessions (old: 11), the
-- edition before over the day before 17 of 396 (old: 20); the pull of 16.12 10 of 71 (old: 12) against 9 of 177 (old: 10). A whole
-- day of all editions: 197 (old: 224) on 20.12 and 222 (old: 262) on 17.12, so the level the brake compares with moves about a tenth.
--
-- Everything else is as in brems_tall2: counts only, the same windows, the same shape of the answer («okter» in a signature is now
-- its bouts), the same rights. Expand only: a new function beside brems_tall2, which the brake on the server calls until its script
-- is renewed (tools/server/vakt/brems.py asks for brems_tall3 and falls back). Idempotent.
create or replace function public.brems_tall3(ny text, gml text, siden timestamptz, gml_fra timestamptz) returns jsonb
language sql stable security definer set search_path = public as $$
  with w as (
    select greatest(least(brems_tall3.siden, now()), now() - interval '3 hours') s,
           greatest(least(brems_tall3.gml_fra, brems_tall3.siden, now()), now() - interval '48 hours') g),
  win as (
    select brems_tall3.ny v, w.s fra, now() til from w
    union all select brems_tall3.gml, w.g, w.s from w),
  sev as (
    select e.id, e.ts, e.msg,
           case when e.src = 'crash' or e.msg like 'Krasj%'
                then coalesce(substring(e.stack from '^\{"version":"([^"]{1,64})"'), e.version) else e.version end v,
           coalesce('p' || e.player_id, 's' || e.session_id::text,
                    'f' || md5(coalesce(e.platform, '') || '|' || coalesce(e.browser, '') || '|' || coalesce(e.gpu, '') || '|' || coalesce(e.scr, ''))) dev
      from errors e, w
     where e.ts >= w.g
       and (e.src = 'crash' or e.msg like 'Krasj%' or e.msg like '3D svart skjerm%' or e.msg like '3D bildet er én farge%'
            or e.msg like '%NaN i kameraet%' or e.msg like '%NaN i egen båt%')),
  hit as (
    select win.v, e.id, e.ts, e.dev, left(regexp_replace(e.msg, '\m[0-9]+([.,][0-9]+)?\M', '#', 'g'), 120) m,
           case when e.ts - lag(e.ts) over (partition by win.v, e.dev order by e.ts, e.id) <= interval '10 minutes' then 0 else 1 end ny_ri
      from win join sev e on e.v = win.v and e.ts >= win.fra and e.ts < win.til),
  bad as (
    select h.v, h.m, h.dev || ':' || sum(h.ny_ri) over (partition by h.v, h.dev order by h.ts, h.id) k from hit h),
  per as (
    select win.v,
           (select count(*) from sessions s where s.version = win.v and s.started_at >= win.fra and s.started_at < win.til) okter,
           (select count(distinct b.k) from bad b where b.v = win.v) alvorlige,
           (select coalesce(jsonb_agg(jsonb_build_object('melding', x.m, 'okter', x.n) order by x.n desc), '[]'::jsonb)
              from (select b.m, count(distinct b.k) n from bad b where b.v = win.v group by b.m order by 2 desc limit 10) x) signaturer
      from win)
  select jsonb_build_object(
    'ny', (select jsonb_build_object('versjon', v, 'okter', okter, 'alvorlige', alvorlige, 'signaturer', signaturer) from per where v = brems_tall3.ny limit 1),
    'gml', (select jsonb_build_object('versjon', v, 'okter', okter, 'alvorlige', alvorlige, 'signaturer', signaturer) from per where v = brems_tall3.gml limit 1),
    'fra', (select s from w), 'gml_fra', (select g from w))
$$;
revoke all on function public.brems_tall3(text, text, timestamptz, timestamptz) from public;
grant execute on function public.brems_tall3(text, text, timestamptz, timestamptz) to anon, authenticated, service_role;
