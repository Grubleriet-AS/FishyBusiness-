-- MK1 (steg 178, 01.12.2026; docs/planer/arter-i-sor.md S1): the mackerel is the player's too, fished with the mackerel harp. It has no
-- local stock in the game (a migrating stock held by the quota: SPECIES.makrell.nostk, core/02-species-gear.js), so the game reports no
-- catch for it to the shared world (catch_put): the catch the shared stock is drawn by is the stock's own. cheat_land compares the
-- landings of four days with the catch reported, and would then mark a player who lands mackerel ('why':'catch') and take her off
-- the leaderboards and the prices. nocatch leaves the mackerel out of that comparison, as the Greenland halibut, the crab and the
-- snow crab are; its price cap stays. Safe to run twice.
-- The whole table as 20261110160000_cheat_flags.sql filled it, with the mackerel's nocatch the only change (tests/unit/juksetabell.test.mjs
-- reads the last migration that fills it and holds it against SPECIES).
insert into public.cheat_sp (sp, kr, nocatch) values
  ('torsk', 66.5, false), ('hyse', 47.8, false), ('sei', 26.9, false), ('lyr', 27.9, false), ('lange', 15.7, false), ('brosme', 14, false),
  ('uer', 19, false), ('kveite', 100.9, false), ('blakveite', 62, true), ('krabbe', 610, true), ('sild', 12.8, false), ('makrell', 48.2, true),
  ('snokrabbe', 110.7, true)
  on conflict (sp) do update set kr = excluded.kr, nocatch = excluded.nocatch;
