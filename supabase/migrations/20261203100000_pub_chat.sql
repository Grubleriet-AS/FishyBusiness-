-- The pub's chat (Puben 2 P2, steg 192; Jonas 03.12.2026: «Tenker puben må ha en fysisk chat der spillere kan snakke sammen», then
-- «Fritekst nå» when asked between preset lines and free text; ui/09b-pub.js and ui/09c-pubsoc.js). The players in the same pub write
-- short lines to each other; the game shows them as bubbles over the writer's figure and in the panel «Praten».
-- Players are from 13 years, so the free text has a floor of protection, all here on the server (the game's own check is only for the
-- words it says back):
--  * who writes: a signed-in account, not a guest, with a player name (names, not taken away), not banned (banned(), the
--    utestenging) and not silenced by the admin (chat_mutes). Guests read, but cannot write.
--  * what: 1-140 characters, control characters out, white space as one space. Refused ('filter') when it has a word on the list
--    (chat_words, read after lower case, leetspeak and repeated letters are folded), a link, an e-mail address, a phone number (eight
--    digits, not money with kr after), a handle (@name, name#1234) or the name of an app for talking elsewhere (Snapchat, Instagram,
--    WhatsApp, Telegram, Kik): meeting a child somewhere else is the risk a chat like this has to close.
--  * how often: one line in 2 s, 12 a minute, 120 an hour, and not the same line twice within a minute ('wait').
--  * the room: the pub's place (pubRoom in the game: the place's name in plain letters), not checked against where the boat is.
--  * what others see: the lines in their room the last 15 minutes, never from a player they have blocked (chat_blocks), never a line
--    the admin or two players' reports have hidden, never from a banned or silenced player. The writer's player name as names has it.
--  * reports: any account (not a guest) can report a line with one of four reasons; a copy of the line and the writer stays with the
--    report for the admin (/admin, «Pubpraten»). Two reports from two accounts hide the line for everyone at once.
--  * how long: the lines go after 30 days, the reports after 180 days, and both at once when the writer deletes the account (the
--    rows hang on players with on delete cascade). docs/systemer/haill-pub-og-bonus.md 5.41 and src/legal/personvern.html say so.
-- Nothing of the tables is open: only the functions below read and write them.

create table if not exists public.chat_lines (
  id bigserial primary key,
  player_id text not null references public.players(id) on delete cascade,
  room text not null check (room ~ '^[a-z0-9-]{1,40}$'),
  body text not null check (char_length(body) between 1 and 140),
  hidden boolean not null default false,
  at timestamptz not null default now()
);
create index if not exists chat_lines_room on public.chat_lines (room, id desc);
create index if not exists chat_lines_player on public.chat_lines (player_id, at desc);
create index if not exists chat_lines_at on public.chat_lines (at);
alter table public.chat_lines enable row level security;
revoke all on public.chat_lines from anon, authenticated;

create table if not exists public.chat_reports (
  id bigserial primary key,
  line_id bigint not null,
  reporter_id text not null references public.players(id) on delete cascade,
  writer_id text not null references public.players(id) on delete cascade,
  room text not null default '',
  body text not null default '',
  why smallint not null check (why between 0 and 3),
  seen_at timestamptz,
  at timestamptz not null default now(),
  unique (line_id, reporter_id)
);
create index if not exists chat_reports_at on public.chat_reports (at desc);
alter table public.chat_reports enable row level security;
revoke all on public.chat_reports from anon, authenticated;

create table if not exists public.chat_blocks (
  player_id text not null references public.players(id) on delete cascade,
  target_id text not null references public.players(id) on delete cascade,
  at timestamptz not null default now(),
  primary key (player_id, target_id)
);
alter table public.chat_blocks enable row level security;
revoke all on public.chat_blocks from anon, authenticated;

create table if not exists public.chat_mutes (
  player_id text primary key references public.players(id) on delete cascade,
  until timestamptz not null,
  reason text not null default '' check (char_length(reason) <= 300),
  at timestamptz not null default now()
);
alter table public.chat_mutes enable row level security;
revoke all on public.chat_mutes from anon, authenticated;

create table if not exists public.chat_words (
  word text primary key check (word ~ '^[a-zæøå]{2,30}$'),
  stem boolean not null default false,          -- true: also the start of a longer word
  at timestamptz not null default now()
);
alter table public.chat_words enable row level security;
revoke all on public.chat_words from anon, authenticated;

