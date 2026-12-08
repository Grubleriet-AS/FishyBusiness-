-- Fiskarlag 2, FL1 (steg 198; docs/planer/fiskarlag-2.md; Jonas 07.12.2026: «Kjør på»; ui/10x-lag.js, the Fiskarlag app on the phone).
-- The players found the fiskarlag themselves: a name and a colour, a formann, a board (styre, up to three) and members, for the whole
-- coast and not for one harbour. The old harbour club (lag_members, lag_join, lag_get, lag_post, lag_board) is not touched: a released
-- game still calls it, so everything here is new and has its own names (lag2_*). Only additions, safe to run twice.
--  * who: a signed-in account, not a guest and not banned. A player is in one lag at a time.
--  * the name: 3-24 letters, digits, spaces and hyphens, unique without regard to case. Refused when it carries the name of a real
--    organisation (the game shows it as «Fiskarlaget <name>», so «fiskarlag» itself is not part of the name, and Norges Fiskarlag's
--    regional names are out), a place on the coast (a lag named after a place would read as a real local fiskarlag, «Vardø
--    Fiskarlag»: the municipalities, the counties, the regions and the places of the game's harbours, lag2_place, written by
--    tools/lag/steder.py), a name the admin has barred, or a word the pub's chat refuses (chat_bad, when the database has it). The
--    admin can give a lag a new name.
--  * the size: 30 members who have been in the game the last 30 days. One who has been away longer is «på land»: she keeps her place
--    and does not count against the 30. Nobody is ever put out by the clock. 100 rows at the most. «In the game» is the later of
--    players.last_seen and the boat's last report (presence.at), so a game left open for weeks counts.
--  * the formann: one. When he has been away 14 days and someone else has not, the one of the board who has been in the lag longest
--    takes over (a member if the board is away too), and he joins the board. The same when he leaves. The last one out ends the lag.
--  * joining: 'open' (one tap), 'ask' (the formann or the board says yes) or 'closed' (by invitation only). An invitation from the
--    formann or the board lets the player in whatever the mode is.
--  * how often: three lags founded a day, ten requests and twenty invitations an hour, counted in lag2_log so that founding and
--    leaving, or inviting and taking it back, does not start the count again.
--  * two at once: what changes who is in a lag or its ranks takes the lag's lock first (lag2_lock), and a lag can have one formann
--    only (the index lag2_formann), so two calls at the same moment cannot make 31 members, four on the board or two formenn.
--  * what the members see of each other: the name, the boat, the rank, whether she is in the game now, and else the whole days since
--    she was (not the hour). When an account is deleted its membership, requests and count go with it, and the lag forgets who
--    founded it and who invited (set null).
-- Nothing of the tables is open: only the functions read and write them. The players are known to the game by the same hashed id as
-- pos_world (left(md5('dsb' || id), 10)) and their player name.

create table if not exists public.lag2 (
  id bigserial primary key,
  name text not null check (name ~ '^[A-Za-zÆØÅæøå0-9][A-Za-zÆØÅæøå0-9 -]{1,22}[A-Za-zÆØÅæøå0-9]$'),
  col smallint not null default 0 check (col between 0 and 11),
  mode text not null default 'open' check (mode in ('open', 'ask', 'closed')),
  lang text not null default 'no' check (lang in ('no', 'en')),
  made_by text references public.players(id) on delete set null,
  reg text,                     -- the part of the coast (landings.reg) where the members landed most the last 14 days, kept by lag2_get
  reg_at timestamptz,
  at timestamptz not null default now()
);
create unique index if not exists lag2_name on public.lag2 (lower(name));
alter table public.lag2 enable row level security;
revoke all on public.lag2 from anon, authenticated;

-- rank: 2 the formann, 1 the board, 0 a member
create table if not exists public.lag2_members (
  player_id text primary key references public.players(id) on delete cascade,
  lag bigint not null references public.lag2(id) on delete cascade,
  rank smallint not null default 0 check (rank between 0 and 2),
  at timestamptz not null default now()
);
create index if not exists lag2_members_lag on public.lag2_members (lag);
create unique index if not exists lag2_formann on public.lag2_members (lag) where rank = 2;
alter table public.lag2_members enable row level security;
revoke all on public.lag2_members from anon, authenticated;

-- 'ask': the player asks for a place. 'inv': the lag has invited her (by: who)
create table if not exists public.lag2_req (
  lag bigint not null references public.lag2(id) on delete cascade,
  player_id text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('ask', 'inv')),
  by text references public.players(id) on delete set null,
  at timestamptz not null default now(),
  primary key (lag, player_id)
);
create index if not exists lag2_req_player on public.lag2_req (player_id);
alter table public.lag2_req enable row level security;
revoke all on public.lag2_req from anon, authenticated;

