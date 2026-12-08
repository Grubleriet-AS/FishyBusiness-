-- The leaderboards counted once a minute, not once a call (K2 in docs/planer/database-last.md; Jonas 06.12.2026, after the database ran out
-- of memory and went to Medium: «vi må se om vi kan gjøre noe for å redusere mengde compute som trengs», and his choice V3 A the same
-- day: the list the others see may be up to a minute old).
--
-- top_list counted the whole list on every call: every player looked up for the guest and the marks, every landing of the week or the
-- month summed, and for the list in total two looks into landings for each of a thousand accounts. Measured in production 06.12.2026:
-- 41 calls a minute, 155 ms and 65 000 block look-ups a call, 19 % of the time the database spent on statements. The game asks by itself
-- at every sale (ui/08-actions.js), in the week's card (ui/05i-ukas.js) and at the pub, so a few lists take nearly every call.
--
-- Now the rows of a list, as every registered and unmarked player sees them, are kept in top_cache for each list (the week or the month
-- and the group; in total; the sea time), and counted again when a call finds them older than top_cfg.ttl_s (60 s; 0 counts at every
-- call, as before). One call counts at a time (an advisory lock on the list); the others read the rows that stand. The caller's own
-- row is always counted now, from the caller's own landings alone, and takes the place of the kept one: a sale shows in one's own place
-- at once, and a guest or a marked account still sees itself. The signature, the answer and every rule (the caps of a row, the marks,
-- the guest) are as they stood in 20261130120000_cheat_shared.sql; top_base holds the counting, once for all and once for one player.
--
-- The tables are unlogged: they are counted again from landings whenever they are empty, and nothing of them needs to survive a crash
-- or be written to the WAL. top_list goes from stable to volatile (it writes the kept rows); the game calls it with POST.
-- Only additions and one body: two tables, the switch, one new function, the body of top_list. Safe to run again.

create unlogged table if not exists public.top_cache (
  key text not null, player_id text not null,
  kg double precision, kr double precision, fs real, boat text, company text, port text,
  primary key (key, player_id));
alter table public.top_cache enable row level security;
create unlogged table if not exists public.top_keys (key text primary key, at timestamptz not null);
alter table public.top_keys enable row level security;
create table if not exists public.top_cfg (one boolean primary key default true check (one), ttl_s int not null default 60 check (ttl_s between 0 and 3600));
alter table public.top_cfg enable row level security;
insert into public.top_cfg (one) values (true) on conflict (one) do nothing;
revoke all on public.top_cache, public.top_keys, public.top_cfg from public, anon, authenticated;

-- The rows a list is ranked from. who_ null: every registered player without an open mark (with the switch cheat_on), what all the
-- others see. who_ given: that player alone, marked or guest or not, found by the player's own rows. kind_ is 'kg' (the week w_, or the
-- month [h0_, h1_) when both are given, in the group grp_; kg and kr of it), 'tot' (all landed since the start) or 'fs' (the sea time).
-- The two branches of a kind count a row the same way; tests/sqltest.py holds one against the other.
create or replace function public.top_base(kind_ text, grp_ text, w_ int, h0_ double precision, h1_ double precision, who_ text default null)
returns table (player_id text, kg double precision, kr double precision, fs real, boat text, company text, port text)
language plpgsql stable security definer set search_path = public as $$
declare co_ boolean := cheat_on(); mo_ boolean := h0_ is not null and h1_ is not null;
  lo_ double precision := case when mo_ then h0_ else w_ * 168.0 end; hi_ double precision := case when mo_ then h1_ else (w_ + 1) * 168.0 end;