-- a text made plain (the kontroll 03.12.2026: the filter was got round with letters from other alphabets, accents, full-width and
-- mathematical letters and invisible characters): NFKC (full-width and mathematical letters become the plain ones), lower case, the
-- accents and the Cyrillic and Greek letters that look like Latin ones as those, and the invisible characters (soft hyphen, joiners,
-- the direction marks, variation selectors, the Hangul and Braille blanks, the tags) out
create or replace function public.chat_norm(t text) returns text language sql immutable set search_path = '' as $$
  select regexp_replace(translate(lower(normalize(coalesce(t, ''), NFKC)), 'áàâäãāăéèêëēėíìîïīóòôõōöúùûüūýÿçñšžаеорсухіјѕкмтвнԁɡαεορτυνικ', 'aaaaaaaeeeeeeiiiiioooooøuuuuuyycnszaeopcyxijskmtbhdgaeoptuvik'),
    '[\u00ad\u034f\u0300-\u036f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e007f]', '', 'g')
$$;
-- a plain text folded for the word list: everything but letters a space, repeated letters once
create or replace function public.chat_fold(t text) returns text language sql immutable set search_path = '' as $$
  select regexp_replace(regexp_replace(coalesce(t, ''), '[^a-zæøå]+', ' ', 'g'), '([a-zæøå])\1+', '\1', 'g')
$$;

-- the words, folded as chat_fold folds the text (so 'fitte' is kept as 'fite'); the admin adds more with admin_chat_word. Slurs, and
-- sexual and degrading words. Not words that are also plain talk (kreft, drep; fag, slutt and nynorsk heil fold to fag, slut, heil),
-- and not talk of suicide: a child asking for help must get through
insert into public.chat_words (word, stem)
select btrim(public.chat_fold(public.chat_norm(w))), s from (values
  ('neger', true), ('nigger', true), ('nigga', true), ('pakkis', true), ('svarting', true), ('homse', true), ('soper', true), ('faggot', true),
  ('retard', true), ('mongo', false), ('spast', true), ('hore', false), ('horer', false), ('horunge', true), ('whore', true),
  ('bitch', true), ('fitte', true), ('kuk', false), ('kuken', false), ('pule', true), ('knulle', true), ('runke', true),
  ('cunt', true), ('dick', false), ('cock', true), ('pussy', true), ('porn', true), ('sex', false), ('sexy', false), ('naken', true),
  ('nudes', true), ('nude', false), ('rape', true), ('voldta', true), ('pedo', true), ('nazi', true)) v(w, s)
on conflict (word) do nothing;

