-- Fiskarlag 2, FL5 (steg 203; docs/planer/fiskarlag-2-liga.md, Jonas' choice L3 07.12.2026: «Bygg nå»): the lag's records, the largest
-- fish of each species among the members.
--
-- The records lie in each player's own save (core/09b-records.js, S.rec), so the game tells the server its own (lag2_rec_put) and the
-- server keeps the largest of each species for each player (lag2_rec). A weight over the species' ceiling is not taken: the ceiling
-- (lag2_rec_cap) is five standard deviations over the middle fish of the species' size curve in SPECIES, never over the weight a fish
-- is let go at (lagRecCap in core/09r-lag.js; tests/unit/lag.test.mjs reads this file and holds the two together). The lag's record
-- of a species is the largest among those who are members now (lag2_rec_get); one who leaves takes hers with her. A marked account
-- (cheat_out_world) and a guest are not on the list. Only additions: one table and three functions.

create table if not exists public.lag2_rec (
  player_id text not null references public.players(id) on delete cascade,
  sp text not null check (sp ~ '^[a-z0-9_]{1,16}$'),
  kg real not null check (kg > 0),
  at timestamptz not null default now(),
  primary key (player_id, sp)
);
alter table public.lag2_rec enable row level security;
revoke all on public.lag2_rec from anon, authenticated;

-- the heaviest single fish of a species the game's own sea can give (kg), null for a species without records
create or replace function public.lag2_rec_cap(p_sp text) returns real language sql immutable set search_path = '' as $$
  select c.kg::real from (values ('torsk', 37), ('hyse', 10), ('sei', 32), ('lyr', 17), ('lange', 49), ('brosme', 17), ('uer', 6), ('kveite', 100), ('blakveite', 15), ('krabbe', 15), ('makrell', 2), ('taskekrabbe', 3), ('sjokreps', 1), ('hummer', 4), ('breiflabb', 74), ('leppefisk', 1)) c(sp, kg) where c.sp = p_sp
$$;

-- my records told to the server: [{sp, kg}], forty at the most. A larger fish takes the place of a smaller; a species without records,
-- a weight of nothing or one over the ceiling is left out. The answer is how many were taken as new records, or 'no' (not signed in, a guest)
create or replace function public.lag2_rec_put(p_recs jsonb) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); r record; n int := 0; k int;
begin
  if p is null or exists (select 1 from players pl where pl.id = p and pl.guest) or jsonb_typeof(p_recs) is distinct from 'array' then return 'no'; end if;
  for r in select left(e ->> 'sp', 16) as sp, case when (e ->> 'kg') ~ '^[0-9]{1,4}(\.[0-9]{1,3})?$' then (e ->> 'kg')::real end as kg from jsonb_array_elements(p_recs) with ordinality as t(e, i) where t.i <= 40 loop
    continue when r.kg is null or r.kg <= 0 or lag2_rec_cap(r.sp) is null or r.kg > lag2_rec_cap(r.sp);
    insert into lag2_rec (player_id, sp, kg) values (p, r.sp, r.kg)
    on conflict (player_id, sp) do update set kg = excluded.kg, at = now() where excluded.kg > lag2_rec.kg;
    get diagnostics k = row_count; n := n + k;
  end loop;
  return n::text;
end $$;

-- my lag's records: for each species the largest fish among the members now: [{sp, kg, id (the public one), user, me}], the heaviest
-- first; null for one in no lag
create or replace function public.lag2_rec_get() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when l.lag is null then null else coalesce((select jsonb_agg(jsonb_build_object('sp', x.sp, 'kg', x.kg, 'id', left(md5('dsb' || x.player_id), 10), 'user', coalesce(x.name, ''), 'me', x.player_id = pid()) order by x.kg desc, x.sp)
      from (select distinct on (r.sp) r.sp, r.kg, r.player_id, nm.name
              from lag2_rec r join lag2_members m on m.player_id = r.player_id and m.lag = l.lag
              left join names nm on nm.player_id = r.player_id and nm.removed_at is null
             where lag2_rec_cap(r.sp) is not null and not cheat_out_world(r.player_id)
             order by r.sp, r.kg desc, r.at, r.player_id) x), '[]'::jsonb) end
    from (select (select m.lag from lag2_members m where m.player_id = pid()) as lag) l
$$;

revoke all on function public.lag2_rec_cap(text), public.lag2_rec_put(jsonb), public.lag2_rec_get() from public, anon, authenticated;
grant execute on function public.lag2_rec_put(jsonb), public.lag2_rec_get() to authenticated;