-- what a player has done that is counted per hour or day: 'make' (a lag founded), 'ask' (a request), 'inv' (an invitation). The rows
-- stay when the lag or the request is gone, and go after two days
create table if not exists public.lag2_log (
  id bigserial primary key,
  player_id text not null references public.players(id) on delete cascade,
  kind text not null check (kind in ('make', 'ask', 'inv')),
  at timestamptz not null default now()
);
create index if not exists lag2_log_player on public.lag2_log (player_id, kind, at);
alter table public.lag2_log enable row level security;
revoke all on public.lag2_log from anon, authenticated;

-- how many of a kind the player has done since then, and one more written down
create or replace function public.lag2_done(p text, k text, since interval) returns int language sql stable security definer set search_path = public as $$
  select count(*)::int from lag2_log where player_id = p and kind = k and at > now() - since
$$;
create or replace function public.lag2_note(p text, k text) returns void language plpgsql security definer set search_path = public as $$
begin
  delete from lag2_log where player_id = p and at < now() - interval '2 days';
  insert into lag2_log (player_id, kind) values (p, k);
end $$;

-- the lag's lock, held to the end of the call: everything that changes who is in a lag or its ranks takes it first
create or replace function public.lag2_lock(l bigint) returns void language sql security definer set search_path = public as $$
  select pg_advisory_xact_lock(7197, (coalesce(l, 0) % 2000000000)::int)
$$;

-- when the player was last in the game: the later of the last start (players.last_seen) and the boat's last report (presence.at)
create or replace function public.lag2_seen(p text) returns timestamptz language sql stable security definer set search_path = public as $$
  select greatest(pl.last_seen, coalesce((select pr.at from presence pr where pr.player_id = pl.id), pl.last_seen)) from players pl where pl.id = p
$$;

