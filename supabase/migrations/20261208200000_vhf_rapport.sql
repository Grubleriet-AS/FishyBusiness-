-- VHF talk, V4 (steg 210; docs/planer/vhf-tale.md V4): the reports with the last 60 seconds heard, the threshold, and the counts.
-- Jonas 08.12.2026: «det må være mulig å rapportere, eller trykke mute på andre spillere», and the choice V2 A: a report carries the
-- last 60 seconds the player herself heard from that player, held in the phone's memory and sent only with the report, kept 90 days
-- for the admin. Nothing of the talk is kept without a report (the relay keeps no sound, tools/server/vhf/server.mjs).
--
-- Only additions: three tables, new functions, and vhf_ticket replaced with the same arguments (20261208160000_vhf_alder.sql; it now
-- reads the talk's own silence too). Nothing that a released version calls is changed.
--
-- vhf_report(who, why, clip, secs, ch): a report from the radio (ui/10y-vhf.js). who is the public id as the relay gives it (as
--   pub_block's), why 0-3 as the pub's (Plaging, Stygt språk, Seksuelt, Annet), clip the frames heard from that player as base64
--   (at most 600 000 bytes; a guest at most 5 reports an hour, an account 20; the format in ui/10y-vhf.js clipOf: «VC1», then per frame the ms since the first, the length and the
--   frame as VHFA made it), secs the seconds of sound in it, ch the channel. The answer {ok, why, muted, m}: why null when kept, else
--   'guest' only for one who is not signed in, 'self', 'nobody' (no such player), 'again' (the same player reported by the same
--   reporter within the hour), 'many' (20 in an hour), 'big', 'bad'. Guests may report (a child who hears something must be able to),
--   but count toward no threshold.
-- The threshold: three different reporters on the same player within a day (accounts older than a day, not guests, reports with
--   sound, reports the admin has not seen; one process's restart in an hour counts the channels and connections once: max, not sum) give 24 hours without sending on the VHF (vhf_mutes, by 'auto'; the ticket says 'muted' with until). The answer then
--   has muted true and m, a short signed word for the relay («M1.<id>.<expiry>.<nonce>.<hmac>» with vhf_secret, 60 s), which the
--   reporter's game passes on at once ('M'), so an over going on stops there and then; without it the silence holds at the next ticket.
--   The admin can lift it (admin_vhf_seen with lift) or silence longer (admin_chat_mute, the pub's list) or close the account
--   (admin_ban_new).
-- vhf_stats_put(body, sig): the relay's counts once an hour and every ten minutes in between (talk seconds, overs, active channels,
--   the most connections), signed with the relay's secret (vhf_secret; sig is one or two hex HMACs, '.' between, while it is changed).
--   Counts only: no id, no place, no channel name. Upserted per hour and process, so a repeat changes nothing.
-- Kept: the reports 90 days (dsb-vhf, pg_cron), a silence till a day after it ran out, the counts 400 days.

create table if not exists public.vhf_reports (
  id bigserial primary key,
  reporter_id text not null references public.players(id) on delete cascade,
  target_id text not null references public.players(id) on delete cascade,
  why smallint not null check (why between 0 and 3),
  clip bytea,
  secs real not null default 0,
  ch smallint,
  guest boolean not null default false,
  seen_at timestamptz,
  at timestamptz not null default now()
);
create index if not exists vhf_reports_target on public.vhf_reports (target_id, at desc);
create index if not exists vhf_reports_at on public.vhf_reports (at desc);
alter table public.vhf_reports enable row level security;
revoke all on public.vhf_reports from anon, authenticated;

create table if not exists public.vhf_mutes (
  player_id text primary key references public.players(id) on delete cascade,
  until timestamptz not null,
  reason text not null default '',
  at timestamptz not null default now()
);
alter table public.vhf_mutes enable row level security;
revoke all on public.vhf_mutes from anon, authenticated;

create table if not exists public.vhf_stats (
  hour timestamptz not null,
  proc text not null,
  talk_s real not null default 0,
  overs int not null default 0,
  chans int not null default 0,
  peak int not null default 0,
  at timestamptz not null default now(),
  primary key (hour, proc)
);
alter table public.vhf_stats enable row level security;
revoke all on public.vhf_stats from anon, authenticated;

create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;

-- ---------- the report ----------
create or replace function public.vhf_report(who text, why int, clip text default null, secs real default 0, ch int default null) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare p text := public.pid(); g boolean; t text; b bytea; n int; until_ timestamptz; k text; pay text; muted boolean := false;
begin
  if p is null then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  select coalesce(pl.guest, false) or public.is_guest() into g from public.players pl where pl.id = p;
  if not found then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if public.banned(p) then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  if vhf_report.why is null or vhf_report.why < 0 or vhf_report.why > 3 then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  select pl.id into t from public.players pl where left(md5('dsb' || pl.id), 10) = vhf_report.who limit 1;
  if t is null then return jsonb_build_object('ok', false, 'why', 'nobody'); end if;
  if t = p then return jsonb_build_object('ok', false, 'why', 'self'); end if;
  if exists (select 1 from public.vhf_reports r where r.reporter_id = p and r.target_id = t and r.at > now() - interval '1 hour') then return jsonb_build_object('ok', false, 'why', 'again'); end if;
  if (select count(*) from public.vhf_reports r where r.reporter_id = p and r.at > now() - interval '1 hour') >= (case when g then 5 else 20 end) then return jsonb_build_object('ok', false, 'why', 'many'); end if;
  if vhf_report.clip is not null and length(vhf_report.clip) > 0 then
    if length(vhf_report.clip) > 820000 then return jsonb_build_object('ok', false, 'why', 'big'); end if;
    begin b := decode(vhf_report.clip, 'base64'); exception when others then return jsonb_build_object('ok', false, 'why', 'bad'); end;
    if length(b) > 600000 then return jsonb_build_object('ok', false, 'why', 'big'); end if;
  end if;
  insert into public.vhf_reports (reporter_id, target_id, why, clip, secs, ch, guest)
    values (p, t, vhf_report.why, b, least(greatest(coalesce(vhf_report.secs, 0), 0), 61), case when vhf_report.ch between 0 and 255 then vhf_report.ch end, g);
  -- the threshold: three different reporters within a day, accounts older than a day, not guests, reports with sound (one who heard
  -- the player; the public ids are seen by every boat, so a report without sound counts for the admin only), not seen by the admin
  select count(distinct r.reporter_id) into n from public.vhf_reports r join public.players pl on pl.id = r.reporter_id
   where r.target_id = t and r.at > now() - interval '1 day' and r.seen_at is null and not r.guest and coalesce(length(r.clip), 0) > 0 and pl.created_at < now() - interval '1 day';
  if n >= 3 and not exists (select 1 from public.vhf_mutes m where m.player_id = t and m.until > now()) then
    until_ := now() + interval '24 hours';
    insert into public.vhf_mutes (player_id, until, reason) values (t, until_, 'auto: ' || n || ' rapporter på et døgn')
      on conflict (player_id) do update set until = excluded.until, reason = excluded.reason, at = now();
    muted := true;
  end if;
  if muted then
    select s.decrypted_secret into k from vault.decrypted_secrets s where s.name = 'vhf_secret' limit 1;
    if k is not null and k ~ '^[0-9a-f]{64,}$' then
      pay := 'M1.' || vhf_report.who || '.' || (floor(extract(epoch from clock_timestamp()))::bigint + 60)::text || '.' || encode(extensions.gen_random_bytes(8), 'hex');
      return jsonb_build_object('ok', true, 'why', null, 'muted', true, 'm', pay || '.' || encode(extensions.hmac(pay, k, 'sha256'), 'hex'));
    end if;
  end if;
  return jsonb_build_object('ok', true, 'why', null, 'muted', muted, 'm', null);
end $$;

-- ---------- the ticket as in 20261208160000_vhf_alder.sql (read the comments in 20261208090000_vhf_ticket.sql), with one change:
-- silenced is the pub's silence (chat_mutes) or the talk's own (vhf_mutes, the threshold), until the later of them ----------
create or replace function public.vhf_ticket() returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare p text := public.pid(); g boolean; yr int; k text; pay text; why text; m timestamptz; l bigint;
begin
  if p is null then raise exception 'not signed in'; end if;
  select pl.guest, coalesce(pl.birth_year, pl.talk_birth_year) into g, yr from public.players pl where pl.id = p;
  if not found then raise exception 'no player'; end if;
  select s.decrypted_secret into k from vault.decrypted_secrets s where s.name = 'vhf_secret' limit 1;
  if k is null or k !~ '^[0-9a-f]{64,}$' then raise exception 'vhf off'; end if;
  select max(x.until) into m from (select mu.until from public.chat_mutes mu where mu.player_id = p and mu.until > now()
                                   union all select vm.until from public.vhf_mutes vm where vm.player_id = p and vm.until > now()) x;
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

-- ---------- the relay's counts ----------
create or replace function public.vhf_stats_put(body text, sig text) returns boolean
language plpgsql volatile security definer set search_path = '' as $$
declare k text; j jsonb; h timestamptz; ok boolean := false; s text;
begin
  if body is null or sig is null or length(body) > 2000 or length(sig) > 200 then return false; end if;
  select x.decrypted_secret into k from vault.decrypted_secrets x where x.name = 'vhf_secret' limit 1;
  if k is null or k !~ '^[0-9a-f]{64,}$' then return false; end if;
  foreach s in array string_to_array(sig, '.') loop
    if s = encode(extensions.hmac(body, k, 'sha256'), 'hex') then ok := true; end if;
  end loop;
  if not ok then return false; end if;
  begin j := body::jsonb; exception when others then return false; end;
  if (j->>'v') is distinct from '1' or jsonb_typeof(j->'h') <> 'number' or coalesce(j->>'p', '') !~ '^[0-9a-f]{8,32}$' then return false; end if;
  h := to_timestamp((j->>'h')::bigint);
  if h < now() - interval '48 hours' or h > now() + interval '1 hour' then return false; end if;
  insert into public.vhf_stats (hour, proc, talk_s, overs, chans, peak)
    values (date_trunc('hour', h), j->>'p', greatest(coalesce((j->>'talk_s')::real, 0), 0), greatest(coalesce((j->>'overs')::int, 0), 0),
            greatest(coalesce((j->>'chans')::int, 0), 0), greatest(coalesce((j->>'peak')::int, 0), 0))
    on conflict (hour, proc) do update set talk_s = excluded.talk_s, overs = excluded.overs, chans = excluded.chans, peak = excluded.peak, at = now();
  return true;
end $$;

-- ---------- the admin (/admin, «VHF») ----------
-- the reported players, the newest report first: [{who, user, n, by (reporters), why (counts per reason), last, open (not seen),
-- vhf_until (the talk's silence), chat_until (the pub's), banned, reps:[{id, why, by, at, secs, ch, guest, seen, clip (bytes)}]}]
create or replace function public.admin_vhf_reports(lim int default 200) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(q.o order by q.last desc) from (
    select max(r.at) as last, jsonb_build_object('who', left(md5('dsb' || r.target_id), 10), 'user', coalesce(max(nm.name), ''), 'n', count(*),
             'by', count(distinct r.reporter_id), 'why', jsonb_build_array(count(*) filter (where r.why = 0), count(*) filter (where r.why = 1),
             count(*) filter (where r.why = 2), count(*) filter (where r.why = 3)), 'last', max(r.at), 'open', count(*) filter (where r.seen_at is null),
             'vhf_until', max(vm.until), 'chat_until', max(cm.until), 'banned', bool_or(banned(r.target_id)),
             'reps', jsonb_agg(jsonb_build_object('id', r.id, 'why', r.why, 'by', left(md5('dsb' || r.reporter_id), 10), 'at', r.at, 'secs', r.secs,
                     'ch', r.ch, 'guest', r.guest, 'seen', r.seen_at is not null, 'clip', coalesce(length(r.clip), 0)) order by r.at desc)) as o
      from vhf_reports r left join names nm on nm.player_id = r.target_id and nm.removed_at is null
      left join vhf_mutes vm on vm.player_id = r.target_id and vm.until > now()
      left join chat_mutes cm on cm.player_id = r.target_id and cm.until > now()
     group by r.target_id order by max(r.at) desc limit least(greatest(coalesce(lim, 200), 1), 1000)) q), '[]'::jsonb);
end $$;

-- one report's sound, as base64 (the admin page plays it)
create or replace function public.admin_vhf_clip(rid bigint) returns text
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (select translate(encode(clip, 'base64'), E'\n', '') from vhf_reports where id = admin_vhf_clip.rid);
end $$;

-- the reports on a player seen (they count no more toward the threshold); with lift, the talk's silence taken away too
create or replace function public.admin_vhf_seen(who text, lift boolean default false) returns boolean
language plpgsql security definer set search_path = public as $$
declare t text;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  select id into t from players where left(md5('dsb' || id), 10) = admin_vhf_seen.who limit 1;
  if t is null then return false; end if;
  update vhf_reports set seen_at = now() where target_id = t and seen_at is null;
  if coalesce(admin_vhf_seen.lift, false) then delete from vhf_mutes where player_id = t; end if;
  return true;
end $$;

-- the numbers per day, the newest first: [{day, talk_min, overs, chans (the most active channels in an hour), peak, reports, per_1000}]
create or replace function public.admin_vhf_stats(days int default 30) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare d int := least(greatest(coalesce(days, 30), 1), 400);
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('day', g.day, 'talk_min', round(coalesce(s.talk, 0)::numeric / 60, 1), 'overs', coalesce(s.overs, 0),
           'chans', coalesce(s.chans, 0), 'peak', coalesce(s.peak, 0), 'reports', coalesce(r.n, 0),
           'per_1000', case when coalesce(s.talk, 0) >= 60 then round(coalesce(r.n, 0) * 1000.0 / (s.talk::numeric / 60.0), 1) end) order by g.day desc)
    from (select generate_series(date_trunc('day', now()) - make_interval(days => d - 1), date_trunc('day', now()), interval '1 day')::date as day) g
    left join (select date_trunc('day', h.hour)::date as day, sum(h.talk) as talk, sum(h.overs) as overs, max(h.chans) as chans, max(h.peak) as peak
                 from (select hour, sum(talk_s) as talk, sum(overs) as overs, max(chans) as chans, max(peak) as peak from vhf_stats group by hour) h group by 1) s on s.day = g.day
    left join (select date_trunc('day', at)::date as day, count(*) as n from vhf_reports group by 1) r on r.day = g.day), '[]'::jsonb);
