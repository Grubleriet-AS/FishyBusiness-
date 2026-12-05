-- Poker between players at the pub's card table (Puben 2 P4, steg 196; docs/planer/puben-2.md, Status 04.12.2026). Jonas' answers in the
-- question tool before anything was built: the law «Bygg og slipp som P3»; the table runs in «Databasen» (not the relay: the relay keeps
-- nothing, knows no account and is not on the test address); «Kortbordet må ha 4 stoler. NPCer sitter på ledige stoler, men flytter seg om
-- en ekte spiller ønsker å delta. På den måten prioriteres alltid ekte spillere» (a fourth NPC, «stram og hard»; the database plays the
-- NPCs by a simpler rule; an NPC gets up «Med en gang»); alone she plays in the game as before and moves here when another sits down
-- («Som i dag, bytt når noen kommer»); «Nei, bare innloggede»; the stakes «Som NPC-bordet» (buy-in from 2 000 kr, blinds 50/100, no cap);
-- «30 s, ut etter 2»; «Enhet stopper, IP merkes»; «Nettostrøm per par» (what A has won net from B over seven days counts as explained up
-- to 50 000 kr; over that, or between two on the same network, it stands unexplained; no cap at the table).
--
-- The table (one per pub, the pub's room as the chat has it: chatRoom in the game, [a-z0-9-]):
--   pk_tables   the hand in play: the deck (never given out), each chair's cards, the betting as core/09q-poker.js has it (4 chairs, 1-4)
--   pk_seats    who sits in each chair: a player at this table ('table'), a player playing alone in her own game who holds the chair
--               ('local', pk_here), or one of the bygd's three (alf, kare, ottar)
--   pk_npc      the three's purses per pub (4 000-12 000 kr, filled again two hours after; at most 12 000 to a hand)
--   pk_ledger   the money between the table and the save: 'buy' (kr < 0) when she sits down or brings more, 'out' (kr > 0) what she takes
--               up; the game applies each row once and marks it done (pk_pending, pk_done), as broker_ledger
--   pk_flow     who won what from whom in each hand (players only), and whether they sat on the same network; 30 days
-- The calls: pk_here(room, device) (alone at the table: holds the chair, tells her when someone wants to play), pk_sit(room, buy, device),
-- pk_state(room), pk_act(room, hand, move, to), pk_rebuy(room, kr), pk_leave(room), pk_pending(), pk_done(ids). The table moves when
-- someone asks (pk_state, pk_act) and once a minute by pg_cron (pk_tick_all): a move not made in 30 s is a fold, two in a row and she is
-- up (her stack back to the save through the ledger).
-- The cash check (saves_cheat_check): what the ledger paid out since the save before explains a rise, less what she won from one
-- opponent over 50 000 kr net in seven days, and less all she won from one on her own network. The local table's sittings as before
-- (poker_put), with poker_port() now 3 × 12 000 (the third NPC).
-- Only additions and bodies: five tables, new functions, the bodies of poker_port and saves_cheat_check (their signatures as before).
-- Safe to run again.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.pk_tables (
  room text primary key check (room ~ '^[a-z0-9-]{1,40}$'),
  hand bigint not null default 0,
  live boolean not null default false,
  done boolean not null default false,
  dealer int not null default 0,
  inh boolean[] not null default '{f,f,f,f}',
  who text[] not null default '{"","","",""}',
  gone boolean[] not null default '{f,f,f,f}',
  iph text[] not null default '{"","","",""}',
  stacks bigint[] not null default '{0,0,0,0}',
  bets bigint[] not null default '{0,0,0,0}',
  total bigint[] not null default '{0,0,0,0}',
  folded boolean[] not null default '{f,f,f,f}',
  allin boolean[] not null default '{f,f,f,f}',
  acted boolean[] not null default '{f,f,f,f}',
  won bigint[] not null default '{0,0,0,0}',
  score bigint[] not null default '{0,0,0,0}',
  holes int[] not null default '{-1,-1,-1,-1,-1,-1,-1,-1}',
  five int[] not null default '{}',
  board int[] not null default '{}',
  street int not null default 0,
  cur_bet bigint not null default 0,
  min_raise bigint not null default 100,
  raises int not null default 0,
  to_act int not null default 0,
  show boolean not null default false,
  log jsonb not null default '[]',
  pots jsonb not null default '[]',
  act_at timestamptz not null default now(),
  done_at timestamptz,
  updated_at timestamptz not null default now()
);
alter table public.pk_tables enable row level security;

create table if not exists public.pk_seats (
  room text not null references public.pk_tables(room) on delete cascade,
  seat int not null check (seat between 1 and 4),
  mode text not null check (mode in ('table', 'local', 'npc')),
  player_id text references public.players(id) on delete cascade,
  npc text check (npc in ('alf', 'kare', 'ottar')),
  stack bigint not null default 0 check (stack >= 0),
  buy bigint not null default 0,
  hands int not null default 0,
  device text,
  iph text,
  misses int not null default 0,
  leaving boolean not null default false,
  want_at timestamptz,
  seen_at timestamptz not null default now(),
  joined_at timestamptz not null default now(),
  primary key (room, seat),
  check ((mode = 'npc') = (npc is not null) and (mode = 'npc') = (player_id is null))
);
create unique index if not exists pk_seats_player on public.pk_seats (player_id) where player_id is not null;
create unique index if not exists pk_seats_npc on public.pk_seats (room, npc) where npc is not null;
alter table public.pk_seats enable row level security;

create table if not exists public.pk_npc (
  room text not null, npc text not null check (npc in ('alf', 'kare', 'ottar')),
  purse bigint not null default 0, kind text not null default 'forsiktig', at timestamptz not null default now(),
  primary key (room, npc)
);
alter table public.pk_npc enable row level security;

create table if not exists public.pk_ledger (
  id bigint generated always as identity primary key,
  player_id text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('buy', 'out')),
  room text not null default '',
  kr bigint not null,
  odd bigint not null default 0,
  data jsonb not null default '{}',
  created_at timestamptz not null default now(),
  done_at timestamptz
);
create index if not exists pk_ledger_open on public.pk_ledger (player_id) where done_at is null;
create index if not exists pk_ledger_done on public.pk_ledger (player_id, done_at) where done_at is not null;
alter table public.pk_ledger enable row level security;

create table if not exists public.pk_flow (
  id bigint generated always as identity primary key,
  winner text not null references public.players(id) on delete cascade,
  loser text not null references public.players(id) on delete cascade,
  kr bigint not null check (kr > 0),
  same_ip boolean not null default false,
  room text not null default '',
  at timestamptz not null default now()
);
create index if not exists pk_flow_winner on public.pk_flow (winner, at desc);
create index if not exists pk_flow_loser on public.pk_flow (loser, at desc);
alter table public.pk_flow enable row level security;
revoke all on public.pk_tables, public.pk_seats, public.pk_npc, public.pk_ledger, public.pk_flow from anon, authenticated;

-- the third NPC at the local table too (ui/09d-poker.js): three at a pub can lose 12 000 kr each to a hand
create or replace function public.poker_port() returns bigint language sql immutable set search_path = '' as $$ select 36000::bigint $$;
revoke all on function public.poker_port() from public, anon, authenticated;

