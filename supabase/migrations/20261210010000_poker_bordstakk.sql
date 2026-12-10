-- The card table between players as poker is played elsewhere (Jonas 09.12.2026, asked by a player on Discord whether the NPCs were
-- capped at 12 000 kr: «ingen tak», as on the poker sites; and, asked what that did to the cash check, «Reiser seg ved 2×»). The bodies
-- of three functions from 20261205100000_poker_bord.sql, their signatures as before, and one column:
--   pk_finish   what an NPC has won stays in front of him into the next hand; before, what he had over 12 000 went back into his purse
--               (pk_npc) at the end of every hand, so a player saw kroner vanish from the table. An NPC who has doubled what he sat down
--               with gets up between hands and goes home with it: his stack into his purse and pk_npc.home_at set. Without that an NPC
--               could carry any sum from one player to another over a few hands, which the dumping check (pk_flow, players only) does
--               not see; before, the pocket did that.
--   pk_deal     an NPC sits down with his buy-in noted (pk_seats.buy, as a player's; at most 12 000, as before), and not while he is
--               home: he is back when his purse is filled again two hours on (pk_purse).
--   pk_tick     a move not made in 30 s is a check where it costs nothing, else a fold (before: always a fold); two in a row still stand
--               her up when the hand is done.
-- The money is the server's own at this table (the ledger pays out what is in front of her), so the cash check is not touched.
-- Only additions and bodies: the column pk_npc.home_at, and the bodies of functions already there. Safe to run again.

alter table public.pk_npc add column if not exists home_at timestamptz;

-- a new hand when two or more can play and a player is among them: the free chairs to the three first (their own chair if it is free)
create or replace function public.pk_deal(t pk_tables) returns pk_tables language plpgsql set search_path = public as $$
declare s pk_seats; q pk_npc; n int; d int[]; k int := 0; heads boolean; sbi int; bbi int; free int[]; home int; want text;
begin
  t.live := false; t.done := false;
  if not exists (select 1 from pk_seats where room = t.room and mode = 'table' and stack > 0) then
    for s in select * from pk_seats where room = t.room and mode = 'npc' loop perform pk_payout(t.room, s, s.stack, 'idle'); end loop;
    return t;
  end if;
  -- (a player alone at her own table who has been asked to join, gets 45 s to finish her hand and come)
  if exists (select 1 from pk_seats where room = t.room and mode = 'local' and want_at > now() - interval '45 seconds' and seen_at > now() - interval '20 seconds') then return t; end if;
  foreach want in array array['alf', 'kare', 'ottar'] loop
    if exists (select 1 from pk_seats where room = t.room and npc = want) then continue; end if;
    home := case want when 'alf' then 1 when 'kare' then 3 else 4 end;
    free := array(select i from generate_series(1, 4) i where not exists (select 1 from pk_seats x where x.room = t.room and x.seat = i) order by i <> home, i);
    if cardinality(free) = 0 then exit; end if;
    q := pk_purse(t.room, want); if q.purse <= 0 then continue; end if;
    if q.home_at is not null and q.home_at >= q.at then continue; end if;   -- (gone home with his winnings: back when his purse is filled again)
    insert into pk_seats (room, seat, mode, npc, stack, buy) values (t.room, free[1], 'npc', want, least(q.purse, 12000), least(q.purse, 12000));
    update pk_npc set purse = purse - least(q.purse, 12000) where room = t.room and npc = want;
  end loop;
  select array_agg(seat order by seat) into d from pk_seats where room = t.room and mode in ('table', 'npc') and stack > 0;
  n := coalesce(cardinality(d), 0);
  if n < 2 then return t; end if;
  t.hand := t.hand + 1; t.live := true; t.inh := '{f,f,f,f}'; t.who := '{"","","",""}'; t.gone := '{f,f,f,f}'; t.iph := '{"","","",""}'; t.stacks := '{0,0,0,0}';
  t.bets := '{0,0,0,0}'; t.total := '{0,0,0,0}'; t.folded := '{f,f,f,f}'; t.allin := '{f,f,f,f}'; t.acted := '{f,f,f,f}'; t.won := '{0,0,0,0}'; t.score := '{0,0,0,0}';
  t.holes := '{-1,-1,-1,-1,-1,-1,-1,-1}'; t.board := '{}'; t.street := 0; t.cur_bet := 0; t.min_raise := 100; t.raises := 0; t.show := false; t.log := '[]'; t.pots := '[]'; t.done_at := null;
  for s in select * from pk_seats where room = t.room and seat = any(d) loop
    t.inh[s.seat] := true; t.stacks[s.seat] := s.stack; t.who[s.seat] := coalesce(s.player_id, 'npc:' || s.npc); t.iph[s.seat] := coalesce(s.iph, '');
  end loop;
  -- the deck: 52 cards ordered by 16 random bytes each from the server's cryptographic source (pgcrypto), never sent to anyone
  select array_agg(c order by extensions.gen_random_bytes(16)) into d from generate_series(0, 51) c;
  for i in 1..4 loop if t.inh[i] then t.holes[2 * i - 1] := d[1 + k]; t.holes[2 * i] := d[1 + k + n]; k := k + 1; end if; end loop;
  t.five := d[2 * n + 1:2 * n + 5];
  t.dealer := pk_nextin(t, case when t.dealer between 1 and 4 then t.dealer else 4 end);
  heads := n = 2; sbi := case when heads then t.dealer else pk_nextin(t, t.dealer) end; bbi := pk_nextin(t, sbi);
  t := pk_put(t, sbi, 50); t := pk_log(t, sbi, 'sb', t.bets[sbi]); t := pk_put(t, bbi, 100); t := pk_log(t, bbi, 'bb', t.bets[bbi]); t.cur_bet := 100;
  t.to_act := pk_next(t, case when heads then ((t.dealer + 2) % 4) + 1 else bbi end, true); t.act_at := now();
  update pk_seats set hands = hands + 1 where room = t.room and seat = any(array(select i from generate_series(1, 4) i where t.inh[i])) and mode = 'table';
  if t.to_act = 0 or ((select count(*) from generate_series(1, 4) j where t.inh[j] and not t.folded[j] and not t.allin[j]) <= 1
       and not exists (select 1 from generate_series(1, 4) j where t.inh[j] and not t.folded[j] and not t.allin[j] and t.bets[j] < t.cur_bet)) then
    t.to_act := 0; t := pk_street(t);
  end if;
  return t;
end $$;

-- a hand done and shown for 5 s: each chair takes what is in front of it, the three keep what they won at the table, go home with it when
-- they have doubled what they sat down with and go when they are empty, a player who missed two moves in a row or asked to go is up; then
-- the next hand
create or replace function public.pk_finish(t pk_tables) returns pk_tables language plpgsql set search_path = public as $$
declare s pk_seats; k bigint;
begin
  for s in select * from pk_seats where room = t.room order by seat loop
    if s.mode <> 'local' and pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)) then
      k := t.stacks[s.seat];
      update pk_seats set stack = k where room = t.room and seat = s.seat; s.stack := k;
    end if;
    -- (one who has doubled what he sat down with gets up and goes home with it, his purse holding it till it is filled again)
    if s.mode = 'npc' and s.stack > 0 and s.stack >= 2 * coalesce(nullif(s.buy, 0), 12000) then
      update pk_npc set purse = purse + s.stack, home_at = now() where room = t.room and npc = s.npc;
      delete from pk_seats where room = t.room and seat = s.seat;
    elsif s.mode = 'npc' and s.stack <= 0 then delete from pk_seats where room = t.room and seat = s.seat;
    elsif s.mode = 'table' and (s.leaving or s.misses >= 2) then perform pk_payout(t.room, s, s.stack, case when s.misses >= 2 then 'away' else 'up' end);
    end if;
  end loop;
  t.live := false; t.done := false; t.inh := '{f,f,f,f}'; t.who := '{"","","",""}'; t.gone := '{f,f,f,f}'; t.iph := '{"","","",""}';   -- (who and the network out of the row once the hand is done)
  return t;
