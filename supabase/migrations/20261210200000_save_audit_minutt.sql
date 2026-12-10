-- The save audit every minute (#511): a round is now bounded by about a second of reading (supabase/functions/save-audit, auditRound),
-- where it read for up to 40 s and was stopped by the runtime's CPU limit in 109 of 156 rounds a day. Shorter rounds, so more of them:
-- what one round leaves, the next takes a minute later. The job as 20261130150000_bokrevisjon.sql made it, with only the schedule changed.
do $$ begin
  perform cron.unschedule('dsb-save-audit');
exception when others then null; end $$;
do $$ begin
  perform cron.schedule('dsb-save-audit', '* * * * *', $c$ select net.http_post(url := 'https://xcqbqzrsgycpeoyclakm.supabase.co/functions/v1/save-audit', headers := '{"Content-Type": "application/json"}'::jsonb, body := '{}'::jsonb); $c$);
exception when others then raise notice 'pg_cron or pg_net is not enabled: the save audit is not scheduled';
end $$;
