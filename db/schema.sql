-- Jarvis shared brain — run this in Supabase SQL Editor (one time).
-- Tables every agent reads/writes.

create table if not exists content_queue (
  id          bigint generated always as identity primary key,
  topic       text not null,
  platform    text,                       -- linkedin | x | tiktok | instagram
  draft       text,
  status      text default 'idea',        -- idea | drafted | scheduled | posted
  scheduled_for timestamptz,
  created_at  timestamptz default now()
);

create table if not exists posts_log (
  id          bigint generated always as identity primary key,
  platform    text,
  content     text,
  ayrshare_id text,
  post_url    text,
  status      text,                       -- success | error | scheduled
  posted_at   timestamptz default now()
);

create table if not exists contacts (
  id          bigint generated always as identity primary key,
  name        text,
  handle      text,
  email       text,
  org         text,
  stage       text default 'new',         -- new | contacted | replied | won | lost
  notes       text,
  created_at  timestamptz default now()
);

create table if not exists outreach_log (
  id            bigint generated always as identity primary key,
  contact_id    bigint references contacts(id),
  channel       text,                     -- email | linkedin | x
  message       text,
  direction     text default 'out',       -- out | in
  next_followup date,
  created_at    timestamptz default now()
);

create table if not exists research_notes (
  id          bigint generated always as identity primary key,
  topic       text,
  summary     text,
  source_url  text,
  tags        text,
  created_at  timestamptz default now()
);

-- keep-alive: one row a daily cron updates so the free project never pauses
create table if not exists keepalive (
  id          int primary key default 1,
  last_ping   timestamptz default now()
);
insert into keepalive (id, last_ping) values (1, now())
  on conflict (id) do nothing;
