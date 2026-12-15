-- Håndboka as a reference work, measured (OV7, steg 246, 15.12.2026; docs/planer/handbok-oppslagsverk.md). For the admin's funnel tab:
-- which pages are read, which searches find nothing, how many answer «Ja» to «Fant du svaret?» per page, and which «?», «Hvorfor?»,
-- «Les mer» and «Mer» are used, and which grey «?» the players press (a menu without a page yet). Only adds a function; no table is
-- changed. Sums and distinct players only, of those who share usage statistics (events are stored only with consent, ui/10f-cloud.js
-- cloudEv), and only for the admin (is_admin(), as admin_hb in 20261010120000_hb.sql).
-- The events the game sends (data in brackets):
--   hbs {id}           a page opened (ui/07c-handbook.js aapne, and «Se også» in the drawer, ui/10c-dock.js)
--   hbq {q, n}         a search of three letters or more without a good answer, 2 s after the typing stopped, once per text and session;
--                      q is the player's own text cut at 60, n the pages still shown (ui/07c-handbook.js)
--   hbsvar {id, ja}    «Fant du svaret?» on a page, once per page and session
--   hjelp {s, a}       a link into the handbook used: s is the menu (a phone app's or drawer page's id), 'hvorfor:<place>', 'ord:<stem>'
--                      or 'mer' (the item cards); a is the page (ui/07e-hjelpknapp.js, ui/10c-dock.js, ui/phone/14-act.js)
--   hjelp_mangler {s}  a grey «?» or link pressed: no page for it yet
--   hblink {id, ok}    «Åpne i spillet» on a web page (ui/11-boot.js; ok: a game was begun, so the page opened); hbdel {id}: «Del lenke» on a page
-- What a player wrote (q) and every id are cut and returned as text; the admin page escapes them (src/admin/visning/trakt.js).
create or replace function public.admin_oppslag(weeks int default 8) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare since timestamptz := now() - make_interval(weeks => greatest(1, least(coalesce(admin_oppslag.weeks, 8), 52)));
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'weeks', greatest(1, least(coalesce(admin_oppslag.weeks, 8), 52)),
    'players', (select count(distinct player_id) from events where kind in ('hbs', 'hbq', 'hbsvar', 'hjelp', 'hjelp_mangler') and ts >= since),
    -- per page: opened (times and players), «Fant du svaret?» (ja/nei, times), came from a web page's «Åpne i spillet», shared. Opened is
    -- every way a page is shown, as the versions out there send it: hbs (the handbook's own taps and «Se også»), a link with its page
    -- (hjelp {s, a}: the «?», «Hvorfor?», «Les mer» and «Mer» show the page without an hbs of their own), and a web page's link that
    -- opened it (hblink with ok). «Les mer» on a page inside the handbook sends hjelp and then hbs for the same page: the hjelp with an
    -- hbs of the same page from the same player within 2 s after it (the events' time is the device's, ui/10f-cloud.js) is not counted twice
    'sider', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'n', n, 'p', p, 'ja', ja, 'nei', nei, 'lenke', lenke, 'del', del) order by p desc, n desc, id) from (
        select id, count(*) filter (where w = 'aapnet') n, count(distinct player_id) filter (where w = 'aapnet') p,
          count(*) filter (where w = 'ja') ja, count(*) filter (where w = 'nei') nei, count(*) filter (where w = 'lenke') lenke, count(*) filter (where w = 'del') del
        from (
          select player_id, left(data ->> 'id', 60) id, 'aapnet' w from events where kind = 'hbs' and data ? 'id' and ts >= since
          union all
          select e.player_id, left(e.data ->> 'a', 60), 'aapnet' from events e where e.kind = 'hjelp' and coalesce(e.data ->> 'a', '') <> '' and e.ts >= since
            and not exists (select 1 from events h where h.player_id = e.player_id and h.kind = 'hbs' and h.ts >= e.ts and h.ts <= e.ts + interval '2 seconds' and h.data ->> 'id' = e.data ->> 'a')
          union all
          select player_id, left(data ->> 'id', 60), 'aapnet' from events where kind = 'hblink' and data ->> 'ok' = 'true' and ts >= since
          union all
          select player_id, left(data ->> 'id', 60), case data ->> 'ja' when 'true' then 'ja' when 'false' then 'nei' end from events where kind = 'hbsvar' and data ? 'id' and ts >= since
          union all
          select player_id, left(data ->> 'id', 60), case kind when 'hblink' then 'lenke' else 'del' end from events where kind in ('hblink', 'hbdel') and data ? 'id' and ts >= since
        ) x where id is not null group by 1 order by 3 desc, 2 desc, 1 limit 120) y), '[]'::jsonb),
    -- the searches without a good answer, the 30 most common (the same text in another case or with spaces round it is one)
    'sok', coalesce((select jsonb_agg(jsonb_build_object('q', q, 'n', n, 'p', p, 'treff', treff) order by n desc, q) from (
        select left(lower(btrim(data ->> 'q')), 60) q, count(*) n, count(distinct player_id) p,
          round(avg(case when jsonb_typeof(data -> 'n') = 'number' then (data ->> 'n')::numeric end), 1) treff
        from events where kind = 'hbq' and coalesce(btrim(data ->> 'q'), '') <> '' and ts >= since group by 1 order by 2 desc, 1 limit 30) x), '[]'::jsonb),
    -- the links used: per place and page
    'hjelp', coalesce((select jsonb_agg(jsonb_build_object('s', s, 'a', a, 'n', n, 'p', p) order by n desc, s) from (
        select left(data ->> 's', 60) s, left(coalesce(data ->> 'a', ''), 60) a, count(*) n, count(distinct player_id) p
        from events where kind = 'hjelp' and data ? 's' and ts >= since group by 1, 2 order by 3 desc limit 150) x), '[]'::jsonb),
    -- the grey ones pressed: per place
    'mangler', coalesce((select jsonb_agg(jsonb_build_object('s', s, 'n', n, 'p', p) order by n desc, s) from (
        select left(data ->> 's', 60) s, count(*) n, count(distinct player_id) p
        from events where kind = 'hjelp_mangler' and data ? 's' and ts >= since group by 1 order by 2 desc limit 80) x), '[]'::jsonb));
end $$;
revoke all on function public.admin_oppslag(int) from public, anon;
grant execute on function public.admin_oppslag(int) to authenticated;
