-- Fiskarlag 2, FL8 (steg 206; docs/planer/fiskarlag-2.md, docs/planer/fiskarlag-2-fadder.md; core/09r-lag.js LAG_FAD, ui/10x-lag.js,
-- ui/10f-cloud.js lagLinkClaim): the link into a lag, and the fadder of a new member.
--
-- Jonas' choices 08.12.2026: the «drypp» is honour and points in the step of the lag's week, never kroner or luck («Heder og
-- ukepoeng»); every member can share the link and the lag's mode decides what it does («Alle deler, modus styrer»); the fadder sees
-- which milestones of «Første uke på sjøen» the apprentice has taken, the ticks only, after the apprentice has been told, and she
-- can turn it off («Bare haker, med beskjed»).
--
--  * the link: detstorebla.no/?lag=<code>, one code per member and lag (lag2_lenke_get makes it). The game keeps the code on the
--    device over the first trip and the sign-up and hands it in when the player is registered (lag2_lenke_claim). An open lag: in.
--    A lag that takes in by request: a request, but in when the one who shared it is the formann or on the board (her link is an
--    invitation). A closed lag: only a link from the formann or the board lets in. A player who is in a lag stays where she is.
--  * the gift of a recruitment: 5 points in the step of the lag's week when the new one is in the lag and has a landing on the
--    account (the server reads landings itself), only for an account younger than 14 days and once per account, for good. Five a
--    week per recruiter: the sixth is marked (over) and gives nothing. The rows stay when a lag ends or an account is deleted, so
--    the count of the week cannot be started again.
--  * the fadder: a member with ten years of sea time (players.fs, the server's own) says she takes apprentices
--    (lag2_members.fadder). A new account (under 14 days) in the lag gets one: the one who recruited her when she takes apprentices,
--    else the fadder with the fewest (three at a time at the most).
--  * the milestones: the apprentice's game says which are taken (lag2_laer_put), the ids only. When all seven of a chapter are
--    there, and for the first chapter the server sees a landing, one event is written per apprentice and chapter: the fadder's
--    honour (the badge is counted from them) and 5 points in the step of the week, three such a week at the most.
--  * the first ice and bait: the fadder gives 200 kg of ice and 20 kg of bait from her own stock, once per apprentice, written in
--    the ledger of «Be laget» (20261208070000_lag2_help.sql) and fetched by the apprentice in two steps as every part there. The
--    ceilings of «Be laget» hold: ten parts a day from one giver, 4 000 kr of value a day to one member.
--  * the lag: recruitment and fadder give a lag 100 points a week at the most.
--
-- What moves is never kroner, luck, gear, a boat or anything bought: no function here takes an amount. An account that is banned,
-- a guest or out of what is shared (cheat_out_world) gives and gets nothing, and its points do not count while it is so.
--
-- Only additions, safe to run twice: four tables, a column with a default, new functions, and a new body with the same signature
-- for lag2_help_gp (20261208070000_lag2_help.sql): the givers' points as before, plus the points of recruitment and fadder.

create table if not exists public.lag2_lenke (
  code text primary key check (code ~ '^[0-9a-f]{10}$'),
  lag bigint not null references public.lag2(id) on delete cascade,
  who text not null references public.players(id) on delete cascade,   -- the member who shares it
  at timestamptz not null default now(),
  unique (lag, who)
);
alter table public.lag2_lenke enable row level security;
revoke all on public.lag2_lenke from anon, authenticated;

-- one row per account that came by a link, for good. counted_at: the gift was given, in the week w; over: the recruiter had had five
-- that week, nothing given
create table if not exists public.lag2_verv (
  id bigserial primary key,
  friend text unique references public.players(id) on delete set null,
  who text references public.players(id) on delete set null,   -- the recruiter
  lag bigint references public.lag2(id) on delete set null,
  at timestamptz not null default now(),
  w int,
  counted_at timestamptz,
  over boolean not null default false
);
create index if not exists lag2_verv_who on public.lag2_verv (who, w);
create index if not exists lag2_verv_lag on public.lag2_verv (lag, w);
alter table public.lag2_verv enable row level security;
revoke all on public.lag2_verv from anon, authenticated;

alter table public.lag2_members add column if not exists fadder boolean not null default false;   -- «Jeg tar imot lærlinger»

-- the apprentice: her fadder, in which lag, whether the fadder sees her ticks (vis) and the ticks (d: the ids of the milestones),
-- and the first ice and bait (once per apprentice)
create table if not exists public.lag2_laerling (
  player_id text primary key references public.players(id) on delete cascade,
  fadder text references public.players(id) on delete set null,
  lag bigint references public.lag2(id) on delete set null,
  at timestamptz not null default now(),
  vis boolean not null default true,
  d text[] not null default '{}',
  gift_at timestamptz,
  gift_by text references public.players(id) on delete set null
);
create index if not exists lag2_laerling_fadder on public.lag2_laerling (fadder);
alter table public.lag2_laerling enable row level security;
revoke all on public.lag2_laerling from anon, authenticated;

-- a chapter an apprentice has completed, once per apprentice and chapter. pts: it counts in the step of the week
create table if not exists public.lag2_fadder_ev (
  id bigserial primary key,
  laerling text references public.players(id) on delete set null,
  ch smallint not null check (ch between 0 and 2),
  fadder text references public.players(id) on delete set null,
  lag bigint references public.lag2(id) on delete set null,
  w int not null,
  pts boolean not null default false,
  at timestamptz not null default now(),
  unique (laerling, ch)
);
create index if not exists lag2_fadder_ev_fadder on public.lag2_fadder_ev (fadder, w);
create index if not exists lag2_fadder_ev_lag on public.lag2_fadder_ev (lag, w);
alter table public.lag2_fadder_ev enable row level security;
revoke all on public.lag2_fadder_ev from anon, authenticated;

-- the numbers, the same as LAG_FAD in core/09r-lag.js (tests/unit/lag.test.mjs holds the two together): 'vpts' the points of a
-- recruitment, 'vweek' the recruitments a week that count, 'fpts' the points of an apprentice's chapter, 'fweek' the chapters a week
-- that count, 'lag' the most a lag gets of both in a week, 'years' the sea time of a fadder, 'cap' her apprentices at a time, 'new'
-- the days an account is new
create or replace function public.lag2_fad_max(p_what text) returns int language sql immutable set search_path = '' as $$
  select case p_what when 'vpts' then 5 when 'vweek' then 5 when 'fpts' then 5 when 'fweek' then 3 when 'lag' then 100 when 'years' then 10 when 'cap' then 3 when 'new' then 14 end
$$;
-- the chapter of a milestone of «Første uke på sjøen» (ACH in core/09f-merker.js; the unit test holds the two together), or null
create or replace function public.lag2_ach_ch(p_id text) returns int language sql immutable set search_path = '' as $$
  select case when p_id in ('took', 'fish', 'land', 'own', 'l10', 'reg', 'sleep') then 0
              when p_id in ('equip', 'l20', 't1', 'yard', 'crew', 'plant2', 'storm') then 1
              when p_id in ('l25', 'gear', 'boat', 'l50', 't5', 'fs5', 'big') then 2 end
$$;

-- a member's points of the week in a lag for recruitment and fadder, and the lag's (100 at the most): only what is hers while she is
-- a member of the lag and not out of what is shared
create or replace function public.lag2_fad_gp_of(p text, l bigint, wk int) returns int language sql stable security definer set search_path = public as $$
  select case when cheat_out_world(p) or not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l) then 0 else
    (lag2_fad_max('vpts') * (select count(*) from lag2_verv v where v.who = p and v.lag = l and v.w = wk and v.counted_at is not null)
     + lag2_fad_max('fpts') * (select count(*) from lag2_fadder_ev e where e.fadder = p and e.lag = l and e.w = wk and e.pts))::int end