-- ---------- the ranking: as eval7 in core/09q-poker.js, the same number (tests/sqltest.py holds them together) ----------
create or replace function public.pk_pack(cat int, k int[]) returns bigint language plpgsql immutable set search_path = '' as $$
declare v bigint := cat;
begin
  for i in 1..5 loop v := v * 16 + coalesce(k[i], 0); end loop;
  return v;
end $$;
create or replace function public.pk_stop(m int) returns int language plpgsql immutable set search_path = '' as $$
begin
  for top in reverse 12..4 loop if ((m >> (top - 4)) & 31) = 31 then return top; end if; end loop;
  if (m & 4111) = 4111 then return 3; end if;   -- (the wheel: A-2-3-4-5, five high)
  return -1;
end $$;
create or replace function public.pk_top(m int, n int) returns int[] language plpgsql immutable set search_path = '' as $$
declare o int[] := '{}';
begin
  for r in reverse 12..0 loop exit when cardinality(o) >= n; if (m & (1 << r)) <> 0 then o := o || r; end if; end loop;
  return o;
end $$;
create or replace function public.pk_eval7(cs int[]) returns bigint language plpgsql immutable set search_path = public as $$
declare cnt int[] := array_fill(0, array[13]); sm int[] := '{0,0,0,0}'; sc int[] := '{0,0,0,0}'; rm int := 0; c int; r int; s int; fs int := 0; t int;
  quads int[] := '{}'; trips int[] := '{}'; pairs int[] := '{}';
begin
  foreach c in array cs loop
    r := c >> 2; s := (c & 3) + 1; cnt[r + 1] := cnt[r + 1] + 1; sm[s] := sm[s] | (1 << r); sc[s] := sc[s] + 1; rm := rm | (1 << r);
  end loop;
  for k in 1..4 loop if sc[k] >= 5 then fs := k; exit; end if; end loop;
  if fs > 0 then t := pk_stop(sm[fs]); if t >= 0 then return pk_pack(8, array[t]); end if; end if;
  for q in reverse 12..0 loop
    if cnt[q + 1] = 4 then quads := quads || q; elsif cnt[q + 1] = 3 then trips := trips || q; elsif cnt[q + 1] = 2 then pairs := pairs || q; end if;
  end loop;
  if cardinality(quads) > 0 then return pk_pack(7, array[quads[1], (pk_top(rm & ~(1 << quads[1]), 1))[1]]); end if;
  if cardinality(trips) > 0 and (cardinality(trips) > 1 or cardinality(pairs) > 0) then
    return pk_pack(6, array[trips[1], case when cardinality(trips) > 1 then greatest(trips[2], coalesce(pairs[1], -1)) else pairs[1] end]);
  end if;
  if fs > 0 then return pk_pack(5, pk_top(sm[fs], 5)); end if;
  t := pk_stop(rm); if t >= 0 then return pk_pack(4, array[t]); end if;
  if cardinality(trips) > 0 then return pk_pack(3, array[trips[1]] || pk_top(rm & ~(1 << trips[1]), 2)); end if;
  if cardinality(pairs) >= 2 then return pk_pack(2, array[pairs[1], pairs[2]] || pk_top(rm & ~(1 << pairs[1]) & ~(1 << pairs[2]), 1)); end if;
  if cardinality(pairs) = 1 then return pk_pack(1, array[pairs[1]] || pk_top(rm & ~(1 << pairs[1]), 3)); end if;
  return pk_pack(0, pk_top(rm, 5));
end $$;
revoke all on function public.pk_pack(int, int[]), public.pk_stop(int), public.pk_top(int, int), public.pk_eval7(int[]) from public, anon, authenticated;

-- ---------- the betting, as core/09q-poker.js (newHand, legal, act, nextStreet, settle), with four chairs and the ones dealt in (inh) ----------
create or replace function public.pk_next(t pk_tables, i int, al boolean) returns int language plpgsql immutable set search_path = public as $$
declare j int;
begin
  for k in 1..4 loop
    j := ((i - 1 + k) % 4) + 1;
    if not t.inh[j] or t.folded[j] or t.allin[j] then continue; end if;
    if al or not t.acted[j] or t.bets[j] < t.cur_bet then return j; end if;
  end loop;
  return 0;
end $$;
-- the next chair dealt in after i (all of them, folded or not)
create or replace function public.pk_nextin(t pk_tables, i int) returns int language plpgsql immutable set search_path = public as $$
declare j int;
begin
  for k in 1..4 loop j := ((i - 1 + k) % 4) + 1; if t.inh[j] then return j; end if; end loop;
  return 0;
end $$;
create or replace function public.pk_put(t pk_tables, i int, x bigint) returns pk_tables language plpgsql immutable set search_path = public as $$
begin
  x := greatest(0, least(x, t.stacks[i]));
  t.stacks[i] := t.stacks[i] - x; t.bets[i] := t.bets[i] + x; t.total[i] := t.total[i] + x;
  if t.stacks[i] <= 0 then t.allin[i] := true; end if;
  return t;
end $$;
create or replace function public.pk_log(t pk_tables, i int, k text, x bigint) returns pk_tables language plpgsql immutable set search_path = public as $$
begin
  t.log := t.log || jsonb_build_array(jsonb_build_object('i', i - 1, 't', k, 'x', x, 's', t.street));
  return t;
end $$;
-- the hand back into its row (a plpgsql row cannot be written whole)
create or replace function public.pk_save(t pk_tables) returns void language sql set search_path = public as $$
  update pk_tables set (hand, live, done, dealer, inh, who, gone, iph, stacks, bets, total, folded, allin, acted, won, score, holes, five, board, street,
      cur_bet, min_raise, raises, to_act, show, log, pots, act_at, done_at, updated_at)
    = (t.hand, t.live, t.done, t.dealer, t.inh, t.who, t.gone, t.iph, t.stacks, t.bets, t.total, t.folded, t.allin, t.acted, t.won, t.score, t.holes, t.five, t.board, t.street,
      t.cur_bet, t.min_raise, t.raises, t.to_act, t.show, t.log, t.pots, t.act_at, t.done_at, t.updated_at)
  where room = t.room
$$;
-- the chair i still plays the hand in play for the one sitting there now
create or replace function public.pk_mine(t pk_tables, i int, w text) returns boolean language sql immutable set search_path = public as $$
  select coalesce(t.live and t.inh[i] and not t.gone[i] and t.who[i] = w, false)
$$;

-- what the chair to act may do: {i, call, canCheck, minTo, maxTo, canRaise, pot}
create or replace function public.pk_legal(t pk_tables) returns jsonb language plpgsql immutable set search_path = public as $$
declare i int := t.to_act; owe bigint; cl bigint; mx bigint; mn bigint;
begin
  if i < 1 or t.done or not t.live then return null; end if;
  owe := greatest(0, t.cur_bet - t.bets[i]); cl := least(owe, t.stacks[i]); mx := t.bets[i] + t.stacks[i];
  mn := case when t.cur_bet > 0 then t.cur_bet + t.min_raise else 100 end; if mn > mx then mn := mx; end if;
  return jsonb_build_object('i', i - 1, 'call', cl, 'canCheck', owe = 0, 'minTo', mn, 'maxTo', mx, 'canRaise', mx > t.cur_bet,
    'pot', (select sum(v) from unnest(t.total) v));
end $$;

