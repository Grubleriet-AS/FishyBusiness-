-- Less data out of Supabase (egress), 15.12.2026 (Jonas: "Starter å få litt problemer på supabase"; the Pro plan's 250 GB were passed
-- on 15.12 with 286 GB, some 35 GB a day since 11.12). Two changes, both expansion only:
--
-- 1. audit_next: a save is read again at most every 30 minutes per account (every 5 with an open 'bok' mark). Since the audit went to
--    every minute (20261210200000_save_audit_minutt.sql) the function read the whole save (some 230 KB for an active player) after every
--    save the game made: 127 000 reads, about 29 GB, in the 24 hours to 15.12 17:00. A new account, and one never read, go at once, as
--    before; the newest save is always read in the end, since the rev still differs when the 30 minutes have passed.
--
-- 2. pos_world2: the same boats as pos_world, each as an array in a fixed order instead of an object with its keys (14.5 KB instead of
--    26 KB for 129 boats; pos_world came 280 000 times a day). The game reads it with pos_world as the fallback (ui/10h-world.js
--    worldTick, PW2_KEYS); pos_world itself stays for the versions already out.

create or replace function public.audit_next(n int default 8) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('p', x.player_id, 'rev', x.rev, 'at', x.updated_at, 'data', x.data)), '[]'::jsonb) from (
    select s.player_id, s.rev, s.updated_at, s.data from saves s left join save_audit a on a.player_id = s.player_id
     where s.data is not null and (a.player_id is null or (a.rev is distinct from s.rev
       and a.at < now() - case when exists (select 1 from cheat_flags f where f.player_id = s.player_id and f.kind = 'bok' and f.cleared_at is null)
                               then interval '5 minutes' else interval '30 minutes' end))
     order by exists (select 1 from cheat_flags f where f.player_id = s.player_id and f.kind = 'bok' and f.cleared_at is null) desc, a.at asc nulls first
     limit least(greatest(coalesce(n, 8), 1), 40)) x $$;
revoke all on function public.audit_next(int) from public, anon, authenticated;
grant execute on function public.audit_next(int) to service_role;

-- the order of the array (keep in step with PW2_KEYS in ui/10h-world.js):
-- id, boat, vtype, x, y, hd, v, st, liv, lk, ck, rt, user, fs, age
create or replace function public.pos_world2(x real, y real, r real default 25) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_array(left(md5('dsb' || q.player_id), 10), case when q.bbad or (q.bbad is null and boat_bad(q.boat)) then '' else q.boat end,
           q.vtype, q.x, q.y, q.hd, q.v, q.st,
           case when q.d <= least(greatest(pos_world2.r, 1), 80) ^ 2 then q.liv else '' end,
           case when q.d <= least(greatest(pos_world2.r, 1), 80) ^ 2 then q.lk else '' end,
           case when q.d <= least(greatest(pos_world2.r, 1), 80) ^ 2 then q.ck else '' end,
           case when q.d <= least(greatest(pos_world2.r, 1), 80) ^ 2 then q.rt else '' end,
           coalesce(q.uname, ''), round(q.pfs::numeric),
           round(extract(epoch from (now() - q.at))::numeric, 1)) order by q.d), '[]'::jsonb)
    from (select pr.*, bn.bad as bbad, pl.fs as pfs, nm.name as uname, (pr.x - pos_world2.x) ^ 2 + (pr.y - pos_world2.y) ^ 2 as d
          from presence pr join players pl on pl.id = pr.player_id left join names nm on nm.player_id = pr.player_id and nm.removed_at is null left join boat_names bn on bn.name = pr.boat
          where pr.player_id is distinct from pid() and not pl.guest and pr.at > now() - interval '2 minutes'
          order by d limit 300) q
$$;
revoke all on function public.pos_world2(real, real, real) from public, anon;
grant execute on function public.pos_world2(real, real, real) to authenticated;
