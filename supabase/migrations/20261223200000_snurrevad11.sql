-- The small Danish seiner, 10.99 m (steg 285b, 23.12.2026, docs/planer/snurrevad.md): the type the server knows, as 20261223120000 did for
-- the one of 14.99 m. Without her an honest landing would be checked against 500 kg and her value against nothing (cheat_vt), the race
-- against 60 knots (vmax), and she could not be sold between players (broker_types). She is locked in the game (lock:true) until steg 283,
-- so nobody has her yet.
--
-- Run it BEFORE a release that has the boat. Only additions, and safe to run twice (tools/ci/migsjekk.py). The first statement is the
-- whole of VESSELS, as before (tests/unit/juksetabell.test.mjs holds it against the game).

insert into public.cheat_vt (vtype, hold, price) values
  ('skiff', 500, 95000), ('trebat', 500, 45000), ('snekke', 1000, 245000), ('plastsjark', 3500, 850000),
  ('sjark', 6500, 1150000), ('hurtigsjark', 5000, 4900000), ('teinekat', 1500, 590000), ('juksebat', 5000, 2400000),
  ('garnsjark', 8000, 1650000), ('sjarkny', 7000, 10500000), ('breisjark', 10000, 9000000), ('snurrevad11', 9500, 11000000), ('kyst15', 28000, 18000000),
  ('snurrevad15', 28000, 20000000), ('kyst21', 55000, 9000000), ('snokrabbe', 500000, 60000000), ('autoliner', 400000, 70000000),
  ('bunntral', 800000, 150000000), ('pelagisk', 2000000, 250000000), ('ringnot38', 400000, 95000000)
  on conflict (vtype) do update set hold = excluded.hold, price = excluded.price;

-- the highest top speed without trim (lopVcap) and the class of the race (lopCls)
insert into public.cheat_vt (vtype, hold, price, vmax, vcls) values
  ('snurrevad11', 9500, 11000000, 12.2, 'middels')
  on conflict (vtype) do update set hold = excluded.hold, price = excluded.price, vmax = excluded.vmax, vcls = excluded.vcls;

insert into public.broker_types (type, price, cls) values
  ('snurrevad11', 11000000, 'open')
  on conflict (type) do update set price = excluded.price, cls = excluded.cls;