$$;
create or replace function public.lag2_fad_gp(l bigint, wk int) returns int language sql stable security definer set search_path = public as $$
  select least(lag2_fad_max('lag'), coalesce((select sum(lag2_fad_gp_of(m.player_id, l, wk)) from lag2_members m where m.lag = l), 0))::int
$$;
-- the givers' points of a lag's week (20261208070000_lag2_help.sql), as it was, plus the points of recruitment and fadder:
-- lag2_uke_count and lag2_avtale_get read it, so the step of the week counts them
create or replace function public.lag2_help_gp(l bigint, wk int) returns int language sql stable security definer set search_path = public as $$
  select (coalesce((select sum(lag2_help_gp_of(m.player_id, l, wk)) from lag2_members m where m.lag = l and not cheat_out_world(m.player_id)), 0) + lag2_fad_gp(l, wk))::int
$$;

-- the gift of a recruitment, when it is due: the new one and the recruiter are in the lag of the link, the new one has a landing,
-- and both may give and get. Five a week per recruiter; the sixth is marked and gives nothing
create or replace function public.lag2_verv_check(f text) returns void language plpgsql security definer set search_path = public as $$
declare v public.lag2_verv; wk int := lag2_w();
begin
  select * into v from lag2_verv where friend = f and counted_at is null and not over for update;
  if not found or v.who is null or v.lag is null then return; end if;
  if not exists (select 1 from lag2_members m where m.player_id = f and m.lag = v.lag) or not exists (select 1 from lag2_members m where m.player_id = v.who and m.lag = v.lag) then return; end if;
  if not exists (select 1 from landings d where d.player_id = f and d.kg > 0) then return; end if;
  if not lag2_help_ok(f) or not lag2_help_ok(v.who) then return; end if;   -- (waits while an account is banned or out of what is shared)
  perform pg_advisory_xact_lock(7194, hashtext(v.who));                    -- (the recruiter: her five a week)
  if (select count(*) from lag2_verv q where q.who = v.who and q.w = wk and (q.counted_at is not null or q.over)) >= lag2_fad_max('vweek') then
    update lag2_verv set over = true, w = wk where id = v.id; return;
  end if;
  update lag2_verv set counted_at = now(), w = wk where id = v.id;
