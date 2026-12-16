-- FS6: one six-hour window for both counts. tech_view groups and limits error kinds
-- and counts sessions over whole days. No messages, player data or client access.
create or replace function public.agent_watch() returns jsonb
language sql stable security invoker set search_path = '' as $$
  select jsonb_build_object(
    'sessions', (select count(*) from public.sessions where started_at >= now() - interval '6 hours' and started_at < now()),
    'errors', (select count(*) from public.errors where ts >= now() - interval '6 hours' and ts < now()))
$$;
revoke all on function public.agent_watch() from public, anon, authenticated;
grant execute on function public.agent_watch() to service_role;
