-- VHF talk, V2 (steg 208; docs/planer/vhf-tale.md): the ticket for the talk relay (tools/server/vhf/server.mjs, wss://detstorebla.no/vhf).
-- Jonas 08.12.2026: «Vi kjører på med fullverdig PTT voice chat over VHF», and the choices the same day: everyone from 13 (V1 C),
-- the public channels reach 20-30 nm, the lag's channel the whole coast (V3).
--
-- As rt_ticket (20261105160000_rt_ticket.sql, unchanged): the game asks for a ticket here and opens /vhf?t=<ticket>; the relay checks
-- it without asking the database, with a secret only the database (Vault, «vhf_secret», its own, not rt_secret) and the relay
-- (/etc/dsb-vhf.env on the server) know. The ticket is
--   V1.<id>.<send>.<lag>.<expiry>.<nonce>.<hmac>
-- id the player's public id, left(md5('dsb' || pid), 10), the same as pos_world and rt_ticket give (never the account); send 1 when the
-- player may talk, 0 when she may only listen; lag the id of her fiskarlag (lag2_members), 0 in none, so the relay lets her onto the
-- lag's channel without asking; the expiry 60 s on (epoch seconds); a random nonce, so the relay takes each ticket once; and the
-- HMAC-SHA256 of the rest, as 64 hex characters. Nothing else of the player goes along: no name, no haill, no money.
--
-- Who may talk (the rest may listen; the relay passes on nothing they send):
--   not a guest (an anonymous sign-in or a player flagged guest)             why 'guest'
--   not banned (banned(), steg 180)                                          why 'banned'
--   not silenced in the pub (chat_mutes, as in the pub and the lag's channel) why 'muted', with until
--   the birth year known and 13 or older (players.birth_year, kept only with consent, tm_consent's own rule: born in the year 13
--   years back or before; personopplysningsloven § 5)                       why 'age'
--   a player name (names), so the others see who talks                      why 'name'
-- The answer: {t: the ticket, send: true|false, why: null or the first reason above, until (muted only), lag: true|false}. The game
-- shows the reason (V3) and asks for the birth year only when it is not known.
--
-- Without the secret in Vault it refuses ('vhf off'), and the game shows no talk. Only additions: one new function.
--
-- The secret: Jonas puts it in once, in SQL Editor, with the line tools/server/setup.sh prints on the server (never in the repo):
--   select vault.create_secret('<64 hex characters>', 'vhf_secret', 'VHF-talereléet (vhf_ticket)');
-- and to change it later: select vault.update_secret((select id from vault.secrets where name = 'vhf_secret'), '<new>');
create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;

create or replace function public.vhf_ticket() returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare p text := public.pid(); g boolean; yr int; k text; pay text; why text; m timestamptz; l bigint;
begin
  if p is null then raise exception 'not signed in'; end if;
  select pl.guest, pl.birth_year into g, yr from public.players pl where pl.id = p;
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