end $$;

-- a new member gets a fadder: the one who recruited her when she takes apprentices, else the fadder of the lag with the fewest. One
-- who has a fadder in her lag keeps her
create or replace function public.lag2_laer_assign(p text) returns void language plpgsql security definer set search_path = public as $$
declare l bigint; r public.lag2_laerling; f text;
begin
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return; end if;
  select * into r from lag2_laerling where player_id = p;
  if r.player_id is not null and r.fadder is not null and r.lag = l and exists (select 1 from lag2_members m where m.player_id = r.fadder and m.lag = l) then return; end if;
  if not exists (select 1 from players pl where pl.id = p and not pl.guest and pl.created_at > now() - make_interval(days => lag2_fad_max('new'))) then return; end if;
  perform lag2_lock(l);
  select c.player_id into f from (
    select m.player_id, m.at,
           (select count(*) from lag2_laerling q join lag2_members qm on qm.player_id = q.player_id and qm.lag = l
             where q.fadder = m.player_id and q.lag = l and q.at > now() - interval '30 days') as n
      from lag2_members m join players pl on pl.id = m.player_id
     where m.lag = l and m.fadder and m.player_id <> p and fs_years(pl.fs) >= lag2_fad_max('years') and lag2_help_ok(m.player_id)
       and lag2_seen(m.player_id) > now() - interval '14 days') c
   where c.n < lag2_fad_max('cap')
   order by (c.player_id is not distinct from (select v.who from lag2_verv v where v.friend = p)) desc, c.n, c.at, c.player_id limit 1;
  if f is null then return; end if;
  insert into lag2_laerling (player_id, fadder, lag) values (p, f, l)
    on conflict (player_id) do update set fadder = excluded.fadder, lag = excluded.lag, at = now(), d = '{}';   -- (a new fadder starts with no ticks: the apprentice is told of her first)
