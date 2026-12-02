-- Steg 180 U1 (01.12.2026, Jonas' økt; docs/planer/utestenging.md): two warnings, then the account is closed.
--
-- Jonas 01.12.2026, after the account that wrote 999 999 999 kr into its save 17 minutes after it was set back: «Burde vi innføre et
-- ban-system som gir spilleren opp til 2 advarseler og deretter banlyser e-postadressen eller noe sånt?», and «Sjekk opp det juridiske
-- og start arbeidet.»
--
-- What counts is a proof only: a mark of the kind 'bok' (20261130150000_bokrevisjon.sql, a break in the chain of balances or a drift
-- that rose), whatever its size. A new breach (a new mark, or another breach on the open mark: cheat_flag counts it in n) is one
-- warning (strikes), but only once the game has been told of the warnings before it (strikes.seen_at, set when the row 'tilbake' that
-- carried the number is done): what the player writes in before he has been told, is the same case. With bok_cfg off nothing is set
-- back and nobody is told, so there is never more than one warning. The same breach read again is not a new one (save_audit.sig), and
-- a mark the admin takes away as wrong («Fjern merket») takes its warning back. A warning counts for ban_cfg.strike_days.
--   warning 1 and 2   the save is set back as before (bok_restore), and the row 'tilbake' the game reads carries the number
--                     (fixes.data: strike, max), so the game can say «Advarsel 1 av 2»
--   the third proof   a proposal in bans ('forslag'). Closing an account has a legal effect (GDPR art. 22; players from 13 years):
--                     a person decides in /admin (admin_ban_set), unless the switch ban_cfg.auto is on (off)
--   closed ('aktiv')  the account cannot write what the world shares: the statement trigger ban_block on the tables the game writes
--                     refuses with 'banned' (save_put4 and every other function unchanged). Feedback (the appeal), errors, the
--                     player row and deleting the account still work. A mark 'ban' in cheat_flags keeps it out of the lists, and
--                     ban_state() tells the game why and when
-- The email's keyed hash (bans.email_hmac) is filled by U2 (the Edge Function, WorkOS); it is cleared when the ban ends.
-- bans has no foreign key to players: a closed account that is deleted keeps its row, so the email can be known again (U2).
-- Only additions: three tables, new functions, triggers, one more kind in cheat_flags' check, a daily cron job.

create table if not exists public.ban_cfg (
  id boolean primary key default true check (id),
  auto boolean not null default false,        -- off: the server proposes and a person closes
  max_strikes int not null default 2,         -- warnings before the proof that proposes closing
  strike_days int not null default 365,       -- how long a warning counts
  keep_days int not null default 730,         -- how long a closing (and the email's hash) stands
  from_at timestamptz default 'infinity');    -- warnings count from this (Jonas 01.12.2026: from the day the terms say it, U4;
                                              -- the admin sets it then with admin_ban_cfg). Until then the saves are set back as before
insert into public.ban_cfg (id) values (true) on conflict do nothing;

create table if not exists public.strikes (
  id bigint generated always as identity primary key,
  player_id text not null references public.players (id) on delete cascade,
  flag_id bigint, at timestamptz not null default now(), revoked_at timestamptz, note text,
  seen_at timestamptz);                       -- when the game was told (the row 'tilbake' with its number done)
create index if not exists strikes_player on public.strikes (player_id);

create table if not exists public.bans (
  id bigint generated always as identity primary key,
  player_id text not null,
  status text not null default 'forslag' check (status in ('forslag', 'aktiv', 'avvist', 'opphevet', 'utlopt')),
  reason jsonb not null default '{}'::jsonb,
  at timestamptz not null default now(), set_at timestamptz, set_by text, ended_at timestamptz, ended_by text, note text,
  email_hmac text);
create unique index if not exists bans_open on public.bans (player_id) where status in ('forslag', 'aktiv');
create index if not exists bans_hmac on public.bans (email_hmac) where email_hmac is not null;

alter table public.ban_cfg enable row level security;
alter table public.strikes enable row level security;
alter table public.bans enable row level security;
revoke all on public.ban_cfg, public.strikes, public.bans from public, anon, authenticated;

alter table public.cheat_flags drop constraint if exists cheat_flags_kind_check;
alter table public.cheat_flags add constraint cheat_flags_kind_check check (kind in ('cash', 'land', 'lop', 'old', 'bok', 'ban'));

create or replace function public.banned(p text) returns boolean language sql stable security definer set search_path = public as $$
  select p is not null and exists (select 1 from bans b where b.player_id = p and b.status = 'aktiv') $$;

-- the warnings that count now
create or replace function public.strikes_live(p text) returns int language sql stable security definer set search_path = public as $$
  select count(*)::int from strikes s, ban_cfg c
   where s.player_id = p and s.revoked_at is null and s.at > now() - make_interval(days => c.strike_days) and s.at >= coalesce(c.from_at, '-infinity'::timestamptz) $$;

-- a proposal set, by the admin or by the switch: the account is out of the lists from now on
create or replace function public.ban_activate(bid bigint, who text) returns boolean language plpgsql security definer set search_path = public as $$
declare b bans; l listings; hb bids;
begin
  update bans set status = 'aktiv', set_at = now(), set_by = who where id = bid and status = 'forslag' returning * into b;
  if b.id is null then return false; end if;
  if exists (select 1 from players x where x.id = b.player_id) then perform cheat_flag(b.player_id, 'ban', 0, jsonb_build_object('ban', b.id)); end if;
  -- nothing goes on to another account through the markets (Kystmegleren and the quota market share listings and bids): the account's
  -- open listings close as a listing without a seller does (listing_settle: the bid held is given back to the bidder), and its own bids
  -- held are given back, the listing's top then the highest bid still held
  for l in select * from listings x where x.seller = b.player_id and x.state = 'open' for update loop
    update listings set state = 'cancelled', settled_at = now() where id = l.id;
    insert into broker_ledger (player_id, kind, listing, kr, data) select q.player_id, 'release', l.id, q.kr + q.fee, jsonb_build_object('name', l.name, 'why', 'gone')
      from bids q where q.listing = l.id and q.state = 'held';
    update bids set state = 'released' where listing = l.id and state = 'held';
    insert into broker_ledger (player_id, kind, listing, kr, data) values (b.player_id, 'back', l.id, 0, jsonb_build_object('vid', l.vid, 'name', l.name, 'why', 'cancelled'));
  end loop;
  for hb in select * from bids x where x.player_id = b.player_id and x.state = 'held' for update loop
    update bids set state = 'released' where id = hb.id;
    update listings x set top_kr = t.kr, top_player = t.player_id from (select null::int) d
      left join lateral (select y.kr, y.player_id from bids y where y.listing = hb.listing and y.state = 'held' order by y.kr desc limit 1) t on true
     where x.id = hb.listing and x.state = 'open';
    insert into broker_ledger (player_id, kind, listing, kr, data) values (b.player_id, 'release', hb.listing, hb.kr + hb.fee, jsonb_build_object('why', 'gone'));
  end loop;
  return true;
end $$;

create or replace function public.ban_end(bid bigint, st text, who text, why text) returns boolean language plpgsql security definer set search_path = public as $$
declare b bans;
begin
  update bans set status = st, ended_at = now(), ended_by = who, note = coalesce(why, note), email_hmac = null
   where id = bid and status in ('forslag', 'aktiv') returning * into b;
  if b.id is null then return false; end if;
  update cheat_flags set cleared_at = now() where player_id = b.player_id and kind = 'ban' and cleared_at is null;
  return true;
end $$;

-- a new breach is one warning, once the game has been told of those before it; the one past the last warning proposes closing
create or replace function public.strike_on_flag() returns trigger language plpgsql security definer set search_path = public as $$
declare c ban_cfg; n int; bid bigint;
begin
  if new.kind <> 'bok' or new.cleared_at is not null then return null; end if;
  if tg_op = 'UPDATE' and new.n <= old.n then return null; end if;
  select * into c from ban_cfg limit 1;
  if now() < coalesce(c.from_at, '-infinity'::timestamptz) then return null; end if;
  if exists (select 1 from strikes s where s.player_id = new.player_id and s.revoked_at is null and s.seen_at is null
               and s.at > now() - make_interval(days => c.strike_days) and s.at >= coalesce(c.from_at, '-infinity'::timestamptz)) then return null; end if;
  insert into strikes (player_id, flag_id, at) values (new.player_id, new.id, now());
  n := strikes_live(new.player_id);
  if n > c.max_strikes and not exists (select 1 from bans b where b.player_id = new.player_id and b.status in ('forslag', 'aktiv')) then
    insert into bans (player_id, reason) values (new.player_id, jsonb_build_object('strikes', n,
      'flags', (select coalesce(jsonb_agg(jsonb_build_object('flag', s.flag_id, 'at', s.at) order by s.at), '[]'::jsonb) from strikes s
                 where s.player_id = new.player_id and s.revoked_at is null and s.at > now() - make_interval(days => c.strike_days) and s.at >= coalesce(c.from_at, '-infinity'::timestamptz))))
      returning id into bid;
    if c.auto then perform ban_activate(bid, 'auto'); end if;
  end if;
  return null;
end $$;
drop trigger if exists cheat_flags_strike on public.cheat_flags;
create trigger cheat_flags_strike after insert or update of n on public.cheat_flags for each row execute function public.strike_on_flag();

-- the game has been told: the row 'tilbake' with the number is done (fix_done from the game, or the audit closing it when the game has
-- saved a whole save from the one put back)
create or replace function public.strike_seen() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.kind = 'tilbake' and new.done_at is not null and old.done_at is null and new.data ? 'strike' then
    update strikes set seen_at = now() where player_id = new.player_id and seen_at is null and revoked_at is null and at <= new.created_at;
  end if;
  return null;
end $$;
drop trigger if exists fixes_strike_seen on public.fixes;
create trigger fixes_strike_seen after update of done_at on public.fixes for each row execute function public.strike_seen();

-- «Fjern merket» by the admin: a mark 'bok' taken away as wrong takes its warning back (the audit itself takes marks away when an
-- account comes back whole, or after the admin's 'nullstill': those warnings stand); a mark 'ban' taken away ends the closing
create or replace function public.strike_on_clear() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.cleared_at is null or old.cleared_at is not null or not is_admin() then return null; end if;
  if new.kind = 'bok' then
    update strikes set revoked_at = now(), note = 'Fjern merket' where flag_id = new.id and revoked_at is null;
    update bans set status = 'avvist', ended_at = now(), ended_by = pid(), note = 'Fjern merket' where player_id = new.player_id and status = 'forslag'
       and strikes_live(new.player_id) <= (select c.max_strikes from ban_cfg c limit 1);
  elsif new.kind = 'ban' then
    perform ban_end(b.id, 'opphevet', pid(), 'Fjern merket') from bans b where b.player_id = new.player_id and b.status = 'aktiv';
  end if;
  return null;
end $$;
drop trigger if exists cheat_flags_strike_clear on public.cheat_flags;
create trigger cheat_flags_strike_clear after update of cleared_at on public.cheat_flags for each row execute function public.strike_on_clear();

-- the row the game is told with that its save was set back carries the warning's number (ui/10w-fix.js)
create or replace function public.strike_on_fix() returns trigger language plpgsql security definer set search_path = public as $$
declare n int; m int;
begin
  if new.kind <> 'tilbake' then return new; end if;
  n := strikes_live(new.player_id);
  if n > 0 then
    select c.max_strikes into m from ban_cfg c limit 1;
    new.data := coalesce(new.data, '{}'::jsonb) || jsonb_build_object('strike', n, 'max', m,
      'ban', exists (select 1 from bans b where b.player_id = new.player_id and b.status in ('forslag', 'aktiv')));
  end if;
  return new;
end $$;
drop trigger if exists fixes_strike on public.fixes;
create trigger fixes_strike before insert on public.fixes for each row execute function public.strike_on_fix();

-- the closed account's own writes are refused, once per statement (the server's own work has no player: pid() is null). An update
-- made by a trigger is let through: deleting the account (delete_me2) sets the player to null in purchases, listings and tows by their
-- foreign keys, and the right to have the account deleted stands for a closed one too
create or replace function public.ban_block() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'UPDATE' and pg_trigger_depth() > 1 then return null; end if;
  if banned(pid()) then raise exception 'banned'; end if;
  return null;
end $$;
-- (the tables are written by the game all the time: presence every 15 s. Each trigger is laid in a subtransaction with a short wait for
-- its lock, and tried again when it meets a game's write in a deadlock or the wait runs out; 01.12.2026 the first release stopped on a
-- deadlock on presence. A trigger already there is left as it is, so the file can run twice)
do $$ declare t text; n int; begin
  perform set_config('lock_timeout', '3s', true);
  foreach t in array array['saves', 'save_hist', 'landings', 'landing_q', 'catches', 'listings', 'bids', 'broker_ledger', 'broker_wish', 'km_wish',
    'lag_members', 'lag_posts', 'friend_req', 'friends', 'friend_codes', 'guestbook', 'hails', 'pub_greets', 'pub_rounds', 'names', 'profiles',
    'avatars', 'logos', 'berths', 'presence', 'lop_runs', 'lop_legs', 'tows', 'referrals', 'ref_codes', 'reg_claims', 'reg_held', 'reg_rights',
    'gear_sets', 'shared_marks', 'guest_links', 'news', 'purchases'] loop
    continue when to_regclass('public.' || t) is null;
    continue when exists (select 1 from pg_trigger g where g.tgname = 'ban_block' and g.tgrelid = to_regclass('public.' || t));
    n := 0;
    loop
      begin
        execute format('create trigger ban_block before insert or update on public.%I for each statement execute function public.ban_block()', t);
        exit;
      exception when deadlock_detected or lock_not_available then
        n := n + 1;
        if n >= 20 then raise; end if;
        perform pg_sleep(0.3 + random());
      end;
    end loop;
  end loop;
  perform set_config('lock_timeout', '0', true);
end $$;

-- the game: is this account closed, why, and the warnings that count (U3)
create or replace function public.ban_state() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); b bans; c ban_cfg;
begin
  if p is null then return jsonb_build_object('ok', false); end if;
  select * into c from ban_cfg limit 1;
  select * into b from bans x where x.player_id = p and x.status = 'aktiv' order by x.id desc limit 1;
  return jsonb_build_object('ok', true, 'banned', b.id is not null, 'at', b.set_at, 'strikes', strikes_live(p), 'max', c.max_strikes,
    'proposed', exists (select 1 from bans x where x.player_id = p and x.status = 'forslag'),
    'why', case when b.id is not null then 'bok' end,
    'until', case when b.id is not null then b.set_at + make_interval(days => c.keep_days) end);
end $$;

-- ---------- admin (is_admin() with aal2 only) ----------
create or replace function public.admin_ban_list() returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return jsonb_build_object('cfg', (select to_jsonb(c) - 'id' from ban_cfg c limit 1),
    'bans', (select coalesce(jsonb_agg(jsonb_build_object('id', b.id, 'player', b.player_id, 'status', b.status, 'reason', b.reason, 'at', b.at,
               'set_at', b.set_at, 'set_by', b.set_by, 'ended_at', b.ended_at, 'note', b.note, 'hmac', b.email_hmac is not null,
               'name', (select coalesce(s.summary ->> 'company', s.summary ->> 'name') from saves s where s.player_id = b.player_id)) order by b.id desc), '[]'::jsonb)
             from (select * from bans order by id desc limit 100) b),
    'strikes', (select coalesce(jsonb_agg(jsonb_build_object('player', s.player_id, 'n', s.n, 'last', s.last)), '[]'::jsonb)
                from (select player_id, count(*) n, max(at) last from strikes where revoked_at is null group by player_id order by max(at) desc limit 100) s));
end $$;

-- a proposal closed (ok) or turned down (not ok)
create or replace function public.admin_ban_set(bid bigint, ok boolean, why text default null) returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  if ok then
    update bans set note = coalesce(why, note) where id = bid and status = 'forslag';
    return ban_activate(bid, pid());
  end if;
  return ban_end(bid, 'avvist', pid(), why);
end $$;

create or replace function public.admin_ban_lift(bid bigint, why text default null) returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return ban_end(bid, 'opphevet', pid(), why);
end $$;

create or replace function public.admin_ban_cfg(auto boolean default null, max_strikes int default null, from_at timestamptz default null) returns jsonb
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update ban_cfg c set auto = coalesce(admin_ban_cfg.auto, c.auto), max_strikes = least(greatest(coalesce(admin_ban_cfg.max_strikes, c.max_strikes), 0), 5),
    from_at = coalesce(admin_ban_cfg.from_at, c.from_at);
  return (select to_jsonb(c) - 'id' from ban_cfg c limit 1);
end $$;

-- every day: a closing ends after keep_days (and the email's hash with it); old warnings and ended rows go
create or replace function public.ban_tidy() returns void language plpgsql security definer set search_path = public as $$
declare c ban_cfg;
begin
  select * into c from ban_cfg limit 1;
  perform ban_end(b.id, 'utlopt', 'tidy', null) from bans b where b.status = 'aktiv' and b.set_at < now() - make_interval(days => c.keep_days);
  delete from bans b where b.status in ('avvist', 'opphevet', 'utlopt') and coalesce(b.ended_at, b.at) < now() - make_interval(days => c.keep_days);
  delete from strikes s where s.at < now() - make_interval(days => c.keep_days)
     and not exists (select 1 from bans b where b.player_id = s.player_id and b.status in ('forslag', 'aktiv'));
end $$;

revoke all on function public.banned(text), public.strikes_live(text), public.ban_activate(bigint, text), public.ban_end(bigint, text, text, text),
  public.strike_on_flag(), public.strike_seen(), public.strike_on_clear(), public.strike_on_fix(), public.ban_block(), public.ban_state(), public.admin_ban_list(),
  public.admin_ban_set(bigint, boolean, text), public.admin_ban_lift(bigint, text), public.admin_ban_cfg(boolean, int, timestamptz), public.ban_tidy()
  from public, anon, authenticated;
grant execute on function public.ban_state(), public.admin_ban_list(), public.admin_ban_set(bigint, boolean, text), public.admin_ban_lift(bigint, text),
  public.admin_ban_cfg(boolean, int, timestamptz) to authenticated;

do $$ begin
  perform cron.unschedule('dsb-ban-tidy');
exception when others then null; end $$;
do $$ begin
  perform cron.schedule('dsb-ban-tidy', '17 3 * * *', $c$ select public.ban_tidy(); $c$);
exception when others then raise notice 'pg_cron is not enabled: ban_tidy is not scheduled';
end $$;