-- is the name a place on the coast (lower case, hyphens as spaces, without «kommune», «fylke», «og omegn» and the like at the end)?
-- The list is written by tools/lag/steder.py: the municipalities and counties of the game's harbours, the places of the plants, the
-- yards and the shops, and the regions
create or replace function public.lag2_place(nm text) returns boolean language sql immutable set search_path = '' as $$
  select regexp_replace(btrim(regexp_replace(translate(lower(coalesce(nm, '')), 'ÆØÅ-', 'æøå '), '\s+', ' ', 'g')), ' (kommune|fylke|fylkeslag|krets|lokallag|region|distrikt|og omegn|omegn)$', '')
    = any(array['agdenes','agder','akershus','akkarfjord','aldersundet','alstahaug','alta','alver','andenes','andøy','ansnes','arendal','arnøyhamn','asker','askvoll','askøy','aure','aust agder','austafjord','avaldsnes','averøy','ballstad','bamble','barentshavet','barkestad','bergen','bergsfjord','berlevåg','bindal','bindalseidet','bjørnafjorden','bjørnøya','bleik','blomsterdalen','bodø','bogøy','bokn','bolga','bosberg','botnhamn','brandasund','brandsfjord','breivikbotn','bremanger','bremnes','brensholmen','brettesnes','bru','brønnøy','brønnøysund','bud','bugøynes','bulandet','burfjord','buskerud','båtsfjord','bærum','bø','bølandet','bømlo','børselv','bøstad','bøvågen','dalane','deatnu','deatnu tana','drøbak','dyfjord','dyrvik','dønna','egersund','eigersund','ellingsøy','engan','engavågen','engelsviken','engeløya','engenes','etne','farsund','fevik','finnmark','finnsnes','finnøy','fiskarstrand','fitjar','fjell','fjordane','fjordgard','fjordgård','flakstad','flatanger','fleinvær','flekkefjord','flekkerøy','florvåg','florø','forsøl','fosen','fosnavåg','fredrikstad','fredvang','frogn','frovåg','frøya','færder','gamvik','gildeskål','gimsøysand','giske','givær','gjesvær','godøya','gressvik','grimstad','gryllefjord','gutvik','hadsel','hagavik','halden','hamarøy','hammerfest','hamn','hamnvik','haram','hareid','harstad','hasvik','havnnes','havøysund','heim','helgeland','helligvær','hellvik','henningsvær','hernar','herre','herøy','herøy møre og romsdal','herøy nordland','hidrasund','hitra','hjelmeland','hjørungavåg','holmestrand','hommersåk','honningsvåg','hordaland','horten','hundvåg','hustadvika','husøy','husøy i senja','hvaler','hvasser','hå','hålogaland','høvik','høylandsbygd','ibestad','ikke angitt','indre billefjord','indre kvarøy','ingøy','inndyr','jan mayen','jæren','jørpeland','kabelvåg','kaldfarnes','kalvåg','kamøyvær','karlsøy','karmøy','kiberg','kinn','kirkenes','kjerringøy','kjerstad','kjøllefjord','klokkarstua','knarrlagsund','kokelv','kongsfjord','konsvikosen','kopervik','kragerø','kragerø skjærgård','kristiansand','kristiansand s','kristiansund','kristiansund n','krokelvdalen','kvalfjord','kvaløya','kvam','kvinnherad','kvitsøy','kvænangen','kysten','langesund','larvik','lauksletta','laukvik','lebesby','leines','leka','leknes','lesund','lier','lierstranda','lindesnes','linesøya','lista','lofoten','longva','longyearbyen','loppa','lovund','lurøy','luster','lyngdal','lyngen','lyngseidet','lysaker','lysekloster','lødingen','mandal','manger','mathopen','mausund','mefjordvær','mehamn','melandsjø','melbu','meløy','midsund','midt norge','midt troms','molde','moskenes','moss','myre','måløy','måsøy','møre','møre og romsdal','namdal','namsos','napp','narvik','nesbru','nevlunghavn','nord norge','nord statland','nord troms','nord trøndelag','norddyrøy','nordfjord','nordfjordeid','nordfold','nordhordland','nordkalotten','nordkapp','nordland','nordmela','nordmøre','nordnesøya','nordreisa','nordsjøen','noreg','norge','norheimsund','norskehavet','norway','nuvsvåg','nærsnes','nærøysund','nøtterøy','ofoten','oksvoll','olderdalen','oldervik','ombo','orkland','osen','oslo','oslofjorden','ottersøy','porsanger','porsgrunn','ramberg','ramfjordbotn','rana','randaberg','raudeberg','reine','reipå','rennesøy','repvåg','revsnes','risør','risøyhamn','roan','rogaland','romsdal','rotsund','russenes','ryfylke','rypefjord','rødøy','rørvik','røst','røsvik','salten','samuelsberg','sande','sande i vestfold','sandefjord','sandnes','sandnessjøen','sandshamn','sarpsborg','selje','selvær','seløy','senja','senjahopen','silda','sirevåg','sistranda','skagerrak','skaland','skarsvåg','skiftun','skjeberg','skjervøy','skjoldastraumen','skjånes','skjærhalden','skrova','skudeneshavn','skutvik','skånevik','sleneset','smøla','sogn','sogn og fjordane','sogndal','sola','sommarøy','sommarøya','son','sor norge','sortland','sponvika','stad','stadlandet','stakkvik','stamsund','stathelle','stavanger','stavern','steigen','steinsdalen','stokkøy','stonglandseidet','storvik','strand','straumsjøen','strønstad','stuvland','stø','sula','sund i lofoten','sunnfjord','sunnhordland','sunnmøre','svalbard','svensby','svolvær','sykkylven','sævelandsvik','søgne','søndeled','sør norge','sør troms','sør trøndelag','sør tverrfjord','sør varanger','sørarnøy','sørburøy','sørfold','sørkjosen','sørlandet','sørreisa','sørvågen','sørvær','tana','tananger','tau','telemark','titran','tjøme','tjørvåg','torsken','torvastad','torød','troms','tromsdalen','tromsø','trondheim','træna','trøndelag','tufjord','tunstad','tussøy','tustna','tvedestrand','tysvær','tønsberg','uløybukt','unjargga nesseby','urangsvåg','utenlandsk','uthaug','vadsø','valderøya','vallersund','valsøyfjord','vangshamn','vannareid','vannvåg','vanse','varanger','varangerbotn','vardø','vear','veavågen','vega','veidnes','veierland','vengsøy','vest agder','vest finnmark','vest norge','vestby','vesterålen','vesterøy','vestfold','vestland','vestlandet','vestre åmøy','vestvågøy','vevang','vindafjord','vågan','værøy','åfjord','ålesund','ånstad','årviksand','øksfjord','øksnes','ølen','ørland','øst finnmark','øst norge','østfold','østlandet','øygarden'])
$$;

-- banned (the utestenging) and the pub's word filter, where the database has them: this file must run on a database from before them too
create or replace function public.lag2_banned(p text) returns boolean language plpgsql stable security definer set search_path = public as $$
declare r boolean := false;
begin
  if to_regprocedure('public.banned(text)') is not null then execute 'select public.banned($1)' into r using p; end if;
  return coalesce(r, false);
end $$;

