-- CB4 (steg 236, docs/planer/the-cold-blue.md): one world for players in two languages. Jonas 11.12.2026: «Jeg tenker at utenlandske og
-- norske spillere skal dele samme verden.» Four things, all additions or a body with the same arguments:
--
-- 1. The word filter (chat_words, 20261203100000_pub_chat.sql; chat_bad is what the pub, the lag's channel and the lag's names ask) gets
--    the common English slurs and sexual words beside the Norwegian ones, and the Norwegian forms it missed (hora, fitta, pikk,
--    voldtekt). The same rule as the list it joins: slurs, sexual and degrading words; not plain swearing in either language (faen and
--    shit both pass), not talk of suicide. A word of five letters or more is also looked for across spaces (n i g g e r), so words that
--    hide inside plain phrases in either language are left out: tranny («ekstra nytt»), chink («which ink»), sluts («slutt sted»),
--    beaner («be an error»), hentai («when tailwind»), raped («trapped», «skrape det»), horen («ashore now»), ludder («include rules»),
--    wetback («wet back»); and so are words that fold onto a plain one or are plain themselves (the list keeps repeated letters once:
--    coon would be con, boobs bobs; tits are birds). Two words already there were stems that caught plain words and are whole words
--    now: cock (cockpit, cocktail) and rape (rapeseed); their longer forms are words of their own (not rapes: it hides in «rapeseed»).
--    Run again, this sets the two back to whole words, whatever the admin chose for them since.
--    pakkis (folded pakis) and nigger (folded niger) are five letters and so are looked for inside the whole text, and stopped
--    «Pakistan» and «Nigeria»: chat_bad now takes those two names and their forms (pakistansk, nigerian, ...) out as whole words
--    before it reads the list. Only the forms listed: a word glued to the name («nigeriaf...») is still read. «Niger» alone is still
--    stopped (the slur with one g is the same word). The admin adds and takes out words in /admin («Pubpraten», admin_chat_word).
-- 2. A player name chat_bad refuses is refused: name_claim says 'bad' (the game asks for another name, ui/10f-cloud.js nameAsk) and
--    name_free false. That is the words, and as in the pub also a link, an e-mail address, a phone number or the name of an app for
--    talking elsewhere (Fisk.no, Snap_123): a name every player sees is not a way to be found elsewhere either. Names taken before
--    stand; the admin takes an offensive one away as before.
-- 3. The flag on the leaderboard (Jonas 14.12.2026, A: «Spilleren velger»): profiles.flag, two capital letters (ISO 3166-1) or null.
--    Null for everyone until the player chooses a country in Innstillinger (flag_set); never from the IP address or the browser. The
--    rows of top_list carry cc only for a player who has one; a guest cannot set one (a guest is on no one else's list).
-- 4. The funnel split by the address and the language (admin_funnel_split): the address from the game's start event ({site:'no'|'com',
--    lang}, ui/10f-cloud.js cloudBegin from steg 236; before that 'ukjent'), the language from the same or else players.lang. The
--    numbers are admin_funnel's for the rows of one address and/or language, and 'groups' has the main numbers per address and language.
--    admin_funnel stands as it was.
--
-- A column that may be null, three new functions (flag_set, top_flag, admin_funnel_split), the word rows and the stem of two of them,
-- and the bodies of chat_bad, top_list, name_claim and name_free with the arguments they had. Safe to run again.

insert into public.chat_words (word, stem)
select btrim(public.chat_fold(public.chat_norm(w))), s from (values
  ('fuck', true), ('fucking', false), ('motherfuck', true), ('cocks', false), ('cocksucker', true), ('twat', true), ('wank', true), ('blowjob', true),
  ('handjob', true), ('dildo', true), ('jizz', true), ('cum', false), ('orgasm', true), ('masturbat', true), ('sexting', false),
  ('molest', true), ('paedo', true), ('spic', false), ('paki', false), ('gook', false),
  ('towelhead', true), ('raghead', true),
  ('hora', false), ('fitta', false), ('pikk', false), ('voldtekt', true)) v(w, s)
on conflict (word) do nothing;
-- (the stems that caught plain words: whole words from now)
insert into public.chat_words (word, stem)
select btrim(public.chat_fold(public.chat_norm(w))), false from (values ('cock'), ('rape')) v(w)
on conflict (word) do update set stem = false;