end $$;

-- my link into my lag: {ok:true, code, mode, direct (a new player comes straight in with it), week (my recruitments that counted
-- this week), max, total}, or {ok:false}
create or replace function public.lag2_lenke_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; rk int; md text; c text; wk int := lag2_w();
begin
  if p is null or is_guest() or lag2_banned(p) then return jsonb_build_object('ok', false); end if;
  select m.lag, m.rank into l, rk from lag2_members m where m.player_id = p;
  if l is null then return jsonb_build_object('ok', false); end if;
  select g.mode into md from lag2 g where g.id = l;
  delete from lag2_lenke k where k.who = p and k.lag <> l;
  select k.code into c from lag2_lenke k where k.lag = l and k.who = p;
  while c is null loop
    c := substr(replace(gen_random_uuid()::text, '-', ''), 1, 10);
    insert into lag2_lenke (code, lag, who) values (c, l, p) on conflict do nothing;
    select k.code into c from lag2_lenke k where k.lag = l and k.who = p;
  end loop;
  return jsonb_build_object('ok', true, 'code', c, 'mode', md, 'direct', md = 'open' or rk >= 1, 'max', lag2_fad_max('vweek'),
    'week', (select count(*) from lag2_verv v where v.who = p and v.w = wk and v.counted_at is not null),
    'total', (select count(*) from lag2_verv v where v.who = p and v.counted_at is not null));
end $$;

-- a player hands in the code of a link: what lag2_join answers ('ok', 'asked', 'in', 'full', 'closed', 'wait', 'guest', 'banned',
-- 'no'), or 'unknown' (no such link), 'self', or 'gone' (the one who shared it is not in the lag now). The game forgets the code on
-- every answer but 'guest'
create or replace function public.lag2_lenke_claim(p_code text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); k public.lag2_lenke; rk int; r text;
begin
  if p is null then return 'no'; end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return 'guest'; end if;
  select * into k from lag2_lenke where code = lower(btrim(coalesce(p_code, '')));
  if k.code is null then return 'unknown'; end if;
  if k.who = p then return 'self'; end if;
  if lag2_banned(p) then return 'banned'; end if;
  if exists (select 1 from lag2_members where player_id = p) then return 'in'; end if;
  perform lag2_lock(k.lag);
  select m.rank into rk from lag2_members m where m.player_id = k.who and m.lag = k.lag;
  if rk is null then return 'gone'; end if;
  if rk >= 1 and not lag2_banned(k.who) then   -- (a link from the formann or the board is an invitation)
    insert into lag2_req (lag, player_id, kind, by) values (k.lag, p, 'inv', k.who) on conflict (lag, player_id) do update set kind = 'inv', by = excluded.by, at = now();
  end if;
  r := lag2_join(k.lag);
  if r in ('ok', 'asked') and exists (select 1 from players pl where pl.id = p and pl.created_at > now() - make_interval(days => lag2_fad_max('new'))) then
    insert into lag2_verv (friend, who, lag) values (p, k.who, k.lag)
      on conflict (friend) do update set who = excluded.who, lag = excluded.lag, at = now() where lag2_verv.counted_at is null and not lag2_verv.over;   -- (a request that came to nothing does not use up her one gift)
  end if;
  if r = 'ok' then perform lag2_laer_assign(p); perform lag2_verv_check(p); end if;
  return r;
end $$;

-- «Jeg tar imot lærlinger» on or off: 'ok', 'years' (under ten years of sea time), 'lag' (in no lag) or 'no'
create or replace function public.lag2_fadder_set(p_on boolean) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or is_guest() or not lag2_help_ok(p) then return 'no'; end if;
  if not exists (select 1 from lag2_members m where m.player_id = p) then return 'lag'; end if;
  if coalesce(p_on, false) and fs_years((select pl.fs from players pl where pl.id = p)) < lag2_fad_max('years') then return 'years'; end if;
  update lag2_members set fadder = coalesce(p_on, false) where player_id = p;
  return 'ok';
