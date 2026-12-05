-- The card table in the pub in the cash check (Puben 2 P3, steg 194; Jonas 04.12.2026, asked whether the evening's 30 000 kr the bygd's
-- card players could lose should stay: «Ingen tak, endre sjekken»). The game (ui/09d-poker.js) plays Texas hold'em against two NPCs at
-- the card table, for game money, and books what a sitting won or lost as one posting when the player gets up. The cash check
-- (saves_cheat_check) reads how the cash rose from one save to the next; a win at the table came from nowhere it knew of. Now:
--   poker_ledger              each sitting's result as the game reports it (kroner won or lost, the hands, the pub's harbour), the
--                             player's own rows kept 30 days (taken away by the next report, and with the account)
--   poker_put(kr, hands, port)   the game reports a sitting (at most 120 an hour)
--   poker_port()              the most the two at one pub can have lost to her in two hours: what each brings to a hand at most
--                             (12 000 kr, PK.HAND in the game) times two. The game has no other limit (no cap on the stake, no cap on
--                             the evening); this is how much the server believes, not how much she may win: what is over stands
--                             unexplained as any rise does (the bucket, then the sum that leaks 300 000 kr a day)
--   saves_cheat_check         as in 20261130120000_cheat_shared.sql, with the sittings won since the save before (per harbour, at most
--                             poker_port() less what that harbour explained in the two hours before) among what explains a rise, and
--                             'poker' in a mark's data
-- Only additions and a body: one table, two new functions, the body of one (its signature as before). Safe to run again.

create table if not exists public.poker_ledger (
  id bigserial primary key,
  player_id text not null references public.players(id) on delete cascade,
  kr bigint not null check (kr between -100000000 and 100000000),
  hands int not null default 0 check (hands between 0 and 100000),
  port text not null default '',
  at timestamptz not null default now()
);
create index if not exists poker_ledger_player on public.poker_ledger (player_id, at desc);
alter table public.poker_ledger enable row level security;
revoke all on public.poker_ledger from anon, authenticated;

create or replace function public.poker_port() returns bigint language sql immutable set search_path = '' as $$ select 24000::bigint $$;
revoke all on function public.poker_port() from public, anon, authenticated;

create or replace function public.poker_put(kr bigint, hands int, port text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p text := pid(); pt text := left(regexp_replace(coalesce(poker_put.port, ''), '[^A-Za-z0-9ÆØÅæøå_-]', '', 'g'), 40);
begin
  if p is null then raise exception 'no player'; end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  if poker_put.kr is null or poker_put.kr < -100000000 or poker_put.kr > 100000000 or coalesce(poker_put.hands, -1) < 0 or poker_put.hands > 100000 then raise exception 'bad'; end if;
  if (select count(*) from poker_ledger where player_id = p and at > now() - interval '1 hour') >= 120 then raise exception 'too many'; end if;
  insert into poker_ledger (player_id, kr, hands, port) values (p, poker_put.kr, poker_put.hands, pt);
  delete from poker_ledger where player_id = p and at < now() - interval '30 days';
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.poker_put(bigint, int, text) from public, anon;
grant execute on function public.poker_put(bigint, int, text) to authenticated;

CREATE OR REPLACE FUNCTION public.saves_cheat_check()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare first boolean := (tg_op = 'INSERT'); osum jsonb; pl players; cc cheat_cash; since timestamptz; mkt jsonb; b record; st record; prior boolean;
  rise bigint; ain bigint := 0; aout bigint := 0; bsum jsonb; bkind text; hrs double precision; rate double precision; cap double precision;
  land double precision := 0; led bigint := 0; pok double precision := 0; rest double precision; tok double precision; used double precision; u double precision; acc double precision;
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
  -- the two there can have lost (POKER_PORT a pub in two hours; what is over stands unexplained, as before)
  -- (pk_now and pk_before: not b, which is the loop's record above)
  select coalesce(sum(least(pk_now.kr, greatest(0, poker_port() - coalesce(pk_before.kr, 0)))), 0) into pok
    from (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0 and x.at > since - interval '15 minutes' group by x.port) pk_now
    left join (select x.port, sum(x.kr) kr from poker_ledger x where x.player_id = new.player_id and x.kr > 0
                 and x.at <= since - interval '15 minutes' and x.at > since - interval '15 minutes' - interval '2 hours' group by x.port) pk_before on pk_before.port = pk_now.port;
  rest := rise - (land + led + pok + cap);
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
      'in', ain, 'out', aout, 'rise', rise, 'hours', round(hrs::numeric, 2), 'land', round(land), 'ledger', led, 'poker', round(pok), 'cap', round(cap), 'bucket', round(used),
      'unexplained', round(u), 'day', round(acc), 'first', first, 'market', jsonb_array_length(mkt) > 0,
      'types0', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(bsum -> 'types') e), ''), 200),
      'types1', left(coalesce((select string_agg(left(e, 16), ',') from jsonb_array_elements_text(new.summary -> 'types') e), ''), 200)));
  end if;
  return null;
exception when others then return null;   -- a check must never stop a save
end $function$;