-- chat_bad as in 20261203100000_pub_chat.sql, with the two countries' names taken out first
create or replace function public.chat_bad(body text) returns text language sql stable security definer set search_path = public as $$
  with n as (select chat_norm(body) as n),
       -- (the names of two countries are taken out before the list is read: pakkis and nigger fold to pakis and niger, which are looked
       -- for inside the whole text too, and stopped «Pakistan» and «Nigeria»; CB4, steg 236)
       v as (select n, regexp_replace(' ' || chat_fold(n) || ' ', '\m(pakistan|pakistani|pakistanis|pakistaner|pakistanere|pakistansk|pakistanske|nigeria|nigerian|nigerians|nigerianer|nigerianere|nigeriansk|nigerianske)\M', ' ', 'g') as a,
                       regexp_replace(' ' || chat_fold(translate(n, '0134578@$!', 'oieastbasi')) || ' ', '\m(pakistan|pakistani|pakistanis|pakistaner|pakistanere|pakistansk|pakistanske|nigeria|nigerian|nigerians|nigerianer|nigerianere|nigeriansk|nigerianske)\M', ' ', 'g') as b from n),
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

-- 2. the player's name
create or replace function public.name_free(name text) returns boolean
language sql stable security definer set search_path = public as $$
  select name_free.name ~ '^[A-Za-zÆØÅæøå0-9_.-]{3,20}$'
    and not exists (select 1 from names n where lower(n.name) = lower(name_free.name) and n.player_id is distinct from pid())
    and not exists (select 1 from names_banned b where b.name = lower(name_free.name))
    and chat_bad(name_free.name) is null
$$;

