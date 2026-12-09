-- Steg 197 (06.12.2026, issue #379): the save between devices fails loudly and never writes over the account in silence. What the
-- server keeps for it, all additions (expand-and-contract):
--
--   * save_hist.kind: 'auto' (as before) or 'conflict' (the account's save, copied here by save_keep_cloud before a player who chose
--     the game on the device writes it over the account). The ten newest 'auto' are kept as before; the other kinds are kept for 30
--     days whatever comes after, so the version the player did not choose is still there when they or support look (save_keep).
--   * save_side: what a device had and the account did not take, sent by the game itself: 'local' (a device that was never in step
--     with the account, e.g. a game begun after the cookies were cleared, which the account's game replaced) and 'conflict' (the game
--     on the device, when the player chose the account's). Kept apart from save_hist on purpose: the check of the kroner reads save_hist
--     as a baseline (cheat_save), and a summary the device sends must never become one. Taking one back is an ordinary forced save,
--     checked like any other. 30 days, ten a day per account at most.
--   * save_list2 / save_side_get: the list the game shows under «Tidligere lagringer», with the kind and when it goes.
--   * admin_save_list / admin_save_restore: the tab «Korrigering» sees an account's kept saves and puts one back. The server writes it
--     as the account's save (as bok_restore does) and leaves a row 'tilbake' in fixes, so the game loads it at once and the check of the
--     kroner leaves that save be (an open correction); the save it replaces is kept as 'conflict' first, so a restore can be undone.
-- save_put4, save_hist_list and save_hist_get, which released versions call, are not touched.

-- (save_hist is written on every save: a lock waited for at most a few seconds, never a queue behind it; 01.12.2026 it deadlocked)
select set_config('lock_timeout', '5s', true);
alter table public.save_hist add column if not exists kind text not null default 'auto';
alter table public.save_hist add column if not exists device_name text;

create table if not exists public.save_side (
  id bigint generated always as identity primary key,
  player_id text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('local', 'conflict')),
  saved_at timestamptz not null, game_t bigint, summary jsonb not null default '{}',
  data text not null, device_name text, created_at timestamptz not null default now()
);
create index if not exists save_side_player on public.save_side (player_id, created_at desc);
alter table public.save_side enable row level security;
revoke all on public.save_side from anon, authenticated;
-- (a closed account writes nothing here either, as on the other tables the game writes: 20261201170000_utestenging.sql)
do $$ begin
  if to_regprocedure('public.ban_block()') is not null and not exists (select 1 from pg_trigger g where g.tgname = 'ban_block' and g.tgrelid = 'public.save_side'::regclass) then
    create trigger ban_block before insert or update on public.save_side for each statement execute function public.ban_block();
  end if;
end $$;
select set_config('lock_timeout', '0', true);

-- (as before, and the kept kinds other than 'auto' out of the ten and gone after 30 days)
create or replace function public.save_keep(p text, d text, sa timestamptz, gt bigint, sm jsonb, keep boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if keep or not exists (select 1 from save_hist h where h.player_id = p and h.kind = 'auto' and h.created_at > now() - interval '30 minutes') then
    insert into save_hist (player_id, saved_at, game_t, summary, data) values (p, sa, gt, coalesce(sm, '{}'::jsonb), d);
  end if;
  delete from save_hist h where h.player_id = p and h.kind = 'auto'
     and h.id not in (select h2.id from save_hist h2 where h2.player_id = p and h2.kind = 'auto' order by h2.created_at desc, h2.id desc limit 10);
  delete from save_hist h where h.player_id = p and h.kind <> 'auto' and h.created_at < now() - interval '30 days';
end $$;

-- the account's save, kept as 'conflict' before the player's chosen game on the device is forced over it (the server's own copy)
create or replace function public.save_keep_cloud() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); cur saves;
begin
  if p is null or is_guest() then raise exception 'not signed in'; end if;
  select * into cur from saves s where s.player_id = p;
  if cur.player_id is null then return jsonb_build_object('ok', false); end if;
  if (select count(*) from save_hist h where h.player_id = p and h.kind = 'conflict' and h.created_at > now() - interval '1 day') >= 10 then
    return jsonb_build_object('ok', false, 'why', 'many');
  end if;
  insert into save_hist (player_id, saved_at, game_t, summary, data, kind, device_name)
    values (p, cur.saved_at, cur.game_t, coalesce(cur.summary, '{}'::jsonb), cur.data, 'conflict', cur.device_name);
  return jsonb_build_object('ok', true);
end $$;

-- the game on this device, which the account did not take (a never-in-step device, or the version the player did not choose)
create or replace function public.save_side_put(data text, saved_at timestamptz, game_t bigint, summary jsonb, kind text, device_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); i bigint;
begin
  if p is null or is_guest() then raise exception 'not signed in'; end if;
  if save_side_put.kind not in ('local', 'conflict') then raise exception 'bad kind'; end if;
  if save_side_put.data is null or length(save_side_put.data) > 4000000 then raise exception 'save too large'; end if;
  delete from save_side s where s.player_id = p and s.created_at < now() - interval '30 days';
  if (select count(*) from save_side s where s.player_id = p and s.created_at > now() - interval '1 day') >= 10 then
    return jsonb_build_object('ok', false, 'why', 'many');
  end if;
  insert into players (id, last_seen) values (p, now()) on conflict (id) do nothing;
  insert into save_side (player_id, kind, saved_at, game_t, summary, data, device_name)
    values (p, save_side_put.kind, save_side_put.saved_at, save_side_put.game_t, coalesce(save_side_put.summary, '{}'::jsonb), save_side_put.data,
            left(coalesce(save_side_put.device_name, ''), 40))
    returning id into i;
  return jsonb_build_object('ok', true, 'id', i);
end $$;

-- «Tidligere lagringer»: the account's kept saves and the device copies, newest first, with when the kept kinds go
create or replace function public.save_list2() returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(x.j order by x.at desc), '[]'::jsonb) from (
    select h.created_at at, jsonb_build_object('src', 'hist', 'id', h.id, 'kind', h.kind, 'saved_at', h.saved_at, 'summary', h.summary, 'device_name', h.device_name, 'at', h.created_at,
             'gone', case when h.kind = 'auto' then null else h.created_at + interval '30 days' end) j
      from save_hist h where h.player_id = pid() and (h.kind = 'auto' or h.created_at > now() - interval '30 days')
    union all
    select s.created_at, jsonb_build_object('src', 'side', 'id', s.id, 'kind', s.kind, 'saved_at', s.saved_at, 'summary', s.summary, 'device_name', s.device_name, 'at', s.created_at,
             'gone', s.created_at + interval '30 days')
      from save_side s where s.player_id = pid() and s.created_at > now() - interval '30 days'
  ) x
$$;
create or replace function public.save_side_get(sid bigint) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce((select jsonb_build_object('data', data, 'saved_at', saved_at, 'game_t', game_t, 'summary', summary) from save_side
    where id = sid and player_id = pid() and created_at > now() - interval '30 days'), 'null'::jsonb)
$$;

-- the tab «Korrigering»: an account's kept saves (without the games themselves), found as admin_fix_find finds it
create or replace function public.admin_save_list(who text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  p := fix_who(who); if p is null then return null; end if;
  return jsonb_build_object('id', p,
    'cur', (select jsonb_build_object('saved_at', s.saved_at, 'summary', s.summary, 'device_name', s.device_name, 'updated_at', s.updated_at, 'rev', s.rev) from saves s where s.player_id = p),
    'list', coalesce((select jsonb_agg(x.j order by x.at desc) from (
      select h.created_at at, jsonb_build_object('src', 'hist', 'id', h.id, 'kind', h.kind, 'saved_at', h.saved_at, 'summary', h.summary, 'device_name', h.device_name, 'at', h.created_at, 'bytes', length(h.data)) j
        from save_hist h where h.player_id = p
      union all
      select s.created_at, jsonb_build_object('src', 'side', 'id', s.id, 'kind', s.kind, 'saved_at', s.saved_at, 'summary', s.summary, 'device_name', s.device_name, 'at', s.created_at, 'bytes', length(s.data))
        from save_side s where s.player_id = p) x), '[]'::jsonb));
end $$;

-- one of them put back as the account's save; the game loads it at once (the row 'tilbake', why 'admin', ui/10w-fix.js fixBack)
create or replace function public.admin_save_restore(who text, src text, sid bigint, note text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text; cur saves; d text; sa timestamptz; gt bigint; sm jsonb; r bigint;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  p := fix_who(who); if p is null then raise exception 'no such account'; end if;
  if exists (select 1 from fixes f where f.player_id = p and f.done_at is null and f.revoked_at is null) then raise exception 'the account has an open correction'; end if;
  if src = 'hist' then select h.data, h.saved_at, h.game_t, h.summary into d, sa, gt, sm from save_hist h where h.id = sid and h.player_id = p;
  elsif src = 'side' then select s.data, s.saved_at, s.game_t, s.summary into d, sa, gt, sm from save_side s where s.id = sid and s.player_id = p;
  else raise exception 'bad source'; end if;
  if d is null then raise exception 'no such save'; end if;
  select * into cur from saves s where s.player_id = p for update;
  if cur.player_id is null then raise exception 'the account has no save'; end if;
  insert into save_hist (player_id, saved_at, game_t, summary, data, kind, device_name)
    values (p, cur.saved_at, cur.game_t, coalesce(cur.summary, '{}'::jsonb), cur.data, 'conflict', cur.device_name);
  r := coalesce(cur.rev, 0) + 1;
  -- (the open correction first: the check of the kroner, saves_cheat_check, is an AFTER trigger on the update below and leaves a save
  -- with an open correction be; written after it, the restore would be flagged as cheating)
  insert into fixes (player_id, kind, data, note) values (p, 'tilbake', jsonb_build_object('why', 'admin', 'saved_at', sa), nullif(trim(admin_save_restore.note), ''));
  update saves set data = d, summary = sm, saved_at = sa, game_t = gt, bytes = length(d), rev = r, updated_at = now(),
         device = null, device_name = null, device_at = null, active_dev = null, active_name = null, active_at = null, active_since = null
   where player_id = p;
  return jsonb_build_object('ok', true, 'rev', r);
end $$;

revoke all on function public.save_keep_cloud(), public.save_side_put(text, timestamptz, bigint, jsonb, text, text), public.save_list2(), public.save_side_get(bigint),
  public.admin_save_list(text), public.admin_save_restore(text, text, bigint, text) from public, anon, authenticated;
grant execute on function public.save_keep_cloud(), public.save_side_put(text, timestamptz, bigint, jsonb, text, text), public.save_list2(), public.save_side_get(bigint),
  public.admin_save_list(text), public.admin_save_restore(text, text, bigint, text) to authenticated;
revoke all on function public.save_keep(text, text, timestamptz, bigint, jsonb, boolean) from public, anon, authenticated;
