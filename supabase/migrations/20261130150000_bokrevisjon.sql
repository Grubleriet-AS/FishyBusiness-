-- Steg 176 (30.11.2026, Jonas' økt; docs/planer/bokrevisjon.md, docs/systemer/skyen-og-felles-verden.md): the server reads the books
-- inside every save, and a save somebody has written in is set back to the last one that was whole.
--
-- Jonas 30.11.2026, about an account that wrote 777 777 777 kr into its save: «spillet skal automatisk gå tilbake til før juksingen ble
-- fanget opp av systemet», and «det er jævlig viktig at vi fanger opp folk som prøver å endre spillet i konsollen, selv med små beløp,
-- fordi det ødelegger hele spillet for alle om de ikke tas.»
--
-- The check of the kroner (20261127120000_cheat_worth.sql) reads the summary the game sends and leaves 300 000 kr a day unexplained.
-- This one reads the save itself, in the Edge Function save-audit (supabase/functions/save-audit/, every five minutes from pg_cron):
-- the chain of balances in S.ledger and the cash less everything booked (audit.mjs). A break in the chain is a proof whatever its
-- size; the drift may never rise. The function only reads and reports; what follows is decided here:
--   save_audit   per account: the revision read last, the drift of the last whole save, when a whole save was last read (clean_at)
--   audit_next   the saves not read yet (an account with an open mark first), for the function
--   audit_done   the function's answer. Whole: the drift and clean_at are kept, and an account set back is let in again (its mark
--                'bok' is taken away). Not whole: a mark of the kind 'bok' in cheat_flags (out of the lists with cheat_on, as the
--                other kinds), once per breach, and with the switch on the save is set back (bok_restore)
--   bok_restore  the newest kept save (save_hist) from before a whole save was last read is put in the account's place (the row in
--                saves, a revision later), kept aside in save_clean, and the game is told with a row in fixes of the kind 'tilbake'
--                (ui/10w-fix.js loads the account's save). Nothing is blocked: a game that writes the old state back is read again
--                within five minutes and set back again, and stays out of the lists meanwhile
--   bok_cfg      the switch, off until Jonas has seen the marks it writes: off, a breach is only marked, and «Sett tilbake» in
--                /admin sets one account back (admin_bok_restore)
-- «Fjern merket» on a mark of this kind takes the account's drift as it is (the trigger on cheat_flags).
-- Only additions: three tables, new functions, one more kind in two check constraints, a trigger on cheat_flags and a cron job.

create table if not exists public.save_audit (
  player_id text primary key references public.players (id) on delete cascade,
  rev bigint, drift bigint, books boolean, at timestamptz not null default now(), clean_at timestamptz, sig text, accept jsonb, last jsonb);
create table if not exists public.save_clean (
  player_id text primary key references public.players (id) on delete cascade,
  data text not null, summary jsonb, saved_at timestamptz, game_t bigint, hist_at timestamptz, at timestamptz not null default now(), done_at timestamptz,
  rev bigint, prev_data text, prev_summary jsonb);   -- (rev: the revision the save set back got; prev_*: the save it took the place of, so a wrong mark loses nothing)
create table if not exists public.bok_cfg (id boolean primary key default true check (id), on_ boolean not null default false);
insert into public.bok_cfg (id) values (true) on conflict do nothing;
alter table public.save_audit enable row level security;
alter table public.save_clean enable row level security;
alter table public.bok_cfg enable row level security;
revoke all on public.save_audit, public.save_clean, public.bok_cfg from public, anon, authenticated;

alter table public.cheat_flags drop constraint if exists cheat_flags_kind_check;
alter table public.cheat_flags add constraint cheat_flags_kind_check check (kind in ('cash', 'land', 'lop', 'old', 'bok'));
alter table public.fixes drop constraint if exists fixes_kind_check;
alter table public.fixes add constraint fixes_kind_check check (kind in ('undo_buy', 'undo', 'tilbake', 'nullstill'));   -- ('nullstill': the admin's own, for an account with no kept save from before; core resetApply)

create or replace function public.bok_on() returns boolean language sql stable set search_path = public as $$
  select coalesce((select c.on_ from bok_cfg c), false) $$;

-- the saves the function has not read: the revision differs from the one read last. An account with an open mark comes first (a
-- game that writes the old state back is read again at once), then the ones waited for longest
create or replace function public.audit_next(n int default 8) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('p', x.player_id, 'rev', x.rev, 'at', x.updated_at, 'data', x.data)), '[]'::jsonb) from (
    select s.player_id, s.rev, s.updated_at, s.data from saves s left join save_audit a on a.player_id = s.player_id
     where s.data is not null and (a.player_id is null or a.rev is distinct from s.rev)
     order by exists (select 1 from cheat_flags f where f.player_id = s.player_id and f.kind = 'bok' and f.cleared_at is null) desc, a.at asc nulls first
     limit least(greatest(coalesce(n, 8), 1), 40)) x $$;

