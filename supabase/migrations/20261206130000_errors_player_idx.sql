-- tm_consent, when the player says no to the statistics, clears the player's rows: «update errors set player_id = null … where player_id = p».
-- errors had an index on ts only, so every such call read the whole table (06.12.2026 in production: 111 calls read 731 MB in thirteen
-- hours, and «tm_consent timeout» was the second most common error while the database was short of memory, 219 players in two days).
-- guest_claim (a guest who registers) and the deleting of an account find errors by player in the same way. Only an addition, safe
-- to run twice.
create index if not exists errors_player on public.errors (player_id) where player_id is not null;