-- the pots to the best hands (a split goes evenly, the odd kroner one at a time from the first chair after the button), and who won what
-- from whom (pk_flow, players only)
create or replace function public.pk_settle(t pk_tables) returns pk_tables language plpgsql set search_path = public as $$
declare live int[] := '{}'; lv bigint[]; prev bigint := 0; amt bigint; ca bigint[]; elig int[]; best bigint; win int[]; each_ bigint; odd bigint; w int; c int; pot bigint;
  fl jsonb := '{}'; key text; lvl bigint; n int; potsj jsonb := '[]';
begin
  t.to_act := 0; t.done := true; t.done_at := now();
  for i in 1..4 loop if t.inh[i] and not t.folded[i] then live := live || i; end if; end loop;
  if cardinality(live) = 1 then
    w := live[1]; pot := (select sum(v) from unnest(t.total) v);
    t.won[w] := pot; t.stacks[w] := t.stacks[w] + pot; potsj := jsonb_build_array(jsonb_build_object('amt', pot, 'win', jsonb_build_array(w - 1), 'refund', false));
    for i in 1..4 loop if i <> w and t.total[i] > 0 then key := w || ':' || i; fl := fl || jsonb_build_object(key, coalesce((fl ->> key)::bigint, 0) + t.total[i]); end if; end loop;
  else
    t.board := t.five[1:5]; t.show := true;
    foreach c in array live loop t.score[c] := pk_eval7(array[t.holes[2 * c - 1], t.holes[2 * c]] || t.five[1:5]); end loop;
    select array_agg(distinct x order by x) into lv from (select t.total[i] x from unnest(live) i where t.total[i] > 0) q;
    n := coalesce(cardinality(lv), 0);
    for li in 1..n loop
      lvl := lv[li]; ca := '{0,0,0,0}'; amt := 0;
      for i in 1..4 loop
        if t.inh[i] then
          ca[i] := least(t.total[i], lvl) - least(t.total[i], prev);
          if li = n then ca[i] := ca[i] + t.total[i] - least(t.total[i], lvl); end if;   -- (what a folded chair put in over the largest still in)
          amt := amt + ca[i];
        end if;
      end loop;
      elig := (select array_agg(i order by i) from unnest(live) i where t.total[i] >= lvl);
      if amt > 0 then
        best := (select max(t.score[i]) from unnest(elig) i);
        win := (select array_agg(i order by ((i - t.dealer - 1 + 8) % 4)) from unnest(elig) i where t.score[i] = best);
        each_ := amt / cardinality(win); odd := amt - each_ * cardinality(win);
        foreach w in array win loop
          t.won[w] := t.won[w] + each_ + case when odd > 0 then 1 else 0 end; t.stacks[w] := t.stacks[w] + each_ + case when odd > 0 then 1 else 0 end;
          if odd > 0 then odd := odd - 1; end if;
          for i in 1..4 loop
            if i <> w and ca[i] > 0 and not (i = any(win)) then key := w || ':' || i; fl := fl || jsonb_build_object(key, coalesce((fl ->> key)::bigint, 0) + ca[i] / cardinality(win)); end if;
          end loop;
        end loop;
        potsj := potsj || jsonb_build_array(jsonb_build_object('amt', amt, 'win', (select jsonb_agg(i - 1) from unnest(win) i), 'refund', cardinality(elig) = 1));
      end if;
      prev := lvl;
    end loop;
  end if;
  t.pots := potsj;
  -- (players only: an NPC's money is the NPC's purse, which the cash check knows the size of)
  for key in select jsonb_object_keys(fl) loop
    w := split_part(key, ':', 1)::int; c := split_part(key, ':', 2)::int;
    if (fl ->> key)::bigint > 0 and t.who[w] not like 'npc:%' and t.who[c] not like 'npc:%' and t.who[w] <> '' and t.who[c] <> ''
       and exists (select 1 from players where id = t.who[w]) and exists (select 1 from players where id = t.who[c]) then
      insert into pk_flow (winner, loser, kr, same_ip, room) values (t.who[w], t.who[c], (fl ->> key)::bigint, t.iph[w] <> '' and t.iph[w] = t.iph[c], t.room);
    end if;
  end loop;
  return t;
end $$;

create or replace function public.pk_street(t pk_tables) returns pk_tables language plpgsql set search_path = public as $$
declare n int;
begin
  loop
    t.bets := '{0,0,0,0}'; t.cur_bet := 0; t.min_raise := 100; t.raises := 0; t.acted := '{f,f,f,f}'; t.street := t.street + 1;
    if t.street >= 4 then return pk_settle(t); end if;
    t.board := t.five[1:(case t.street when 1 then 3 when 2 then 4 else 5 end)];
    select count(*) into n from generate_series(1, 4) i where t.inh[i] and not t.folded[i] and not t.allin[i];
    if n >= 2 then t.to_act := pk_next(t, t.dealer, true); t.act_at := now(); return t; end if;
  end loop;
end $$;

-- a move by the chair to act: 'fold' | 'check' | 'call' | 'raise' (to: a total bet this round); a check that cannot be made is a fold,
-- a raise not over the bet a call
create or replace function public.pk_move(t pk_tables, mv text, to_ bigint) returns pk_tables language plpgsql set search_path = public as $$
declare i int := t.to_act; g jsonb := pk_legal(t); x bigint; first boolean; sz bigint; nl int; a int[] := '{}'; owes boolean := false; lone boolean := false; mb bigint;
begin
  if g is null then return t; end if;
  if mv = 'check' and not (g ->> 'canCheck')::boolean then mv := 'fold'; end if;
  if mv = 'raise' then
    to_ := greatest((g ->> 'minTo')::bigint, least((g ->> 'maxTo')::bigint, coalesce(to_, 0)));
    if to_ <= t.cur_bet then mv := 'call';
    else
      first := t.cur_bet = 0; sz := to_ - t.cur_bet; if sz >= t.min_raise then t.min_raise := sz; end if; t.cur_bet := to_;
      t := pk_put(t, i, to_ - t.bets[i]); t.raises := t.raises + 1;
      for j in 1..4 loop if j <> i then t.acted[j] := false; end if; end loop;
      t := pk_log(t, i, case when t.allin[i] then 'allin' when first then 'bet' else 'raise' end, to_);
    end if;
  end if;
  if mv = 'call' then
    x := least((g ->> 'call')::bigint, t.stacks[i]); t := pk_put(t, i, x);
    t := pk_log(t, i, case when x = 0 then 'check' when t.allin[i] then 'allin' else 'call' end, x);
  elsif mv = 'check' then t := pk_log(t, i, 'check', 0);
  elsif mv <> 'raise' then t.folded[i] := true; t := pk_log(t, i, 'fold', 0);
  end if;
  t.acted[i] := true;
  select count(*) into nl from generate_series(1, 4) j where t.inh[j] and not t.folded[j];
  if nl = 1 then return pk_settle(t); end if;
  for j in 1..4 loop if t.inh[j] and not t.folded[j] and not t.allin[j] then a := a || j; if not t.acted[j] or t.bets[j] < t.cur_bet then owes := true; end if; end if; end loop;
  if cardinality(a) = 1 then
    select coalesce(max(t.bets[j]), 0) into mb from generate_series(1, 4) j where t.inh[j] and j <> a[1];
    lone := t.bets[a[1]] >= mb;
  end if;
  if not owes or cardinality(a) = 0 or lone then return pk_street(t); end if;
  t.to_act := pk_next(t, i, false); t.act_at := now();
  if t.to_act = 0 then return pk_street(t); end if;
  return t;
