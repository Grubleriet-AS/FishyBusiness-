-- Juleflagget (steg 271, docs/planer/romjul.md «Juleflagget», valg 1 A; Jonas 21.12.2026: «juleflagg i vimpelform i Malerverkstedet;
-- låses opp ved seks av ni kalenderluker; synlig for andre spillere; skal fungere uten kjøp av den vanlige flaggpakken; skal fungere
-- for spillere som allerede har åpnet seks luker når funksjonen lanseres»). Needs 20261221150000_romjul.sql (jul_luker).
-- (Its shape is the game's: a nisse from 22.12.2026, 'f:JUL.nisse'. Nothing here reads the shape.)
--
--   des_julflagg   the product the entitlement points at (entitlements.product_id references products): a skin that is not active,
--                  so shop_quote never sells it. It is won, and it does not hang on the flags (des_flagg).
--   jul_flagg()    a trigger on jul_luker: when a hatch is written and the account then has six or more, the flag is the account's
--                  (a row in entitlements, source 'jul:6', once). Every way a hatch is written goes through it, so jul_luke_gi and
--                  jul_luke of the file before are as they were. The game hears of it with what the account owns (tm_hello,
--                  shop_state: both give every entitlement).
--   the backfill   the accounts that have six hatches already when this file is run (a release after 29.12.2026) get the flag
--                  here. No one else: an account with five has none.
--   pos_put        as in 20261113160000_liv_navn.sql, with the same signature (the released games call it) and one more case in
--                  what the others are shown: 'f:JUL.<shape>' needs des_julflagg, as the house flag ('f:LOGO.') needs des_logo and
--                  a nation's flag des_flagg. So an account with the flags and not the Christmas flag does not fly it for the
--                  others, and an account with the Christmas flag alone flies that and no nation's. A game from before this reads
--                  a code it does not know as Norway's flag (vessel3d.js flagOf). Everything else in the function is unchanged.
-- Only additions, and safe to run twice.

insert into public.products (id, kind, name_no, name_en, price_nok, active, data) values
  ('des_julflagg', 'skin', 'Juleflagget', 'The Christmas flag', 0, false, '{"give":"cos","k":"julflagg","won":"jul"}')
on conflict (id) do update set kind = excluded.kind, name_no = excluded.name_no, name_en = excluded.name_en, price_nok = excluded.price_nok, active = false, data = excluded.data;

create or replace function public.jul_flagg() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from jul_luker l where l.player_id = new.player_id) >= 6 then
    insert into entitlements (player_id, product_id, source) values (new.player_id, 'des_julflagg', 'jul:6') on conflict (player_id, product_id) do nothing;
  end if;
  return null;
end $$;
revoke all on function public.jul_flagg() from public, anon, authenticated;
drop trigger if exists jul_flagg on public.jul_luker;
create trigger jul_flagg after insert on public.jul_luker for each row execute function public.jul_flagg();

insert into public.entitlements (player_id, product_id, source)
  select l.player_id, 'des_julflagg', 'jul:6' from public.jul_luker l group by l.player_id having count(*) >= 6
on conflict (player_id, product_id) do nothing;

create or replace function public.pos_put(x real, y real, hd real, v real, st text, boat text, vtype text, liv text default '', fs real default null,
                                          lk text default '', ck text default '', rt text default '') returns void
language plpgsql security definer set search_path = public as $$
declare p text := pid(); lv text := left(regexp_replace(coalesce(pos_put.liv, ''), '[^A-Za-z0-9:;,._=-]', '', 'g'), 320); own text[];
begin
  if p is null then raise exception 'not signed in'; end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  if pos_put.x is null or pos_put.y is null or pos_put.x <> pos_put.x or pos_put.y <> pos_put.y or abs(pos_put.x) > 5000 or abs(pos_put.y) > 5000 then raise exception 'bad position'; end if;
  -- the paid parts only when the account owns them (liv_paid; the flag by its kind: the house flag, the Christmas flag, a nation's)
  if lv ~ '(^|;)f:' or exists (select 1 from liv_paid q where lv ~ ('(^|;)' || q.k || ':')) then
    select coalesce(array_agg(e.product_id), '{}') into own from entitlements e where e.player_id = p and e.product_id like 'des\_%';
    select coalesce(string_agg(u.x, ';' order by u.o), '') into lv from unnest(string_to_array(lv, ';')) with ordinality u(x, o)
     where case when split_part(u.x, ':', 1) = 'f' then (case when split_part(u.x, ':', 2) like 'LOGO.%' then 'des_logo' when split_part(u.x, ':', 2) like 'JUL.%' then 'des_julflagg' else 'des_flagg' end) = any(own)
                else not exists (select 1 from liv_paid q where q.k = split_part(u.x, ':', 1) and not (q.product = any(own))) end;
  end if;
  insert into presence (player_id, boat, vtype, x, y, hd, v, st, liv, lk, ck, rt, at)
    values (p, left(btrim(regexp_replace(coalesce(pos_put.boat, ''), '[<>&"''`\\]', '', 'g')), 24), left(regexp_replace(coalesce(pos_put.vtype, ''), '[^a-z0-9_]', '', 'g'), 24),
            pos_put.x, pos_put.y, coalesce(pos_put.hd, 0), least(greatest(coalesce(pos_put.v, 0), 0), 60), left(regexp_replace(coalesce(pos_put.st, ''), '[^a-z]', '', 'g'), 16),
            lv,
            left(regexp_replace(coalesce(pos_put.lk, ''), '[^a-z0-9.;-]', '', 'g'), 64), left(regexp_replace(coalesce(pos_put.ck, ''), '[^a-z0-9.;-]', '', 'g'), 300),
            left(regexp_replace(coalesce(pos_put.rt, ''), '[^0-9.,;-]', '', 'g'), 640), now())
    on conflict (player_id) do update set boat = excluded.boat, vtype = excluded.vtype, x = excluded.x, y = excluded.y, hd = excluded.hd,
      v = excluded.v, st = excluded.st, liv = excluded.liv, lk = excluded.lk, ck = excluded.ck, rt = excluded.rt, at = excluded.at;
  if is_guest() then update players set guest = true where id = p and not guest; end if;
  if pos_put.fs is not null and pos_put.fs = pos_put.fs and pos_put.fs >= 0 then
    update players pl set fs = greatest(pl.fs, least(pos_put.fs, case when pl.fs_at is null then 65000 else pl.fs + 5000 * extract(epoch from now() - pl.fs_at) / 3600 end)),
      fs_at = now() where pl.id = p;
  end if;
end $$;
