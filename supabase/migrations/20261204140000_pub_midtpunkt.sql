-- Puben 2 P5, punkt 1 and 3 (steg 195; docs/planer/puben-2.md «P5», Jonas 02.12.2026 «V3 A … P5 (punkt 1–3)»; ui/09c-pubsoc.js and
-- ui/09b-pub.js). Only additions: three new tables, an index and new functions; nothing a released game calls is changed.
--
-- 1. «Kveldens skrøne»: the week's biggest fish from each boat in the harbour hangs on the wall behind the bar with the boat's name,
--    and the others can raise a glass to it («Skål», a fixed gesture). Status only: no money and no things.
--    * The game sends its own week's biggest fish (core/09n-ukas.js S.uke.big, from recCatch) with pub_brag_put: one row per account
--      and game week, the newest wins.
--    * pub_brag_get(ports, wk) shows a fish only when the server's own numbers bear it out («bare fangst som er sjekket»): the boat has
--      landed at one of the pub's receivers that week (landings, the landing notes), it has landed at least the fish's weight of that
--      species that week, it is not a guest, not banned and not out of what the others see (cheat_out, the cheat check). So a fish
--      typed into the call shows nowhere unless the landings behind it are there and passed the check.
--    * pub_brag_toast: one «Skål» per account, fish and week; the count shows on the board. The owner sees it there too.
-- 3. The live quiz on Friday evening (game time, the same for everyone in the shared world: hour 110 of the game week, Friday 20:00):
--    five questions, each open 4.5 game minutes (45 s) of its 6 (1 real minute). The questions are the game's own bank (QUIZ in
--    ui/09c-pubsoc.js, a set from the week); the server keeps the answers and refuses one outside the question's window, by its own
--    clock (pub_live_clock: world_gh, the shared world's game hour). The others in the same pub (the room, as the chat's) see the
--    answers come in; the game counts who was right from its own bank.
-- Who: a signed-in account, not a guest, not banned. Nothing of the tables is open: only the functions read and write them. The rows
-- hang on players with on delete cascade and go after 30 days (brag, toasts) and 14 days (the live answers).

create table if not exists public.pub_brag (
  player_id text not null references public.players(id) on delete cascade,
  w integer not null check (w between 0 and 100000),
  sp text not null check (sp ~ '^[a-z_]{1,16}$'),
  kg real not null check (kg > 0 and kg <= 500),
  boat text not null default '' check (char_length(boat) <= 24),
  at timestamptz not null default now(),
  primary key (player_id, w)
);
create index if not exists pub_brag_w on public.pub_brag (w);
alter table public.pub_brag enable row level security;
revoke all on public.pub_brag from anon, authenticated;

create table if not exists public.pub_brag_toasts (
  from_id text not null references public.players(id) on delete cascade,
  to_id text not null references public.players(id) on delete cascade,
  w integer not null,
  at timestamptz not null default now(),
  primary key (from_id, to_id, w)
);
create index if not exists pub_brag_toasts_to on public.pub_brag_toasts (to_id, w);
alter table public.pub_brag_toasts enable row level security;
revoke all on public.pub_brag_toasts from anon, authenticated;

create table if not exists public.pub_live (
  player_id text not null references public.players(id) on delete cascade,
  w integer not null check (w between 0 and 100000),
  q smallint not null check (q between 0 and 4),
  k smallint not null check (k between 0 and 2),
  room text not null check (room ~ '^[a-z0-9-]{1,40}$'),
  at timestamptz not null default now(),
  primary key (player_id, w, q)
);
create index if not exists pub_live_room on public.pub_live (room, w);
alter table public.pub_live enable row level security;
revoke all on public.pub_live from anon, authenticated;

-- who landed at a harbour in a week (pub_brag_get): the landings by port and game hour
create index if not exists landings_port_gh on public.landings (port, gh);

-- ---------- 1. the week's biggest fish ----------
-- the game's own: 'ok' or 'no'
create or replace function public.pub_brag_put(wk integer, fish text, weight real, boatname text default '') returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or is_guest() or banned(p) then return 'no'; end if;
  if wk is null or wk < 0 or wk > 100000 or fish is null or fish !~ '^[a-z_]{1,16}$' or weight is null or not (weight > 0 and weight <= 500) then return 'no'; end if;
  insert into pub_brag (player_id, w, sp, kg, boat)
    values (p, wk, fish, round(weight::numeric, 1), left(trim(regexp_replace(coalesce(boatname, ''), '[<>&"''`\\[:cntrl:]]', '', 'g')), 24))
    on conflict on constraint pub_brag_pkey do update set sp = excluded.sp, kg = excluded.kg, boat = excluded.boat, at = now();
  delete from pub_brag b where b.at < now() - interval '30 days';
  return 'ok';
end $$;