-- the reason a line is refused, or null. The text made plain is read three ways: without its signs, with the leetspeak read as letters
-- (0 o, 1 i, 3 e, 4 a, 5 s, 7 t, 8 b, @ a, $ s, ! i), and both without spaces for the words of five letters or more and the apps
-- (n i g g e r, n.i.g.g.e.r, ni*ger); the signs at the end of a word («hore!») are only signs in the first way. Then a link, an e-mail
-- address, a phone number (eight digits with up to two signs between, after the amounts with kr, kg, tonn and the like are taken out),
-- a handle (@name, name#1234) and an app to talk elsewhere. Short words inside longer ones are not looked for (profitere, skrape)
create or replace function public.chat_bad(body text) returns text language sql stable security definer set search_path = public as $$
  with n as (select chat_norm(body) as n),
       v as (select n, ' ' || chat_fold(n) || ' ' as a, ' ' || chat_fold(translate(n, '0134578@$!', 'oieastbasi')) || ' ' as b from n),
       w as (select n, a, b, regexp_replace(replace(a, ' ', ''), '([a-zæøå])\1+', '\1', 'g') as ca, regexp_replace(replace(b, ' ', ''), '([a-zæøå])\1+', '\1', 'g') as cb,
                    regexp_replace(n, '\d[\d .,]*\s*((kr|kroner|nok|kg|kilo|tonn|meter|m|nm|knop|mil|timer|t|min)\M|,-|%)', ' ', 'g') as m from v)
  select case
    when exists (select 1 from chat_words cw, w where w.a like '% ' || cw.word || ' %' or w.b like '% ' || cw.word || ' %'
                   or (cw.stem and (w.a like '% ' || cw.word || '%' or w.b like '% ' || cw.word || '%'))
                   or (char_length(cw.word) >= 5 and (w.ca like '%' || cw.word || '%' or w.cb like '%' || cw.word || '%'))) then 'word'
    when (select n from w) ~ '(https?|www\.|\m[a-z0-9-]+ ?(\.|\mdot\M|\mpunktum\M|\mprikk\M) ?(com|no|net|org|io|gg|app|me|se|dk|tv|ly|link|co|be|uk|de|xyz|info|ru)\M|\mgg ?/)' then 'link'
    when (select n from w) ~ '[a-z0-9._%+-]+ ?@ ?[a-z0-9.-]+ ?\. ?[a-z]{2,}' or (select a from w) ~ ' (gmail|hotmail|outlook|icloud|yahoo|proton|protonmail) ' then 'link'
    when (select m from w) ~ '(\d[^a-z0-9æøå]{0,2}){7,}\d' then 'contact'
    when (select n from w) ~ '@ ?[a-z0-9_.]{3,}' or (select n from w) ~ '# ?\d{4}\M' then 'contact'
    when (select a from w) ~ ' (snap|insta|kik|skype|viber|wechat) ' or (select b from w) ~ ' (snap|insta|kik|skype|viber) '
      or (select ca || ' ' || cb from w) ~ '(snapchat|instagram|whatsap|watsap|telegram|discord|tiktok|onlyfans|omegle|mesenger|wechat)' then 'contact'
    else null end
$$;

-- write a line in the pub at room: {ok:true, id} or {ok:false, why: 'no' | 'guest' | 'name' | 'banned' | 'muted' (with until) | 'wait' | 'filter' (with what) | 'bad'}
create or replace function public.pub_say(room text, body text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t text; m timestamptz; bad text; nid bigint;
begin
  if p is null then return jsonb_build_object('ok', false, 'why', 'no'); end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if banned(p) then return jsonb_build_object('ok', false, 'why', 'banned'); end if;
  if not exists (select 1 from names where player_id = p and removed_at is null) then return jsonb_build_object('ok', false, 'why', 'name'); end if;
  select until into m from chat_mutes where player_id = p and until > now();
  if m is not null then return jsonb_build_object('ok', false, 'why', 'muted', 'until', m); end if;
  if pub_say.room is null or pub_say.room !~ '^[a-z0-9-]{1,40}$' then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  t := btrim(regexp_replace(regexp_replace(normalize(coalesce(pub_say.body, ''), NFC), '[[:cntrl:]\u00ad\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e007f]', '', 'g'), '\s+', ' ', 'g'));
  -- (a line of nothing but blanks that look like something, or marks with no letter under them, is no line)
  if btrim(chat_norm(t)) = '' or btrim(chat_norm(t)) !~ '[[:alnum:][:punct:]]' then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  -- one call at a time per player, so calls sent together cannot all pass the pace before any is written (the kontroll 03.12.2026)
  perform pg_advisory_xact_lock(hashtextextended('pub_say:' || p, 0));
  if char_length(t) < 1 or char_length(t) > 140 then return jsonb_build_object('ok', false, 'why', 'bad'); end if;
  if exists (select 1 from chat_lines where player_id = p and at > now() - interval '2 seconds')
     or (select count(*) from chat_lines where player_id = p and at > now() - interval '1 minute') >= 12
     or (select count(*) from chat_lines where player_id = p and at > now() - interval '1 hour') >= 120
     or exists (select 1 from chat_lines where player_id = p and at > now() - interval '1 minute' and lower(chat_lines.body) = lower(t)) then
    return jsonb_build_object('ok', false, 'why', 'wait');
  end if;
  bad := chat_bad(t);
  if bad is not null then return jsonb_build_object('ok', false, 'why', 'filter', 'what', bad); end if;
  insert into chat_lines (player_id, room, body) values (p, pub_say.room, t) returning id into nid;
  delete from chat_lines where at < now() - interval '30 days';
  delete from chat_reports where at < now() - interval '180 days';
  return jsonb_build_object('ok', true, 'id', nid);
end $$;

-- the lines in room after id «after» from the last 15 minutes, oldest first, at most 60, and the ids in the window that are gone since
-- (hidden by reports or the admin, from a writer silenced, banned or blocked by me), so a game that has them takes them away:
-- {lines:[{id, from (as pos_world: left(md5('dsb' || player), 10)), user (player name), body, age (s), me}], gone:[id]}
create or replace function public.pub_chat_get(room text, after bigint default 0) returns jsonb
language sql stable security definer set search_path = public as $$
  with win as (select c.id, c.player_id, c.body, c.at, c.hidden, nm.name,
                      c.hidden or exists (select 1 from chat_blocks b where b.player_id = pid() and b.target_id = c.player_id)
                        or exists (select 1 from chat_mutes mu where mu.player_id = c.player_id and mu.until > now()) or banned(c.player_id) or nm.name is null as off
                 from chat_lines c left join names nm on nm.player_id = c.player_id and nm.removed_at is null
                where c.room = pub_chat_get.room and c.at > now() - interval '15 minutes')
  select jsonb_build_object(
    'lines', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'from', left(md5('dsb' || x.player_id), 10), 'user', x.name, 'body', x.body,
               'age', round(extract(epoch from (now() - x.at))::numeric), 'me', x.player_id = pid()) order by x.id)
        from (select * from win where not off and id > coalesce(pub_chat_get.after, 0) order by id desc limit 60) x), '[]'::jsonb),
    'gone', coalesce((select jsonb_agg(id order by id) from win where off and id <= coalesce(pub_chat_get.after, 0)), '[]'::jsonb))
