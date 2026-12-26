-- The fiskarlag a boat on the chart belongs to (lag2_of, 20261208030000_lag2_liga.sql) is asked by the boats' public hash, the first ten
-- hex of md5('dsb' || player_id), as players_hid answers it on players (20261116120000_lansering.sql). lag2_members had no index for
-- the expression, so every call worked out the hash for every member of every lag; the client asks in the background (ui/10x-lag.js,
-- issue #1086). Only an index: safe to run twice, nothing changed in the data or in any function.
create index if not exists lag2_members_hid on public.lag2_members ((left(md5('dsb' || player_id), 10)));