create or replace function public.name_claim(name text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null or is_guest() then raise exception 'not signed in'; end if;
  if name_claim.name !~ '^[A-Za-zÆØÅæøå0-9_.-]{3,20}$' or chat_bad(name_claim.name) is not null then return 'bad'; end if;
  if exists (select 1 from names_banned b where b.name = lower(name_claim.name)) then return 'taken'; end if;
  if exists (select 1 from names n where lower(n.name) = lower(name_claim.name) and n.player_id <> p) then return 'taken'; end if;
  insert into names (player_id, name) values (p, name_claim.name)
    on conflict (player_id) do update set name = excluded.name, at = now(), removed_at = null, reason = null;
  return 'ok';
exception when unique_violation then return 'taken';
end $$;

-- 3. the flag
alter table public.profiles add column if not exists flag text check (flag ~ '^[A-Z]{2}$');

-- set the player's own flag ('' or null takes it off): 'ok', 'guest' or 'bad'
create or replace function public.flag_set(cc text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); c text := upper(btrim(coalesce(flag_set.cc, '')));
begin
  if p is null then raise exception 'not signed in'; end if;
  if is_guest() then return 'guest'; end if;
  if c <> '' and c !~ '^[A-Z]{2}$' then return 'bad'; end if;
  insert into profiles (player_id, flag) values (p, nullif(c, '')) on conflict (player_id) do update set flag = excluded.flag;
  return 'ok';
end $$;
revoke all on function public.flag_set(text) from public, anon;
grant execute on function public.flag_set(text) to authenticated;

-- {cc} for a row of the leaderboard when the player has chosen a flag, else nothing
create or replace function public.top_flag(who text) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce((select jsonb_build_object('cc', pf.flag) from profiles pf where pf.player_id = top_flag.who and pf.flag is not null), '{}'::jsonb)
$$;
revoke all on function public.top_flag(text) from public, anon, authenticated;

-- top_list as in 20261206150000_top_cache.sql, with the flag on the rows
create or replace function public.top_list(kind text, w int default 0, grp text default 'all', off int default 0, n int default 20,
  h0 double precision default null, h1 double precision default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare p text := pid(); k text := case when top_list.kind in ('kr', 'tot', 'tkg', 'fs') then top_list.kind else 'kg' end;
  mo boolean := top_list.h0 is not null and top_list.h1 is not null;
  g text := case when top_list.grp in ('open', 'lukket') then top_list.grp else 'all' end;
  bk text; ck text; ts timestamptz; ttl int; got boolean;
begin
  if p is null then raise exception 'not signed in'; end if;
  off := least(greatest(coalesce(top_list.off, 0), 0), 100000); n := least(greatest(coalesce(top_list.n, 20), 1), 100);
  if mo and k in ('kg', 'kr') and (h0 <> h0 or h1 <> h1 or abs(h0) > 1e7 or h1 <= h0 or h1 - h0 > 32 * 24) then raise exception 'bad month'; end if;
  if k in ('kg', 'kr') and not mo and (w is null or w < 0 or w > 100000) then raise exception 'bad week'; end if;
  -- the list the rows are kept under: kg and kr of a week or a month in a group are one list ranked two ways, as tot and tkg are
  bk := case when k in ('tot', 'tkg') then 'tot' when k = 'fs' then 'fs' else 'kg' end;
  ck := case when bk <> 'kg' then bk else 'kg|' || g || '|' || case when mo then 'm' || h0::text || '|' || h1::text else 'w' || w::text end end;
  ttl := coalesce((select c.ttl_s from top_cfg c), 60);
  select tk.at into ts from top_keys tk where tk.key = ck;
  if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
    -- (a list never counted waits for the one counting it; one that is only old is read as it stands while another call counts it)
    if ts is null then perform pg_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); got := true;
    else got := pg_try_advisory_xact_lock(hashtextextended('top_list|' || ck, 0)); end if;
    if got then
      select tk.at into ts from top_keys tk where tk.key = ck;
      if ts is null or ts <= clock_timestamp() - make_interval(secs => ttl) then
        delete from top_cache tc where tc.key = ck;
        insert into top_cache (key, player_id, kg, kr, fs, boat, company, port)
          select ck, b.player_id, b.kg, b.kr, b.fs, b.boat, b.company, b.port from top_base(bk, g, w, h0, h1) b;
        insert into top_keys (key, at) values (ck, clock_timestamp()) on conflict (key) do update set at = excluded.at;
        -- (the lists nobody has asked for in a day are taken away, by one call at a time)
        if pg_try_advisory_xact_lock(hashtextextended('top_list|sweep', 0)) then
          delete from top_cache tc using top_keys tk where tk.key = tc.key and tk.at < now() - interval '1 day';
          delete from top_keys tk where tk.at < now() - interval '1 day';
        end if;
      end if;
    end if;
  end if;
  -- 'fs': the registered players by the server's sea time (players.fs, capped in pos_put), the level in years as fsOf counts it. Only the
  -- level: the skills are the player's own, and haill is never in it. A guest sees only themselves (rank among the registered), as above.
  if k = 'fs' then
    return (
      with c as (select tc.player_id, tc.fs from top_cache tc where tc.key = ck and tc.player_id <> p
                 union all select b.player_id, b.fs from top_base(bk, g, w, h0, h1, p) b),
      r as (select c.player_id, c.fs, rank() over (order by c.fs desc) rk from c)
      select jsonb_build_object(
        'kind', k, 'grp', 'all',
        'rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'y', fs_years(a.fs), 'me', player_id = p,
                            'boat', coalesce((select x.boat from landings x where x.player_id = a.player_id order by x.id desc limit 1), ''),
                            'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                            'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), '')) || top_flag(a.player_id) order by rk, a.player_id)
                          from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
        'off', off,
        'mine', (select jsonb_build_object('rank', rk, 'y', fs_years(fs)) from r where player_id = p),
        'n', (select count(*) from r)));
  end if;
  return (
    with c as (select tc.player_id, tc.kg, tc.kr, tc.boat, tc.company, tc.port from top_cache tc where tc.key = ck and tc.player_id <> p
               union all select b.player_id, b.kg, b.kr, b.boat, b.company, b.port from top_base(bk, g, w, h0, h1, p) b),
    r as (select c.*, rank() over (order by case when k in ('kg', 'tkg') then c.kg else c.kr end desc) rk from c)
    select jsonb_build_object(
      'kind', k, 'grp', g,
      'rows', coalesce((select jsonb_agg((jsonb_build_object('rank', rk, 'hid', left(md5('dsb' || a.player_id), 10), 'boat', coalesce(boat, ''),
                          'company', coalesce(company, ''), 'port', port,
                          'kg', round(kg::numeric), 'kr', round(kr::numeric), 'me', player_id = p,
                          'f', (select fo.no from founders fo where fo.player_id = a.player_id),
                          'user', coalesce((select nm.name from names nm where nm.player_id = a.player_id and nm.removed_at is null), ''))
                          || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = a.player_id)) else '{}'::jsonb end
                          || top_flag(a.player_id)) order by rk, a.player_id)
                        from (select * from r order by rk, player_id offset off limit n) a), '[]'::jsonb),
      'off', off,
      'mine', (select jsonb_build_object('rank', rk, 'kg', round(kg::numeric), 'kr', round(kr::numeric))
                     || case when k in ('tot', 'tkg') then jsonb_build_object('worth', (select least(pf.worth, cheat_worth_cap(pf.player_id)) from profiles pf where pf.player_id = p)) else '{}'::jsonb end from r where player_id = p),
      'n', (select count(*) from c)));
end $$;
revoke all on function public.top_list(text, int, text, int, int, double precision, double precision) from public, anon, authenticated;
grant execute on function public.top_list(text, int, text, int, int, double precision, double precision) to authenticated;

