-- Fiskarlag 2, the rest of FL4b (steg 209; docs/planer/fiskarlag-2.md FL4b; core/09r-lag.js lagKvRows, ui/10x-lag.js): the lag's
-- quotas. A member who chooses to shows the lag how much she has left of each species (Jonas 08.12.2026: «Medlemmet slår det
-- på»): nothing is shared before she has turned it on, and it is forgotten the moment she turns it off. The lag sees the ones who
-- show theirs, and the sum of them.
--
-- The quotas lie in each player's own save, so the numbers are what her game says (the meters of her boat, core/03l-room.js
-- rmMeters): they are shown to her lag and used for nothing else. No quota is made, moved or counted here, and nothing of kroner.
-- A row says a species, the kilos left and the limit; eight rows at the most. What a game said more than fourteen days ago is not
-- shown. A guest, a banned account and one in no lag show and see nothing; one who leaves the lag is not shown in it, and one
-- who comes back to it must turn it on again.
--
-- Only additions, safe to run twice: one table and three functions.

create table if not exists public.lag2_kvote (
  player_id text primary key references public.players(id) on delete cascade,
  lag bigint not null references public.lag2(id) on delete cascade,
  q jsonb not null default '[]'::jsonb,
  at timestamptz not null default now()
);
create index if not exists lag2_kvote_lag on public.lag2_kvote (lag);
alter table public.lag2_kvote enable row level security;
revoke all on public.lag2_kvote from anon, authenticated;

-- show my quotas to my lag (this turns it on), or say them again: 'ok', 'lag' (in no lag), 'bad' (not rows the game makes) or 'no'.
-- p_q: [{sp, left, limit}], kilos
create or replace function public.lag2_kvote_put(p_q jsonb) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; c jsonb;
begin
  if p is null or is_guest() or lag2_banned(p) or not exists (select 1 from players where id = p and not guest) then return 'no'; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return 'lag'; end if;
  if p_q is null or jsonb_typeof(p_q) <> 'array' or jsonb_array_length(p_q) > 8 then return 'bad'; end if;
  if exists (select 1 from jsonb_array_elements(p_q) e where jsonb_typeof(e) <> 'object' or coalesce(e ->> 'sp', '') !~ '^[a-z]{2,12}$'
               or jsonb_typeof(e -> 'left') is distinct from 'number' or jsonb_typeof(e -> 'limit') is distinct from 'number'
               or (e ->> 'left')::numeric < 0 or (e ->> 'left')::numeric > 50000000 or (e ->> 'limit')::numeric < 0 or (e ->> 'limit')::numeric > 50000000) then return 'bad'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('sp', x.sp, 'left', x.lf, 'limit', x.lm) order by x.sp), '[]'::jsonb) into c
    from (select e ->> 'sp' as sp, max(round((e ->> 'left')::numeric))::bigint as lf, max(round((e ->> 'limit')::numeric))::bigint as lm from jsonb_array_elements(p_q) e group by 1) x;
  insert into lag2_kvote (player_id, lag, q) values (p, l, c) on conflict (player_id) do update set lag = excluded.lag, q = excluded.q, at = now();
  return 'ok';
end $$;

-- stop showing my quotas: what was shared is forgotten at once. 'ok' or 'no'
create or replace function public.lag2_kvote_off() returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then return 'no'; end if;
  delete from lag2_kvote where player_id = p;
  return 'ok';
end $$;

-- the lag's quotas for me: {lag:true, on (I show mine), rows:[{id, user, me, days (whole days since her game said it), q:[{sp, left,
-- limit}]}] (the members of my lag who show theirs, the last fourteen days), sum:{sp:{left, limit, n}}}, or {lag:false}. Null when
-- not signed in. The rows of those who have left the lag are forgotten here
create or replace function public.lag2_kvote_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null then return null; end if;
  if is_guest() or lag2_banned(p) then return jsonb_build_object('lag', false); end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  delete from lag2_kvote k where k.player_id = p and (k.lag is distinct from l or k.at < (select m.at from lag2_members m where m.player_id = p));   -- (mine from a lag I have left, or from before I came back to it)
  if l is null then return jsonb_build_object('lag', false); end if;
  -- (and of those who have left the lag, or left it and come back since they said it: coming back is not saying yes again)
  delete from lag2_kvote k where k.lag = l and not exists (select 1 from lag2_members m where m.player_id = k.player_id and m.lag = l and m.at <= k.at);
  return jsonb_build_object('lag', true, 'on', exists (select 1 from lag2_kvote k where k.player_id = p),
    'rows', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || k.player_id), 10),
        'user', coalesce((select nm.name from names nm where nm.player_id = k.player_id and nm.removed_at is null), ''),
        'me', k.player_id = p, 'days', floor(extract(epoch from (now() - k.at)) / 86400)::int, 'q', k.q) order by (k.player_id = p) desc, k.at desc)
      from lag2_kvote k where k.lag = l and k.at > now() - interval '14 days' and not lag2_banned(k.player_id)), '[]'::jsonb),
    'sum', coalesce((select jsonb_object_agg(s.sp, jsonb_build_object('left', s.lf, 'limit', s.lm, 'n', s.n))
      from (select e ->> 'sp' as sp, sum((e ->> 'left')::numeric)::bigint as lf, sum((e ->> 'limit')::numeric)::bigint as lm, count(*) as n
              from lag2_kvote k cross join lateral jsonb_array_elements(k.q) e
             where k.lag = l and k.at > now() - interval '14 days' and not lag2_banned(k.player_id) group by 1) s), '{}'::jsonb));
end $$;

revoke all on function public.lag2_kvote_put(jsonb), public.lag2_kvote_off(), public.lag2_kvote_get() from public, anon, authenticated;
grant execute on function public.lag2_kvote_put(jsonb), public.lag2_kvote_off(), public.lag2_kvote_get() to authenticated;