end $$;

-- the apprentice lets the fadder see her ticks, or not (off: the ticks the server has are forgotten): 'ok' or 'no'
create or replace function public.lag2_laer_vis(p_on boolean) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then return 'no'; end if;
  update lag2_laerling set vis = coalesce(p_on, false), d = case when coalesce(p_on, false) then d else '{}' end where player_id = p;
  if not found then return 'no'; end if;
  return 'ok';
end $$;

-- the apprentice's game says which milestones are taken (the ids), and for which fadder (p_to, her hashed id: the one the game has told
-- the apprentice of; another fadder, one she got since, gets nothing and the answer is {ok:false}): {ok:true, vis} or {ok:false} (no fadder in her lag). Nothing is
-- kept while she has turned it off. A chapter with all seven gives the fadder one event, once per apprentice and chapter, in order;
-- the first chapter only when the server sees a landing on the account
create or replace function public.lag2_laer_put(p_d text[], p_to text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); r public.lag2_laerling; dd text[]; c int; wk int := lag2_w();
begin
  if p is null or is_guest() or not lag2_help_ok(p) or coalesce(array_length(p_d, 1), 0) > 60 then return jsonb_build_object('ok', false); end if;
  perform pg_advisory_xact_lock(hashtextextended('lag2_laer:' || p, 0));
  perform lag2_laer_assign(p);
  perform lag2_verv_check(p);
  select * into r from lag2_laerling where player_id = p;
  if r.player_id is null or r.fadder is null or r.lag is null
     or not exists (select 1 from lag2_members m where m.player_id = p and m.lag = r.lag)
     or not exists (select 1 from lag2_members m where m.player_id = r.fadder and m.lag = r.lag)
     or left(md5('dsb' || r.fadder), 10) is distinct from p_to then return jsonb_build_object('ok', false); end if;
  if not r.vis then return jsonb_build_object('ok', true, 'vis', false); end if;
  dd := array(select distinct x from unnest(coalesce(p_d, '{}'::text[])) x where lag2_ach_ch(x) is not null order by x);
  update lag2_laerling set d = dd where player_id = p;
  for c in 0..2 loop
    continue when (select count(*) from unnest(dd) x where lag2_ach_ch(x) = c) < 7 or exists (select 1 from lag2_fadder_ev e where e.laerling = p and e.ch = c);
    exit when c = 0 and not exists (select 1 from landings d where d.player_id = p and d.kg > 0);
    exit when c > 0 and not exists (select 1 from lag2_fadder_ev e where e.laerling = p and e.ch = c - 1);
    perform pg_advisory_xact_lock(7193, hashtext(r.fadder));   -- (the fadder: her three a week)
    insert into lag2_fadder_ev (laerling, ch, fadder, lag, w, pts)
      values (p, c, r.fadder, r.lag, wk, lag2_help_ok(r.fadder) and (select count(*) from lag2_fadder_ev e where e.fadder = r.fadder and e.w = wk and e.pts) < lag2_fad_max('fweek'))
      on conflict do nothing;
  end loop;
  return jsonb_build_object('ok', true, 'vis', true);
end $$;