-- why a name is refused, or null: 'bad' (the form), 'org' (a real organisation's name in it), 'place' (a place on the coast), 'word'
-- (barred or a word the chat refuses)
create or replace function public.lag2_name_bad(nm text) returns text language plpgsql stable security definer set search_path = public as $$
declare bad text;
begin
  if nm is null or nm !~ '^[A-Za-zÆØÅæøå0-9][A-Za-zÆØÅæøå0-9 -]{1,22}[A-Za-zÆØÅæøå0-9]$' or nm ~ '  ' or nm ~ '--' then return 'bad'; end if;
  if nm ~* '(fiskarlag|fiskerlag|fiskarsamlag|fiskarfylking|fiskeb[åÅa]t|fisklag|sildelag|sal[g]?slag|forbund|forening|kystvakt|direktorat|havforskning|redningsselskap|sj[øØo]mat|\mnorges\M|\mnoregs\M|\mnorsk\M|\mnorske\M|\mnorwegian\M)'
     or nm ~* '^(nord|s[øØo]r|vest|[øØo]st|midt)$' then return 'org'; end if;
  if lag2_place(nm) then return 'place'; end if;
  if exists (select 1 from names_banned b where b.name = lower(nm)) then return 'word'; end if;
  if to_regprocedure('public.chat_bad(text)') is not null then
    execute 'select public.chat_bad($1)' into bad using nm;
    if bad is not null then return 'word'; end if;
  end if;
  return null;
end $$;

-- the members who count against the 30: in the game the last 30 days
create or replace function public.lag2_n(l bigint) returns int language sql stable security definer set search_path = public as $$
  select count(*)::int from lag2_members m where m.lag = l and lag2_seen(m.player_id) > now() - interval '30 days'
$$;

-- a lag without a formann gets one: someone who has been in the game the last 14 days first, then the board before the members, then
-- the one who has been in the lag longest
create or replace function public.lag2_heir(l bigint) returns void language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from lag2_members where lag = l and rank = 2) then return; end if;
  update lag2_members set rank = 2 where player_id = (
    select m.player_id from lag2_members m where m.lag = l
     order by (lag2_seen(m.player_id) > now() - interval '14 days') desc, m.rank desc, m.at asc, m.player_id limit 1);
end $$;

-- the formann who has been away 14 days hands over to one who has not: the board first, the longest in the lag first. He joins the
-- board (a member when the board is full). With nobody else about, he stays
create or replace function public.lag2_fix(l bigint) returns void language plpgsql security definer set search_path = public as $$
declare f text; h text;
begin
  select m.player_id into f from lag2_members m where m.lag = l and m.rank = 2 limit 1;
  if f is null then perform lag2_heir(l); return; end if;
  if lag2_seen(f) > now() - interval '14 days' then return; end if;
  perform lag2_lock(l);   -- (and look again: another member's call may have made the change while this one waited)
  select m.player_id into f from lag2_members m where m.lag = l and m.rank = 2 limit 1;
  if f is null then perform lag2_heir(l); return; end if;
  if lag2_seen(f) > now() - interval '14 days' then return; end if;
  select m.player_id into h from lag2_members m
   where m.lag = l and m.player_id <> f and lag2_seen(m.player_id) > now() - interval '14 days' order by m.rank desc, m.at asc, m.player_id limit 1;
  if h is null then return; end if;
  update lag2_members set rank = case when (select count(*) from lag2_members where lag = l and rank = 1 and player_id <> h) < 3 then 1 else 0 end where player_id = f;
  update lag2_members set rank = 2 where player_id = h;
end $$;

-- found a lag: {ok:true, id} or {ok:false, why: 'no' | 'guest' | 'banned' | 'in' | 'bad' | 'org' | 'place' | 'word' | 'taken' | 'wait'}
create or replace function public.lag2_create(p_name text, p_col int default 0, p_mode text default 'open', p_lang text default 'no') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); nm text := regexp_replace(btrim(coalesce(p_name, '')), '\s+', ' ', 'g'); bad text; nid bigint;
begin
  if p is null then return jsonb_build_object('ok', false, 'why', 'no'); end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if lag2_banned(p) then return jsonb_build_object('ok', false, 'why', 'banned'); end if;
  if exists (select 1 from lag2_members where player_id = p) then return jsonb_build_object('ok', false, 'why', 'in'); end if;
  bad := lag2_name_bad(nm);
  if bad is not null then return jsonb_build_object('ok', false, 'why', bad); end if;
  -- a lag everyone has left gives its name back (the last one out ends it; an account deleted leaves one behind)
  delete from lag2 l where not exists (select 1 from lag2_members m where m.lag = l.id) and (lower(l.name) = lower(nm) or l.at < now() - interval '1 hour');
  if lag2_done(p, 'make', interval '1 day') >= 3 then return jsonb_build_object('ok', false, 'why', 'wait'); end if;
  if exists (select 1 from lag2 l where lower(l.name) = lower(nm)) then return jsonb_build_object('ok', false, 'why', 'taken'); end if;
  insert into lag2 (name, col, mode, lang, made_by)
    values (nm, least(greatest(coalesce(p_col, 0), 0), 11), case when p_mode in ('open', 'ask', 'closed') then p_mode else 'open' end, case when p_lang = 'en' then 'en' else 'no' end, p)
    returning id into nid;
  insert into lag2_members (player_id, lag, rank) values (p, nid, 2);
  delete from lag2_req where player_id = p;
  perform lag2_note(p, 'make');
  return jsonb_build_object('ok', true, 'id', nid);