-- 4. the funnel by address and language
create or replace function public.admin_funnel_split(weeks int default 8, site_ text default null, lang_ text default null) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return (
    with f as (select player_id, min(started_at) t0 from sessions group by player_id),
    e as (select player_id, count(*) filter (where kind = 'sale') sales, bool_or(kind = 'ach' and data ->> 'id' = 'fish') fish
          from events where kind in ('sale', 'ach') group by player_id),
    s as (select f.player_id, (select x.data from events x where x.player_id = f.player_id and x.kind = 'start' order by x.ts limit 1) d from f),
    r0 as (select f.player_id, f.t0, date_trunc('week', f.t0 at time zone 'Europe/Oslo')::date wk,
            case when s.d ->> 'site' in ('no', 'com') then s.d ->> 'site' else 'ukjent' end site,
            case when coalesce(s.d ->> 'lang', pl.lang) ~* '^en' then 'en' when coalesce(s.d ->> 'lang', pl.lang) ~* '^(no|nb|nn)' then 'no' else 'ukjent' end lang,
            coalesce(e.fish, false) or coalesce(e.sales, 0) > 0 caught, coalesce(e.sales, 0) sales,
            pl.id like 'user\_%' and not pl.guest reg,
            exists (select 1 from sessions x where x.player_id = f.player_id and x.started_at >= f.t0 + interval '1 day') d1,
            exists (select 1 from sessions x where x.player_id = f.player_id and x.started_at >= f.t0 + interval '7 days') d7,
            exists (select 1 from sessions x where x.player_id = f.player_id and x.started_at >= f.t0 + interval '30 days') d30,
            exists (select 1 from events x where x.player_id = f.player_id and x.kind in ('shop_buy', 'upg') and x.ts < f.t0 + interval '7 days'
              and x.data ? 'lv' and (x.data ->> 'w' = 'equip' or (x.kind = 'upg' and x.data ->> 'k' = 'prop'))) tier
          from f join players pl on pl.id = f.player_id left join e on e.player_id = f.player_id left join s on s.player_id = f.player_id),
    r as (select * from r0 where (admin_funnel_split.site_ is null or r0.site = admin_funnel_split.site_) and (admin_funnel_split.lang_ is null or r0.lang = admin_funnel_split.lang_)),
    w as (select wk, count(*) start, count(*) filter (where caught) catch, count(*) filter (where sales >= 1) land1, count(*) filter (where sales >= 3) land3,
            count(*) filter (where reg) reg, count(*) filter (where d1) d1, count(*) filter (where t0 <= now() - interval '1 day') d1n,
            count(*) filter (where d7) d7, count(*) filter (where t0 <= now() - interval '7 days') d7n,
            count(*) filter (where d30) d30, count(*) filter (where t0 <= now() - interval '30 days') d30n,
            count(*) filter (where tier) tier, count(*) filter (where tier and t0 <= now() - interval '7 days') tier7
          from r group by wk)
    select jsonb_build_object(
      'all', (select jsonb_build_object('start', coalesce(sum(start), 0), 'catch', coalesce(sum(catch), 0), 'land1', coalesce(sum(land1), 0), 'land3', coalesce(sum(land3), 0),
                'reg', coalesce(sum(reg), 0), 'd1', coalesce(sum(d1), 0), 'd1n', coalesce(sum(d1n), 0), 'd7', coalesce(sum(d7), 0), 'd7n', coalesce(sum(d7n), 0),
                'd30', coalesce(sum(d30), 0), 'd30n', coalesce(sum(d30n), 0), 'tier', coalesce(sum(tier), 0), 'tier7', coalesce(sum(tier7), 0)) from w),
      'weeks', coalesce((select jsonb_agg(to_jsonb(x) order by x.wk desc) from (select * from w order by wk desc limit greatest(1, least(coalesce(admin_funnel_split.weeks, 8), 52))) x), '[]'::jsonb),
      'site', admin_funnel_split.site_, 'lang', admin_funnel_split.lang_,
      'groups', coalesce((select jsonb_agg(to_jsonb(g) order by g.start desc, g.site, g.lang) from (
          select site, lang, count(*) start, count(*) filter (where caught) catch, count(*) filter (where sales >= 1) land1, count(*) filter (where sales >= 3) land3,
            count(*) filter (where reg) reg, count(*) filter (where d1) d1, count(*) filter (where t0 <= now() - interval '1 day') d1n,
            count(*) filter (where d7) d7, count(*) filter (where t0 <= now() - interval '7 days') d7n
          from r0 group by site, lang) g), '[]'::jsonb)));
end $$;
revoke all on function public.admin_funnel_split(int, text, text) from public, anon;
grant execute on function public.admin_funnel_split(int, text, text) to authenticated;
