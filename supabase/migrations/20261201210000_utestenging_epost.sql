-- Steg 180 U2 (01.12.2026, Jonas' økt; docs/planer/utestenging.md): the e-mail of a closed account is known again.
--
-- Jonas 01.12.2026: «… og deretter banlyser e-postadressen eller noe sånt?». A closed account's address is kept as a keyed hash only
-- (HMAC-SHA-256 with the secret BAN_HMAC_KEY, supabase/functions/_shared/epost.mjs), in bans.email_hmac while the closing stands
-- (ban_end and ban_tidy clear it: 24 months, Jonas' choice U-F). A new account is held against the hashes of the closings that stand,
-- and one with the same address is a proposal in bans for a person to decide (GDPR art. 22: never closed by itself, also with
-- ban_cfg.auto on). Nothing is kept of an account that is not on the list: not its hash, not its address.
--   ban_mail_next(n)       for the Edge Function save-audit: the closings with no hash yet (one try a day; a guest has no address), and,
--                          while any closing has a hash, the accounts made since the last check (ban_cfg.mail_at)
--   ban_mail_set(bid, h)   the hash of a closing (h null: tried, no address)
--   ban_mail_check(p,h,at) a new account's hash held against the list; the clock moved on to its time
--   ban_mail_open(p)       for account-delete: the closing (or the proposal) of this account that has no hash yet (the address goes
--                          from WorkOS with the account, so it is read first; a proposal turned down loses its hash, ban_end)
-- Only additions: two columns that may be null, new functions.

alter table public.ban_cfg add column if not exists mail_at timestamptz;   -- the accounts made up to this time are checked
alter table public.bans add column if not exists mail_tried_at timestamptz;

create or replace function public.ban_mail_next(n int default 10) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'bans', (select coalesce(jsonb_agg(jsonb_build_object('id', b.id, 'p', b.player_id)), '[]'::jsonb) from (
      select b.id, b.player_id from bans b where b.status = 'aktiv' and b.email_hmac is null and (b.mail_tried_at is null or b.mail_tried_at < now() - interval '1 day')
       order by b.id limit least(greatest(coalesce(n, 10), 1), 50)) b),
    'new', case when exists (select 1 from bans b where b.status = 'aktiv' and b.email_hmac is not null) then
      (select coalesce(jsonb_agg(jsonb_build_object('p', x.id, 'at', x.created_at) order by x.created_at), '[]'::jsonb) from (
        select pl.id, pl.created_at from players pl, ban_cfg c
         where not coalesce(pl.guest, false) and pl.created_at > coalesce(c.mail_at, now() - interval '1 day')
           and not exists (select 1 from bans b where b.player_id = pl.id and b.status in ('forslag', 'aktiv'))
         order by pl.created_at limit least(greatest(coalesce(n, 10), 1), 50)) x)
    else '[]'::jsonb end) $$;

create or replace function public.ban_mail_set(bid bigint, h text) returns void language sql security definer set search_path = public as $$
  update bans set email_hmac = case when h ~ '^[0-9a-f]{64}$' then h else email_hmac end, mail_tried_at = now() where id = bid and status in ('forslag', 'aktiv') $$;

create or replace function public.ban_mail_check(p text, h text, at_ timestamptz) returns jsonb language plpgsql security definer set search_path = public as $$
declare m bans; bid bigint;
begin
  update ban_cfg set mail_at = greatest(coalesce(mail_at, '-infinity'::timestamptz), coalesce(at_, now()));
  if h is null or h !~ '^[0-9a-f]{64}$' then return jsonb_build_object('ok', true, 'match', false); end if;
  select * into m from bans b where b.status = 'aktiv' and b.email_hmac = h and b.player_id <> p order by b.id limit 1;
  if m.id is null then return jsonb_build_object('ok', true, 'match', false); end if;
  if not exists (select 1 from bans b where b.player_id = p and b.status in ('forslag', 'aktiv')) then
    insert into bans (player_id, reason) values (p, jsonb_build_object('why', 'epost', 'ban', m.id, 'who', left(md5('dsb' || m.player_id), 10))) returning id into bid;
  end if;
  return jsonb_build_object('ok', true, 'match', true, 'ban', bid);
end $$;

create or replace function public.ban_mail_open(p text) returns bigint language sql stable security definer set search_path = public as $$
  select b.id from bans b where b.player_id = p and b.status in ('forslag', 'aktiv') and b.email_hmac is null order by b.id desc limit 1 $$;

revoke all on function public.ban_mail_next(int), public.ban_mail_set(bigint, text), public.ban_mail_check(text, text, timestamptz), public.ban_mail_open(text) from public, anon, authenticated;
grant execute on function public.ban_mail_next(int), public.ban_mail_set(bigint, text), public.ban_mail_check(text, text, timestamptz), public.ban_mail_open(text) to service_role;