-- the fadder gives her apprentice (hashed id) the first ice and bait, from her own stock (p_sub: the bait): 'ok', 'gone' (not my
-- apprentice in my lag), 'again' (she has had it), 'max' (my ten parts of the day), 'cap' (she has got the day's value), 'bad' (not
-- one of the game's baits) or 'no'. Two rows in the ledger of «Be laget», fetched by her as every part there
create or replace function public.lag2_fadder_gift(p_target text, p_sub text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t text; r public.lag2_laerling; wk int := lag2_w();
begin
  if p is null or is_guest() or not lag2_help_ok(p) then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or t = p then return 'gone'; end if;
  perform pg_advisory_xact_lock(hashtextextended('lag2_help:' || p, 0));   -- (the giver: her ten a day)
  perform pg_advisory_xact_lock(7195, hashtext(t));                        -- (the one who gets it: her value of the day)
  select * into r from lag2_laerling where player_id = t and fadder = p for update;
  if r.player_id is null or r.lag is null or not lag2_help_ok(t)
     or not exists (select 1 from lag2_members m where m.player_id = p and m.lag = r.lag)
     or not exists (select 1 from lag2_members m where m.player_id = t and m.lag = r.lag) then return 'gone'; end if;
  if r.gift_at is not null then return 'again'; end if;
  if not lag2_help_bait(p_sub) then return 'bad'; end if;
  if (select count(*) from lag2_help_ledger g where g.giver = p and g.at > now() - interval '1 day') + 2 > lag2_help_max('gifts') then return 'max'; end if;
  if coalesce((select sum(g.kr) from lag2_help_ledger g where g.taker = t and g.at > now() - interval '1 day'), 0) + lag2_help_kr('is') + lag2_help_kr('agn') > lag2_help_max('cap') then return 'cap'; end if;
  insert into lag2_help_ledger (help, lag, giver, taker, kind, sub, qty, kr, w) values
    (null, r.lag, p, t, 'is', '', lag2_help_qty('is'), lag2_help_kr('is'), wk),
    (null, r.lag, p, t, 'agn', p_sub, lag2_help_qty('agn'), lag2_help_kr('agn'), wk);
  update lag2_laerling set gift_at = now(), gift_by = p where player_id = t;
  return 'ok';
end $$;

-- fadder and recruitment for me: {lag, on (I take apprentices), years (my sea time, the server's), n (the chapters my apprentices
-- have completed: the badge), gave:[the apprentices (hashed ids) I have given the first ice and bait], gp (my points of the week
-- for recruitment and fadder), verv:{total, week, max, rows:[{id, user, st ('ok', 'over' or 'wait')}]} (the ones who came by my
-- link, ten at the most), fadder:{id, user, vis, gift} (mine, as an apprentice) or null, laer:[{id, user, vis, d (her ticks) and ch (the
-- chapters completed), both empty when she has turned it off, gift}] (my apprentices in my lag), max (the numbers)}. Null when not
-- signed in. Gives a new member her fadder when she has none
create or replace function public.lag2_fadder_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; fon boolean; wk int := lag2_w();
begin
  if p is null then return null; end if;
  select m.lag, m.fadder into l, fon from lag2_members m where m.player_id = p;
  if l is not null and not is_guest() and lag2_help_ok(p) then perform lag2_laer_assign(p); perform lag2_verv_check(p); end if;
  return jsonb_build_object('lag', l is not null, 'on', coalesce(fon, false),
    'years', fs_years((select pl.fs from players pl where pl.id = p)),
    'n', (select count(*) from lag2_fadder_ev e where e.fadder = p),
    'gp', case when l is null then 0 else lag2_fad_gp_of(p, l, wk) end,
    'gave', coalesce((select jsonb_agg(left(md5('dsb' || q.player_id), 10)) from lag2_laerling q where q.gift_by = p), '[]'::jsonb),
    'verv', jsonb_build_object('max', lag2_fad_max('vweek'),
      'total', (select count(*) from lag2_verv v where v.who = p and v.counted_at is not null),
      'week', (select count(*) from lag2_verv v where v.who = p and v.w = wk and v.counted_at is not null),
      'rows', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.friend), 10),
          'user', coalesce((select nm.name from names nm where nm.player_id = x.friend and nm.removed_at is null), ''),
          'st', case when x.counted_at is not null then 'ok' when x.over then 'over' else 'wait' end) order by x.id desc)
        from (select v.* from lag2_verv v where v.who = p and v.friend is not null order by v.id desc limit 10) x), '[]'::jsonb)),
    'fadder', (select jsonb_build_object('id', left(md5('dsb' || q.fadder), 10),
          'user', coalesce((select nm.name from names nm where nm.player_id = q.fadder and nm.removed_at is null), ''), 'vis', q.vis, 'gift', q.gift_at is not null)
        from lag2_laerling q where q.player_id = p and q.lag = l and exists (select 1 from lag2_members m where m.player_id = q.fadder and m.lag = l)),
    'laer', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.player_id), 10),
          'user', coalesce((select nm.name from names nm where nm.player_id = x.player_id and nm.removed_at is null), ''), 'vis', x.vis,
          'd', case when x.vis then to_jsonb(x.d) else '[]'::jsonb end, 'gift', x.gift_at is not null,
          'ch', case when x.vis then coalesce((select jsonb_agg(e.ch order by e.ch) from lag2_fadder_ev e where e.laerling = x.player_id), '[]'::jsonb) else '[]'::jsonb end) order by x.at desc)
        from (select q.* from lag2_laerling q join lag2_members qm on qm.player_id = q.player_id and qm.lag = l
               where q.fadder = p and q.lag = l and q.at > now() - interval '60 days' order by q.at desc limit 10) x), '[]'::jsonb),
    'max', jsonb_build_object('vpts', lag2_fad_max('vpts'), 'vweek', lag2_fad_max('vweek'), 'fpts', lag2_fad_max('fpts'), 'fweek', lag2_fad_max('fweek'),
      'lag', lag2_fad_max('lag'), 'years', lag2_fad_max('years'), 'cap', lag2_fad_max('cap'), 'new', lag2_fad_max('new')));