-- what a new game starts with (START_KR in core/05-vessels.js; tests/unit/bokrevisjon.test.mjs holds the two together): a drift of
-- exactly this is a new game, or one never written in, whatever the account's drift was before
create or replace function public.bok_start() returns bigint language sql immutable set search_path = '' as $$ select 2000::bigint $$;

create or replace function public.bok_restore(p text) returns text
language plpgsql security definer set search_path = public as $$
declare a save_audit; h save_hist; cur saves; r bigint;
begin
  select * into a from save_audit x where x.player_id = p;
  select * into cur from saves s where s.player_id = p for update;
  if cur.player_id is null then return 'none'; end if;
  select * into h from save_hist x where x.player_id = p and x.created_at <= coalesce(a.clean_at, '-infinity'::timestamptz) order by x.created_at desc, x.id desc limit 1;
  if h.id is null then return 'none'; end if;   -- (no kept save from before: the mark stays, and the admin sees why)
  -- the kept saves from after a whole save was last read may be the written-in one: they go, so neither this function nor
  -- «Tidligere lagringer» in the game can put one of them back (the save that is taken out of the account's place is kept in save_clean)
  delete from save_hist x where x.player_id = p and x.created_at > coalesce(a.clean_at, '-infinity'::timestamptz);
  r := coalesce(cur.rev, 0) + 1;
  insert into save_clean (player_id, data, summary, saved_at, game_t, hist_at, at, done_at, rev, prev_data, prev_summary)
    values (p, h.data, h.summary, h.saved_at, h.game_t, h.created_at, now(), null, r, cur.data, cur.summary)
    on conflict (player_id) do update set data = excluded.data, summary = excluded.summary, saved_at = excluded.saved_at, game_t = excluded.game_t, hist_at = excluded.hist_at, at = now(), done_at = null,
      rev = excluded.rev, prev_data = case when save_clean.done_at is null then save_clean.prev_data else excluded.prev_data end, prev_summary = case when save_clean.done_at is null then save_clean.prev_summary else excluded.prev_summary end;
  update saves set data = h.data, summary = h.summary, saved_at = h.saved_at, game_t = h.game_t, bytes = length(h.data), rev = r, updated_at = now(),
         device = null, device_name = null, device_at = null, active_dev = null, active_name = null, active_at = null, active_since = null
   where player_id = p;
  if not exists (select 1 from fixes f where f.player_id = p and f.kind = 'tilbake' and f.done_at is null and f.revoked_at is null) then
    insert into fixes (player_id, kind, data, note) values (p, 'tilbake', '{}'::jsonb, null);
  end if;
  return 'ok';
end $$;

create or replace function public.audit_done(p text, rv bigint, at_ timestamptz, res jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare a save_audit; nb int; d1 bigint; rise bigint := 0; bad boolean; sg text; did text := null; sc save_clean; bk boolean; brs jsonb; up bigint;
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
  -- the breaks the admin has taken as they are («Fjern merket») are not read again: a break is known by its size (its place in the chain moves with every posting)
  select coalesce(jsonb_agg(b), '[]'::jsonb), coalesce(sum(greatest((b ->> 'jump')::bigint, 0)), 0) into brs, up
    from jsonb_array_elements(case when jsonb_typeof(res -> 'breaks') = 'array' then res -> 'breaks' else '[]'::jsonb end) b
   where coalesce(b ->> 'jump', '') ~ num and not coalesce(a.accept, '[]'::jsonb) @> jsonb_build_array((b ->> 'jump'));
  nb := jsonb_array_length(brs);
  -- the drift is held against the last whole save's only between two saves that both have the books (a save from before them gets
  -- its sums when it is first loaded, bookMigrate, and its drift moves then), and a drift of a new game's is never a rise
  if a.drift is not null and coalesce(a.books, false) and bk and abs(d1 - bok_start()) > 2 then rise := d1 - a.drift; end if;
  bad := nb > 0 or rise > 2;
  if not bad then
    -- (within the two kroner the drift read first stands, so the slack cannot be used again with every save)
    insert into save_audit (player_id, rev, drift, books, at, clean_at, sig, last) values (p, rv, d1, bk, now(), at_, null, null)
      on conflict (player_id) do update set rev = excluded.rev, at = now(), sig = null, last = null, books = excluded.books,
        drift = case when save_audit.drift is not null and coalesce(save_audit.books, false) and excluded.books and excluded.drift between save_audit.drift and save_audit.drift + 2 then save_audit.drift else excluded.drift end,
        -- (the save the server itself put back is no news: only a save the game has made counts as read whole from then on)
        clean_at = case when exists (select 1 from save_clean c where c.player_id = p and c.done_at is null and rv <= c.rev) then save_audit.clean_at else excluded.clean_at end;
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
  sg := md5((select coalesce(string_agg((b ->> 'jump'), ',' order by b ->> 'jump'), '') from jsonb_array_elements(brs) b) || '|' || case when rise > 2 then d1::text else '' end);
  if a.sig is distinct from sg or not exists (select 1 from cheat_flags f where f.player_id = p and f.kind = 'bok' and f.cleared_at is null) then
    perform cheat_flag(p, 'bok', greatest(up, rise, 0), jsonb_build_object('v', 1, 'n', nb, 'drift0', a.drift, 'drift1', d1, 'cash', res -> 'cash',
      'breaks', (select coalesce(jsonb_agg(b), '[]'::jsonb) from (select b from jsonb_array_elements(brs) b limit 6) q)));
  end if;
  insert into save_audit (player_id, rev, at, sig, last) values (p, rv, now(), sg, jsonb_build_object('breaks', brs, 'drift', d1, 'books', bk))
    on conflict (player_id) do update set rev = excluded.rev, at = now(), sig = excluded.sig, last = excluded.last;
  if bok_on() then
    did := bok_restore(p);
    update cheat_flags set data = data || jsonb_build_object('restore', did) where player_id = p and kind = 'bok' and cleared_at is null;
  end if;
  return jsonb_build_object('ok', true, 'whole', false, 'restore', did);
end $$;

-- «Fjern merket» on a mark of this kind: the admin takes the save as it is. The breaks read last are not read again, and the drift
-- read next is the one to stand against (not when the audit itself takes the mark away after a save was set back)
create or replace function public.bok_cleared() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.kind = 'bok' and new.cleared_at is not null and old.cleared_at is null and not exists (select 1 from save_clean c where c.player_id = new.player_id and c.done_at > now() - interval '5 seconds') then
    update save_audit a set drift = null, books = null, sig = null, rev = null,
      accept = (select coalesce(jsonb_agg(distinct k), '[]'::jsonb) from (
        select k from jsonb_array_elements(coalesce(a.accept, '[]'::jsonb)) k
        union all select to_jsonb((b ->> 'jump')) from jsonb_array_elements(case when jsonb_typeof(a.last -> 'breaks') = 'array' then a.last -> 'breaks' else '[]'::jsonb end) b) q)
     where a.player_id = new.player_id;
  end if;
  return null;
end $$;
drop trigger if exists cheat_flags_bok_cleared on public.cheat_flags;
create trigger cheat_flags_bok_cleared after update of cleared_at on public.cheat_flags for each row execute function public.bok_cleared();

-- ---------- admin (is_admin() with aal2 only): the numbers, the switch, and one account set back ----------
create or replace function public.admin_bok() returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return jsonb_build_object('on', bok_on(),
    'saves', (select count(*) from saves), 'read', (select count(*) from save_audit a where a.drift is not null),
    'waiting', (select count(*) from saves s left join save_audit a on a.player_id = s.player_id where a.player_id is null or a.rev is distinct from s.rev),
    'unread', (select count(*) from save_audit a where a.drift is null and a.last is not null and a.sig is null),
    'last', (select max(a.at) from save_audit a),
    'marks', (select count(*) from cheat_flags f where f.kind = 'bok' and f.cleared_at is null),
    'back', (select count(*) from save_clean), 'back_open', (select count(*) from save_clean c where c.done_at is null));
end $$;
create or replace function public.admin_bok_set(on_ boolean) returns void language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update bok_cfg set on_ = coalesce(admin_bok_set.on_, false);
end $$;
create or replace function public.admin_bok_restore(fid bigint) returns text language plpgsql security definer set search_path = public as $$
declare f cheat_flags; r text;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  select * into f from cheat_flags x where x.id = fid and x.kind = 'bok' and x.cleared_at is null;
  if f.id is null then return 'gone'; end if;
  r := bok_restore(f.player_id);
  update cheat_flags set data = data || jsonb_build_object('restore', r) where id = f.id;
  return r;
end $$;

revoke all on function public.bok_on(), public.bok_start(), public.audit_next(int), public.audit_done(text, bigint, timestamptz, jsonb), public.bok_restore(text), public.bok_cleared(),
  public.admin_bok(), public.admin_bok_set(boolean), public.admin_bok_restore(bigint) from public, anon, authenticated;
grant execute on function public.admin_bok(), public.admin_bok_set(boolean), public.admin_bok_restore(bigint) to authenticated;
grant execute on function public.audit_next(int), public.audit_done(text, bigint, timestamptz, jsonb) to service_role;

-- every five minutes (as the push sender, 20261005120000_push.sql); the function reads until nothing waits or its time is up
do $$ begin
  perform cron.unschedule('dsb-save-audit');
exception when others then null; end $$;
do $$ begin
  perform cron.schedule('dsb-save-audit', '*/5 * * * *', $c$ select net.http_post(url := 'https://xcqbqzrsgycpeoyclakm.supabase.co/functions/v1/save-audit', headers := '{"Content-Type": "application/json"}'::jsonb, body := '{}'::jsonb); $c$);
exception when others then raise notice 'pg_cron or pg_net is not enabled: the save audit is not scheduled';
end $$;