end $$;

-- a chair out of the hand in play without a move of its own (she got up, an NPC made room): folded; the hand goes on
create or replace function public.pk_out(t pk_tables, i int) returns pk_tables language plpgsql set search_path = public as $$
declare nl int;
begin
  if not t.live or t.done or not t.inh[i] or t.folded[i] then return t; end if;
  if t.to_act = i then return pk_move(t, 'fold', 0); end if;
  t.folded[i] := true; t := pk_log(t, i, 'fold', 0);
  select count(*) into nl from generate_series(1, 4) j where t.inh[j] and not t.folded[j];
  if nl = 1 then return pk_settle(t); end if;
  if t.to_act = 0 then return t; end if;
  -- (the one to act may now have nothing to answer)
  if not exists (select 1 from generate_series(1, 4) j where t.inh[j] and not t.folded[j] and not t.allin[j] and j <> t.to_act) and t.bets[t.to_act] >= t.cur_bet then return pk_street(t); end if;
  return t;
end $$;

-- ---------- the bygd's three at a table with players: by the hand's strength, the pot's odds, their type and a little bluff ----------
-- (the game's NPCs run a Monte Carlo of the cards not seen, POKER.npc; here a rule: the database plays them, Jonas 04.12.2026
-- «Databasen, enklere regel»). The strength against one hand, then against those still in.
create or replace function public.pk_strength(h int[], bd int[]) returns double precision language plpgsql immutable set search_path = public as $$
declare hi int := greatest(h[1] >> 2, h[2] >> 2); lo int := least(h[1] >> 2, h[2] >> 2); su boolean := (h[1] & 3) = (h[2] & 3); v bigint; vb bigint; cat int; s double precision;
  bonus double precision := 0; sc int[] := '{0,0,0,0}'; rm int := 0; c int;
begin
  if cardinality(bd) = 0 then
    if hi = lo then return 0.5 + hi * 0.033; end if;
    return 0.26 + hi * 0.025 + lo * 0.01 + case when su then 0.04 else 0 end + case when hi - lo = 1 then 0.03 else 0 end;
  end if;
  v := pk_eval7(h || bd); cat := (v / 1048576)::int;
  vb := case when cardinality(bd) >= 2 then pk_eval7(bd) else 0 end;
  if cardinality(bd) >= 2 and cat <= (vb / 1048576)::int then s := 0.18 + hi * 0.01;   -- (the hand plays the board)
  elsif cat = 0 then s := 0.1 + hi * 0.012;
  elsif cat = 1 then s := 0.36 + ((v / 65536) % 16) * 0.03;
  else s := (array[0.2, 0.5, 0.72, 0.8, 0.85, 0.88, 0.94, 0.98, 0.995, 1.0])[cat + 1];
  end if;
  if cardinality(bd) < 5 then   -- the draws
    foreach c in array h || bd loop sc[(c & 3) + 1] := sc[(c & 3) + 1] + 1; rm := rm | (1 << (c >> 2)); end loop;
    if sc[(h[1] & 3) + 1] = 4 or sc[(h[2] & 3) + 1] = 4 then bonus := bonus + 0.14; end if;
    for top in reverse 12..3 loop if ((rm >> (top - 3)) & 15) = 15 then bonus := bonus + 0.09; exit; end if; end loop;
  end if;
  return least(0.99, s + bonus);
end $$;

-- {t, to}: as POKER.npc, with the type's numbers as POKER.TYPES (and 'hard', the fourth at the table: «stram og hard»)
create or replace function public.pk_npc_move(t pk_tables, kind text) returns jsonb language plpgsql volatile set search_path = public as $$
declare g jsonb := pk_legal(t); i int; opp int; e double precision; base double precision; thr double precision; pot bigint; cl bigint; odds double precision; bluff boolean;
  m double precision; ra double precision; sz double precision; bl double precision; pr double precision; nev boolean := false; canr boolean; na int; stp bigint;
begin
  if g is null then return jsonb_build_object('t', 'check'); end if;
  case kind
    when 'los' then m := -0.07; ra := 0.26; sz := 0.85; bl := 0.12; pr := 0.02;
    when 'kare' then m := -1; ra := 0.5; sz := 0.7; bl := 0.02; pr := 0; nev := true;
    when 'hard' then m := 0.12; ra := 0.3; sz := 1.1; bl := 0.03; pr := 0.04;
    else m := 0.07; ra := 0.42; sz := 0.6; bl := 0.03; pr := 0.05;
  end case;
  i := (g ->> 'i')::int + 1;
  select count(*) - 1 into opp from generate_series(1, 4) j where t.inh[j] and not t.folded[j];
  select count(*) into na from generate_series(1, 4) j where t.inh[j] and not t.folded[j] and not t.allin[j];
  e := power(pk_strength(array[t.holes[2 * i - 1], t.holes[2 * i]], t.board), 0.75 + 0.25 * greatest(1, opp));
  base := 1.0 / (opp + 1); thr := base + (1 - base) * ra + pr * t.raises;
  pot := (g ->> 'pot')::bigint; cl := (g ->> 'call')::bigint; odds := cl::double precision / greatest(1, pot + cl); bluff := random() < bl;
  canr := (g ->> 'canRaise')::boolean and na > 1;
  if (g ->> 'canCheck')::boolean then
    if canr and (e > thr or (bluff and t.street > 0)) then
      stp := t.cur_bet + greatest(t.min_raise, (round(pot * sz * (case when e > thr + 0.2 then 1 else 0.6 end) / 50) * 50)::bigint);
      return jsonb_build_object('t', 'raise', 'to', least((g ->> 'maxTo')::bigint, greatest((g ->> 'minTo')::bigint, stp)));
    end if;
    return jsonb_build_object('t', 'check');
  end if;
  if canr and e > thr + 0.05 and t.raises < 3 then
    stp := t.cur_bet + greatest(t.min_raise, (round(pot * sz / 50) * 50)::bigint);
    return jsonb_build_object('t', 'raise', 'to', least((g ->> 'maxTo')::bigint, greatest((g ->> 'minTo')::bigint, stp)));
  end if;
  if nev or e >= odds + m + pr * t.raises then return jsonb_build_object('t', 'call'); end if;
  if canr and bluff and t.raises = 0 then
    stp := t.cur_bet + greatest(t.min_raise, (round(pot * sz * 0.7 / 50) * 50)::bigint);
    return jsonb_build_object('t', 'raise', 'to', least((g ->> 'maxTo')::bigint, greatest((g ->> 'minTo')::bigint, stp)));
  end if;
  return jsonb_build_object('t', 'fold');
end $$;

-- ---------- the people at the table ----------
-- an account that may play others: signed in, not a guest, with a player name, not banned (Jonas «Nei, bare innloggede»)
create or replace function public.pk_who() returns text language plpgsql stable security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then raise exception 'guest'; end if;
  if banned(p) then raise exception 'banned'; end if;
  if not exists (select 1 from names where player_id = p and removed_at is null) then raise exception 'name'; end if;
  return p;
