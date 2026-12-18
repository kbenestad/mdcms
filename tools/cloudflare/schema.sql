-- D1 table for tools/cloudflare/functions/mdcms-log.js
CREATE TABLE IF NOT EXISTS pageviews (
  id       INTEGER PRIMARY KEY,
  time     TEXT NOT NULL,
  site     TEXT NOT NULL,
  page     TEXT NOT NULL,
  folder   TEXT NOT NULL,
  section  TEXT NOT NULL,
  category TEXT NOT NULL,
  session  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS pageviews_time ON pageviews (time);
