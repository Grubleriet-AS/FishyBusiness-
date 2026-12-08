-- Fiskarlag 2 FL4b part C (steg 202, 08.12.2026; docs/planer/fiskarlag-2.md «FL4b»: «en hjemmel som legges ut i kvotemarkedet, kan tilbys
-- lagets medlemmer i et døgn før den går ut til alle. Laget blir veien fra åpen til lukket gruppe.»). A right put out «to the lag first»
-- is seen, bid on and bought only by the members of the seller's lag for one day; then it is in the market for everyone, and the time the
-- seller chose runs from then. That it is unseen lies here, on the server: the game is never sent a listing it may not see.
--
--   listings.lag        the seller's lag when she put it out (null: an ordinary listing; a lag that ends sets it to null, so the listing
--                       is then in the market for everyone at once)
--   listings.lag_until  the end of the lag's day. until is that day and the hours chosen, so everyone gets the whole time she chose
--   listings.lag_told   «Ønsket hjemmel» has been told (km_tell): not when it is put out, as nobody outside the lag sees it then, but
--                       when the day is over (km_lag_open, run by the settlement every minute)
--   km_lag_sees         may this player see, bid on and buy the listing now: the one rule, asked by listings_get, listing_bid and listing_buy
--   km_put2             km_put with lag_first. A new name beside km_put, which the released game calls and which stands as it was
--                       (CLAUDE.md, «Migreringer er bakoverkompatible»). Only a right (a structure quota cannot take a boat from the open
--                       group to the closed), and only from a member of a lag with someone else in it: 'lag kind', 'no lag'
--   listings_get        the same arguments and the same answer as before, less what the player may not see; a listing with a lag's day
--                       has lag_until, and lag: true while only the lag sees it. A game from before this file reads it as it did
--   listing_bid, listing_buy   as before; a listing the player may not see is 'gone', as one that does not exist
--   listing_settle      as before, and tells «Ønsket hjemmel» of the listings whose day is over
-- Only additions and functions replaced with the same arguments: safe to run twice. Only game money; nothing here touches real money.

alter table public.listings add column if not exists lag bigint references public.lag2(id) on delete set null;
alter table public.listings add column if not exists lag_until timestamptz;
alter table public.listings add column if not exists lag_told boolean not null default false;
create index if not exists listings_lag_open on public.listings (lag_until) where state = 'open' and lag_until is not null and not lag_told;

-- may p see, bid on and buy l now? Everyone when it has no lag's day or the day is over; in the day the seller and the members of that lag
create or replace function public.km_lag_sees(l listings, p text) returns boolean
language sql stable security definer set search_path = public as $$
  select l.lag is null or l.lag_until is null or l.lag_until <= now() or coalesce(l.seller = p, false)
    or exists (select 1 from lag2_members m where m.player_id = p and m.lag = l.lag)
$$;

-- «Ønsket hjemmel» for the listings whose day with the lag is over: told once, as km_put tells an ordinary one when it is put out
create or replace function public.km_lag_open() returns int
language plpgsql security definer set search_path = public as $$
declare l listings; n int := 0;
begin
  for l in select * from listings where state = 'open' and lag_until is not null and not lag_told and (lag_until <= now() or lag is null) for update skip locked loop
    update listings set lag_told = true where id = l.id;
    perform km_tell(l); n := n + 1;
  end loop;
  return n;
end $$;