-- the board for a pub: its receivers' ids (at most 12) and the game week. [{id (as pos_world), user, boat, sp, kg, sk (toasts), mine
-- (I have toasted it), me}], the biggest first, at most 8
create or replace function public.pub_brag_get(ports text[], wk integer) returns jsonb
language sql stable security definer set search_path = public as $$
  with here as (select distinct l.player_id from landings l
                 where l.port = any (ports[1:12]) and l.gh >= wk * 168.0 and l.gh < (wk + 1) * 168.0),
       landed as (select l.player_id, l.sp, sum(l.kg) as kg from landings l
                   where l.player_id in (select player_id from here) and l.gh >= wk * 168.0 and l.gh < (wk + 1) * 168.0 group by l.player_id, l.sp),
       wall as (select fb.player_id, fb.sp, fb.kg, fb.boat from pub_brag fb
                  join players pl on pl.id = fb.player_id and not pl.guest
                  join landed d on d.player_id = fb.player_id and d.sp = fb.sp and d.kg >= fb.kg
                 where fb.w = wk and not cheat_out(fb.player_id) and not banned(fb.player_id)
                 order by fb.kg desc limit 8)
  select coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || x.player_id), 10), 'user', coalesce(nm.name, ''), 'boat', x.boat, 'sp', x.sp, 'kg', x.kg,
           'sk', (select count(*) from pub_brag_toasts t where t.to_id = x.player_id and t.w = wk),
           'mine', exists (select 1 from pub_brag_toasts t where t.to_id = x.player_id and t.w = wk and t.from_id = pid()),
           'me', x.player_id = pid()) order by x.kg desc), '[]'::jsonb)
    from wall x left join names nm on nm.player_id = x.player_id and nm.removed_at is null
$$;

-- «Skål» for a fish on the board (target: the id as pub_brag_get gives it): 'ok', 'again' or 'no'
create or replace function public.pub_brag_toast(target text, wk integer) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t text;
begin
  if p is null or is_guest() or banned(p) then return 'no'; end if;
  select fb.player_id into t from pub_brag fb where fb.w = wk and left(md5('dsb' || fb.player_id), 10) = target limit 1;
  if t is null or t = p then return 'no'; end if;
  insert into pub_brag_toasts (from_id, to_id, w) values (p, t, wk) on conflict do nothing;
  if not found then return 'again'; end if;
  delete from pub_brag_toasts x where x.at < now() - interval '30 days';
  return 'ok';
end $$;

-- ---------- 3. the live quiz ----------
-- the shared world's game hour (the tests put their own in its place)
create or replace function public.pub_live_clock() returns double precision language sql stable set search_path = public as $$ select world_gh() $$;

-- an answer (q 0-4, k 0-2) while the question is open: 'ok', 'again' (answered it), 'late' (not open) or 'no'
create or replace function public.pub_live_answer(room text, wk integer, q integer, k integer) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t0 double precision; g double precision := pub_live_clock();
begin
  if p is null or is_guest() or banned(p) then return 'no'; end if;
  if pub_live_answer.room is null or pub_live_answer.room !~ '^[a-z0-9-]{1,40}$' or wk is null or wk < 0 or wk > 100000
     or pub_live_answer.q is null or pub_live_answer.q < 0 or pub_live_answer.q > 4 or pub_live_answer.k is null or pub_live_answer.k < 0 or pub_live_answer.k > 2 then return 'no'; end if;
  -- (open from 0 to 0.075 game hours into its slot of 0.1, with 0.006 for the way there: about 4 s)
  t0 := wk * 168.0 + 110.0 + pub_live_answer.q * 0.1;
  if g < t0 - 0.002 or g > t0 + 0.081 then return 'late'; end if;
  insert into pub_live (player_id, w, q, k, room) values (p, wk, pub_live_answer.q, pub_live_answer.k, pub_live_answer.room) on conflict do nothing;
  if not found then return 'again'; end if;
  delete from pub_live x where x.at < now() - interval '14 days';
  return 'ok';
end $$;

-- the answers in a pub's room in a week: [{id (as pos_world), user, q, k, me}]
create or replace function public.pub_live_get(room text, wk integer) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', left(md5('dsb' || a.player_id), 10), 'user', coalesce(nm.name, ''), 'q', a.q, 'k', a.k, 'me', a.player_id = pid()) order by a.at), '[]'::jsonb)
    from (select x.* from pub_live x join players pl on pl.id = x.player_id and not pl.guest
           where x.room = pub_live_get.room and x.w = wk and not banned(x.player_id) order by x.at limit 400) a
    left join names nm on nm.player_id = a.player_id and nm.removed_at is null
$$;

revoke all on function public.pub_live_clock() from public, anon, authenticated;
revoke all on function public.pub_brag_put(integer, text, real, text), public.pub_brag_get(text[], integer), public.pub_brag_toast(text, integer),
  public.pub_live_answer(text, integer, integer, integer), public.pub_live_get(text, integer) from public, anon, authenticated;
grant execute on function public.pub_brag_put(integer, text, real, text), public.pub_brag_get(text[], integer), public.pub_brag_toast(text, integer),
  public.pub_live_answer(text, integer, integer, integer), public.pub_live_get(text, integer) to authenticated;