begin
  if kind_ = 'fs' then
    if who_ is not null then
      return query select pl.id, null::double precision, null::double precision, pl.fs, null::text, null::text, null::text
        from players pl where pl.id = who_ and pl.fs > 0;
    else
      return query select pl.id, null::double precision, null::double precision, pl.fs, null::text, null::text, null::text
        from players pl where pl.fs > 0 and not pl.guest and not (co_ and exists (select 1 from cheat_flags cf where cf.player_id = pl.id and cf.cleared_at is null));
    end if;
  elsif kind_ = 'tot' then
    if who_ is not null then
      return query select pt.player_id, pt.kg, pt.kr, null::real,
          (select x.boat from landings x where x.player_id = pt.player_id order by x.id desc limit 1),
          (select x.company from landings x where x.player_id = pt.player_id and x.company <> '' order by x.id desc limit 1), null::text
        from player_tot pt where pt.player_id = who_ and exists (select 1 from players pl where pl.id = who_);
    else
      return query select pt.player_id, pt.kg, pt.kr, null::real,
          (select x.boat from landings x where x.player_id = pt.player_id order by x.id desc limit 1),
          (select x.company from landings x where x.player_id = pt.player_id and x.company <> '' order by x.id desc limit 1), null::text
        from player_tot pt
        where exists (select 1 from players pl where pl.id = pt.player_id and not pl.guest)
          and not (co_ and exists (select 1 from cheat_flags cf where cf.player_id = pt.player_id and cf.cleared_at is null));
    end if;
  else
    if who_ is not null then
      return query
        with l as (select x.* from landings x where x.player_id = who_ and (grp_ = 'all' or x.acc = grp_) and x.gh >= lo_ and x.gh < hi_
                     and exists (select 1 from players pl where pl.id = who_)),
        t as (select l.player_id, sum(coalesce(l.kgc, least(l.kg, land_cap(l.acc))))::double precision kg,
                     sum(case when l.kgc is null then least(l.kr, land_cap(l.acc) * 1000) else l.kr end)::double precision kr,
                     (array_agg(l.boat order by l.id desc))[1] boat, (array_agg(l.company order by l.id desc) filter (where l.company <> ''))[1] company from l group by l.player_id),
        pt as (select distinct on (a.player_id) a.player_id, a.port from (select l.player_id, l.port, sum(l.kg) s from l group by l.player_id, l.port) a order by a.player_id, a.s desc)
        select t.player_id, t.kg, t.kr, null::real, t.boat, t.company, pt.port from t left join pt on pt.player_id = t.player_id;
    else
      return query
        with l as (select x.* from landings x where (grp_ = 'all' or x.acc = grp_) and x.gh >= lo_ and x.gh < hi_
                     and exists (select 1 from players pl where pl.id = x.player_id and not pl.guest)
                     and not (co_ and exists (select 1 from cheat_flags cf where cf.player_id = x.player_id and cf.cleared_at is null))),
        t as (select l.player_id, sum(coalesce(l.kgc, least(l.kg, land_cap(l.acc))))::double precision kg,
                     sum(case when l.kgc is null then least(l.kr, land_cap(l.acc) * 1000) else l.kr end)::double precision kr,
                     (array_agg(l.boat order by l.id desc))[1] boat, (array_agg(l.company order by l.id desc) filter (where l.company <> ''))[1] company from l group by l.player_id),
        pt as (select distinct on (a.player_id) a.player_id, a.port from (select l.player_id, l.port, sum(l.kg) s from l group by l.player_id, l.port) a order by a.player_id, a.s desc)
        select t.player_id, t.kg, t.kr, null::real, t.boat, t.company, pt.port from t left join pt on pt.player_id = t.player_id;
    end if;
  end if;
end $$;
revoke all on function public.top_base(text, text, int, double precision, double precision, text) from public, anon, authenticated;

