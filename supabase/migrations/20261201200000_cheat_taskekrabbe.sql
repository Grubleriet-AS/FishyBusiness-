-- MK2 (steg 179, 01.12.2026; docs/planer/arter-i-sor.md S2): the brown crab (taskekrabbe) is the player's, in the crab pots. It is a
-- shellfish with the shellfish's stock layer, so the game reports no catch for it to the shared world (catch_put), as for the king crab;
-- cheat_land would then mark a player who lands it ('why':'catch'). nocatch leaves it out of that comparison; the price cap is above the
-- dearest month in SPECIES (15.32 kr/kg, the live crab in July 2025 by Fiskeridirektoratet's landing notes). The whole table as
-- 20261201180000_cheat_makrell.sql filled it, with the brown crab added (tests/unit/juksetabell.test.mjs reads the last migration that
-- fills it and holds it against SPECIES). Safe to run twice.
insert into public.cheat_sp (sp, kr, nocatch) values
  ('torsk', 66.5, false), ('hyse', 47.8, false), ('sei', 26.9, false), ('lyr', 27.9, false), ('lange', 15.7, false), ('brosme', 14, false),
  ('uer', 19, false), ('kveite', 100.9, false), ('blakveite', 62, true), ('krabbe', 610, true), ('sild', 12.8, false), ('makrell', 48.2, true),
  ('snokrabbe', 110.7, true), ('taskekrabbe', 20, true)
  on conflict (sp) do update set kr = excluded.kr, nocatch = excluded.nocatch;
