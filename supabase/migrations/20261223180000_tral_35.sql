-- Steg 32a (H4a, 23.12.2026; docs/planer/havsteget-h4-tral.md). Two tables that follow the game's own data; no player's data is touched.
--
-- 1. The register of ocean permits: 35 cod trawl permits, not 36 (Fiskeridirektoratet, J-254-2026 § 5 and the register, 87.89 quota
--    factors). HREG.tral in src/js/core/03d-quota.js is 35 as well, and a game with the old number shows min(the server's, its own).
--    world_agg is the summary of the year, made again at the next call; the year's row is cleared so the new number shows at once.
-- 2. The beaked redfish (snabeluer) as a species of its own: the server knows its highest price. It comes off the common stock as the
--    cod does, so the game reports its catch (nocatch false). The whole table as 20261203220000_cheat_leppefisk.sql filled it, with
--    snabeluer added (tests/unit/juksetabell.test.mjs reads the last migration that fills it and holds it against SPECIES): at most
--    20.3 kr/kg in December 2025, so the cap is 22.
-- Safe to run twice.
update public.reg_rights set total = 35 where id = 'tral';
delete from public.world_agg where y is not null;
insert into public.cheat_sp (sp, kr, nocatch) values
  ('torsk', 66.5, false), ('hyse', 47.8, false), ('sei', 26.9, false), ('lyr', 27.9, false), ('lange', 15.7, false), ('brosme', 14, false),
  ('uer', 19, false), ('kveite', 100.9, false), ('blakveite', 62, true), ('krabbe', 610, true), ('sild', 12.8, false), ('makrell', 48.2, true),
  ('snokrabbe', 110.7, true), ('taskekrabbe', 20, true), ('sjokreps', 300, true), ('hummer', 450, true), ('breiflabb', 50, false), ('leppefisk', 800, true),
  ('snabeluer', 22, false)
  on conflict (sp) do update set kr = excluded.kr, nocatch = excluded.nocatch;
