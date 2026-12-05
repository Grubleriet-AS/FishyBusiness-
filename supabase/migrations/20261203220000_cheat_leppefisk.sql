-- S5, steg 193 (03.12.2026; docs/planer/arter-i-sor.md S5): the wrasse (leppefisk) is the player's, in the wrasse pots, sold alive by the
-- piece. It has a stock of its own near the coast as the crabs (shell in SPECIES), so the game reports no catch for it to the shared
-- world: nocatch true. The price cap is a kilo's: the kind priced highest by the kilo, the goldsinny (bergnebb, 24 g at about 17 kr a
-- piece), pays about 1.9 times the corkwing's pm, at most 744 kr/kg in September, so the cap is 800 (the landings note's 346 kr/kg in
-- 2025 is the mean of the kinds; Fiskeridirektoratet's landing notes, fiske-arter.json meta). The whole table as
-- 20261203180000_cheat_breiflabb.sql filled it, with the wrasse added (tests/unit/juksetabell.test.mjs reads the last migration that fills
-- it and holds it against SPECIES). Safe to run twice.
insert into public.cheat_sp (sp, kr, nocatch) values
  ('torsk', 66.5, false), ('hyse', 47.8, false), ('sei', 26.9, false), ('lyr', 27.9, false), ('lange', 15.7, false), ('brosme', 14, false),
  ('uer', 19, false), ('kveite', 100.9, false), ('blakveite', 62, true), ('krabbe', 610, true), ('sild', 12.8, false), ('makrell', 48.2, true),
  ('snokrabbe', 110.7, true), ('taskekrabbe', 20, true), ('sjokreps', 300, true), ('hummer', 450, true), ('breiflabb', 50, false), ('leppefisk', 800, true)
  on conflict (sp) do update set kr = excluded.kr, nocatch = excluded.nocatch;
