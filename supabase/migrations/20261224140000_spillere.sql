-- Who is a player, not a bot (issue #1006, 24.12.2026; Magnus: «we need to find a way to weed out players from bot traffic. Perhaps
-- using the letter and login as proper measures instead of simply a hit?», and «Account or 'Ta over'»).
-- A row in players is made at every start (tm_hello), also for a link preview or a crawler that runs the page, and one person can have
-- several guest ids (a browser, a device, a private window each): the ~14 000 rows are hits, not people. A player is someone who
--   signed in: an account (user_…, never a guest), or
--   pressed «Ta over» on the letter in their game: saves.summary.op.tk (core/05-vessels.js openSum), or op.dn, the first trip done,
--   which stands for all its steps; or, for a game saved before the letter had its marks (summary without op, before 01.12.2026),
--   has landed fish (landings; nobody lands without having taken the boat over).
-- Each is a person's deliberate act, and each is known for every player, consent or not: the save and the landings are the game, not
-- the usage statistics (sessions, events), which only those who say yes send. Counts only, nobody named; the admins' own rows are left
-- out. «new» is the same for the rows made in the last «days» (a guest's registering moves the account's created_at to the registering).
-- Only an addition: a new function, nothing else changed.
create or replace function public.admin_players(days integer default 30) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare
  dd integer := greatest(1, least(coalesce(days, 30), 400));
  t0 timestamptz := now() - make_interval(days => dd);
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return (
    with p as (
      select pl.id like 'user\_%' and not pl.guest as acc, pl.created_at >= t0 as fresh, v.player_id is not null as saved,
             coalesce(jsonb_typeof(v.summary -> 'op') = 'object', false) as hasop,   -- (false, not null, for a save without op or with no save)
             coalesce((v.summary -> 'op' ->> 'tk') = '1' or (v.summary -> 'op' ->> 'dn') = '1', false) as letter,
             exists (select 1 from landings l where l.player_id = pl.id) as landed
      from players pl left join saves v on v.player_id = pl.id
      where not coalesce(pl.game_admin, false)),
    q as (select *, acc or letter or (not hasop and landed) as player from p),
    c as (select fresh, count(*) n, count(*) filter (where acc) accounts, count(*) filter (where saved) saved,
                 count(*) filter (where letter or (not hasop and landed)) started, count(*) filter (where player) players,
                 count(*) filter (where player and not acc) guest_players,
                 count(*) filter (where saved and not hasop and not landed and not acc) unsure
          from q group by grouping sets ((), (fresh)))
    select jsonb_build_object('days', dd, 'generated', now(),
      'all', (select jsonb_build_object('rows', coalesce(sum(n), 0), 'accounts', coalesce(sum(accounts), 0), 'saved', coalesce(sum(saved), 0),
                'started', coalesce(sum(started), 0), 'players', coalesce(sum(players), 0), 'guest_players', coalesce(sum(guest_players), 0),
                'unsure', coalesce(sum(unsure), 0)) from c where fresh is null),
      'new', (select jsonb_build_object('rows', coalesce(sum(n), 0), 'accounts', coalesce(sum(accounts), 0), 'saved', coalesce(sum(saved), 0),
                'started', coalesce(sum(started), 0), 'players', coalesce(sum(players), 0), 'guest_players', coalesce(sum(guest_players), 0),
                'unsure', coalesce(sum(unsure), 0)) from c where fresh is true)));
end $$;
revoke all on function public.admin_players(integer) from public, anon, authenticated;
grant execute on function public.admin_players(integer) to authenticated;
