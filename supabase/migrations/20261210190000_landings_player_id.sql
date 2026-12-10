-- The all-time leaderboard's recount timed out (#510; 110 of 120 statement time-outs in production 08.-10.12.2026): top_base('tot')
-- looks up every registered player's latest boat and company in landings by player_id, ordered by id, and landings had an index for
-- (player_id, at) only, so each look-up sorted the player's rows or walked back through the whole table. Only an addition; safe to
-- run again. (Not «concurrently»: the migrations run in a transaction; building it holds back new landings for a moment.)
create index if not exists landings_player_id on public.landings (player_id, id desc);