$$;

-- report a line (why: 0 bullying, 1 foul language, 2 sexual, 3 other): 'ok', 'again' (reported it before) or 'no'; two accounts hide it
create or replace function public.pub_chat_report(line bigint, why int) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); c chat_lines%rowtype;
begin
  -- (the kontroll 03.12.2026: one person with two accounts could hide any line; now only an account with a name that is not banned or
  -- silenced reports, only a line it could see, from the last day and not hidden already, and the admin sees who reported)
  if p is null or is_guest() or not exists (select 1 from players where id = p and not guest) then return 'no'; end if;
  if banned(p) or exists (select 1 from chat_mutes where player_id = p and until > now()) or not exists (select 1 from names where player_id = p and removed_at is null) then return 'no'; end if;
  if pub_chat_report.why is null or pub_chat_report.why < 0 or pub_chat_report.why > 3 then return 'no'; end if;
  select * into c from chat_lines where id = pub_chat_report.line and at > now() - interval '1 day' and not hidden;
  if c.id is null or c.player_id = p then return 'no'; end if;
  if exists (select 1 from chat_blocks where player_id = p and target_id = c.player_id) then return 'no'; end if;
  if (select count(*) from chat_reports where reporter_id = p and at > now() - interval '1 hour') >= 30 then return 'no'; end if;
  insert into chat_reports (line_id, reporter_id, writer_id, room, body, why) values (c.id, p, c.player_id, c.room, c.body, pub_chat_report.why)
    on conflict (line_id, reporter_id) do nothing;
  if not found then return 'again'; end if;
  if (select count(distinct reporter_id) from chat_reports where line_id = c.id) >= 2 then update chat_lines set hidden = true where id = c.id; end if;
  return 'ok';
end $$;

-- block a player (who: the id as pos_world gives it) or let her through again (on false): 'ok' or 'no'
create or replace function public.pub_block(who text, on_ boolean default true) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); t text;
begin
  if p is null or is_guest() then return 'no'; end if;
  select id into t from players where left(md5('dsb' || id), 10) = pub_block.who limit 1;
  if t is null or t = p then return 'no'; end if;
  if coalesce(pub_block.on_, true) then insert into chat_blocks (player_id, target_id) values (p, t) on conflict do nothing;
  else delete from chat_blocks where player_id = p and target_id = t; end if;
  return 'ok';
end $$;

-- the players I have blocked: [{who, user}]
create or replace function public.pub_blocks() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('who', left(md5('dsb' || b.target_id), 10), 'user', coalesce(nm.name, '')) order by b.at desc), '[]'::jsonb)
    from chat_blocks b left join names nm on nm.player_id = b.target_id and nm.removed_at is null where b.player_id = pid()
$$;

-- ---------- the admin (/admin, «Pubpraten») ----------
-- the reports, newest first, one row per line: {line, room, body, who (writer), user, n (reports), why (counts per reason), hidden, muted, at, seen, by (the reporters)}
create or replace function public.admin_chat_reports(lim int default 200) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(r order by r->>'at' desc) from (
    select jsonb_build_object('line', cr.line_id, 'room', max(cr.room), 'body', max(cr.body), 'who', left(md5('dsb' || max(cr.writer_id)), 10),
             'user', coalesce(max(nm.name), ''), 'n', count(*), 'why', jsonb_build_array(count(*) filter (where cr.why = 0), count(*) filter (where cr.why = 1),
             count(*) filter (where cr.why = 2), count(*) filter (where cr.why = 3)), 'hidden', coalesce(bool_or(cl.hidden), true),
             'muted', max(mu.until), 'at', max(cr.at), 'seen', bool_and(cr.seen_at is not null), 'by', jsonb_agg(distinct left(md5('dsb' || cr.reporter_id), 10))) as r
      from chat_reports cr left join chat_lines cl on cl.id = cr.line_id left join names nm on nm.player_id = cr.writer_id and nm.removed_at is null
      left join chat_mutes mu on mu.player_id = cr.writer_id and mu.until > now()
     group by cr.line_id order by max(cr.at) desc limit least(greatest(coalesce(lim, 200), 1), 1000)) q), '[]'::jsonb);
end $$;