-- km_put (20261108230000_kvotemarked.sql) with lag_first: the same limits, checks and answer; with lag_first the listing is the lag's
-- alone for one day and then everyone's for the hours chosen. {id, until, item, lag_until}
create or replace function public.km_put2(vid text, item jsonb, value bigint, start_kr bigint, buynow bigint, hours int, seller_name text default '', lag_first boolean default false)
returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := broker_who(); it jsonb; b jsonb; k text; base text; l listings; lg bigint := null; day interval := interval '0';
begin
  if km_put2.vid is null or km_put2.vid = '' or length(km_put2.vid) > 16 then raise exception 'bad ref'; end if;
  it := km_item(km_put2.item); k := it->>'kind';
  if k = 'struct' and (it->>'until')::numeric - greatest((it->>'y')::numeric, km_year()) < 1 then raise exception 'short'; end if;   -- (KM.minLeft: a year on the shared clock)
  if km_put2.hours is null or km_put2.hours not in (1, 6, 24, 72) then raise exception 'bad hours'; end if;
  b := km_band(it);
  if km_put2.value is null or km_put2.value <= 0 or km_put2.value < (b->>'lo')::bigint or km_put2.value > (b->>'hi')::bigint then raise exception 'bad value'; end if;
  if km_put2.start_kr is null or km_put2.start_kr < ceil(km_put2.value * 0.4) or km_put2.start_kr > floor(km_put2.value * 1.6) then raise exception 'start'; end if;
  if km_put2.buynow is not null and (km_put2.buynow <= km_put2.start_kr or km_put2.buynow > floor(km_put2.value * 1.6)) then raise exception 'buynow'; end if;
  if coalesce(km_put2.lag_first, false) then
    if k <> 'right' then raise exception 'lag kind'; end if;
    select m.lag into lg from lag2_members m where m.player_id = p;
    if lg is null or not exists (select 1 from lag2_members o where o.lag = lg and o.player_id <> p) then raise exception 'no lag'; end if;
    day := interval '1 day';
  end if;
  perform 1 from players where id = p for update;   -- one listing at a time per player, so the count holds
  if (select count(*) from listings ls where ls.seller = p and ls.state = 'open') >= 3 then raise exception 'too many'; end if;
  base := split_part(km_put2.vid, '/', 1);
  if exists (select 1 from listings ls where ls.seller = p and ls.state = 'open'
               and (ls.vid = km_put2.vid or ls.vid = base or (k = 'right' and split_part(ls.vid, '/', 1) = base))) then raise exception 'listed'; end if;
  insert into listings (seller, seller_name, vid, kind, type, name, vessel, item, value, ref_kr, lic_kr, start_kr, buynow, hours, port, x, y, until, lag, lag_until)
    values (p, left(regexp_replace(coalesce(km_put2.seller_name, ''), '[<>&"]', '', 'g'), 40), km_put2.vid, k, null,
            case when k = 'right' then 'Hjemmel ' else 'Strukturkvote ' end || (it->>'hl'), '{}'::jsonb, it, km_put2.value, (b->>'kr')::bigint, 0,
            km_put2.start_kr, km_put2.buynow, km_put2.hours, '', null, null, now() + day + make_interval(hours => km_put2.hours),
            lg, case when lg is not null then now() + day end)
    returning * into l;
  if lg is null then perform km_tell(l); end if;   -- (with the lag first: told when the day is over, km_lag_open)
  return jsonb_build_object('id', l.id, 'until', l.until, 'item', it, 'lag_until', l.lag_until);
end $$;

