-- The opening's anonymous count (01.12.2026; Jonas chose «Anonym telling» after the first trailers on TikTok). Some 44 % of the new
-- players from the first trailer went in the first minute, and that minute is blind: the consent to the statistics is asked after the
-- letter and the boat's name. The game (src/js/steg.js, and DSB_STEP where each step happens) adds 1 here to «this day, this step, this
-- kind of browser, this link» and nothing else: no player, no device, no address is kept. Read by the admin (admin_steps, the funnel tab).
--   step: page (a visit by a link or inside an app, at the top of the page), new (a new game, the cloud's start), guest (the guest's
--         account), envelope, opened, take (the letter's «Ta over»), pick (the start's «Start her»), map (its chart in), naust (the
--         naust in 3D) or no3d (given up without it), t_<id> (a step of the first trip, ui/07b-first-trip.js tutEv: its steps' ids and
--         the marks tutMark sends, listed here so nobody can fill the table with steps of their own; a step added to the trip later is
--         thrown away until it is added here too), catch1, done;
--   via:  tiktok, insta, fb (the page opened inside that app) or web;
--   src:  the link's ?fra=, [a-z0-9-] up to 24 characters, '' without; past 200 links in a day the rest count as 'annet'.
-- Anyone with the public key can call tm_step, so the numbers can be blown up or the day's 200 links used up on purpose: they show
-- where people go, not exact heads. The rows are bounded: 33 steps x 4 browsers x 201 links a day.
create table if not exists public.open_steps (
  d date not null, step text not null, via text not null default 'web', src text not null default '', n integer not null default 0,
  primary key (d, step, via, src));
alter table public.open_steps enable row level security;
revoke all on table public.open_steps from public, anon, authenticated;
create index if not exists open_steps_d_src on public.open_steps (d, src);

create or replace function public.tm_step(k text, w text default 'web', s text default '') returns void language plpgsql security definer set search_path = public as $$
declare day date := (now() at time zone 'Europe/Oslo')::date;
begin
  if k is null or not (k = any (array['page', 'new', 'guest', 'envelope', 'opened', 'take', 'pick', 'map', 'naust', 'no3d', 'catch1', 'done',
      't_n1', 't_nout', 't_intro', 't_gps', 't_route1', 't_fish2', 't_cast1', 't_sail', 't_fish', 't_deck', 't_full', 't_route2', 't_cast2', 't_land', 't_slip', 't_reg', 't_goal',
      't_book', 't_jigOn', 't_regLater', 't_free_haill'])) then return; end if;
  if w is null or w not in ('tiktok', 'insta', 'fb', 'web') then w := 'web'; end if;
  s := lower(coalesce(s, '')); if s !~ '^[a-z0-9-]{0,24}$' then s := ''; end if;
  if s <> '' and not exists (select 1 from open_steps o where o.d = day and o.src = s) and (select count(distinct o.src) from open_steps o where o.d = day) >= 200 then s := 'annet'; end if;
  insert into open_steps (d, step, via, src, n) values (day, k, w, s, 1) on conflict (d, step, via, src) do update set n = open_steps.n + 1;
end $$;
revoke all on function public.tm_step(text, text, text) from public, anon, authenticated;
grant execute on function public.tm_step(text, text, text) to anon, authenticated;

create or replace function public.admin_steps(days integer default 14) returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('d', o.d, 'step', o.step, 'via', o.via, 'src', o.src, 'n', o.n) order by o.d desc, o.step)
    from open_steps o where o.d > (now() at time zone 'Europe/Oslo')::date - greatest(1, least(coalesce(days, 14), 90))), '[]'::jsonb);
end $$;
revoke all on function public.admin_steps(integer) from public, anon, authenticated;
grant execute on function public.admin_steps(integer) to authenticated;
