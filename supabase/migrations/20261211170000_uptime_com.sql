-- The Cold Blue's address in the watch for «down» (steg 233, docs/planer/the-cold-blue.md, 11.12.2026): thecoldbluegame.com is the
-- same edition on its own domain and its own certificate (tools/server/Caddyfile), so it can be down while detstorebla.no is up (the
-- certificate not renewed, the DNS changed at the registrar). Only a row added; uptime_tick (20261110190000_err_kanal_uptime.sql) asks
-- every site in the table, and a second run changes nothing.
insert into public.uptime (site, url, label, test, ok_below) values
  ('com', 'https://thecoldbluegame.com/version.json', 'thecoldbluegame.com', false, 300)
on conflict (site) do nothing;