-- a bid as before (20261108230000_kvotemarked.sql); a listing in its lag's day is 'gone' for the one who may not see it
create or replace function public.listing_bid(lid bigint, kr bigint, deliver text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := broker_who(); l listings; o bids; mn bigint; fee bigint;
begin
  perform listing_settle();
  select * into l from listings where id = listing_bid.lid for update;
  if l.id is null or l.state <> 'open' or l.until <= now() or not km_lag_sees(l, p) then raise exception 'gone'; end if;
  if l.seller = p then raise exception 'own'; end if;
  if l.top_player = p then raise exception 'top'; end if;
  if (select count(*) from bids b where b.player_id = p and b.at > now() - interval '1 minute') >= 20 then raise exception 'too many'; end if;
  mn := case when l.top_kr is null then l.start_kr else ceil(l.top_kr * 1.02)::bigint end;
  if listing_bid.kr is null or listing_bid.kr < mn then raise exception 'low %', mn; end if;
  if l.buynow is not null and listing_bid.kr >= l.buynow then raise exception 'buynow'; end if;
  if listing_bid.deliver is not null and length(listing_bid.deliver) > 40 then raise exception 'bad port'; end if;
  fee := case when l.kind = 'boat' and listing_bid.deliver is not null and listing_bid.deliver <> l.port then round(listing_bid.kr * 0.02)::bigint else 0 end;
  if not broker_cash_ok(p, listing_bid.kr + fee) then raise exception 'cash'; end if;
  for o in update bids set state = 'released' where listing = l.id and state = 'held' returning * loop
    insert into broker_ledger (player_id, kind, listing, kr, data) values (o.player_id, 'release', l.id, o.kr + o.fee, jsonb_build_object('name', l.name, 'why', 'outbid', 'by', listing_bid.kr));
  end loop;
  insert into bids (listing, player_id, kr, fee, deliver) values (l.id, p, listing_bid.kr, fee, case when fee > 0 then listing_bid.deliver end);
  insert into broker_ledger (player_id, kind, listing, kr, data) values (p, 'bid', l.id, -(listing_bid.kr + fee), jsonb_build_object('name', l.name, 'bid', listing_bid.kr, 'fee', fee));
  update listings set top_kr = listing_bid.kr, top_player = p, bids_n = bids_n + 1 where id = l.id;
  return jsonb_build_object('ok', true, 'top_kr', listing_bid.kr, 'next', ceil(listing_bid.kr * 1.02)::bigint, 'until', l.until, 'fee', fee);
end $$;

-- «Kjøp nå» as before; a listing in its lag's day is 'gone' for the one who may not see it
create or replace function public.listing_buy(lid bigint, deliver text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := broker_who(); l listings; o bids; fee bigint;
begin
  perform listing_settle();
  select * into l from listings where id = listing_buy.lid for update;
  if l.id is null or l.state <> 'open' or l.until <= now() or not km_lag_sees(l, p) then raise exception 'gone'; end if;
  if l.seller = p then raise exception 'own'; end if;
  if l.buynow is null then raise exception 'no buynow'; end if;
  if listing_buy.deliver is not null and length(listing_buy.deliver) > 40 then raise exception 'bad port'; end if;
  fee := case when l.kind = 'boat' and listing_buy.deliver is not null and listing_buy.deliver <> l.port then round(l.buynow * 0.02)::bigint else 0 end;
  if not broker_cash_ok(p, l.buynow + fee) then raise exception 'cash'; end if;
  for o in update bids set state = 'released' where listing = l.id and state = 'held' returning * loop
    insert into broker_ledger (player_id, kind, listing, kr, data) values (o.player_id, 'release', l.id, o.kr + o.fee, jsonb_build_object('name', l.name, 'why', 'bought'));
  end loop;
  insert into bids (listing, player_id, kr, fee, deliver, state) values (l.id, p, l.buynow, fee, case when fee > 0 then listing_buy.deliver end, 'won');
  insert into broker_ledger (player_id, kind, listing, kr, data) values (p, 'buy', l.id, -(l.buynow + fee), jsonb_build_object('name', l.name, 'price', l.buynow, 'fee', fee));
  update listings set bids_n = bids_n + 1, top_kr = l.buynow, top_player = p where id = l.id;
  perform broker_sold(l, p, l.buynow, case when fee > 0 then listing_buy.deliver end);
  return jsonb_build_object('ok', true, 'price', l.buynow, 'fee', fee);
end $$;

-- what is for sale, as before (20261108230000_kvotemarked.sql), less the listings in their lag's day for those outside the lag
-- (km_lag_sees). A listing put out to a lag first has lag_until, and lag: true while only the lag sees it
create or replace function public.listings_get(x real default null, y real default null, r real default null, kind text default 'boat') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); out jsonb; ks text[];
begin
  if p is null then raise exception 'not signed in'; end if;
  ks := case coalesce(listings_get.kind, 'boat') when 'boat' then array['boat'] when 'right' then array['right'] when 'struct' then array['struct'] when 'km' then array['right', 'struct'] end;
  if ks is null then raise exception 'bad kind'; end if;
  perform listing_settle();
  select jsonb_build_object(
    'now', now(),
    'list', coalesce((select jsonb_agg(z.j order by z.d, z.u) from (
        select jsonb_build_object('id', l.id, 'type', l.type, 'name', l.name, 'vessel', l.vessel - 'pgear', 'value', l.value, 'lic_kr', l.lic_kr, 'start', l.start_kr,
          'buynow', l.buynow, 'top', l.top_kr, 'bids', l.bids_n, 'port', l.port, 'x', l.x, 'y', l.y, 'at', l.created_at, 'until', l.until, 'seller', l.seller_name,
          'mine', l.seller = p, 'top_me', l.top_player = p, 'kind', l.kind) || case when l.kind = 'boat' then '{}'::jsonb else jsonb_build_object('item', l.item) end
          || case when l.lag_until is null then '{}'::jsonb else jsonb_build_object('lag_until', l.lag_until, 'lag', l.lag is not null and l.lag_until > now()) end j,
          case when l.kind <> 'boat' or listings_get.x is null or listings_get.y is null then 0 else sqrt(power(l.x - listings_get.x, 2) + power(l.y - listings_get.y, 2)) end d,
          l.until u
        from listings l where l.state = 'open' and l.until > now() and l.kind = any(ks) and km_lag_sees(l, p)
          and (l.kind <> 'boat' or listings_get.r is null or listings_get.x is null or listings_get.y is null
               or sqrt(power(l.x - listings_get.x, 2) + power(l.y - listings_get.y, 2)) <= listings_get.r)
        order by d, l.until limit 200) z), '[]'::jsonb),
    'mine', coalesce((select jsonb_agg(jsonb_build_object('id', l.id, 'vid', l.vid, 'name', l.name, 'state', l.state, 'start', l.start_kr, 'buynow', l.buynow, 'top', l.top_kr,
          'bids', l.bids_n, 'until', l.until, 'price', l.price, 'port', l.port, 'kind', l.kind) || case when l.kind = 'boat' then '{}'::jsonb else jsonb_build_object('item', l.item) end
          || case when l.lag_until is null then '{}'::jsonb else jsonb_build_object('lag_until', l.lag_until, 'lag', l.lag is not null and l.lag_until > now()) end
          order by l.created_at desc)
        from listings l where l.seller = p and l.kind = any(ks) and (l.state = 'open' or l.settled_at > now() - interval '1 day')), '[]'::jsonb),
    'bids', coalesce((select jsonb_agg(jsonb_build_object('listing', b.listing, 'kr', b.kr, 'fee', b.fee, 'top', l.top_kr, 'until', l.until, 'name', l.name, 'state', l.state, 'kind', l.kind))
        from bids b join listings l on l.id = b.listing where b.player_id = p and b.state = 'held'), '[]'::jsonb),
    'sold', coalesce((select jsonb_agg(jsonb_build_object('type', s.type, 'price', s.price, 'port', s.port, 'at', s.settled_at, 'kind', s.kind)
          || case when s.kind = 'boat' then '{}'::jsonb else jsonb_build_object('id', s.item->>'id', 'value', s.value) end order by s.settled_at desc)
        from (select * from listings l where l.state = 'sold' and l.kind = any(ks) and l.settled_at > now() - interval '30 days' order by l.settled_at desc
              limit case when 'boat' = any(ks) then 12 else 30 end) s), '[]'::jsonb)
  ) into out;
  return out;
end $$;

-- the settlement as before (20261107140000_broker.sql), and «Ønsket hjemmel» told of the listings whose day with the lag is over
create or replace function public.listing_settle() returns int
language plpgsql security definer set search_path = public as $$
declare l listings; b bids; n int := 0;
begin
  for l in select * from listings where state = 'open' and (until <= now() or seller is null) order by until for update skip locked loop
    select * into b from bids where listing = l.id and state = 'held' order by kr desc limit 1;
    if l.seller is null then
      update listings set state = 'cancelled', settled_at = now() where id = l.id;
      if b.id is not null then update bids set state = 'released' where id = b.id;
        insert into broker_ledger (player_id, kind, listing, kr, data) values (b.player_id, 'release', l.id, b.kr + b.fee, jsonb_build_object('name', l.name, 'why', 'gone')); end if;
    elsif b.id is not null then
      update bids set state = 'won' where id = b.id;
      perform broker_sold(l, b.player_id, b.kr, b.deliver);
    else
      update listings set state = 'unsold', settled_at = now() where id = l.id;
      insert into broker_ledger (player_id, kind, listing, kr, data) values (l.seller, 'back', l.id, 0, jsonb_build_object('vid', l.vid, 'name', l.name, 'why', 'unsold'));
    end if;
    n := n + 1;
  end loop;
  -- the old: ledger rows applied 90 days ago, listings closed 120 days ago (the sold ones are the price anchor for 30 days)
  delete from broker_ledger g where g.done_at < now() - interval '90 days';
  delete from listings x where x.state <> 'open' and x.settled_at < now() - interval '120 days';
  perform km_lag_open();
  return n;
end $$;

revoke all on function public.km_lag_sees(listings, text), public.km_lag_open(), public.km_put2(text, jsonb, bigint, bigint, bigint, int, text, boolean),
  public.listing_bid(bigint, bigint, text), public.listing_buy(bigint, text), public.listings_get(real, real, real, text), public.listing_settle()
  from public, anon, authenticated;
grant execute on function public.km_put2(text, jsonb, bigint, bigint, bigint, int, text, boolean), public.listing_bid(bigint, bigint, text), public.listing_buy(bigint, text),
  public.listings_get(real, real, real, text) to authenticated;
grant execute on function public.listing_settle() to service_role;