end $$;
-- the network she comes from, as a keyed hash (HMAC with the server's secret in the Vault, rt_secret: an address cannot be worked back
-- from it without the key), never the address; kept while she sits, and only same or not in pk_flow
create or replace function public.pk_iph() returns text language plpgsql stable security definer set search_path = public as $$
declare h json := nullif(current_setting('request.headers', true), '')::json; ip text; k text;
begin
  -- (the address Cloudflare saw, as shop_gate reads its cf-ipcountry: not x-forwarded-for, whose first entry the client can write)
  ip := btrim(coalesce(h ->> 'cf-connecting-ip', ''));
  if ip = '' then return ''; end if;
  begin select v.decrypted_secret into k from vault.decrypted_secrets v where v.name = 'rt_secret' limit 1; exception when others then k := null; end;
  return encode(extensions.hmac('dsb-pk|' || ip, coalesce(k, 'dsb-pk-' || current_database()), 'sha256'), 'hex');
exception when others then return '';
end $$;
create or replace function public.pk_room_ok(r text) returns boolean language sql immutable set search_path = '' as $$ select r is not null and r ~ '^[a-z0-9-]{1,40}$' $$;

-- money from the table to her save (the ledger), and her chair empty
create or replace function public.pk_payout(r text, s pk_seats, kr bigint, why text) returns void language plpgsql set search_path = public as $$
declare odd bigint := 0;
begin
  if s.mode = 'npc' then
    update pk_npc set purse = purse + greatest(kr, 0) where room = r and npc = s.npc;
  elsif s.mode = 'table' then
    -- the unusual in this sitting (Jonas «Nettostrøm per par»): all she won from one on her own network, and what she won from one
    -- opponent over 50 000 kr net in seven days (what she won from him less what he won from her); the cash check takes it off
    select coalesce(sum(case when fw.ip > 0 then fw.kr else least(fw.kr, greatest(0, f7.won - f7.lost - 50000)) end), 0) into odd
      from (select x.loser, sum(x.kr) kr, sum(case when x.same_ip then x.kr else 0 end) ip from pk_flow x
             where x.winner = s.player_id and x.at >= s.joined_at group by x.loser) fw
      cross join lateral (select (select coalesce(sum(y.kr), 0) from pk_flow y where y.winner = s.player_id and y.loser = fw.loser and y.at > now() - interval '7 days') won,
                                 (select coalesce(sum(y.kr), 0) from pk_flow y where y.winner = fw.loser and y.loser = s.player_id and y.at > now() - interval '7 days') lost) f7;
    insert into pk_ledger (player_id, kind, room, kr, odd, data) values (s.player_id, 'out', r, greatest(kr, 0), least(odd, greatest(kr, 0)),
      jsonb_build_object('buy', s.buy, 'net', greatest(kr, 0) - s.buy, 'hands', s.hands, 'why', why));
  end if;
  delete from pk_seats where room = r and seat = s.seat;
end $$;

-- a chair given up now: out of the hand in play (folded), what is in front of her paid out
create or replace function public.pk_up(t pk_tables, s pk_seats, why text) returns pk_tables language plpgsql set search_path = public as $$
declare k bigint := s.stack;
begin
  if pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)) then
    t := pk_out(t, s.seat);
    k := t.stacks[s.seat]; t.stacks[s.seat] := 0; t.gone[s.seat] := true;   -- (her money in the pot stays in the pot, and who won it from her is kept)
  end if;
  perform pk_payout(t.room, s, k, why);
  return t;
end $$;

-- the three's purses: 4 000-12 000 kr each, again two hours after they were filled; Alf careful or loose
create or replace function public.pk_purse(r text, n text) returns pk_npc language plpgsql set search_path = public as $$
declare q pk_npc;
begin
  insert into pk_npc (room, npc, purse, kind, at) values (r, n, 4000 + floor(random() * 17) * 500, case when n = 'alf' then (array['forsiktig', 'los'])[1 + floor(random() * 2)::int] when n = 'kare' then 'kare' else 'hard' end, now())
    on conflict (room, npc) do update set purse = case when pk_npc.at < now() - interval '2 hours' then excluded.purse else pk_npc.purse end,
      kind = case when pk_npc.at < now() - interval '2 hours' then excluded.kind else pk_npc.kind end,
      at = case when pk_npc.at < now() - interval '2 hours' then now() else pk_npc.at end
    returning * into q;
  return q;
end $$;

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
    insert into pk_seats (room, seat, mode, npc, stack) values (t.room, free[1], 'npc', want, least(q.purse, 12000));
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

-- a hand done and shown for 5 s: each chair takes what is in front of it, the three put over 12 000 in their pocket and go when they are
-- empty, a player who missed two moves in a row or asked to go is up; then the next hand
create or replace function public.pk_finish(t pk_tables) returns pk_tables language plpgsql set search_path = public as $$
declare s pk_seats; k bigint;
begin
  for s in select * from pk_seats where room = t.room order by seat loop
    if s.mode <> 'local' and pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)) then
      k := t.stacks[s.seat];
      if s.mode = 'npc' and k > 12000 then update pk_npc set purse = purse + k - 12000 where room = t.room and npc = s.npc; k := 12000; end if;
      update pk_seats set stack = k where room = t.room and seat = s.seat; s.stack := k;
    end if;
    if s.mode = 'npc' and s.stack <= 0 then delete from pk_seats where room = t.room and seat = s.seat;
    elsif s.mode = 'table' and (s.leaving or s.misses >= 2) then perform pk_payout(t.room, s, s.stack, case when s.misses >= 2 then 'away' else 'up' end);
    end if;
  end loop;
  t.live := false; t.done := false; t.inh := '{f,f,f,f}'; t.who := '{"","","",""}'; t.gone := '{f,f,f,f}'; t.iph := '{"","","",""}';   -- (who and the network out of the row once the hand is done)
  return t;
end $$;

-- the table moves on as far as it can now: the three's moves (one each 1.2 s, so the players see them), a move not made in 30 s is a
-- fold (two in a row and she is up when the hand is done), a hand shown for 5 s gives way to the next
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
        t := pk_move(t, 'fold', 0);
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

-- every minute (pg_cron): the tables no one has asked about for 20 s, so a player gone away is folded and stood up, and her money paid out
create or replace function public.pk_tick_all() returns int language plpgsql set search_path = public as $$
declare r text; n int := 0;
begin
  for r in select room from pk_tables where updated_at < now() - interval '20 seconds' and (live or exists (select 1 from pk_seats s where s.room = pk_tables.room)) loop
    perform pk_tick(r); n := n + 1;
  end loop;
  delete from pk_flow where at < now() - interval '30 days';
  delete from pk_ledger where done_at < now() - interval '90 days';
  return n;
end $$;
revoke all on function public.pk_next(pk_tables, int, boolean), public.pk_nextin(pk_tables, int), public.pk_put(pk_tables, int, bigint), public.pk_log(pk_tables, int, text, bigint),
  public.pk_legal(pk_tables), public.pk_settle(pk_tables), public.pk_street(pk_tables), public.pk_move(pk_tables, text, bigint), public.pk_out(pk_tables, int),
  public.pk_save(pk_tables), public.pk_mine(pk_tables, int, text), public.pk_strength(int[], int[]), public.pk_npc_move(pk_tables, text), public.pk_who(), public.pk_iph(), public.pk_room_ok(text), public.pk_payout(text, pk_seats, bigint, text),
  public.pk_up(pk_tables, pk_seats, text), public.pk_purse(text, text), public.pk_deal(pk_tables), public.pk_finish(pk_tables), public.pk_tick(text), public.pk_tick_all() from public, anon, authenticated;

