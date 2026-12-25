-- The load on the database, by what the game calls (K1 in docs/planer/database-last.md, 25.12.2026). Read-only: the statistics Postgres
-- keeps of its own statements, never a save or a player. Run it twice, some ten minutes apart in an ordinary hour, and take the difference:
-- the numbers count from «siden». One row per call:
--   andel_tid   its share of the database's time, in per cent
--   per_min     calls a minute since «siden»
--   ms          milliseconds a call
--   wal_andel   its share of what the database wrote (WAL), in per cent
--   wal_kb      written per call
with s as (
  select coalesce(substring(query from '"public"\."([a-z0-9_]+)"\('), substring(query from 'public\.([a-z0-9_]+)\('), left(regexp_replace(query, '\s+', ' ', 'g'), 40)) as kall,
         calls, total_exec_time as ms, wal_bytes
  from pg_stat_statements
), g as (select kall, sum(calls) as calls, sum(ms) as ms, sum(wal_bytes) as wal from s group by 1),
t as (select sum(ms) as ms, sum(wal) as wal from g), i as (select stats_reset, extract(epoch from now() - stats_reset) / 60 as min from pg_stat_statements_info)
select g.kall, g.calls, round((100 * g.ms / nullif(t.ms, 0))::numeric, 1) as andel_tid, round((g.calls / i.min)::numeric, 1) as per_min,
       round((g.ms / nullif(g.calls, 0))::numeric, 1) as ms, round(100 * g.wal / nullif(t.wal, 0), 1) as wal_andel,
       round(g.wal / nullif(g.calls, 0) / 1024, 1) as wal_kb, i.stats_reset as siden, now() as naa
from g, t, i order by g.ms desc limit 15;
