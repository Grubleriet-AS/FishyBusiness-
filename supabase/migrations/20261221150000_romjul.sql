-- Romjula 2026 (Jonas 21.12.2026, docs/planer/romjul.md: «Ja, kjør på i en ny økt»): the calendar of nine hatches, the starter pack on a
-- first purchase, and the Christmas edition of Sjøværspakken. Only additions, and safe to run again.
--
--   products            pakke_start: Turbotrim and Skippertak for 8 hours, 2 haill and one «Ferdig nå» (the yard done now), 49 kr
--                       (255 kr the cheapest way otherwise, core/03t-tilbud.js PACKS.start). data.first: sold only to an account
--                       that has never paid for anything. No end: switched off with active = false
--                       pakke_jul: Sjøværspakken with one haill more (5), 249 kr, sold through Friday 1.1.2027 Norwegian time
--                       (data.until, the same moment as PACKS.jul.until). pakke_sesong stands as it is: the game hides its card
--                       meanwhile, and a page that stood open over the release can still buy it
--   shop_quote(product) as in 20261127130000_blackweek.sql, and a product with data.first is refused for an account with a purchase
--                       that was paid (paid_at set: a refunded one counts too, it was a first purchase). A purchase begun and not
--                       paid does not count, so two payment windows open at once can give two (the player pays twice and gets the
--                       content twice; not locked, docs/planer/romjul.md «Usikkert»)
--   jul_luker           the hatches an account has opened, one row each. Row level security on and no policy: only the functions
--                       below read and write it (steg 271 reads it for the Christmas flag at six hatches)
--   jul_gave(dag)       what the hatch of a date gives: the product and the grant's data, or null for a date with no hatch. The
--                       dates and the gifts stand here and nowhere else on the server
--   jul_luke_gi(p, dag) opens the hatch of the date for the account: the row, and the gift as a grant with no purchase, marked
--                       comp (the game's word for a gift from us, with no price: the confirmation says «En gave») and jul (the
--                       date). The flags of 29.12 (des_flagg) are given as a row in entitlements too, for pos_put reads only
--                       there when it decides what others see. Not to be called from outside: the date is the caller's
--   jul_luke()          the signed-in player opens today's hatch: the date is the server's, in Norwegian time. A guest is refused
--                       (haill for guests could be harvested with new guest accounts, as the Black Week gift)
--   tilbud_state()      what the game must know: the date in Norway, the hatches the account has opened, and whether the account
--                       can buy the starter pack. shop_state() is left alone: released versions call it
--   grants_jul          one gift per account and date, whatever gives it
--
-- The game gets the gifts at the next claim (ui/10i-shop.js shopClaim4): every product is one every version of the game knows.
-- Nothing that shares anything with other players reads any of this, but the flags, which are cosmetic and seen as before.

insert into public.products (id, kind, name_no, name_en, price_nok, data) values
  ('pakke_start', 'booster', 'Startpakken: Turbotrim og Skippertak i 8 timer, 2 haill og én «Ferdig nå»', 'The starter pack: Turbo tune and Skippertak for 8 hours, 2 luck and one «Done now»', 49,
    '{"items":[{"give":"haill","type":"haill","n":2},{"give":"trim","k":"t8"},{"give":"skip","k":"s8"},{"give":"yard"}],"first":true}'),
  ('pakke_jul', 'booster', 'Sjøværspakken, juleutgaven: 5 haill, Turbotrim og Skippertak i 24 timer', 'The fishing trip pack, Christmas edition: 5 luck, Turbo tune and Skippertak for 24 hours', 249,
    '{"items":[{"give":"haill","type":"haill","n":5},{"give":"trim","k":"t24"},{"give":"skip","k":"s24"}],"until":"2027-01-01T23:00:00Z"}')
on conflict (id) do update set kind = excluded.kind, name_no = excluded.name_no, name_en = excluded.name_en, price_nok = excluded.price_nok, active = true, data = excluded.data;

