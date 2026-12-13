-- The admin's push about crashes goes on the rate, not on three since the last push (13.12.2026, Magnus' økt). In production
-- 30.11.-13.12.2026 there were 6 529 «Krasj» on 35 351 sessions, about 470 a day, so «3 krasj siden sist» held at nearly every run and
-- the push said nothing. Now err_alert tells of crashes only when the last hour had at least 5 and at least twice as many per hour of
-- play as the seven days before it (and at least one is new since the last push); the nødbrems already watches crashes per release.
-- An hour of play is a session's time between its start and its last beat inside the window (err_play_h), so the night, when few start
-- and the crashes come from sessions that started earlier, does not look like a spike. The sessions have no channel: the test
-- edition's crashes are measured against every session in the project (in the test project those are the test edition's).
-- New errors, the grave ones, the half hour and the test edition's night are as before (20261110190000_err_kanal_uptime.sql).
-- Same signature; only pg_cron calls it. Safe to run twice.

create or replace function public.err_play_h(a timestamptz, b timestamptz) returns numeric language sql stable security definer set search_path = public as $$
  select coalesce(sum(extract(epoch from least(s.last_beat, b) - greatest(s.started_at, a)) / 3600.0), 0)
    from sessions s where s.last_beat > a and s.started_at < b
$$;
revoke all on function public.err_play_h(timestamptz, timestamptz) from public, anon, authenticated;

-- (the clock as an argument, so the night can be tried; pg_cron calls it with none)
create or replace function public.err_alert(at timestamptz default now()) returns int
language plpgsql security definer set search_path = public as $$
declare
  c text; kid text; kat text;
  cur bigint; top bigint; last_at bigint; now_s bigint := extract(epoch from at)::bigint;
  nnew int; ncrash int; nbad int; lst text; bad text; body text; n int; total int := 0;
  h_crash int; w_crash int; h_play numeric; w_play numeric; spike boolean;
begin
  foreach c in array array['', 'test'] loop
    kid := 'err_alert_id' || case when c = '' then '' else '_' || c end;
    kat := 'err_alert_at' || case when c = '' then '' else '_' || c end;
    select max(id) into top from errors where coalesce(ch, '') = c;
    if top is null then continue; end if;
    select v into cur from push_state where k = kid;
    if cur is null then insert into push_state values (kid, top) on conflict (k) do nothing; continue; end if;   -- (the first look starts now)
    if top <= cur then continue; end if;
    if c = 'test' and err_night(at) then continue; end if;   -- (the cursor waits: told at seven)
    select v into last_at from push_state where k = kat;
    if last_at is not null and now_s - last_at < 1800 then continue; end if;

    -- (the watchdog's «kom tilbake» is never new by itself: it has where it was in it, and the hang it ends was told already)
    with b as (select e.msg, e.src from errors e where e.id > cur and e.id <= top and coalesce(e.ch, '') = c and e.msg not like 'Spillet hang i %kom tilbake%'),
         g as (select regexp_replace(b.msg, '\d+', '#', 'g') m, min(b.msg) msg, count(*) c from b group by 1),
         nw as (select g.* from g where not exists (select 1 from errors o where o.id <= cur and o.ts > now() - interval '60 days'
                                                      and regexp_replace(o.msg, '\d+', '#', 'g') = g.m))
    select (select count(*) from nw),
           (select string_agg('«' || left(x.msg, 70) || '»' || case when x.c > 1 then ' ×' || x.c else '' end, E'\n' order by x.c desc)
              from (select * from nw order by c desc limit 3) x)
      into nnew, lst;
    select count(*) filter (where e.src = 'crash'),
           count(*) filter (where e.grave),
           string_agg(distinct left(e.msg, 60), ' · ') filter (where e.grave)
      into ncrash, nbad, bad
      from (select o.src, o.msg, (o.src like 'fn:%' or o.msg like '3D svart skjerm%' or o.msg like 'Oppstarten står fast%' or o.msg like 'Lagringen feilet%'
                                  or (o.msg like 'Spillet hang i %' and o.msg not like '%kom tilbake%')) grave
              from errors o where o.id > cur and o.id <= top and coalesce(o.ch, '') = c) e;

    -- crashes per hour of play: the last hour against the seven days before it
    select count(*) filter (where e.ts > at - interval '1 hour'), count(*) filter (where e.ts <= at - interval '1 hour')
      into h_crash, w_crash
      from errors e where e.src = 'crash' and coalesce(e.ch, '') = c and e.ts > at - interval '7 days' and e.ts <= at;
    h_play := err_play_h(at - interval '1 hour', at);
    w_play := err_play_h(at - interval '7 days', at - interval '1 hour');
    spike := ncrash > 0 and h_crash >= 5 and h_crash * w_play >= 2 * w_crash * h_play;

    update push_state set v = top where k = kid;
    if nnew = 0 and not spike and nbad = 0 then continue; end if;

    body := concat_ws(E'\n',
      case when nnew > 0 then nnew || case when nnew = 1 then ' ny feil: ' else ' nye feil: ' end || lst end,
      case when spike then h_crash || ' krasj siste time: ' || round(100 * h_crash / greatest(h_play, 0.01)) || ' per 100 spilletimer'
                           || case when w_play > 0 then ', vanlig ' || round(100 * w_crash / w_play) else '' end end,
      case when nbad > 0 and nnew = 0 then 'Alvorlig: ' || bad end);
    insert into push_queue (player_id, send_at, tag, title, body, kind, expires_at)
      select p.id, now(), case when c = 'test' then 'dsb-err-test' else 'dsb-err' end,
             case when c = 'test' then '[test] Feil i spillet' else 'Feil i spillet' end, left(body, 240), 'srv', now() + interval '12 hours'
        from players p where p.game_admin and exists (select 1 from push_subs s where s.player_id = p.id);
    get diagnostics n = row_count;
    total := total + n;
    insert into push_state values (kat, now_s) on conflict (k) do update set v = excluded.v;
  end loop;
  return total;
end $$;
revoke all on function public.err_alert(timestamptz) from public, anon, authenticated;
