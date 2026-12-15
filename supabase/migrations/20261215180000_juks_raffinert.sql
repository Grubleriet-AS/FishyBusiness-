-- The cheat check refined from what it marked (15.12.2026, Jonas' økt: «Ta en gjennomgang på om juksefilteret kan raffineres mer
-- basert på dataen vi har nå», then «Ja, fiks det du må fikse»; docs/systemer/skyen-og-felles-verden.md, «Juksefilteret raffinert»).
-- What the marks of 30.11–15.12.2026 showed, and what this file does about each:
--
--   1. The savings and the tax account. The audit of the books (20261130150000_bokrevisjon.sql) reads the cash and its chain only.
--      11.12.2026 an account's savings rose from 1.6 to 6.1 million in under a minute with the cash untouched; the audit read the save
--      whole, and only the check of the kroner saw it (it lets 300 000 kr a day pass). Every krone into or out of the two accounts is
--      booked (bankMove, taxPay, the interest), so the function save-audit now also answers bdrift: what they hold plus what is booked
--      to them, 0 for a game that began with the books. audit_done holds it as it holds the drift: a rise since the last whole save is
--      a breach (a mark 'bok', set back with the switch on, as before). The first read of an account has nothing to stand against: a
--      bank drift there, in a save whose cash drift says its books are whole from the start, is written to cheat_shadow ('bank0') for
--      the admin to judge, not marked, until it has been seen on real saves (the first reading after the function goes out reads
--      every account once)
--   2. A game played before the account was made. 09.12.2026 an account made at 17:29:01 sent 14 landings of up to a hold each eight
--      seconds later: a game played before registering, its queue sent at once. The bucket starts the account with 8 holds, so it was
--      marked. In the account's first hour, a landing no bigger than a hold is taken while the account has landed no more than 80
--      holds in all; one landing bigger than a hold is marked as before, and the catch is held against the landings as before
--   3. The evidence was gone. The catch reported (catches) is kept four days, so a mark on the landings older than that could not be
--      judged. catch_day keeps the kilos landed and reported per account and day for 30 days, filled every hour (catch_day_tick)
--   4. The catch's slack. The landings of four days may be three times the catch reported plus six holds: for a sjark (6 500 kg)
--      39 tonnes with no catch at all. On 684 accounts 15.12.2026, 99 % landed less than twice what they reported. A stricter rule,
--      three times the catch plus 3 tonnes per vessel, runs beside it in the shadow (cheat_shadow 'land3t'): written, never marked,
--      never keeping anyone out or telling anyone, so its hits can be read for two weeks before anyone decides to use it
--   5. The admin's list of what waits for a person (admin_juks_todo): the open marks with the evidence behind each (the audit's
--      numbers, when the account was made and first landed, the 30 days of kilos), the shadow's hits and the proposals to close.
--      The page judges each (src/admin/visning/vurdering.js) and shows the judgement with its reason; a person still decides
--
-- Only additions: two tables, a column, new functions, and three functions replaced with the same signatures (audit_done, bok_cleared,
-- cheat_land), each doing what it did before and the new on top. Safe to run twice.