-- ---------- what a player sees: the table as it stands, her own cards, never another's before the showdown ----------
create or replace function public.pk_view(r text, p text) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare t pk_tables; me int; seats jsonb := '[]'; s record; g jsonb; mine jsonb := '[]';
begin
  select * into t from pk_tables where room = r;
  select seat into me from pk_seats where room = r and player_id = p;
  for s in select x.*, nm.name from pk_seats x left join names nm on nm.player_id = x.player_id and nm.removed_at is null where x.room = r order by x.seat loop
    seats := seats || jsonb_build_array(jsonb_build_object('seat', s.seat - 1, 'mode', s.mode, 'npc', s.npc, 'me', s.player_id = p,
      'from', case when s.player_id is not null then left(md5('dsb' || s.player_id), 10) end, 'user', s.name,
      'stack', case when pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)) then t.stacks[s.seat] else s.stack end,
      'in', pk_mine(t, s.seat, coalesce(s.player_id, 'npc:' || s.npc)),
      'misses', case when s.player_id = p then s.misses end, 'want', s.mode = 'local' and s.want_at > now() - interval '45 seconds'));
  end loop;
  if t.room is null then return jsonb_build_object('room', r, 'live', false, 'seats', seats, 'me', case when me is null then null else me - 1 end); end if;
  if me is not null and pk_mine(t, me, p) then mine := jsonb_build_array(t.holes[2 * me - 1], t.holes[2 * me]); end if;
  g := case when me is not null and t.live and not t.done and t.to_act = me then pk_legal(t) end;
  return jsonb_build_object('room', r, 'hand', t.hand, 'live', t.live, 'done', t.done, 'street', t.street, 'board', to_jsonb(t.board),
    'dealer', t.dealer - 1, 'toAct', t.to_act - 1, 'left', case when t.live and not t.done and t.to_act > 0 then greatest(0, ceil(extract(epoch from (t.act_at + interval '30 seconds' - now())))) end,
    'me', case when me is null then null else me - 1 end, 'mine', mine, 'legal', g, 'curBet', t.cur_bet, 'minRaise', t.min_raise,
    'bets', to_jsonb(t.bets), 'total', to_jsonb(t.total), 'folded', to_jsonb(t.folded), 'allin', to_jsonb(t.allin), 'inh', to_jsonb(t.inh), 'stacks', to_jsonb(t.stacks),
    'won', case when t.done then to_jsonb(t.won) end, 'score', case when t.done and t.show then to_jsonb(t.score) end, 'pots', case when t.done then t.pots end,
    -- (the cards of those still in at the showdown; a folded hand is never shown)
    'shown', case when t.done and t.show then (select jsonb_agg(case when t.inh[i] and not t.folded[i] then jsonb_build_array(t.holes[2 * i - 1], t.holes[2 * i]) else null end order by i) from generate_series(1, 4) i) end,
    'log', t.log, 'seats', seats);
end $$;
revoke all on function public.pk_view(text, text) from public, anon, authenticated;