exception when unique_violation then return jsonb_build_object('ok', false, 'why', 'taken');
end $$;

-- join a lag: 'ok' (in: it is open, or it had invited me), 'asked' (the board answers), 'in' (I am in a lag), 'full', 'closed', 'wait',
-- 'guest', 'banned' or 'no'
create or replace function public.lag2_join(p_lag bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); md text; inv boolean;
begin
  if p is null then return 'no'; end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return 'guest'; end if;
  if lag2_banned(p) then return 'banned'; end if;
  if exists (select 1 from lag2_members where player_id = p) then return 'in'; end if;
  perform lag2_lock(p_lag);
  select mode into md from lag2 where id = p_lag;
  if md is null then return 'no'; end if;
  inv := exists (select 1 from lag2_req where lag = p_lag and player_id = p and kind = 'inv');
  if lag2_n(p_lag) >= 30 or (select count(*) from lag2_members where lag = p_lag) >= 100 then return 'full'; end if;
  if inv or md = 'open' then
    insert into lag2_members (player_id, lag, rank) values (p, p_lag, 0);
    delete from lag2_req where player_id = p;
    perform lag2_heir(p_lag);
    return 'ok';
  end if;
  if md = 'closed' then return 'closed'; end if;
  if exists (select 1 from lag2_req where lag = p_lag and player_id = p and kind = 'ask') then return 'asked'; end if;
  if lag2_done(p, 'ask', interval '1 hour') >= 10 then return 'wait'; end if;
  insert into lag2_req (lag, player_id, kind) values (p_lag, p, 'ask') on conflict (lag, player_id) do update set at = now();
  perform lag2_note(p, 'ask');
  return 'asked';
exception when unique_violation then return 'in';
end $$;

-- the formann or the board answers the player (hashed id) who asked for a place: 'ok', 'in' (she is in a lag now), 'full' or 'no'
create or replace function public.lag2_answer(p_target text, p_yes boolean) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; t text;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  perform lag2_lock(l);
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l and m.rank >= 1) then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or not exists (select 1 from lag2_req where lag = l and player_id = t and kind = 'ask') then return 'no'; end if;
  if not coalesce(p_yes, false) then delete from lag2_req where lag = l and player_id = t; return 'ok'; end if;
  if lag2_banned(t) then delete from lag2_req where lag = l and player_id = t; return 'no'; end if;
  if exists (select 1 from lag2_members where player_id = t) then delete from lag2_req where lag = l and player_id = t; return 'in'; end if;
  if lag2_n(l) >= 30 or (select count(*) from lag2_members where lag = l) >= 100 then return 'full'; end if;
  insert into lag2_members (player_id, lag, rank) values (t, l, 0);
  delete from lag2_req where player_id = t;
  return 'ok';
exception when unique_violation then return 'in';
end $$;

-- say no to an invitation, or take back that I asked
create or replace function public.lag2_decline(p_lag bigint) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then return 'no'; end if;
  delete from lag2_req where lag = p_lag and player_id = p;
  return 'ok';
end $$;

-- the formann or the board invites a player (hashed id): 'ok', 'joined' (she had asked, so she is in), 'in' (she is in a lag), 'full',
-- 'wait' or 'no'. p_undo takes the invitation back
create or replace function public.lag2_invite(p_target text, p_undo boolean default false) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; t text;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  perform lag2_lock(l);
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l and m.rank >= 1) then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or t = p then return 'no'; end if;
  if coalesce(p_undo, false) then delete from lag2_req where lag = l and player_id = t and kind = 'inv'; return 'ok'; end if;
  if lag2_banned(t) then return 'no'; end if;
  if exists (select 1 from lag2_members where player_id = t) then return 'in'; end if;
  if lag2_n(l) >= 30 or (select count(*) from lag2_members where lag = l) >= 100 then return 'full'; end if;
  if exists (select 1 from lag2_req where lag = l and player_id = t and kind = 'ask') then
    insert into lag2_members (player_id, lag, rank) values (t, l, 0);
    delete from lag2_req where player_id = t;
    return 'joined';
  end if;
  if exists (select 1 from lag2_req where lag = l and player_id = t and kind = 'inv') then return 'ok'; end if;
  if lag2_done(p, 'inv', interval '1 hour') >= 20 then return 'wait'; end if;
  insert into lag2_req (lag, player_id, kind, by) values (l, t, 'inv', p) on conflict (lag, player_id) do update set kind = 'inv', by = excluded.by, at = now();
  perform lag2_note(p, 'inv');
  return 'ok';
exception when unique_violation then return 'in';
end $$;

