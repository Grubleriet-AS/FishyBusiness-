-- Fiskarlag 2, FL5 (steg 203; docs/planer/fiskarlag-2-liga.md): the season events' board for the lags. Lofotfisket and the other
-- shared events (core/09c-seasons.js EVENTS, ev_top in 20261030130000_season_ev.sql) count each landing in the event's area and days;
-- this is the same landings by lag: what the members have landed in the event since they joined, as ev_top counts the kilos (60 tonnes
-- a landing at the most), a marked account not in it. The ten first and my own lag: [{rank, id, name, col, kg, n (boats), mine}], for
-- anyone signed in; the lags' names only. One new function, nothing else.
create or replace function public.lag2_ev_top(p_ev text, p_y int) returns jsonb
language sql stable security definer set search_path = public as $$
  select case when pid() is null then null else
    coalesce(jsonb_agg(jsonb_build_object('rank', v.rk, 'id', v.id, 'name', v.name, 'col', v.col, 'kg', round(v.kg::numeric), 'n', v.n, 'mine', v.mine) order by v.rk, v.id) filter (where v.rk <= 10 or v.mine), '[]'::jsonb) end
    from (select g.id, g.name, g.col, sum(least(l.kg, 60000)) as kg, count(distinct l.player_id) as n, rank() over (order by sum(least(l.kg, 60000)) desc) as rk,
                 exists (select 1 from lag2_members m2 where m2.player_id = pid() and m2.lag = g.id) as mine
            from landings l join lag2_members m on m.player_id = l.player_id and l.at >= m.at join lag2 g on g.id = m.lag
           where l.ev <> '' and l.ev = left(regexp_replace(coalesce(p_ev, ''), '[^a-z0-9_]', '', 'g'), 16) and l.y = p_y and l.acc in ('open', 'lukket') and not cheat_out(l.player_id)
           group by g.id) v
$$;
revoke all on function public.lag2_ev_top(text, int) from public, anon, authenticated;
grant execute on function public.lag2_ev_top(text, int) to authenticated;
