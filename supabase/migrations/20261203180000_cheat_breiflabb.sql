-- Steg 192 (03.12.2026; docs/planer/arter-i-sor.md «Breiflabb»): the anglerfish (breiflabb) is the player's, in the monkfish net (360 mm),
-- a little in the cod nets. It is a fish with its place in the common stock (no stock layer of its own), so the game reports its catch
-- to the shared world as it does the cod's: nocatch false. The price cap is above the dearest month in SPECIES (38.78 kr/kg in April
-- 2025, boats under 28 m, Fiskeridirektoratet's landing notes). The whole table as 20261203120000_cheat_hummer.sql filled it, with the
-- anglerfish added (tests/unit/juksetabell.test.mjs reads the last migration that fills it and holds it against SPECIES). Safe to run twice.
insert into public.cheat_sp (sp, kr, nocatch) values
  ('torsk', 66.5, false), ('hyse', 47.8, false), ('sei', 26.9, false), ('lyr', 27.9, false), ('lange', 15.7, false), ('brosme', 14, false),
  ('uer', 19, false), ('kveite', 100.9, false), ('blakveite', 62, true), ('krabbe', 610, true), ('sild', 12.8, false), ('makrell', 48.2, true),
  ('snokrabbe', 110.7, true), ('taskekrabbe', 20, true), ('sjokreps', 300, true), ('hummer', 450, true), ('breiflabb', 50, false)
  on conflict (sp) do update set kr = excluded.kr, nocatch = excluded.nocatch;
