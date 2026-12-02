-- Steg 180, after the independent control of U4 (01.12.2026, Jonas' økt; docs/planer/utestenging.md): what the terms promise holds.
--
-- The terms § 10 (src/legal/vilkar.html, from 15 January 2027) say that a closed account cannot buy, that closing is never decided by
-- the machine alone (GDPR art. 22; players from 13 years), and that the player is told the reason. And the privacy policy says how long
-- a proposal is kept. What was missing:
--   * a closed account could still pay: shop-checkout writes the purchase with the service role (no player in the token), so the
--     statement trigger ban_block let it through. A row trigger on purchases now refuses a new purchase for a closed account
--   * ban_cfg.auto could be turned on from /admin (admin_ban_cfg): it is no longer set there, and stays off
--   * ban_state said 'bok' for every closing: it now gives the reason (bok: the save written in; epost: the address of a closed account;
--     admin: another serious breach, § 10) and the admin's own words, which the game shows
--   * a proposal nobody decided was kept for good (with the address' hash, ban_mail_open): ban_tidy turns it down after 90 days
-- Only additions: one trigger and its function, and three functions replaced with the same signatures (not called by a released game).

create or replace function public.ban_buy_block() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.player_id is not null and banned(new.player_id) then raise exception 'banned'; end if;
  return new;
end $$;
drop trigger if exists purchases_ban on public.purchases;
create trigger purchases_ban before insert on public.purchases for each row execute function public.ban_buy_block();

create or replace function public.ban_state() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); b bans; c ban_cfg;
begin
  if p is null then return jsonb_build_object('ok', false); end if;
  select * into c from ban_cfg limit 1;
  select * into b from bans x where x.player_id = p and x.status = 'aktiv' order by x.id desc limit 1;
  return jsonb_build_object('ok', true, 'banned', b.id is not null, 'at', b.set_at, 'strikes', strikes_live(p), 'max', c.max_strikes,
    'proposed', exists (select 1 from bans x where x.player_id = p and x.status = 'forslag'),
    'why', case when b.id is null then null when b.reason ->> 'why' = 'epost' then 'epost' when b.reason ->> 'by' = 'admin' then 'admin' else 'bok' end,
    'note', b.note,
    'until', case when b.id is not null then b.set_at + make_interval(days => c.keep_days) end);
end $$;

-- (auto is not set from here: a person closes an account, as the terms say)
create or replace function public.admin_ban_cfg(auto boolean default null, max_strikes int default null, from_at timestamptz default null) returns jsonb
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  update ban_cfg c set max_strikes = least(greatest(coalesce(admin_ban_cfg.max_strikes, c.max_strikes), 0), 5),
    from_at = coalesce(admin_ban_cfg.from_at, c.from_at);
  return (select to_jsonb(c) - 'id' from ban_cfg c limit 1);
end $$;

create or replace function public.ban_tidy() returns void language plpgsql security definer set search_path = public as $$
declare c ban_cfg;
begin
  select * into c from ban_cfg limit 1;
  perform ban_end(b.id, 'utlopt', 'tidy', null) from bans b where b.status = 'aktiv' and b.set_at < now() - make_interval(days => c.keep_days);
  perform ban_end(b.id, 'avvist', 'tidy', 'Ikke avgjort på 90 dager') from bans b where b.status = 'forslag' and b.at < now() - interval '90 days';
  delete from bans b where b.status in ('avvist', 'opphevet', 'utlopt') and coalesce(b.ended_at, b.at) < now() - make_interval(days => c.keep_days);
  delete from strikes s where s.at < now() - make_interval(days => c.keep_days)
     and not exists (select 1 from bans b where b.player_id = s.player_id and b.status in ('forslag', 'aktiv'));
end $$;

revoke all on function public.ban_buy_block(), public.ban_state(), public.admin_ban_cfg(boolean, int, timestamptz), public.ban_tidy() from public, anon, authenticated;
grant execute on function public.ban_state(), public.admin_ban_cfg(boolean, int, timestamptz) to authenticated;
