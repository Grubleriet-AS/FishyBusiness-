-- The account set back by the admin is clean from then on (01.12.2026; Jonas, about the account that wrote 999 999 999 kr into its save
-- 17 minutes after it was set back with 'nullstill': «Ja, kjør på. Denne juksingen må stoppes»).
--
-- 20261130150000_bokrevisjon.sql read the breaks from before the reset again: they stay in the last 250 postings, so no save after it was
-- ever whole, clean_at was never set, and a new breach could not be set back ('none'). Now audit_done, when the account has a 'nullstill'
-- done (fixes.result.t is the game's clock when it was done, core resetApply):
--   * takes the breaks from before it (t at or before result.t) as seen; a break after it is a breach as before
--   * starts the drift afresh at the first read after it (resetApply moves the cash with one posting, so the drift is the old one)
--   * keeps the first whole save after it (save_keep with keep, so the kept save before it, perhaps the written-in state, is not the one
--     a later breach is set back to), sets clean_at then, and takes the marks 'bok' and 'cash' away (the account is in again)
-- Only the body of audit_done changes (the same signature, not called by the game).

create or replace function public.audit_done(p text, rv bigint, at_ timestamptz, res jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare a save_audit; nr record; reset boolean := false; nb int; d1 bigint; rise bigint := 0; bad boolean; sg text; did text := null; sc save_clean; bk boolean; brs jsonb; up bigint;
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
  bad := nb > 0 or rise > 2;
  if not bad then
    -- (within the two kroner the drift read first stands, so the slack cannot be used again with every save)
    insert into save_audit (player_id, rev, drift, books, at, clean_at, sig, last) values (p, rv, d1, bk, now(), at_, null, null)
      on conflict (player_id) do update set rev = excluded.rev, at = now(), sig = null, last = null, books = excluded.books,
        drift = case when not reset and save_audit.drift is not null and coalesce(save_audit.books, false) and excluded.books and excluded.drift between save_audit.drift and save_audit.drift + 2 then save_audit.drift else excluded.drift end,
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

revoke all on function public.audit_done(text, bigint, timestamptz, jsonb) from public, anon, authenticated;
grant execute on function public.audit_done(text, bigint, timestamptz, jsonb) to service_role;
