-- The opening's funnel from the saves (Jonas 01.12.2026, «Tell fra lagringene»). After the first trailers on TikTok some 44 % of the new
-- players went in the first minute, and that minute is blind to the usage statistics (asked after the letter and the boat's name).
-- Counting it in the browser would read the device without consent (ekomloven § 3-15), so this reads what the game sends anyway: every
-- save's summary has «op» (core/05-vessels.js openSum, ui/10f-cloud.js saveSum) for a game begun with it: tk, pk, mp (the letter's «Ta over»,
-- the start's «Start her», its chart in), ns or n3 (the naust in 3D, or given up without it), st (the first trip's steps done), f1 (the
-- first fish), ln (the landings), dn (the first trip done, which stands for all its steps) and fra (the link it came by, ?fra=).
-- admin_opening(days): the accounts made in the last days (not the admin's), those that never saved, and of the games with «op» how many
-- reached each step, and per link. Games begun before (a save without «op») are left out and counted as «old», and the window starts no
-- earlier than the first account with «op» (since), so the accounts from before that never saved are not taken for new ones. The summary is the
-- player's own to send, so a player can only skew his own row. Only the admin with aal2 reads it; nothing is kept beyond the saves.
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
      select pl.id, v.player_id is not null as saved, case when jsonb_typeof(v.summary -> 'op') = 'object' then v.summary -> 'op' end as op
      from players pl left join saves v on v.player_id = pl.id
      where pl.created_at >= lo and not coalesce(pl.game_admin, false)),
    f as (
      select op, left(coalesce(op ->> 'fra', ''), 24) as fra, (op ->> 'dn') = '1' as dn,
        case when (op ->> 'ln') ~ '^[0-9]{1,3}$' then (op ->> 'ln')::int else 0 end as ln
      from p where op is not null)
  select jsonb_build_object(
    'days', dd, 'since', lo,
    'accounts', (select count(*) from p where op is not null or not saved),
    'nosave', (select count(*) from p where not saved),
    'old', (select count(*) from p where saved and op is null),
    'saved', (select count(*) from f),
    'tk', (select count(*) from f where dn or (op ->> 'tk') = '1'),
    'pk', (select count(*) from f where dn or (op ->> 'pk') = '1'),
    'mp', (select count(*) from f where dn or (op ->> 'mp') = '1'),
    'naust', (select count(*) from f where dn or (op ->> 'ns') = '1' or (op ->> 'n3') = '1'),
    'no3d', (select count(*) from f where (op ->> 'n3') = '1'),
    'f1', (select count(*) from f where dn or (op ->> 'f1') = '1'),
    'ln1', (select count(*) from f where ln >= 1),
    'ln3', (select count(*) from f where ln >= 3),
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