create or replace function public.shop_quote(product text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare p text := pid(); r products;
begin
  if p is null then raise exception 'not signed in'; end if;
  if is_guest() then raise exception 'guest'; end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  if shop_closed(p) then raise exception 'closed'; end if;
  select * into r from products where id = shop_quote.product and active;
  if r.id is null then raise exception 'no such product'; end if;
  if r.data ? 'until' and now() >= (r.data ->> 'until')::timestamptz then raise exception 'no such product'; end if;
  if r.data ? 'first' and exists (select 1 from purchases u where u.player_id = p and u.paid_at is not null) then raise exception 'not a first purchase'; end if;
  if (select count(*) from purchases where player_id = p and created_at > now() - interval '1 hour') >= 30 then raise exception 'too many'; end if;
  return jsonb_build_object('pid', p, 'id', r.id, 'name_no', r.name_no, 'name_en', r.name_en, 'price_nok', r.price_nok, 'data', r.data);
end $$;
-- (the rights stay as they are: «or replace» keeps them, and the signed-in player calls it through shop-checkout, 20261006040000_shop.sql)

create table if not exists public.jul_luker (
  player_id text not null references public.players(id) on delete cascade, dag date not null,
  at timestamptz not null default now(), primary key (player_id, dag)
);
alter table public.jul_luker enable row level security;
revoke all on public.jul_luker from anon, authenticated;

create unique index if not exists grants_jul on public.grants (player_id, (data ->> 'jul')) where (data ? 'jul');

create or replace function public.jul_gave(dag date) returns jsonb language sql immutable set search_path = '' as $$
  select case
    when dag in ('2026-12-24', '2026-12-28', '2027-01-01') then '{"product":"trim_2","data":{"give":"trim","k":"t2"}}'::jsonb
    when dag in ('2026-12-25', '2026-12-31') then '{"product":"haill","data":{"give":"haill","type":"haill"}}'::jsonb
    when dag in ('2026-12-26', '2026-12-30') then '{"product":"skip_2","data":{"give":"skip","k":"s2"}}'::jsonb
    when dag = '2026-12-27' then '{"product":"verft_na","data":{"give":"yard"}}'::jsonb
    when dag = '2026-12-29' then '{"product":"des_flagg","data":{"give":"cos","k":"flagg"}}'::jsonb
  end
$$;

create or replace function public.jul_luke_gi(p text, dag date) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g jsonb := jul_gave(dag); n int;
begin
  if g is null then return jsonb_build_object('ok', false, 'why', 'date'); end if;
  insert into jul_luker (player_id, dag) values (p, dag) on conflict do nothing;
  get diagnostics n = row_count;
  if n = 0 then return jsonb_build_object('ok', false, 'why', 'open'); end if;
  insert into grants (player_id, product_id, data)
    values (p, g ->> 'product', (g -> 'data') || jsonb_build_object('comp', true, 'jul', to_char(dag, 'YYYY-MM-DD')))
    on conflict do nothing;
  if g #>> '{data,give}' = 'cos' then
    insert into entitlements (player_id, product_id, source) values (p, g ->> 'product', 'jul:' || to_char(dag, 'YYYY-MM-DD')) on conflict (player_id, product_id) do nothing;
  end if;
  return jsonb_build_object('ok', true, 'dag', to_char(dag, 'YYYY-MM-DD'), 'product', g ->> 'product');
end $$;

create or replace function public.jul_luke() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  if is_guest() then return jsonb_build_object('ok', false, 'why', 'guest'); end if;
  if not exists (select 1 from players where id = p) then raise exception 'no player'; end if;
  return jul_luke_gi(p, (now() at time zone 'Europe/Oslo')::date);
end $$;

create or replace function public.tilbud_state() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare p text := pid();
begin
  if p is null then raise exception 'not signed in'; end if;
  return jsonb_build_object('v', 1, 'dag', to_char((now() at time zone 'Europe/Oslo')::date, 'YYYY-MM-DD'),
    'luker', coalesce((select jsonb_agg(to_char(l.dag, 'YYYY-MM-DD') order by l.dag) from jul_luker l where l.player_id = p), '[]'::jsonb),
    'start', not is_guest() and exists (select 1 from products k where k.id = 'pakke_start' and k.active)
      and not exists (select 1 from purchases u where u.player_id = p and u.paid_at is not null));
end $$;

revoke all on function public.jul_gave(date), public.jul_luke_gi(text, date), public.jul_luke(), public.tilbud_state() from public, anon, authenticated;
grant execute on function public.jul_luke(), public.tilbud_state() to authenticated;