-- the latest lines in all rooms (to see a report in its context): [{id, room, who, user, body, hidden, at}]
create or replace function public.admin_chat_recent(room text default null, lim int default 200) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'room', c.room, 'who', left(md5('dsb' || c.player_id), 10), 'user', coalesce(nm.name, ''),
           'body', c.body, 'hidden', c.hidden, 'at', c.at) order by c.id desc)
    from (select * from chat_lines where admin_chat_recent.room is null or chat_lines.room = admin_chat_recent.room order by id desc limit least(greatest(coalesce(lim, 200), 1), 1000)) c
    left join names nm on nm.player_id = c.player_id and nm.removed_at is null), '[]'::jsonb);
end $$;

-- hide a line, or show it again; the reports on it are marked seen
create or replace function public.admin_chat_hide(line bigint, hide boolean) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  update chat_lines set hidden = coalesce(admin_chat_hide.hide, true) where id = admin_chat_hide.line;
  if not found then return false; end if;
  update chat_reports set seen_at = now() where line_id = admin_chat_hide.line and seen_at is null;
  return true;
end $$;

-- silence a writer for days (0: lift it), with a reason; the reports on her lines are marked seen
create or replace function public.admin_chat_mute(who text, days int, reason text) returns boolean
language plpgsql security definer set search_path = public as $$
declare t text;
begin
  if not is_admin() then raise exception 'not admin'; end if;
  select id into t from players where left(md5('dsb' || id), 10) = admin_chat_mute.who limit 1;
  if t is null then return false; end if;
  if coalesce(admin_chat_mute.days, 0) <= 0 then delete from chat_mutes where player_id = t;
  else insert into chat_mutes (player_id, until, reason) values (t, now() + make_interval(days => least(admin_chat_mute.days, 3650)), left(coalesce(admin_chat_mute.reason, ''), 300))
         on conflict (player_id) do update set until = excluded.until, reason = excluded.reason, at = now(); end if;
  update chat_reports set seen_at = now() where writer_id = t and seen_at is null;
  return true;
end $$;

-- the word list: [{word, stem}], or add (on true) or take out (on false) a word (folded as chat_fold folds it)
create or replace function public.admin_chat_word(word text default null, stem boolean default false, on_ boolean default true) returns jsonb
language plpgsql security definer set search_path = public as $$
#variable_conflict use_column
declare w text := btrim(chat_fold(chat_norm(admin_chat_word.word)));
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if w <> '' and w ~ '^[a-zæøå]{2,30}$' then
    if coalesce(admin_chat_word.on_, true) then insert into chat_words (word, stem) values (w, coalesce(admin_chat_word.stem, false)) on conflict (word) do update set stem = excluded.stem;
    else delete from chat_words where chat_words.word = w; end if;
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object('word', cw.word, 'stem', cw.stem) order by cw.word) from chat_words cw), '[]'::jsonb);
end $$;

-- (the helpers for no player, not even signed in: chat_bad would let anyone try lines against the list without the pace; the kontroll 03.12.2026)
revoke all on function public.chat_norm(text), public.chat_fold(text), public.chat_bad(text) from public, anon, authenticated;
revoke all on function public.pub_say(text, text), public.pub_chat_get(text, bigint), public.pub_chat_report(bigint, int),
  public.pub_block(text, boolean), public.pub_blocks(), public.admin_chat_reports(int), public.admin_chat_recent(text, int), public.admin_chat_hide(bigint, boolean),
  public.admin_chat_mute(text, int, text), public.admin_chat_word(text, boolean, boolean) from public, anon;
grant execute on function public.pub_say(text, text), public.pub_chat_get(text, bigint), public.pub_chat_report(bigint, int), public.pub_block(text, boolean),
  public.pub_blocks(), public.admin_chat_reports(int), public.admin_chat_recent(text, int), public.admin_chat_hide(bigint, boolean), public.admin_chat_mute(text, int, text),
  public.admin_chat_word(text, boolean, boolean) to authenticated;

-- ---------- kept for 30 days, the reports for 180, a silencing till it is over (personvern.html), also when nobody writes ----------
do $$ begin
  create extension if not exists pg_cron;
  perform cron.unschedule('dsb-chat') where exists (select 1 from cron.job where jobname = 'dsb-chat');
  perform cron.schedule('dsb-chat', '41 3 * * *', $c$ delete from public.chat_lines where at < now() - interval '30 days'; delete from public.chat_reports where at < now() - interval '180 days'; delete from public.chat_mutes where until < now() - interval '1 day'; $c$);
exception when others then raise notice 'pg_cron is not enabled: turn it on under Database → Extensions and run this block again';
end $$;
