-- The opening's funnel from the saves, step 219 (docs/planer/forste-uka.md, issue #495; Jonas 10.12.2026 «kjør på, start med F0 og
-- «Ta over»»): admin_opening as in 20261201230000_apning.sql, with
--   the letter's steps (ui/08b-letter.js letterMark, core/05-vessels.js openSum): lm the games whose edition has the marks, of them lt the
--   letter shown, le the envelope tapped, lr «Ta over» up and ltk «Ta over» pressed. 77 % of the new games went before «Ta over» in the
--   first days of the count and the funnel could not say where;
--   ln2, the second landing: the fall is between the first landing and the second (59 % land again, 88 % of those a third);
--   o36 and o36_ln1..3: the landings among the games begun 36 hours ago or more, so the fresh ones do not pull the shares down. A game
--   begins when its letter was shown (op.b, seconds); a game without it (from before) at the account's created_at, which a guest's
--   registering moves to the registering (guest_merge), so b is read first.
-- Only additions to what the function returns; the signature and the admin's lock are the same.
create or replace function public.admin_opening(days integer default 14) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare
  dd integer := greatest(1, least(coalesce(days, 14), 90));
  ids text[] := array['n1', 'nout', 'intro', 'gps', 'route1', 'fish2', 'cast1', 'sail', 'fish', 'deck', 'full', 'route2', 'cast2', 'land', 'slip', 'reg', 'goal'];
  r jsonb; lo timestamptz;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  select min(pl.created_at) into lo from players pl join saves v on v.player_id = pl.id where jsonb_typeof(v.summary -> 'op') = 'object';
  lo := greatest(now() - make_interval(days => dd), coalesce(lo, now()));
  with p as (
      select pl.id, pl.created_at as ca, v.player_id is not null as saved, case when jsonb_typeof(v.summary -> 'op') = 'object' then v.summary -> 'op' end as op
      from players pl left join saves v on v.player_id = pl.id
      where pl.created_at >= lo and not coalesce(pl.game_admin, false)),
    f as (
      select op, case when (op ->> 'b') ~ '^[0-9]{9,11}$' then to_timestamp((op ->> 'b')::bigint) else ca end as ca, left(coalesce(op ->> 'fra', ''), 24) as fra, (op ->> 'dn') = '1' as dn,
        case when (op ->> 'ln') ~ '^[0-9]{1,3}$' then (op ->> 'ln')::int else 0 end as ln
      from p where op is not null)
  select jsonb_build_object(
    'days', dd, 'since', lo,
    'accounts', (select count(*) from p where op is not null or not saved),
    'nosave', (select count(*) from p where not saved),
    'old', (select count(*) from p where saved and op is null),
    'saved', (select count(*) from f),
    -- (steg 219: the letter's steps, among the games whose edition has the marks, lm; «Ta over» stands for all three in openSum)
    'lm', (select count(*) from f where (op ->> 'lm') = '1'),
    'lt', (select count(*) from f where (op ->> 'lm') = '1' and (dn or (op ->> 'lt') = '1')),
    'le', (select count(*) from f where (op ->> 'lm') = '1' and (dn or (op ->> 'le') = '1')),
    'lr', (select count(*) from f where (op ->> 'lm') = '1' and (dn or (op ->> 'lr') = '1')),
    'ltk', (select count(*) from f where (op ->> 'lm') = '1' and (dn or (op ->> 'tk') = '1')),
    'tk', (select count(*) from f where dn or (op ->> 'tk') = '1'),
    'pk', (select count(*) from f where dn or (op ->> 'pk') = '1'),
    'mp', (select count(*) from f where dn or (op ->> 'mp') = '1'),
    'naust', (select count(*) from f where dn or (op ->> 'ns') = '1' or (op ->> 'n3') = '1'),
    'no3d', (select count(*) from f where (op ->> 'n3') = '1'),
    'f1', (select count(*) from f where dn or (op ->> 'f1') = '1'),
    'ln1', (select count(*) from f where ln >= 1),
    'ln2', (select count(*) from f where ln >= 2),
    'ln3', (select count(*) from f where ln >= 3),
    -- (steg 219: from the first landing on, only the games begun 36 hours ago or more, which have had time for the next ones)
    'o36', (select count(*) from f where ca <= now() - interval '36 hours'),
    'o36_ln1', (select count(*) from f where ca <= now() - interval '36 hours' and ln >= 1),
    'o36_ln2', (select count(*) from f where ca <= now() - interval '36 hours' and ln >= 2),
    'o36_ln3', (select count(*) from f where ca <= now() - interval '36 hours' and ln >= 3),
    'dn', (select count(*) from f where dn),
    'st', (select jsonb_object_agg(i, (select count(*) from f where dn or (jsonb_typeof(op -> 'st') = 'array' and (op -> 'st') ? i))) from unnest(ids) i),
    'fra', coalesce((select jsonb_agg(to_jsonb(x) order by x.n desc, x.fra) from (
        select fra, count(*) as n, count(*) filter (where dn or (op ->> 'tk') = '1') as tk, count(*) filter (where dn or (op ->> 'pk') = '1') as pk,
          count(*) filter (where dn or (op ->> 'mp') = '1') as mp, count(*) filter (where dn or (op ->> 'ns') = '1' or (op ->> 'n3') = '1') as naust,
          count(*) filter (where dn or (op ->> 'f1') = '1') as f1, count(*) filter (where ln >= 1) as ln1, count(*) filter (where dn) as dn
        from f where fra ~ '^[a-z0-9-]{1,24}$' group by fra order by count(*) desc limit 30) x), '[]'::jsonb)
  ) into r;
  return r;
end $$;
revoke all on function public.admin_opening(integer) from public, anon, authenticated;
grant execute on function public.admin_opening(integer) to authenticated;