-- leave the lag. The formann's place goes on (lag2_heir), and the last one out ends the lag
create or replace function public.lag2_leave() returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint;
begin
  if p is null then return 'no'; end if;
  select m.lag into l from lag2_members m where m.player_id = p;
  if l is null then return 'no'; end if;
  perform lag2_lock(l);
  delete from lag2_members where player_id = p and lag = l;
  if not found then return 'no'; end if;
  if not exists (select 1 from lag2_members where lag = l) then delete from lag2 where id = l; return 'ok'; end if;
  perform lag2_heir(l);
  return 'ok';
end $$;

-- the formann sets a member's rank (hashed id): 1 the board (three at the most), 0 a member, 2 hands the lag over (and he joins the
-- board, or the members when it is full): 'ok', 'full' or 'no'
create or replace function public.lag2_rank(p_target text, p_rank int) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; t text;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank = 2;
  if l is null or p_rank is null or p_rank not between 0 and 2 or lag2_banned(p) then return 'no'; end if;
  perform lag2_lock(l);
  if not exists (select 1 from lag2_members m where m.player_id = p and m.lag = l and m.rank = 2) then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or t = p or not exists (select 1 from lag2_members where lag = l and player_id = t) then return 'no'; end if;
  if p_rank = 1 and (select count(*) from lag2_members where lag = l and rank = 1 and player_id <> t) >= 3 then return 'full'; end if;
  if p_rank = 2 then
    update lag2_members set rank = case when (select count(*) from lag2_members where lag = l and rank = 1 and player_id <> t) < 3 then 1 else 0 end where player_id = p;
  end if;
  update lag2_members set rank = p_rank where player_id = t;
  return 'ok';
exception when unique_violation then return 'no';
end $$;

-- take a member out of the lag (hashed id): the formann anyone, the board a member: 'ok' or 'no'
create or replace function public.lag2_kick(p_target text) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; t text;
begin
  select m.lag into l from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  perform lag2_lock(l);
  select m.rank into r from lag2_members m where m.player_id = p and m.lag = l;
  if r is null or r < 1 then return 'no'; end if;
  t := friend_who(p_target);
  if t is null or t = p then return 'no'; end if;
  delete from lag2_members where lag = l and player_id = t and rank < r;
  if not found then return 'no'; end if;
  return 'ok';
end $$;

-- the lag's settings: the colour, how one joins and the language by the formann or the board; the name by the formann. A null is left
-- as it is: 'ok', 'no', or why the name is refused ('bad', 'org', 'place', 'word', 'taken')
create or replace function public.lag2_set(p_col int default null, p_mode text default null, p_lang text default null, p_name text default null) returns text
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int; nm text; bad text;
begin
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p and m.rank >= 1;
  if l is null or lag2_banned(p) then return 'no'; end if;
  if p_name is not null then
    if r < 2 then return 'no'; end if;
    nm := regexp_replace(btrim(p_name), '\s+', ' ', 'g');
    bad := lag2_name_bad(nm);
    if bad is not null then return bad; end if;
    delete from lag2 g where lower(g.name) = lower(nm) and g.id <> l and not exists (select 1 from lag2_members m where m.lag = g.id);
    if exists (select 1 from lag2 where lower(name) = lower(nm) and id <> l) then return 'taken'; end if;
    update lag2 set name = nm where id = l;
  end if;
  update lag2 set col = case when p_col between 0 and 11 then p_col else col end,
                  mode = case when p_mode in ('open', 'ask', 'closed') then p_mode else mode end,
                  lang = case when p_lang in ('no', 'en') then p_lang else lang end where id = l;
  return 'ok';
exception when unique_violation then return 'taken';
end $$;