end $$;

-- the admin's days of recruitment and fadder (counts only): [{d, links (accounts that came by a link), counted, over, laer (apprentices
-- given a fadder), ch (chapters completed), gifts (first ice and bait given)}]
create or replace function public.admin_lag2_fadder(p_days int default 14) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('d', v.d,
      'links', (select count(*) from lag2_verv q where q.at >= v.d and q.at < v.d + interval '1 day'),
      'counted', (select count(*) from lag2_verv q where q.counted_at >= v.d and q.counted_at < v.d + interval '1 day'),
      'over', (select count(*) from lag2_verv q where q.over and q.at >= v.d and q.at < v.d + interval '1 day'),
      'laer', (select count(*) from lag2_laerling q where q.at >= v.d and q.at < v.d + interval '1 day'),
      'ch', (select count(*) from lag2_fadder_ev q where q.at >= v.d and q.at < v.d + interval '1 day'),
      'gifts', (select count(*) from lag2_laerling q where q.gift_at >= v.d and q.gift_at < v.d + interval '1 day')) order by v.d desc)
    from (select generate_series(date_trunc('day', now()) - (least(greatest(coalesce(p_days, 14), 1), 60) - 1) * interval '1 day', date_trunc('day', now()), interval '1 day') as d) v), '[]'::jsonb);
end $$;

revoke all on function public.lag2_fad_max(text), public.lag2_ach_ch(text), public.lag2_fad_gp_of(text, bigint, int), public.lag2_fad_gp(bigint, int), public.lag2_help_gp(bigint, int),
  public.lag2_verv_check(text), public.lag2_laer_assign(text) from public, anon, authenticated;
revoke all on function public.lag2_lenke_get(), public.lag2_lenke_claim(text), public.lag2_fadder_set(boolean), public.lag2_laer_vis(boolean), public.lag2_laer_put(text[], text),
  public.lag2_fadder_gift(text, text), public.lag2_fadder_get(), public.admin_lag2_fadder(int) from public, anon, authenticated;
grant execute on function public.lag2_lenke_get(), public.lag2_lenke_claim(text), public.lag2_fadder_set(boolean), public.lag2_laer_vis(boolean), public.lag2_laer_put(text[], text),
  public.lag2_fadder_gift(text, text), public.lag2_fadder_get(), public.admin_lag2_fadder(int) to authenticated;
