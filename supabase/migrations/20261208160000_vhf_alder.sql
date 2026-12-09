-- VHF talk, V3 (steg 209; docs/planer/vhf-tale.md): the birth year for the talk's age limit, kept on its own, without the consent to
-- the measuring. Jonas 08.12.2026, «Eget fødselsår» (valg A in docs/spill-dette/208.md): before this the birth year was kept only with
-- the consent to the measuring (tm_consent, 20261004120000_cloud.sql: a no deletes it), so one who had said no to the measuring could
-- never talk on the VHF. The privacy policy (V0, Jonas' text) says that the birth year is used for the age limit of the talk.
--
-- Only additions: a column, a function, and vhf_ticket replaced with the same arguments (20261208090000_vhf_ticket.sql; it now reads
-- this year when the consent's is not there). tm_consent is not touched, and does not touch this column: a no to the measuring
-- deletes players.birth_year as before, but not the talk's year.
--
-- vhf_birth_year(y): the game asks for it once, when the ticket says 'age' and no year is known (ui/10y-vhf.js). It keeps the year only
--   when the player is 13 or older by it (born in the year 13 years back or before: the same rule as tm_consent and vhf_ticket), and
--   only the first time: a year once known is not changed by the player (an admin can, in SQL Editor). Under 13 nothing is kept (the
--   game remembers the answer on the device only, so it does not ask again). The answer: {ok, why}: why null when kept, else 'guest'
--   (a guest cannot talk), 'known' (a year is known already), 'young' (under 13, nothing kept), 'bad' (not a year between 1900 and now).
-- The year goes nowhere else: not in the ticket (only send 0/1), not on the leaderboard, not to the others.
alter table public.players add column if not exists talk_birth_year int;

create or replace function public.vhf_birth_year(y int) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare p text := public.pid(); g boolean; yr int; ty int; now_y int := extract(year from now())::int;
begin
  if p is null then raise exception 'not signed in'; end if;
  select pl.guest, pl.birth_year, pl.talk_birth_year into g, yr, ty from public.players pl where pl.id = p;
  if not found then raise exception 'no player'; end if;
  if coalesce(g, false) or public.is_guest() then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if yr is not null or ty is not null then return jsonb_build_object('ok', false, 'why', 'known'); end if;
  if y is null or y < 1900 or y > now_y then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  if y > now_y - 13 then return jsonb_build_object('ok', false, 'why', 'young'); end if;
  update public.players set talk_birth_year = y where id = p;
  return jsonb_build_object('ok', true, 'why', null);
end $$;

revoke all on function public.vhf_birth_year(int) from public, anon;
grant execute on function public.vhf_birth_year(int) to authenticated;

-- the ticket as in 20261208090000_vhf_ticket.sql (read the comments there), with one change: the birth year is the consent's
-- (players.birth_year) or, without it, the talk's own (talk_birth_year)
create or replace function public.vhf_ticket() returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare p text := public.pid(); g boolean; yr int; k text; pay text; why text; m timestamptz; l bigint;
begin
  if p is null then raise exception 'not signed in'; end if;
  select pl.guest, coalesce(pl.birth_year, pl.talk_birth_year) into g, yr from public.players pl where pl.id = p;
  if not found then raise exception 'no player'; end if;
  select s.decrypted_secret into k from vault.decrypted_secrets s where s.name = 'vhf_secret' limit 1;
  if k is null or k !~ '^[0-9a-f]{64,}$' then raise exception 'vhf off'; end if;
  select mu.until into m from public.chat_mutes mu where mu.player_id = p and mu.until > now();
  why := case
    when coalesce(g, false) or public.is_guest() then 'guest'
    when public.banned(p) then 'banned'
    when m is not null then 'muted'
    when yr is null or yr > extract(year from now())::int - 13 then 'age'
    when not exists (select 1 from public.names nm where nm.player_id = p and nm.removed_at is null) then 'name'
  end;
  if why is null or why <> 'guest' then select q.lag into l from public.lag2_members q where q.player_id = p; end if;
  pay := 'V1.' || left(md5('dsb' || p), 10) || '.' || case when why is null then '1' else '0' end || '.' || coalesce(l, 0)::text || '.'
         || (floor(extract(epoch from clock_timestamp()))::bigint + 60)::text || '.' || encode(extensions.gen_random_bytes(8), 'hex');
  return jsonb_build_object('t', pay || '.' || encode(extensions.hmac(pay, k, 'sha256'), 'hex'), 'send', why is null, 'why', why,
    'until', case when why = 'muted' then m end, 'lag', l is not null);
end $$;

revoke all on function public.vhf_ticket() from public, anon;
grant execute on function public.vhf_ticket() to authenticated;