create or replace function public.top_list(kind text, w int default 0, grp text default 'all', off int default 0, n int default 20,
  h0 double precision default null, h1 double precision default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare p text := pid(); k text := case when top_list.kind in ('kr', 'tot', 'tkg', 'fs') then top_list.kind else 'kg' end;
  mo boolean := top_list.h0 is not null and top_list.h1 is not null;
  g text := case when top_list.grp in ('open', 'lukket') then top_list.grp else 'all' end;
  bk text; ck text; ts timestamptz; ttl int; got boolean;
begin
  if p is null then raise exception 'not signed in'; end if;
  off := least(greatest(coalesce(top_list.off, 0), 0), 100000); n := least(greatest(coalesce(top_list.n, 20), 1), 100);
  if mo and k in ('kg', 'kr') and (h0 <> h0 or h1 <> h1 or abs(h0) > 1e7 or h1 <= h0 or h1 - h0 > 32 * 24) then raise exception 'bad month'; end if;
  if k in ('kg', 'kr') and not mo and (w is null or w < 0 or w > 100000) then raise exception 'bad week'; end if;
  -- the list the rows are kept under: kg and kr of a week or a month in a group are one list ranked two ways, as tot and tkg are
  bk := case when k in ('tot', 'tkg') then 'tot' when k = 'fs' then 'fs' else 'kg' end;
  ck := case when bk <> 'kg' then bk else 'kg|' || g || '|' || case when mo then 'm' || h0::text || '|' || h1::text else 'w' || w::text end end;
  ttl := coalesce((select c.ttl_s from top_cfg c), 60);
  select tk.at into ts from top_keys tk where tk.key = ck;
  if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
    -- (a list never counted waits for the one counting it; one that is only old is read as it stands while another call counts it)
    if ts is null then perform pg_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); got := true;
    else got := pg_try_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); end if;
    if got then
      select tk.at into ts from top_keys tk where tk.key = ck;
      if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
        delete from top_cache tc where tc.key = ck;
        insert into top_cache (key, player_id, kg, kr, fs, boat, company, port)
          select ck, b.player_id, b.kg, b.kr, b.fs, b.boat, b.company, b.port from top_base(bk, g, w, h0, h1) b;
        insert into top_keys (key, at) values (ck, clock_timestamp()) on conflict (key) do update set at = excluded.at;
        -- (the lists nobody has asked for in a day are taken away, by one call at a time)
        if pg_try_advisory_xact_lock(hashtextextended('top_list|sweep', 0)) then
          delete from top_cache tc using top_keys tk where tk.key = tc.key and tk.at < now() - interval '1 day';
          delete from top_keys tk where tk.at < now() - interval '1 day';
        end if;
      end if;
    end if;
  end if;
  -- 'fs': the registered players by the server's sea time (players.fs, capped in pos_put), the level in years as fsOf counts it. Only the
  -- level: the skills are the player's own, and haill is never in it. A guest sees only themselves (rank among the registered), as above.
  if k = 'fs' then
    return (
      with c as (select tc.player_id, tc.fs from top_cache tc where tc.key = ck and tc.player_id <> p
                 union all select b.player_id, b.fs from top_base(bk, g, w, h0, h1, p) b),
      r as (select c.player_id, c.fs, rank() over (order by c.fs desc) rk from c)
      select jsonb_build_object(
        'kind', k, 'grp', 'all',
        'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'y', fs_years(a.fs), 'me', player_id = p,
                            'boat', coalesce((select x.boat from landings x where x.player_id = a.player_id order by x.id desc limit 1), ''),
                            'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                            'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), '')) order by rk, a.player_id)
                          from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
        'off', off,
        'mine', (select jsonb_build_object('rank', rk, 'y', fs_years(fs)) from r where player_id = p),
        'n', (select count(*) from r)));
  end if;
  return (
    with c as (select tc.player_id, tc.kg, tc.kr, tc.boat, tc.company, tc.port from top_cache tc where tc.key = ck and tc.player_id <> p
               union all select b.player_id, b.kg, b.kr, b.boat, b.company, b.port from top_base(bk, g, w, h0, h1, p) b),
    r as (select c.*, rank() over (order by case when k in ('kg', 'tkg') then c.kg else c.kr end desc) rk from c)
    select jsonb_build_object(
      'kind', k, 'grp', g,
      'rows', coalesce((select jsonb_agg((jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'boat', coalesce(boat, ''),
                          'company', coalesce(company, ''), 'port', port,
                          'kg', round(kg::numeric), 'kr', round(kr::numeric), 'me', player_id = p,
                          'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                          'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), ''))
                          || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = a.player_id)) else '{}'::jsonb end) order by rk, a.player_id)
                        from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
      'off', off,
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric), 'kr', round(kr::numeric))
                     || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = p)) else '{}'::jsonb end from r where player_id = p),
      'n', (select count(*) from c)));
end $$;
revoke all on function public.top_list(text, int, text, int, int, double precision, double precision) from public, anon, authenticated;
grant execute on function public.top_list(text, int, text, int, int, double precision, double precision) to authenticated;
