-- Who the revenue comes from (issue #1010, part B; Magnus 24.12.2026: «se om noen få spillere (hvaler) trekker opp inntekten»):
-- per paying player in the period and the one before, the mean against the median, the share from the largest (top 1, top 5,
-- the top 10 % of the payers), the spread in kroner steps, and the largest payers of the period. The same days and the same
-- rule as the revenue charts (admin_trend): a purchase counts on the Norwegian date it was paid, only status 'paid' (a refund
-- turns the row 'refunded', so it falls out), and the period is the last `days` dates, ending yesterday when only whole days are
-- wanted (the switch «Bare hele dager» on /admin) and today when not; the period before is the `days` dates before it.
-- A player deleted since (player_id set null, the purchase kept for the books) counts as one payer per purchase and is shown
-- as «slettet». The player only shortened, as the transaction log on /admin shows it (left(id, 14)); never an e-mail or a name.
-- Only the admin with aal2 (is_admin()). Only an addition: a new function, nothing else changed.
create or replace function public.admin_payer_spread(days integer default 30, whole boolean default true) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare
  nd integer := greatest(1, least(coalesce(days, 30), 400));
  zone text := 'Europe/Oslo';
  d_to date := (now() at time zone 'Europe/Oslo')::date - case when coalesce(whole, true) then 1 else 0 end;
  d_from date := d_to - nd + 1;
  p_from date := d_from - nd;
begin
  if not is_admin() then raise exception 'admin only'; end if;
  return (
    with b as (select case when (pu.paid_at at time zone zone)::date >= d_from then 'cur' else 'prev' end per,
                      coalesce(pu.player_id, 'slettet:' || pu.id) pid, pu.player_id is null anon, coalesce(pu.amount_nok, 0) kr, pu.paid_at
               from purchases pu
               where pu.status = 'paid' and pu.paid_at is not null and (pu.paid_at at time zone zone)::date between p_from and d_to),
      pp as (select per, pid, bool_or(anon) anon, sum(kr) kr, count(*) buys, min(paid_at) first_at, max(paid_at) last_at from b group by per, pid),
      rk as (select pp.*, row_number() over (partition by per order by kr desc, pid) r, count(*) over (partition by per) m from pp),
      agg as (select per, count(*) payers, sum(kr) revenue, round(avg(kr)::numeric, 2) mean,
                     round((percentile_cont(0.5) within group (order by kr))::numeric, 2) median,
                     sum(kr) filter (where r = 1) top1, sum(kr) filter (where r <= 5) top5,
                     sum(kr) filter (where r <= ceil(m * 0.1)) top10p, max(ceil(m * 0.1))::int top10n
              from rk group by per),
      st as (select per, t, count(*) payers, sum(kr) kr
             from (select per, kr, case when kr < 50 then 0 when kr < 200 then 1 when kr < 500 then 2 when kr < 1000 then 3 else 4 end t from pp) x
             group by per, t),
      one as (select a.per, jsonb_build_object('payers', a.payers, 'revenue', a.revenue, 'mean', a.mean, 'median', a.median,
                       'top1', a.top1, 'top5', a.top5, 'top10p', a.top10p, 'top10n', a.top10n,
                       'steps', coalesce((select jsonb_agg(jsonb_build_object('t', s.t, 'payers', s.payers, 'kr', s.kr) order by s.t) from st s where s.per = a.per), '[]'::jsonb)) j
              from agg a)
    select jsonb_build_object('days', nd, 'whole', coalesce(whole, true), 'from', d_from, 'to', d_to, 'prev_from', p_from, 'generated', now(),
      'cur', (select j from one where per = 'cur'),
      'prev', (select j from one where per = 'prev'),
      'top', coalesce((select jsonb_agg(jsonb_build_object('player', case when anon then 'slettet' else left(pid, 14) end, 'kr', kr, 'buys', buys,
                                                           'first', first_at, 'last', last_at) order by r)
                       from rk where per = 'cur' and r <= 10), '[]'::jsonb))
  );
end $$;
revoke all on function public.admin_payer_spread(integer, boolean) from public, anon, authenticated;
grant execute on function public.admin_payer_spread(integer, boolean) to authenticated;
