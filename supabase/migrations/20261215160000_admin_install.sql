-- The app on the home screen (steg PWA1, 15.12.2026, ui/10p-install.js; Jonas: «For få spillere bruker spillet som en nedlastet PWA app»):
-- for the admin's funnel, per platform, of those who share usage statistics, in the last weeks:
--   sessions  players with a session, how many of them had one from the icon (app), how many had three or more (back) and of those
--             how many from the icon (back_app)
--   events    the install card's events per os and kind, times (n) and players (p): install_ask (shown), install_later («Senere»),
--             install_go (the button), install_choice (the browser's dialog answered, data.ok), install_reg (an iPhone guest registering
--             first), install_pic (a tap on the drawing), install_done (Android's appinstalled), install_app (the first start from the
--             icon on a device, also an iPhone) and install_gift (the 5 000 kr)
-- Sums only; only an addition (a new function), safe to run twice.
create or replace function public.admin_install(weeks int default 8) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare since timestamptz := now() - make_interval(weeks => greatest(1, least(coalesce(admin_install.weeks, 8), 52)));
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (
    with s as (select player_id, platform pf, bool_or(coalesce(pwa, false)) app, count(*) n from sessions
               where started_at >= since and player_id is not null and platform in ('android', 'ios') group by 1, 2),
    e as (select coalesce(data ->> 'os', 'annet') pf, kind, count(*) n, count(distinct player_id) p from events
          where ts >= since and kind like 'install\_%' group by 1, 2)
    select jsonb_build_object(
      'weeks', greatest(1, least(coalesce(admin_install.weeks, 8), 52)),
      'sessions', coalesce((select jsonb_object_agg(pf, x) from (select pf, jsonb_build_object('players', count(*), 'app', count(*) filter (where app),
                  'back', count(*) filter (where n >= 3), 'back_app', count(*) filter (where n >= 3 and app)) x from s group by pf) q), '{}'::jsonb),
      'events', coalesce((select jsonb_object_agg(pf || ':' || kind, jsonb_build_object('n', n, 'p', p)) from e), '{}'::jsonb)));
end $$;
revoke all on function public.admin_install(int) from public, anon;
grant execute on function public.admin_install(int) to authenticated;
