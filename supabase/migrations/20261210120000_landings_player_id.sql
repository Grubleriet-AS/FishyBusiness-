-- The last boat and company of each player, looked up by top_base ('tot') and top_list ('fs') as «where player_id = … order by id desc
-- limit 1», had no index on (player_id, id): each look walked landings_pkey backwards until it found the player. For the list in total
-- (about 1 300 players, 106 000 landings) that was 5.6 million block look-ups and 10.6 s in production 10.12.2026, past the 8 s
-- statement_timeout of the role authenticated: the call was cancelled every time, the list never reached top_cache, and the game showed
-- its local list of the harbour instead (Jonas 10.12.2026, «Det virker som den bare viser NPC-spillere?»). With the index: 67 ms.
-- Already made by hand in production 10.12.2026 with this same statement; only an addition, safe to run again.
create index if not exists landings_player_id on public.landings (player_id, id desc);
