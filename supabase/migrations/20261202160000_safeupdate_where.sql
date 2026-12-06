-- An UPDATE with no WHERE is refused when it comes through the API (02.12.2026). Supabase loads pg-safeupdate in PostgREST's sessions,
-- so «update ban_cfg set …» inside a function called over /rest/v1/rpc fails with «UPDATE requires a WHERE clause» (21000), while the
-- same call from psql or pg_cron passes, as it did in the tests. Three functions had it:
--   ban_mail_check  (20261201210000_utestenging_epost.sql) failed on every call from save-audit since 01.12.2026 22:04 UTC, some 240
--                   an hour: no new account was checked against a closed account's address, and ban_cfg.mail_at never moved on
--   admin_ban_cfg   (20261201220000_utestenging_kjop.sql) and admin_bok_set (20261130150000_bokrevisjon.sql): the admin's switches,
--                   not used yet, would have failed the first time
-- Both tables hold one row (id boolean primary key check (id)), so «where id» is that row. The bodies are otherwise as they were; the
-- grants stay with «create or replace». Only functions replaced with the same arguments.
-- tests/sqltest.py checks that no function in public, as the migrations leave it, has an UPDATE or a DELETE without WHERE.

create or replace function public.ban_mail_check(p text, h text, at_ timestamptz) returns jsonb language plpgsql security definer set search_path = public as $$
declare m bans; bid bigint;
begin
  update ban_cfg set mail_at = greatest(coalesce(mail_at, '-infinity'::timestamptz), coalesce(at_, now())) where id;
  if h is null or h !~ '^[0-9a-f]{64}$' then return jsonb_build_object('ok', true, 'match', false); end if;
  select * into m from bans b where b.status = 'aktiv' and b.email_hmac = h and b.player_id <> p order by b.id limit 1;
  if m.id is null then return jsonb_build_object('ok', true, 'match', false); end if;
  if not exists (select 1 from bans b where b.player_id = p and b.status in ('forslag', 'aktiv')) then
    insert into bans (player_id, reason) values (p, jsonb_build_object('why', 'epost', 'ban', m.id, 'who', left(md5('dsb' || m.player_id), 10))) returning id into bid;
  end if;
  return jsonb_build_object('ok', true, 'match', true, 'ban', bid);
end $$;

create or replace function public.admin_ban_cfg(auto boolean default null, max_strikes int default null, from_at timestamptz default null) returns jsonb
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update ban_cfg c set max_strikes = least(greatest(coalesce(admin_ban_cfg.max_strikes, c.max_strikes), 0), 5),
    from_at = coalesce(admin_ban_cfg.from_at, c.from_at) where c.id;
  return (select to_jsonb(c) - 'id' from ban_cfg c limit 1);
end $$;

create or replace function public.admin_bok_set(on_ boolean) returns void language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update bok_cfg set on_ = coalesce(admin_bok_set.on_, false) where id;
end $$;
