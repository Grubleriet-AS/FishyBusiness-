-- Fiskarlag 2, the rest of FL2 (steg 208; docs/planer/fiskarlag-2.md FL2; ui/10x-lag.js, ui/03-map.js): the members of my fiskarlag on
-- the chart also when their game is closed, where the boat last lay, as friends are (friends_get, 20261009180000_friends.sql).
-- Jonas 08.12.2026: «Ja, i alle lag». The privacy statement says it (src/legal/personvern.html, «Fiskarlaget ditt»).
--
-- lag2_pos() gives the other members of my lag with a boat reported the last thirty days: the hashed id, the player name, the boat's
-- name and where it lay, whether she is in the game now (on: reported the last three minutes) and else the whole days since, never
-- the hour (as lag2_get says it, and as the privacy statement promises). Nothing else of the boat. Not for a guest, a banned account
-- or one in no lag, and a member who is banned or out of what is shared (cheat_out_world) is not in it. One who leaves the lag is
-- gone from the answer at once.
--
-- Only an addition, safe to run twice: one new function.

create or replace function public.lag2_pos() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null or is_guest() or lag2_banned(p) then return '[]'::jsonb; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return '[]'::jsonb; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.player_id), 10),
        'user', coalesce((select nm.name from names nm where nm.player_id = x.player_id and nm.removed_at is null), ''),
        'boat', x.boat, 'x', x.x, 'y', x.y, 'on', x.at > now() - interval '3 minutes', 'days', floor(extract(epoch from (now() - x.at)) / 86400)::int) order by x.at desc)
    from (select m.player_id, pr.boat, pr.x, pr.y, pr.at from lag2_members m join presence pr on pr.player_id = m.player_id
           where m.lag = l and m.player_id <> p and pr.at > now() - interval '30 days' and not cheat_out_world(m.player_id) and not lag2_banned(m.player_id)
           order by pr.at desc limit 100) x), '[]'::jsonb);
end $$;
revoke all on function public.lag2_pos() from public, anon, authenticated;
grant execute on function public.lag2_pos() to authenticated;