-- my lag: {lag:{id, name, col, mode, lang, at, n, cap, reg}, rank, members:[{id, user, boat, rank, me, on, st, days, land}], asks:[{id, user}],
-- invs:[{id, user}]}; without a lag: {lag:null, inv:[{id, name, col, n, by}], asked:[{id, name, col}], old}. old is the harbour of the
-- old harbour club I am in, if any. on: the boat reported within two minutes (st is then what it does); days: whole days since she was
-- last in the game (lag2_seen), never the hour. reg is the part of the coast (landings.reg) where the members have landed most the last
-- 14 days, counted again when it is six hours old. Null when not signed in; {guest:true} for a guest
create or replace function public.lag2_get() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid(); l bigint; r int;
begin
  if p is null then return null; end if;
  if is_guest() or not exists (select 1 from players where id = p and not guest) then return jsonb_build_object('guest', true); end if;
  select m.lag, m.rank into l, r from lag2_members m where m.player_id = p;
  if l is null then
    return jsonb_build_object('lag', null,
      'inv', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col, 'n', lag2_n(g.id), 'by', coalesce(nm.name, '')) order by q.at desc)
        from lag2_req q join lag2 g on g.id = q.lag left join names nm on nm.player_id = q.by and nm.removed_at is null where q.player_id = p and q.kind = 'inv'), '[]'::jsonb),
      'asked', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col) order by q.at desc)
        from lag2_req q join lag2 g on g.id = q.lag where q.player_id = p and q.kind = 'ask'), '[]'::jsonb),
      'old', (select port from lag_members where player_id = p));
  end if;
  perform lag2_fix(l);
  select m.rank into r from lag2_members m where m.player_id = p;
  update lag2 g set reg_at = now(), reg = (select d.reg from landings d join lag2_members m on m.player_id = d.player_id
      where m.lag = l and d.at > now() - interval '14 days' and coalesce(d.reg, '') <> '' group by d.reg order by sum(d.kg) desc limit 1)
   where g.id = l and (g.reg_at is null or g.reg_at < now() - interval '6 hours');
  return jsonb_build_object(
    'lag', (select jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col, 'mode', g.mode, 'lang', g.lang, 'at', g.at, 'n', lag2_n(g.id), 'cap', 30, 'reg', g.reg)
      from lag2 g where g.id = l),
    'rank', r,
    'members', coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || m.player_id), 10), 'user', coalesce(nm.name, ''), 'boat', coalesce(pr.boat, pl.boat, ''),
        'rank', m.rank, 'me', m.player_id = p, 'on', coalesce(pr.at > now() - interval '2 minutes', false),
        'st', case when pr.at > now() - interval '2 minutes' then coalesce(pr.st, '') else '' end,
        'days', floor(extract(epoch from (now() - lag2_seen(m.player_id))) / 86400)::int,
        'land', lag2_seen(m.player_id) <= now() - interval '30 days') order by m.rank desc, m.at asc, m.player_id)
      from lag2_members m join players pl on pl.id = m.player_id left join presence pr on pr.player_id = m.player_id
      left join names nm on nm.player_id = m.player_id and nm.removed_at is null where m.lag = l), '[]'::jsonb),
    'asks', case when r >= 1 then coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'user', coalesce(nm.name, '')) order by q.at)
      from lag2_req q left join names nm on nm.player_id = q.player_id and nm.removed_at is null where q.lag = l and q.kind = 'ask'), '[]'::jsonb) else '[]'::jsonb end,
    'invs', case when r >= 1 then coalesce((select jsonb_agg(jsonb_build_object('id', left(md5('dsb' || q.player_id), 10), 'user', coalesce(nm.name, '')) order by q.at desc)
      from lag2_req q left join names nm on nm.player_id = q.player_id and nm.removed_at is null where q.lag = l and q.kind = 'inv'), '[]'::jsonb) else '[]'::jsonb end);
end $$;

-- the lags one can join or ask (not the closed ones, not the full ones), the ones that land where I land first, then the ones with
-- most members in the game the last week: [{id, name, col, mode, lang, n, act, reg, near}], 30 at the most. n is the members who
-- count against the 30, as the lag's own page has it. p_q: a part of the name
create or replace function public.lag2_find(p_q text default null) returns jsonb
language sql stable security definer set search_path = public as $$
  with me as (select (select d.reg from landings d where d.player_id = pid() and d.at > now() - interval '14 days' and coalesce(d.reg, '') <> ''
                       group by d.reg order by sum(d.kg) desc limit 1) as reg),
       c as (select g.id, g.name, g.col, g.mode, g.lang, g.reg, count(*)::int as rows_,
                    (count(*) filter (where lag2_seen(m.player_id) > now() - interval '7 days'))::int as act,
                    (count(*) filter (where lag2_seen(m.player_id) > now() - interval '30 days'))::int as n
               from lag2 g join lag2_members m on m.lag = g.id
              where g.mode <> 'closed' and (coalesce(p_q, '') = '' or position(lower(btrim(p_q)) in lower(g.name)) > 0)
              group by g.id)
  select coalesce(jsonb_agg(x.j), '[]'::jsonb) from (
    select jsonb_build_object('id', c.id, 'name', c.name, 'col', c.col, 'mode', c.mode, 'lang', c.lang, 'n', c.n, 'act', c.act, 'reg', c.reg,
                              'near', c.reg is not null and c.reg = (select reg from me)) as j
      from c where c.n < 30 and c.rows_ < 100
     order by (c.reg is not null and c.reg = (select reg from me)) desc, c.act desc, c.n desc, c.id limit 30) x
$$;

-- the lag of the players with these hashed ids (the AIS card, the Venner app): {hid: {id, name, col, mode}}, 50 ids at the most
create or replace function public.lag2_of(p_ids text[]) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(q.h, jsonb_build_object('id', q.id, 'name', q.name, 'col', q.col, 'mode', q.mode)), '{}'::jsonb)
    from (select left(md5('dsb' || m.player_id), 10) as h, g.id, g.name, g.col, g.mode from lag2_members m join lag2 g on g.id = m.lag
           where pid() is not null and left(md5('dsb' || m.player_id), 10) = any((coalesce(p_ids, '{}'::text[]))[1:50])) q
