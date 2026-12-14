-- «Slett kontoen» timed out for any player with more than a handful of sessions (Ranndolf 14.12.2026: nine tries, each «delete_me2
-- canceling statement due to statement timeout»; the authenticated role's limit is 8 s). Deleting the player cascades to sessions, and each
-- session cascades to events by session_id, which had no index: one sequential scan of all events (2.5 M rows) per session.
-- Built by hand in production on 14.12.2026 with «create index concurrently», so this is a no-op there; only an addition; safe to run
-- again. (Not «concurrently» here: the migrations run in a transaction; building it holds back new events for a moment.)
create index if not exists events_session on public.events (session_id);