alter table public.save_audit add column if not exists bdrift bigint;   -- (the bank drift of the last whole save, as drift is the cash's)

create table if not exists public.cheat_shadow (
  player_id text not null references public.players (id) on delete cascade,
  kind text not null check (kind in ('bank0', 'land3t')),
  over bigint not null default 0, n int not null default 1, data jsonb not null default '{}'::jsonb,
  at timestamptz not null default now(), last_at timestamptz not null default now(), seen_at timestamptz,
  primary key (player_id, kind));
create table if not exists public.catch_day (
  player_id text not null references public.players (id) on delete cascade,
  d date not null, land_kg real not null default 0, catch_kg real not null default 0,
  primary key (player_id, d));
alter table public.cheat_shadow enable row level security;
alter table public.catch_day enable row level security;
revoke all on public.cheat_shadow, public.catch_day from public, anon, authenticated;

-- ---------- 1. the audit's answer, with the bank drift (as 20261201150000_nullstill_ren.sql had it, and the bank on top) ----------
create or replace function public.audit_done(p text, rv bigint, at_ timestamptz, res jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare a save_audit; nr record; reset boolean := false; nb int; d1 bigint; rise bigint := 0; bad boolean; sg text; did text := null; sc save_clean; bk boolean; brs jsonb; up bigint;
  bd1 bigint; brise bigint := 0;
  -- (the bank's slack: bankMove moves the øre of a capped deposit or a withdrawal but books whole kroner, so an honest game creeps by up
  -- to 50 øre a move; 1 000 kr is thousands of such moves, and what was written into the savings 11.12.2026 was millions)
  btol constant bigint := 1000;
  num constant text := '^-?[0-9]{1,15}$';
begin
  if not exists (select 1 from saves s where s.player_id = p) then return jsonb_build_object('ok', false); end if;
  select * into a from save_audit x where x.player_id = p;
  -- a save the function could not read (not the format, too large, a number no account can hold): noted, nothing follows
  if coalesce((res ->> 'ok')::boolean, false) is not true or coalesce(res ->> 'drift', '') !~ num then
    insert into save_audit (player_id, rev, at, last) values (p, rv, now(), res) on conflict (player_id) do update set rev = excluded.rev, at = now(), last = excluded.last;
    return jsonb_build_object('ok', true, 'read', false);
  end if;
  d1 := (res ->> 'drift')::bigint; bk := coalesce((res ->> 'books')::boolean, false);
  -- (the bank drift: null from a function from before it, and then nothing about the bank is held or changed)
  bd1 := case when coalesce(res ->> 'bdrift', '') ~ num then (res ->> 'bdrift')::bigint end;
  -- the account set back by the admin (fixes 'nullstill', core resetApply): the breaks from before it are taken as seen (the game's
  -- clock then, result.t), and when it was done after the last read, the drift starts afresh from this read
  select f.done_at, case when (f.result ->> 't') ~ '^[0-9]{1,12}(\.[0-9]+)?$' then (f.result ->> 't')::double precision end t into nr
    from fixes f where f.player_id = p and f.kind = 'nullstill' and f.done_at is not null and coalesce((f.result ->> 'ok')::boolean, false) order by f.done_at desc limit 1;
  reset := nr.done_at is not null and nr.done_at > coalesce(a.at, '-infinity'::timestamptz);
  -- the breaks the admin has taken as they are («Fjern merket») are not read again: a break is known by its size (its place in the chain moves with every posting)
  select coalesce(jsonb_agg(b), '[]'::jsonb), coalesce(sum(greatest((b ->> 'jump')::bigint, 0)), 0) into brs, up
    from jsonb_array_elements(case when jsonb_typeof(res -> 'breaks') = 'array' then res -> 'breaks' else '[]'::jsonb end) b
   where coalesce(b ->> 'jump', '') ~ num and not coalesce(a.accept, '[]'::jsonb) @> jsonb_build_array((b ->> 'jump'))
     and not (nr.t is not null and coalesce(b ->> 't', '') ~ '^[0-9]{1,12}(\.[0-9]+)?$' and (b ->> 't')::double precision <= nr.t);
  nb := jsonb_array_length(brs);
  -- the drift is held against the last whole save's only between two saves that both have the books (a save from before them gets
  -- its sums when it is first loaded, bookMigrate, and its drift moves then), and a drift of a new game's is never a rise
  if not reset and a.drift is not null and coalesce(a.books, false) and bk and abs(d1 - bok_start()) > 2 then rise := d1 - a.drift; end if;
  -- the bank drift likewise: held against the last whole save's, and a new game's (0) is never a rise
  if not reset and bd1 is not null and a.bdrift is not null and coalesce(a.books, false) and bk and abs(bd1) > btol then brise := bd1 - a.bdrift; end if;
  -- the first read of the bank: nothing to stand against. Books whole from the start (the cash drift is a new game's) and money in
  -- the savings or the tax account that was never booked there: to the shadow for a person to judge, no mark (point 1 above)
  if a.bdrift is null and bd1 is not null and bk and abs(d1 - bok_start()) <= 2 and abs(bd1) > btol and nb = 0 then
    insert into cheat_shadow (player_id, kind, over, data) values (p, 'bank0', abs(bd1), jsonb_build_object('bdrift', bd1, 'bank', res -> 'bank', 'drift', d1, 'cash', res -> 'cash'))
      on conflict (player_id, kind) do update set over = excluded.over, data = excluded.data, n = cheat_shadow.n + 1, last_at = now();
  end if;
  bad := nb > 0 or rise > 2 or brise > btol;
  if not bad then
    -- (within the two kroner the drift read first stands, so the slack cannot be used again with every save)
    insert into save_audit (player_id, rev, drift, bdrift, books, at, clean_at, sig, last) values (p, rv, d1, bd1, bk, now(), at_, null, null)
      on conflict (player_id) do update set rev = excluded.rev, at = now(), sig = null, last = null, books = excluded.books,
        drift = case when not reset and save_audit.drift is not null and coalesce(save_audit.books, false) and excluded.books and excluded.drift between save_audit.drift and save_audit.drift + 2 then save_audit.drift else excluded.drift end,
        bdrift = case when excluded.bdrift is null then save_audit.bdrift
                      when not reset and save_audit.bdrift is not null and coalesce(save_audit.books, false) and excluded.books and excluded.bdrift between save_audit.bdrift and save_audit.bdrift + btol then save_audit.bdrift
                      else excluded.bdrift end,
        -- (the save the server itself put back is no news: only a save the game has made counts as read whole from then on)
        clean_at = case when exists (select 1 from save_clean c where c.player_id = p and c.done_at is null and rv <= c.rev) then save_audit.clean_at else excluded.clean_at end;
    -- the first whole save after the admin set the account back is kept (save_keep keeps one in 30 minutes, so the one before could be
    -- the written-in state), and is what a later breach is set back to: clean_at at the time it was kept
    if reset then
      perform save_keep(p, s.data, s.saved_at, s.game_t, s.summary, true) from saves s where s.player_id = p;
      update save_audit set clean_at = now() where player_id = p;
      update cheat_flags set cleared_at = now() where player_id = p and kind in ('bok', 'cash') and cleared_at is null;
      delete from cheat_cash where player_id = p;
    end if;
    -- an account that was set back, and whose game has saved a whole save since, is in again; the row the game was told with is closed
    select * into sc from save_clean c where c.player_id = p and c.done_at is null;
    if sc.player_id is not null and rv > coalesce(sc.rev, 0) then
      update save_clean set done_at = now() where player_id = p;
      update cheat_flags set cleared_at = now() where player_id = p and kind = 'bok' and cleared_at is null;
      update fixes set done_at = now(), result = coalesce(result, '{"by":"audit"}'::jsonb) where player_id = p and kind = 'tilbake' and done_at is null and revoked_at is null;
    end if;
    return jsonb_build_object('ok', true, 'whole', true);
  end if;
  -- the same breach read again (the switch off, or the game wrote it back) is not a new one
  sg := md5((select coalesce(string_agg((b ->> 'jump'), ',' order by b ->> 'jump'), '') from jsonb_array_elements(brs) b) || '|' || case when rise > 2 then d1::text else '' end
            || case when brise > btol then '|b' || bd1::text else '' end);
  if a.sig is distinct from sg or not exists (select 1 from cheat_flags f where f.player_id = p and f.kind = 'bok' and f.cleared_at is null) then
    perform cheat_flag(p, 'bok', greatest(up, rise, brise, 0), jsonb_build_object('v', 1, 'n', nb, 'drift0', a.drift, 'drift1', d1, 'cash', res -> 'cash',
      'bdrift0', a.bdrift, 'bdrift1', bd1, 'bank', res -> 'bank',
      'breaks', (select coalesce(jsonb_agg(b), '[]'::jsonb) from (select b from jsonb_array_elements(brs) b limit 6) q)));
  end if;
  insert into save_audit (player_id, rev, at, sig, last) values (p, rv, now(), sg, jsonb_build_object('breaks', brs, 'drift', d1, 'books', bk, 'bdrift', bd1))
    on conflict (player_id) do update set rev = excluded.rev, at = now(), sig = excluded.sig, last = excluded.last;
  if bok_on() then
    did := bok_restore(p);
    update cheat_flags set data = data || jsonb_build_object('restore', did) where player_id = p and kind = 'bok' and cleared_at is null;
  end if;
  return jsonb_build_object('ok', true, 'whole', false, 'restore', did);
end $$;

-- «Fjern merket» on a mark 'bok' takes the account as it is: the breaks and the cash drift as before, and now the bank drift read
-- with the breach as the one to stand against (left null, the next read would be a first one, and the shadow would see it again)
create or replace function public.bok_cleared() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.kind = 'bok' and new.cleared_at is not null and old.cleared_at is null and not exists (select 1 from save_clean c where c.player_id = new.player_id and c.done_at > now() - interval '5 seconds') then
    update save_audit a set drift = null, books = null, sig = null, rev = null,
      bdrift = coalesce(case when coalesce(a.last ->> 'bdrift', '') ~ '^-?[0-9]{1,15}$' then (a.last ->> 'bdrift')::bigint end, a.bdrift),
      accept = (select coalesce(jsonb_agg(distinct k), '[]'::jsonb) from (
        select k from jsonb_array_elements(coalesce(a.accept, '[]'::jsonb)) k
        union all select to_jsonb((b ->> 'jump')) from jsonb_array_elements(case when jsonb_typeof(a.last -> 'breaks') = 'array' then a.last -> 'breaks' else '[]'::jsonb end) b) q)
     where a.player_id = new.player_id;
  end if;
  return null;
end $$;

-- ---------- 2 and 4. the landings (as 20261110160000_cheat_flags.sql had it, with the first hour and the shadow on top) ----------
create or replace function public.cheat_land(p text, kg double precision) returns void
language plpgsql security definer set search_path = public as $$
declare cap double precision; b cheat_bucket; have double precision; need double precision; lprev double precision; c4 double precision; last_l timestamptz; born timestamptz; clr timestamptz;
  fl int; l_all double precision;
begin
  if kg is null or not (kg > 0) then return; end if;
  select greatest(coalesce((select v.hold from cheat_vt v where v.vtype = pr.vtype), 0), coalesce((select v.hold from cheat_vt v where v.vtype = s.summary ->> 'type'), 0), 500)
           * least(greatest(coalesce(nullif(s.summary ->> 'fleet', '')::int, 1), 1), 40),
         case when coalesce(nullif(s.summary ->> 'fleet', '')::int, 1) > 1 then coalesce(pl.fleet_value, 0) * 0.0085 else 0 end, pl.created_at,
         least(greatest(coalesce(nullif(s.summary ->> 'fleet', '')::int, 1), 1), 40)
    into cap, need, born, fl
    from players pl left join presence pr on pr.player_id = pl.id left join saves s on s.player_id = pl.id where pl.id = p;
  cap := greatest(coalesce(cap, 500), coalesce(need, 0), 500); fl := coalesce(fl, 1);
  select * into b from cheat_bucket c where c.player_id = p for update;
  if found then have := least(8 + 21 * 24, b.holds + extract(epoch from (now() - b.at)) / 3600.0);
  else
    select max(l.at) into last_l from landings l where l.player_id = p;
    have := 8 + least(21 * 24, greatest(extract(epoch from (now() - coalesce(last_l, born, now()))) / 3600.0, 0));
  end if;
  need := kg / cap;
  -- (15.12.2026) the account's first hour: a game played before the account was made sends its landings at once. Each no bigger than
  -- a hold is a trip that can have been made, up to 30 holds in all (a game played on for days without the account is marked as before, and «Til avgjørelse» judges it); a landing bigger than a hold is marked as before
  if need > have and kg <= cap and born > now() - interval '1 hour' then
    select coalesce(sum(l.kg), 0) into l_all from landings l where l.player_id = p;
    if l_all + kg <= 30 * cap then have := need; end if;
  end if;
  if need > have then
    perform cheat_flag(p, 'land', round((need - have) * cap)::bigint, jsonb_build_object('why', 'fleet', 'kg', round(kg), 'hold', round(cap), 'had', round(have::numeric, 2)));
    have := 0;
  else have := have - need; end if;
  insert into cheat_bucket (player_id, holds, at) values (p, have, now()) on conflict (player_id) do update set holds = excluded.holds, at = excluded.at;
  select max(f.cleared_at) into clr from cheat_flags f where f.player_id = p and f.kind = 'land';
  select coalesce(sum(l.kg), 0) into lprev from landings l where l.player_id = p and l.at > greatest(now() - interval '4 days', coalesce(clr, '-infinity'::timestamptz))
     and l.at < now() - interval '1 hour' and not exists (select 1 from cheat_sp s where s.sp = l.sp and s.nocatch);
  if lprev > least(6 * cap, 3000.0 * fl) then
    select coalesce(sum(c.kg), 0) into c4 from catches c where c.player_id = p and c.at > now() - interval '4 days';
    if lprev > 6 * cap and lprev > 3 * c4 + 6 * cap then
      perform cheat_flag(p, 'land', round(lprev - 3 * c4 - 6 * cap)::bigint, jsonb_build_object('why', 'catch', 'landed4d', round(lprev), 'caught4d', round(c4), 'hold', round(cap)));
    end if;
    -- (point 4: the stricter rule in the shadow; written only, never a mark)
    if lprev > 3 * c4 + 3000.0 * fl then
      insert into cheat_shadow (player_id, kind, over, data) values (p, 'land3t', round(lprev - 3 * c4 - 3000.0 * fl)::bigint,
          jsonb_build_object('landed4d', round(lprev), 'caught4d', round(c4), 'fleet', fl, 'hold', round(cap)))
        on conflict (player_id, kind) do update set over = greatest(cheat_shadow.over, excluded.over), data = excluded.data, n = cheat_shadow.n + 1, last_at = now();
    end if;
  end if;
end $$;

-- ---------- 3. the kilos per account and day, kept 30 days ----------
-- (yesterday and today in Norway, worked out again from the rows every hour: the catch is kept four days, so both days are whole;
-- the species no catch is reported for are left out of the landings, as cheat_land leaves them out)
create or replace function public.catch_day_tick() returns int language plpgsql security definer set search_path = public as $$
declare d0 date := (now() at time zone 'Europe/Oslo')::date - 1; t0 timestamptz; n int;
begin
  t0 := d0::timestamp at time zone 'Europe/Oslo';
  insert into catch_day (player_id, d, land_kg, catch_kg)
  select x.player_id, x.d, sum(x.l), sum(x.c) from (
      select l.player_id, (l.at at time zone 'Europe/Oslo')::date d, l.kg::double precision l, 0::double precision c from landings l
       where l.at >= t0 and not exists (select 1 from cheat_sp s where s.sp = l.sp and s.nocatch)
      union all
      select c.player_id, (c.at at time zone 'Europe/Oslo')::date, 0, c.kg from catches c where c.at >= t0) x
   where exists (select 1 from players pl where pl.id = x.player_id)
   group by 1, 2
  on conflict (player_id, d) do update set land_kg = excluded.land_kg, catch_kg = excluded.catch_kg;
  get diagnostics n = row_count;
  delete from catch_day where d < (now() at time zone 'Europe/Oslo')::date - 30;
  delete from cheat_shadow where last_at < now() - interval '30 days';
  return n;
end $$;

-- ---------- 5. what waits for a person ----------
create or replace function public.admin_juks_todo() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare d30 date := (now() at time zone 'Europe/Oslo')::date - 30;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return jsonb_build_object('start', bok_start(),
    'marks', coalesce((select jsonb_agg(jsonb_build_object('id', f.id, 'who', left(md5('dsb' || f.player_id), 10),
        'name', coalesce((select nm.name from names nm where nm.player_id = f.player_id and nm.removed_at is null), ''),
        'boat', coalesce((select pr.boat from presence pr where pr.player_id = f.player_id), ''), 'guest', coalesce(pl.guest, false),
        'kind', f.kind, 'over', f.over, 'n', f.n, 'at', f.at, 'last', f.last_at, 'kept', f.kept_at, 'data', f.data,
        'others', (select coalesce(jsonb_agg(o.kind), '[]'::jsonb) from cheat_flags o where o.player_id = f.player_id and o.cleared_at is null and o.id <> f.id),
        'shadow', (select coalesce(jsonb_agg(s.kind), '[]'::jsonb) from cheat_shadow s where s.player_id = f.player_id),
        'audit', (select jsonb_build_object('drift', a.drift, 'bdrift', a.bdrift, 'books', a.books, 'clean_at', a.clean_at, 'at', a.at) from save_audit a where a.player_id = f.player_id),
        'created', pl.created_at, 'first_land', (select min(l.at) from landings l where l.player_id = f.player_id),
        'days', (select coalesce(jsonb_agg(jsonb_build_object('d', c.d, 'l', round(c.land_kg), 'c', round(c.catch_kg)) order by c.d), '[]'::jsonb) from catch_day c where c.player_id = f.player_id and c.d >= d30))
        order by f.last_at desc)
      from cheat_flags f left join players pl on pl.id = f.player_id where f.cleared_at is null and f.kind not in ('old', 'ban')), '[]'::jsonb),
    'shadow', coalesce((select jsonb_agg(jsonb_build_object('who', left(md5('dsb' || s.player_id), 10), 'kind', s.kind,
        'name', coalesce((select nm.name from names nm where nm.player_id = s.player_id and nm.removed_at is null), ''),
        'over', s.over, 'n', s.n, 'at', s.at, 'last', s.last_at, 'seen', s.seen_at, 'data', s.data,
        'marked', exists (select 1 from cheat_flags f where f.player_id = s.player_id and f.cleared_at is null and f.kind <> 'old'),
        'banned', exists (select 1 from bans b where b.player_id = s.player_id and b.status = 'aktiv'))
        order by s.last_at desc) from cheat_shadow s), '[]'::jsonb));
end $$;
-- the admin has looked at a shadow's hit: it stays in the list for the count, without asking again until it is hit again
create or replace function public.admin_shadow_seen(who text, k text) returns boolean language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update cheat_shadow s set seen_at = now() where s.kind = k and left(md5('dsb' || s.player_id), 10) = who;
  get diagnostics n = row_count;
  return n > 0;
end $$;
-- (a hit after it was seen asks again)
create or replace function public.cheat_shadow_unseen() returns trigger language plpgsql set search_path = public as $$
begin
  if new.n > old.n then new.seen_at := null; end if;
  return new;
end $$;
drop trigger if exists cheat_shadow_unseen on public.cheat_shadow;
create trigger cheat_shadow_unseen before update of n on public.cheat_shadow for each row execute function public.cheat_shadow_unseen();

revoke all on function public.audit_done(text, bigint, timestamptz, jsonb), public.bok_cleared(), public.cheat_land(text, double precision), public.catch_day_tick(),
  public.admin_juks_todo(), public.admin_shadow_seen(text, text), public.cheat_shadow_unseen() from public, anon, authenticated;
grant execute on function public.admin_juks_todo(), public.admin_shadow_seen(text, text) to authenticated;
grant execute on function public.audit_done(text, bigint, timestamptz, jsonb) to service_role;

-- every hour; the first run fills yesterday and today
do $$ begin
  perform cron.unschedule('dsb-catch-day');
exception when others then null; end $$;
do $$ begin
  perform cron.schedule('dsb-catch-day', '23 * * * *', $c$ select public.catch_day_tick(); $c$);
exception when others then raise notice 'pg_cron is not enabled: the kilos per day are not kept';
end $$;
select public.catch_day_tick();