$$;

-- the admin: the lags, newest first, and the numbers the plan reads (docs/planer/fiskarlag-2.md FL1): the share of the registered
-- players in a lag, the lags with five or more in the game the last week, and who came back on day 7 and day 30 or later, in a lag and not
create or replace function public.admin_lag2(lim int default 300) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not admin'; end if;
  return jsonb_build_object(
    'lags', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'name', g.name, 'col', g.col, 'mode', g.mode, 'lang', g.lang, 'at', g.at,
        'n', (select count(*) from lag2_members m where m.lag = g.id),
        'act', (select count(*) from lag2_members m where m.lag = g.id and lag2_seen(m.player_id) > now() - interval '7 days'),
        'formann', (select coalesce(nm.name, '') from lag2_members m left join names nm on nm.player_id = m.player_id and nm.removed_at is null where m.lag = g.id and m.rank = 2 limit 1)) order by g.at desc)
      from (select * from lag2 order by at desc limit least(greatest(coalesce(lim, 300), 1), 1000)) g), '[]'::jsonb),
    'stat', (
      with pl as (select p.id, p.created_at, p.last_seen, exists (select 1 from lag2_members m where m.player_id = p.id) as inlag from players p where not p.guest),
           lg as (select m.lag, count(*) filter (where lag2_seen(m.player_id) > now() - interval '7 days') as act from lag2_members m group by m.lag)
      select jsonb_build_object('registered', (select count(*) from pl), 'members', (select count(*) from pl where inlag),
        'lags', (select count(*) from lg), 'lags5', (select count(*) from lg where act >= 5),
        'd7_in', (select jsonb_build_array(count(*) filter (where last_seen >= created_at + interval '7 days'), count(*)) from pl where inlag and created_at < now() - interval '7 days'),
        'd7_out', (select jsonb_build_array(count(*) filter (where last_seen >= created_at + interval '7 days'), count(*)) from pl where not inlag and created_at < now() - interval '7 days'),
        'd30_in', (select jsonb_build_array(count(*) filter (where last_seen >= created_at + interval '30 days'), count(*)) from pl where inlag and created_at < now() - interval '30 days'),
        'd30_out', (select jsonb_build_array(count(*) filter (where last_seen >= created_at + interval '30 days'), count(*)) from pl where not inlag and created_at < now() - interval '30 days'))));
end $$;

-- the admin gives a lag a new name (one that does not belong in the game): 'ok', 'bad', 'taken' or 'no'
create or replace function public.admin_lag2_name(p_lag bigint, p_name text) returns text
language plpgsql security definer set search_path = public as $$
declare nm text := regexp_replace(btrim(coalesce(p_name, '')), '\s+', ' ', 'g');
begin
  if not is_admin() then raise exception 'not admin'; end if;
  if nm !~ '^[A-Za-zÆØÅæøå0-9][A-Za-zÆØÅæøå0-9 -]{1,22}[A-Za-zÆØÅæøå0-9]$' then return 'bad'; end if;
  if exists (select 1 from lag2 where lower(name) = lower(nm) and id <> p_lag) then return 'taken'; end if;
  update lag2 set name = nm where id = p_lag;
  if not found then return 'no'; end if;
  return 'ok';
exception when unique_violation then return 'taken';
end $$;

revoke all on function public.lag2_banned(text), public.lag2_name_bad(text), public.lag2_n(bigint), public.lag2_heir(bigint), public.lag2_fix(bigint),
  public.lag2_done(text, text, interval), public.lag2_note(text, text), public.lag2_lock(bigint), public.lag2_seen(text), public.lag2_place(text) from public, anon, authenticated;
revoke all on function public.lag2_create(text, int, text, text), public.lag2_join(bigint), public.lag2_answer(text, boolean), public.lag2_decline(bigint),
  public.lag2_invite(text, boolean), public.lag2_leave(), public.lag2_rank(text, int), public.lag2_kick(text), public.lag2_set(int, text, text, text),
  public.lag2_get(), public.lag2_find(text), public.lag2_of(text[]), public.admin_lag2(int), public.admin_lag2_name(bigint, text) from public, anon, authenticated;
grant execute on function public.lag2_create(text, int, text, text), public.lag2_join(bigint), public.lag2_answer(text, boolean), public.lag2_decline(bigint),
  public.lag2_invite(text, boolean), public.lag2_leave(), public.lag2_rank(text, int), public.lag2_kick(text), public.lag2_set(int, text, text, text),
  public.lag2_get(), public.lag2_find(text), public.lag2_of(text[]), public.admin_lag2(int), public.admin_lag2_name(bigint, text) to authenticated;
