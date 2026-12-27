-- Two lookups of the fiskarlag made lighter (issue #1086). Only an index and a body: no signature, no answer and no data changed, and
-- safe to run twice.
--
-- 1. The fiskarlag a boat on the chart belongs to (lag2_of, 20261208030000_lag2_liga.sql) is asked by the boats' public hash, the first
--    ten hex of md5('dsb' || player_id), as players_hid answers it on players (20261116120000_lansering.sql). lag2_members had no index
--    for the expression, so every call worked out the hash for every member of every lag. Measured on a local PostgreSQL 15 with 20 000
--    made-up members and 50 hashes: 68.7 ms without the index, 0.8 ms with it.
create index if not exists lag2_members_hid on public.lag2_members ((left(md5('dsb' || player_id), 10)));

-- 2. The list of lag to join (lag2_find, 20261207200000_lag2.sql) as it stood, with when each member was last seen worked out once a
--    member instead of twice (lag2_seen in both counts). The join gives what lag2_seen gives: every member has its row in players
--    (lag2_members.player_id references it) and presence has one row at the most for each player. Measured on the same made-up data
--    with 1 000 lag: the list without a search word from 142-172 ms to 18-24 ms, and the same answer, row for row, as the old body for
--    six searches (none, empty, «nr 1», «NR 12 », a word with no hit, «laget»), with closed and asking lag and members at the edges.
create or replace function public.lag2_find(p_q text default null) returns jsonb
language sql stable security definer set search_path = public as $$
  with me as (select (select d.reg from landings d where d.player_id = pid() and d.at > now() - interval '14 days' and coalesce(d.reg, '') <> ''
                       group by d.reg order by sum(d.kg) desc limit 1) as reg),
       c as (select g.id, g.name, g.col, g.mode, g.lang, g.reg, count(*)::int as rows_,
                    (count(*) filter (where s.seen > now() - interval '7 days'))::int as act,
                    (count(*) filter (where s.seen > now() - interval '30 days'))::int as n
               from lag2 g join lag2_members m on m.lag = g.id
               join players pl on pl.id = m.player_id left join presence pr on pr.player_id = m.player_id
               cross join lateral (select greatest(pl.last_seen, coalesce(pr.at, pl.last_seen)) as seen) s
              where g.mode <> 'closed' and (coalesce(p_q, '') = '' or position(lower(btrim(p_q)) in lower(g.name)) > 0)
              group by g.id)
  select coalesce(jsonb_agg(x.j), '[]'::jsonb) from (
    select jsonb_build_object('id', c.id, 'name', c.name, 'col', c.col, 'mode', c.mode, 'lang', c.lang, 'n', c.n, 'act', c.act, 'reg', c.reg,
                              'near', c.reg is not null and c.reg = (select reg from me)) as j
      from c where c.n < 30 and c.rows_ < 100
     order by (c.reg is not null and c.reg = (select reg from me)) desc, c.act desc, c.n desc, c.id limit 30) x
$$;
