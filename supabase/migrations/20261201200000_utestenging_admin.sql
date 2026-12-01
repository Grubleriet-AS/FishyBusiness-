-- Steg 180 U5 (01.12.2026, Jonas' økt; docs/planer/utestenging.md): the admin's part of closing an account, and what is to be paid back.
--
-- Jonas 01.12.2026, choice U-E: «Refunder det ubrukte». A closed account keeps nothing it can use (no cloud, no lists, no markets), and
-- the supplier may not keep the price of what is not delivered (digitalytelsesloven §§ 37 and 45). What is to be paid back is read
-- here, per purchase, and shown in /admin with the payment's place in Stripe; the admin pays it back in Stripe, and the webhook marks the
-- purchase refunded as it does today (shop_refund). Nothing here moves money.
--   ban_refund(p)      the account's paid purchases, each with what is left of it: a haill, a yard or a hop not used is all left; a tune
--                      or a skippertak started is left for the hours it has not run; a design is the player's for good and is kept;
--                      what is used up is nothing. kr is the purchase's price times what is left (a bundle's grants share it equally)
--   admin_ban_list()   the bans with the public id, the name, the warnings and the refund (replaces the one from
--                      20261201170000_utestenging.sql, the same signature; only /admin calls it)
--   admin_ban_new(who) the admin closes an account at once, by its public id or WorkOS id (a mark seen, or Jonas' word): a proposal set
--                      in one step, with the reason
-- Only additions: new functions, and one replaced with the same signature.

-- the hours a tune or a skippertak runs (core: TRIM and SKIP in the shop; std, light and max are game days, six game hours to the hour)
create or replace function public.ban_grant_hours(g jsonb) returns double precision language sql immutable set search_path = '' as $$
  select case g ->> 'give'
    when 'trim' then case g ->> 'k' when 't2' then 2 when 't8' then 8 when 't24' then 24 when 't72' then 72 when 'ic' then 48 when 'pump' then 24 when 'turbo' then 72 end
    when 'skip' then case g ->> 'k' when 's2' then 2 when 's8' then 8 when 's24' then 24 when 's72' then 72 when 'light' then 4 when 'std' then 8 when 'max' then 16 end
  end::double precision $$;

-- what is left of one grant, 0 to 1
create or replace function public.ban_grant_left(g grants) returns double precision language sql stable set search_path = public as $$
  select case
    when g.revoked_at is not null then 0
    when g.data ->> 'give' = 'cos' then 0
    when g.data ->> 'give' in ('haill', 'yard', 'hopp') then case when g.used_at is null then 1 else 0 end
    when g.data ->> 'give' in ('trim', 'skip') then case when g.done_at is null then 1
      when ban_grant_hours(g.data) is null then 0
      else greatest(0, 1 - extract(epoch from (now() - g.done_at)) / 3600 / ban_grant_hours(g.data)) end
    else 0 end $$;

create or replace function public.ban_refund(p text) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', u.id, 'product', u.product_id, 'name', pr.name_no, 'kr', u.amount_nok, 'paid', u.paid_at, 'pi', u.payment_intent,
      'left', round(x.lf::numeric, 3), 'back', round(coalesce(u.amount_nok, 0) * x.lf),
      'what', case when x.cos then 'varig' when x.lf >= 0.999 then 'ubrukt' when x.lf > 0 then 'delvis' else 'brukt' end) order by u.paid_at), '[]'::jsonb)
    from purchases u left join products pr on pr.id = u.product_id,
    lateral (select coalesce(avg(ban_grant_left(g)), 0) lf, coalesce(bool_and(g.data ->> 'give' = 'cos'), pr.kind = 'skin') cos from grants g where g.purchase_id = u.id) x
   where u.player_id = p and u.status = 'paid' $$;

create or replace function public.admin_ban_list() returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return jsonb_build_object('cfg', (select to_jsonb(c) - 'id' from ban_cfg c limit 1),
    'bans', (select coalesce(jsonb_agg(jsonb_build_object('id', b.id, 'player', b.player_id, 'who', left(md5('dsb' || b.player_id), 10), 'status', b.status, 'reason', b.reason, 'at', b.at,
               'set_at', b.set_at, 'set_by', b.set_by, 'ended_at', b.ended_at, 'note', b.note, 'hmac', b.email_hmac is not null,
               'name', coalesce((select nm.name from names nm where nm.player_id = b.player_id and nm.removed_at is null), ''),
               'gone', not exists (select 1 from players x where x.id = b.player_id),
               'strikes', strikes_live(b.player_id),
               'refund', case when b.status in ('forslag', 'aktiv') then ban_refund(b.player_id) else '[]'::jsonb end) order by b.id desc), '[]'::jsonb)
             from (select * from bans order by (status in ('forslag', 'aktiv')) desc, id desc limit 100) b),
    'strikes', (select coalesce(jsonb_agg(jsonb_build_object('player', s.player_id, 'who', left(md5('dsb' || s.player_id), 10), 'n', s.n, 'seen', s.seen, 'last', s.last)), '[]'::jsonb)
                from (select player_id, count(*) n, count(seen_at) seen, max(at) last from strikes where revoked_at is null group by player_id order by max(at) desc limit 100) s));
end $$;

-- the admin closes an account at once (a mark seen in Juks, or Jonas' word): the open proposal is set, or a new one is made and set
create or replace function public.admin_ban_new(who text, why text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text; bid bigint;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  if coalesce(btrim(why), '') = '' then raise exception 'why'; end if;
  p := fix_who(who); if p is null then return jsonb_build_object('ok', false, 'why', 'none'); end if;
  if banned(p) then return jsonb_build_object('ok', false, 'why', 'already'); end if;
  select b.id into bid from bans b where b.player_id = p and b.status = 'forslag';
  if bid is null then
    insert into bans (player_id, reason) values (p, jsonb_build_object('by', 'admin', 'strikes', strikes_live(p),
      'flags', (select coalesce(jsonb_agg(jsonb_build_object('flag', f.id, 'kind', f.kind, 'over', f.over, 'at', f.at) order by f.id), '[]'::jsonb) from cheat_flags f where f.player_id = p and f.kind in ('bok', 'cash', 'land'))))
      returning id into bid;
  end if;
  update bans set note = left(btrim(why), 500) where id = bid;
  perform ban_activate(bid, pid());
  return jsonb_build_object('ok', true, 'id', bid, 'pub', left(md5('dsb' || p), 10));
end $$;

revoke all on function public.ban_grant_hours(jsonb), public.ban_grant_left(grants), public.ban_refund(text), public.admin_ban_list(), public.admin_ban_new(text, text) from public, anon, authenticated;
grant execute on function public.admin_ban_list(), public.admin_ban_new(text, text) to authenticated;
