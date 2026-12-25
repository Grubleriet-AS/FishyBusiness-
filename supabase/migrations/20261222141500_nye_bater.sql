-- Three new boats (steg 272, 22.12.2026, docs/planer/nye-bater.md): the types the server knows. Without them an honest landing with one
-- of them would be checked against 500 kg and her value against nothing (cheat_vt, 20261110160000), the race against 60 knots
-- (vmax, 20261113200000), and she could not be sold between players (broker_types, 20261107140000).
--
-- Run it BEFORE a release that has the boats: a game that has them and a server that does not would give the player who buys one a mark.
-- The other way round is safe: nobody has the types before the game does. Only additions, and safe to run twice (tools/ci/migsjekk.py).
-- The first statement is the whole of VESSELS, as before (tests/unit/juksetabell.test.mjs holds it against the game).

insert into public.cheat_vt (vtype, hold, price) values
  ('skiff', 500, 95000), ('trebat', 500, 45000), ('snekke', 1000, 245000), ('plastsjark', 3500, 850000),
  ('sjark', 6500, 1150000), ('hurtigsjark', 5000, 4900000), ('teinekat', 1500, 590000), ('juksebat', 5000, 2400000),
  ('garnsjark', 8000, 1650000), ('sjarkny', 7000, 10500000), ('breisjark', 10000, 9000000), ('kyst15', 28000, 18000000),
  ('kyst21', 55000, 9000000), ('snokrabbe', 500000, 60000000), ('autoliner', 400000, 70000000), ('bunntral', 800000, 150000000),
  ('pelagisk', 2000000, 250000000), ('ringnot38', 400000, 95000000)
  on conflict (vtype) do update set hold = excluded.hold, price = excluded.price;

-- the highest top speed without trim (lopVcap) and the class of the race (lopCls)
insert into public.cheat_vt (vtype, hold, price, vmax, vcls) values
  ('teinekat', 1500, 590000, 25, 'rask'),
  ('juksebat', 5000, 2400000, 36.3, 'rask'),
  ('garnsjark', 8000, 1650000, 11.6, 'middels')
  on conflict (vtype) do update set hold = excluded.hold, price = excluded.price, vmax = excluded.vmax, vcls = excluded.vcls;

insert into public.broker_types (type, price, cls) values
  ('teinekat', 590000, 'open'),
  ('juksebat', 2400000, 'open'),
  ('garnsjark', 1650000, 'open')
  on conflict (type) do update set price = excluded.price, cls = excluded.cls;