end $$;

revoke all on function public.vhf_report(text, int, text, real, int), public.vhf_ticket(), public.vhf_stats_put(text, text),
  public.admin_vhf_reports(int), public.admin_vhf_clip(bigint), public.admin_vhf_seen(text, boolean), public.admin_vhf_stats(int) from public, anon;
grant execute on function public.vhf_report(text, int, text, real, int), public.vhf_ticket(), public.admin_vhf_reports(int), public.admin_vhf_clip(bigint),
  public.admin_vhf_seen(text, boolean), public.admin_vhf_stats(int) to authenticated;
-- (the relay has only the game's publishable key: its counts come as anon, and only a body signed with vhf_secret is taken)
grant execute on function public.vhf_stats_put(text, text) to anon, authenticated;

-- ---------- kept: the reports 90 days, a silence till a day after it ran out, the counts 400 days (personvern.html, V0) ----------
do $$ begin
  create extension if not exists pg_cron;
  perform cron.unschedule('dsb-vhf') where exists (select 1 from cron.job where jobname = 'dsb-vhf');
  perform cron.schedule('dsb-vhf', '47 3 * * *', $c$ delete from public.vhf_reports where at < now() - interval '90 days'; delete from public.vhf_mutes where until < now() - interval '1 day'; delete from public.vhf_stats where hour < now() - interval '400 days'; $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