end $$;

-- the table moves on as far as it can now: the three's moves (one each 1.2 s, so the players see them), a move not made in 30 s is a
-- check where that costs nothing, else a fold (two in a row and she is up when the hand is done), a hand shown for 5 s gives way to the next
create or replace function public.pk_tick(r text) returns void language plpgsql set search_path = public as $$
declare t pk_tables; t0 pk_tables; s pk_seats; q pk_npc; mv jsonb;
begin
  select * into t from pk_tables where room = r for update;
  if t.room is null then return; end if;
  t0 := t;
  delete from pk_seats where room = r and mode = 'local' and seen_at < now() - interval '20 seconds';
  -- (a player at the table not heard from in 90 s and not in the hand, an empty stack waiting for nothing: up, her stack to the ledger)
  for s in select * from pk_seats x where x.room = r and x.mode = 'table' and x.seen_at < now() - interval '90 seconds' and not pk_mine(t, x.seat, x.player_id) loop
    perform pk_payout(r, s, s.stack, 'away');
  end loop;
  for step in 1..12 loop
    if t.live and not t.done then
      select * into s from pk_seats where room = r and seat = t.to_act;
      if s.seat is null or not pk_mine(t, t.to_act, coalesce(s.player_id, 'npc:' || s.npc)) then t := pk_move(t, 'fold', 0); continue; end if;
      if s.mode = 'npc' then
        exit when now() < t.act_at + interval '1.2 seconds';
        select * into q from pk_npc where room = r and npc = s.npc;
        mv := pk_npc_move(t, coalesce(q.kind, 'forsiktig'));
        t := pk_move(t, mv ->> 't', nullif(mv ->> 'to', '')::bigint);
      else
        exit when now() < t.act_at + interval '30 seconds';
        update pk_seats set misses = misses + 1 where room = r and seat = s.seat;
        t := pk_move(t, 'check', 0);   -- (a check where it costs nothing, else a fold: pk_move folds a check that cannot be made)
      end if;
    elsif t.live and t.done then
      exit when now() < t.done_at + interval '5 seconds';
      t := pk_finish(t);
    else
      t := pk_deal(t);
      exit when not t.live;
    end if;
  end loop;
  -- (the log kept short)
  if jsonb_array_length(t.log) > 40 then t.log := (select jsonb_agg(x) from (select x from jsonb_array_elements(t.log) with ordinality a(x, o) order by o offset jsonb_array_length(t.log) - 40) q); end if;
  if t is distinct from t0 then t.updated_at := now(); perform pk_save(t); end if;   -- (asked every 1.5 s: written only when it moved)
end $$;