-- alone at her own table (the game plays the NPCs): she holds a chair here so another who sits down knows she is there, and hears when
-- someone wants to play (then the game finishes her hand and moves her here). Called every few seconds while she sits. {want, seats}
create or replace function public.pk_here(room text, device text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pk_who(); r text := pk_here.room; free int; s pk_seats;
begin
  if not pk_room_ok(r) or coalesce(pk_here.device, '') !~ '^[A-Za-z0-9_-]{8,64}$' then raise exception 'bad'; end if;
  insert into pk_tables (room) values (r) on conflict do nothing;
  perform 1 from pk_tables where pk_tables.room = r for update;
  select * into s from pk_seats x where x.player_id = p;
  if s.seat is not null and s.room <> r and s.mode = 'local' then delete from pk_seats x where x.player_id = p and x.mode = 'local'; s := null; end if;   -- (a chair held alone in another pub: gone)
  if s.seat is not null and (s.room <> r or s.mode <> 'local') then raise exception 'seated'; end if;
  if s.seat is null then
    select i into free from generate_series(1, 4) i where not exists (select 1 from pk_seats x where x.room = r and x.seat = i) order by i <> 2, i limit 1;
    if free is null then return jsonb_build_object('want', false, 'full', true); end if;
    insert into pk_seats (room, seat, mode, player_id, device, iph) values (r, free, 'local', p, pk_here.device, pk_iph());
  else
    update pk_seats set seen_at = now(), device = pk_here.device where pk_seats.room = r and player_id = p;
  end if;
  return jsonb_build_object('want', exists (select 1 from pk_seats x where x.room = r and x.mode = 'table'), 'view', pk_view(r, p));
end $$;

-- sit down at the table with players: buy (kroner, from 2 000, in fifties) from the current account, as the game's save has it; a
-- player alone at her own table here takes her own chair; a full table makes an NPC get up at once (Jonas «Med en gang»)
create or replace function public.pk_sit(room text, buy bigint, device text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pk_who(); r text := pk_sit.room; t pk_tables; s pk_seats; mine pk_seats; seat_ int; cash bigint; dv text := coalesce(pk_sit.device, ''); lid bigint; ih text := pk_iph();
begin
  if not pk_room_ok(r) or dv !~ '^[A-Za-z0-9_-]{8,64}$' then raise exception 'bad'; end if;
  if pk_sit.buy is null or pk_sit.buy < 2000 or pk_sit.buy % 50 <> 0 or pk_sit.buy > 1000000000 then raise exception 'bad buy'; end if;
  -- (no more than the cash in her last save in the cloud, and some, since the save can be half a minute old)
  select nullif(x.summary ->> 'cash', '')::numeric::bigint into cash from saves x where x.player_id = p;
  if pk_sit.buy > greatest(coalesce(cash, 15000), 0) + 20000 then raise exception 'cash'; end if;
  insert into pk_tables (room) values (r) on conflict do nothing;
  select * into t from pk_tables where pk_tables.room = r for update;
  select * into mine from pk_seats x where x.player_id = p;
  if mine.seat is not null and mine.room <> r and mine.mode = 'local' then delete from pk_seats x where x.player_id = p and x.mode = 'local'; mine := null; end if;
  if mine.seat is not null and mine.room = r and mine.mode = 'table' then return jsonb_build_object('ok', true, 'ledger', null, 'view', pk_view(r, p)); end if;
  if mine.seat is not null and (mine.room <> r or mine.mode <> 'local') then raise exception 'seated'; end if;
  -- the same device at the table under another account: no (Jonas «Enhet stopper, IP merkes»)
  if exists (select 1 from pk_seats x where x.room = r and x.player_id <> p and x.device = dv) then raise exception 'device'; end if;
  if mine.seat is not null then seat_ := mine.seat;
  else
    select i into seat_ from generate_series(1, 4) i where not exists (select 1 from pk_seats x where x.room = r and x.seat = i) order by i <> 2, i limit 1;
    if seat_ is null then
      select * into s from pk_seats x where x.room = r and x.mode = 'npc' order by pk_mine(t, x.seat, 'npc:' || x.npc), x.stack, x.seat limit 1;
      if s.seat is null then raise exception 'full'; end if;
      t := pk_up(t, s, 'room'); seat_ := s.seat;
      perform pk_save(t);
    end if;
  end if;
  delete from pk_seats x where x.room = r and x.seat = seat_ and x.player_id = p;
  insert into pk_seats (room, seat, mode, player_id, stack, buy, device, iph) values (r, seat_, 'table', p, pk_sit.buy, pk_sit.buy, dv, ih);
  insert into pk_ledger (player_id, kind, room, kr, data) values (p, 'buy', r, -pk_sit.buy, jsonb_build_object('seat', seat_)) returning id into lid;
  -- (the others alone at their own tables here are asked to come)
  update pk_seats set want_at = now() where pk_seats.room = r and mode = 'local' and want_at is null;
  perform pk_tick(r);
  return jsonb_build_object('ok', true, 'ledger', lid, 'view', pk_view(r, p));
end $$;

-- the table as it stands, after it has moved on as far as it can
create or replace function public.pk_state(room text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or not pk_room_ok(pk_state.room) then raise exception 'bad'; end if;
  update pk_seats set seen_at = now() where pk_seats.room = pk_state.room and player_id = p and seen_at < now() - interval '5 seconds';
  perform pk_tick(pk_state.room);
  return pk_view(pk_state.room, p);
end $$;

-- her move in hand number «hand» (a move for a hand that is over is no move)
create or replace function public.pk_act(room text, hand bigint, mv text, to_kr bigint default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pk_who(); r text := pk_act.room; t pk_tables; me int;
begin
  if not pk_room_ok(r) or pk_act.mv not in ('fold', 'check', 'call', 'raise') then raise exception 'bad'; end if;
  select * into t from pk_tables where pk_tables.room = r for update;
  select seat into me from pk_seats where pk_seats.room = r and player_id = p and mode = 'table';
  if t.room is not null and me is not null and t.live and not t.done and t.hand = pk_act.hand and t.to_act = me and pk_mine(t, me, p) then
    t := pk_move(t, pk_act.mv, pk_act.to_kr);
    perform pk_save(t);
    update pk_seats set misses = 0, seen_at = now() where pk_seats.room = r and seat = me;
  end if;
  perform pk_tick(r);
  return pk_view(r, p);
end $$;

-- more to the table when she is out (stack 0 and not in a hand)
create or replace function public.pk_rebuy(room text, kr bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pk_who(); r text := pk_rebuy.room; s pk_seats; t pk_tables; cash bigint; lid bigint;
begin
  if not pk_room_ok(r) or pk_rebuy.kr is null or pk_rebuy.kr < 2000 or pk_rebuy.kr % 50 <> 0 or pk_rebuy.kr > 1000000000 then raise exception 'bad'; end if;
  select * into t from pk_tables where pk_tables.room = r for update;
  select * into s from pk_seats where pk_seats.room = r and player_id = p and mode = 'table';
  if s.seat is null then raise exception 'not seated'; end if;
  if s.stack > 0 or pk_mine(t, s.seat, p) then raise exception 'not out'; end if;
  select nullif(x.summary ->> 'cash', '')::numeric::bigint into cash from saves x where x.player_id = p;
  if pk_rebuy.kr > greatest(coalesce(cash, 15000), 0) + 20000 then raise exception 'cash'; end if;
  update pk_seats set stack = pk_rebuy.kr, buy = buy + pk_rebuy.kr, misses = 0 where pk_seats.room = r and seat = s.seat;
  insert into pk_ledger (player_id, kind, room, kr, data) values (p, 'buy', r, -pk_rebuy.kr, jsonb_build_object('seat', s.seat, 'rebuy', true)) returning id into lid;
  perform pk_tick(r);
  return jsonb_build_object('ok', true, 'ledger', lid, 'view', pk_view(r, p));
end $$;

-- up from the table (or from holding a chair alone): a hand in play is folded, what is in front of her goes to her save
create or replace function public.pk_leave(room text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pid(); r text := pk_leave.room; s pk_seats; t pk_tables;
begin
  if p is null or not pk_room_ok(r) then raise exception 'bad'; end if;
  select * into t from pk_tables where pk_tables.room = r for update;
  select * into s from pk_seats where pk_seats.room = r and player_id = p;
  if s.seat is null then return jsonb_build_object('ok', true); end if;
  t := pk_up(t, s, 'up');
  perform pk_save(t);
  perform pk_tick(r);
  return jsonb_build_object('ok', true);
end $$;

-- the ledger rows not yet in her save, and done when the game has them (as broker_pending, broker_done)
create or replace function public.pk_pending() returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', g.id, 'kind', g.kind, 'kr', g.kr, 'room', g.room, 'data', g.data, 'at', g.created_at) order by g.id), '[]'::jsonb)
    from pk_ledger g where g.player_id = pid() and g.done_at is null
$$;
create or replace function public.pk_done(ids bigint[]) returns void language sql security definer set search_path = public as $$
  update pk_ledger set done_at = now() where player_id = pid() and id = any(pk_done.ids) and done_at is null
$$;
revoke all on function public.pk_here(text, text), public.pk_sit(text, bigint, text), public.pk_state(text), public.pk_act(text, bigint, text, bigint),
  public.pk_rebuy(text, bigint), public.pk_leave(text), public.pk_pending(), public.pk_done(bigint[]) from public, anon;
grant execute on function public.pk_here(text, text), public.pk_sit(text, bigint, text), public.pk_state(text), public.pk_act(text, bigint, text, bigint),
  public.pk_rebuy(text, bigint), public.pk_leave(text), public.pk_pending(), public.pk_done(bigint[]) to authenticated;

-- ---------- the cash check: as in 20261204100000_poker_ledger.sql, with the table between players ----------
-- What the ledger paid out since the save before (pk_ledger 'out', the rows not done and those done since) explains a rise, less the
-- unusual: what she won in that time from one opponent over 50 000 kr net in seven days (what she won from him less what he won from
-- her), and all she won from one on her own network. The unusual stands unexplained as any rise does (the bucket, then the sum that
-- leaks 300 000 kr a day and marks the account over 300 000). Only the body; the signature and the trigger as before.
CREATE OR REPLACE FUNCTION public.saves_cheat_check()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare first boolean := (tg_op = 'INSERT'); osum jsonb; pl players; cc cheat_cash; since timestamptz; mkt jsonb; b record; st record; prior boolean;
  rise bigint; ain bigint := 0; aout bigint := 0; bsum jsonb; bkind text; hrs double precision; rate double precision; cap double precision;
  land double precision := 0; led bigint := 0; pok double precision := 0; rest double precision; tok double precision; used double precision; u double precision; acc double precision;
  pko double precision := 0; pku double precision := 0; pkx double precision := 0; pkb bigint := 0;
begin
  if first then osum := null; else
    if new.player_id is distinct from old.player_id then return null; end if;
    osum := old.summary;
  end if;
  if not cheat_sum_ok(new.summary) then   -- not readable: keep the last one that was, so the next has something to stand against
    if cheat_sum_ok(osum) then
      insert into cheat_cash (player_id, base) values (new.player_id, osum || jsonb_build_object('_at', extract(epoch from coalesce(old.updated_at, now()))))
        on conflict (player_id) do update set base = excluded.base;
    end if;
    -- a game from before HS5b, from cheat_old_from() on: out of the lists until it has saved with an updated game (a mark of its own
    -- kind, taken away below by the first save that can be read; the admin is not told of it)
    if now() >= cheat_old_from() and cheat_kr(new.summary) is not null
       and not coalesce((select q.game_admin from players q where q.id = new.player_id), false) then
      perform cheat_flag(new.player_id, 'old', 0, jsonb_build_object('why', 'old'));
    end if;
    return null;
  end if;
  update cheat_flags set cleared_at = now() where player_id = new.player_id and kind = 'old' and cleared_at is null;
  select * into pl from players where id = new.player_id;
  if coalesce(pl.game_admin, false) then return null; end if;
  select * into cc from cheat_cash c where c.player_id = new.player_id;
  since := case when first then coalesce(pl.created_at, now()) else coalesce(old.updated_at, now()) end;
  -- (the save before could not be read: the time runs from the last one that could, cheat_cash.base)
  if not first and not cheat_sum_ok(osum) and cheat_sum_ok(cc.base) and (cc.base ->> '_at') ~ '^[0-9]{1,12}(\.[0-9]+)?$' then
    since := least(since, to_timestamp((cc.base ->> '_at')::double precision));
  end if;
  if exists (select 1 from fixes f where f.player_id = new.player_id and f.revoked_at is null and (f.done_at is null or f.done_at > since - interval '15 minutes')) then return null; end if;
  -- (a boat handed over is in the game before broker_done says so: every row not yet done, and the ones done since the save before)
  select coalesce(jsonb_agg(g.data ->> 'type'), '[]'::jsonb) into mkt from broker_ledger g where g.player_id = new.player_id and g.kind = 'boat'
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  prior := cheat_sum_ok(osum) or cheat_sum_ok(cc.base) or exists (select 1 from save_hist h where h.player_id = new.player_id and cheat_sum_ok(h.summary));
  for b in
    select 'prev'::text k, osum s where cheat_sum_ok(osum)
    union all select 'kept', cc.base where not cheat_sum_ok(osum) and cheat_sum_ok(cc.base)
    union all select 'start', new.summary || jsonb_build_object('cash', 15000, 'bank', 0, 'debt', 0) where first
    -- (a new game as it is, for an account the check has read before: «Start på nytt» is never a rise)
    union all select 'new', jsonb_build_object('cash', 15000, 'bank', 0, 'debt', 0, 'types', jsonb_build_array('trebat'), 'licv', 0) where not first and prior
    union all select 'hist', h.summary from save_hist h where h.player_id = new.player_id and cheat_sum_ok(h.summary)
  loop
    select * into st from cheat_step(b.s, new.summary, mkt, b.k = 'new');
    if rise is null or st.rise < rise then rise := st.rise; ain := st.a_in; aout := st.a_out; bsum := b.s; bkind := b.k; end if;
  end loop;
  -- the table between players: a buy-in the game applied since the save before (pk_done, no slack) is money that must have been there,
  -- so it counts back on the rise; else money written in could hide behind a buy-in and come out explained as the payout (kontrollen 05.12.2026)
  if rise is not null then
    select coalesce(sum(-g.kr), 0) into pkb from pk_ledger g where g.player_id = new.player_id and g.kind = 'buy' and g.done_at > since and g.done_at <= now();
    rise := rise + pkb;
  end if;
  if rise is null or rise <= 0 then return null; end if;   -- (null: the first readable save of an account that has saved before)
  hrs := least(greatest(extract(epoch from (now() - since)) / 3600.0, 0), 21 * 24);
  select coalesce(sum(greatest(coalesce((select v.hold from cheat_vt v where v.vtype = left(e, 16)), 0), 500)), 500) * 30.0 into rate
    from jsonb_array_elements_text(new.summary -> 'types') e;
  cap := rate * hrs;
  if rise <= cap then return null; end if;
  select coalesce(sum(l.kg * 2 * coalesce((select s.kr from cheat_sp s where s.sp = l.sp), 150)), 0) into land
    from landings l where l.player_id = new.player_id and l.at > since - interval '15 minutes';
  select coalesce(sum(g.kr), 0) into led from broker_ledger g where g.player_id = new.player_id and g.kr > 0
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  -- the card table in the pub (20261204100000_poker_ledger.sql): what she won from the bygd's card players at each pub, at most what
  -- the three there can have lost (POKER_PORT a pub in two hours; what is over stands unexplained, as before)
  -- (pk_now and pk_before: not b, which is the loop's record above)
  select coalesce(sum(least(pk_now.kr, greatest(0, poker_port() - coalesce(pk_before.kr, 0)))), 0) into pok
    from (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0 and x.at > since - interval '15 minutes' group by x.port) pk_now
    left join (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0
                 and x.at <= since - interval '15 minutes' and x.at > since - interval '15 minutes' - interval '2 hours' group by x.port) pk_before on pk_before.port = pk_now.port;
  -- the table between players (20261205100000_poker_bord.sql): what the ledger paid out, less the unusual (Jonas «Nettostrøm per par»)
  -- (the unusual is worked out for each sitting when she gets up, pk_payout: pk_ledger.odd)
  select coalesce(sum(g.kr), 0), coalesce(sum(g.odd), 0) into pko, pku from pk_ledger g where g.player_id = new.player_id and g.kind = 'out'
     and (g.done_at is null or g.done_at > since - interval '15 minutes');
  pkx := greatest(0, pko - pku);
  rest := rise - (land + led + pok + pkx + cap);
  if rest <= 0 then return null; end if;
  -- the bucket: one hour of the fleet's hold at 30 kr a kg, full at the start, for what comes in one piece
  tok := least(rate, coalesce(cc.tok, rate) + rate * greatest(extract(epoch from (now() - coalesce(cc.tok_at, now()))) / 3600.0, 0));
  used := least(tok, rest); u := rest - used;
  acc := greatest(coalesce(cc.kr, 0) - 300000.0 * greatest(extract(epoch from (now() - coalesce(cc.at, now()))) / 86400.0, 0), 0) + u;
  insert into cheat_cash (player_id, kr, at, tok, tok_at) values (new.player_id, acc, now(), tok - used, now())
    on conflict (player_id) do update set kr = excluded.kr, at = excluded.at, tok = excluded.tok, tok_at = excluded.tok_at;
  if acc > 300000 then
    perform cheat_flag(new.player_id, 'cash', round(acc - 300000)::bigint, jsonb_build_object('v', 2, 'base', bkind,
      'cash0', cheat_kr(bsum), 'cash1', cheat_kr(new.summary), 'bank0', cheat_num(bsum, 'bank'), 'bank1', cheat_num(new.summary, 'bank'),
      'debt0', cheat_num(bsum, 'debt'), 'debt1', cheat_num(new.summary, 'debt'), 'w0', cheat_w(bsum), 'w1', cheat_w(new.summary),
      'in', ain, 'out', aout, 'rise', rise, 'hours', round(hrs::numeric, 2), 'land', round(land), 'ledger', led, 'poker', round(pok),
      'table', round(pkx), 'unusual', round(pku), 'buyin', pkb, 'cap', round(cap), 'bucket', round(used),
      'unexplained', round(u), 'day', round(acc), 'first', first, 'market', jsonb_array_length(mkt) > 0,
      'types0', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(bsum -> 'types') e), ''), 200),
      'types1', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(new.summary -> 'types') e), ''), 200)));
  end if;
  return null;
exception when others then return null;   -- a check must never stop a save
end $function$;

-- the minute's tick (pg_cron where it is; the local test database has none)
do $$ begin
  create extension if not exists pg_cron;
  perform cron.schedule('dsb-poker', '* * * * *', $c$ select public.pk_tick_all(); $c$);
exception when others then null;
end $$;
