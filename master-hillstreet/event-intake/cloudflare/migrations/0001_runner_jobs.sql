CREATE TABLE runner_jobs (
  delivery_id TEXT PRIMARY KEY NOT NULL,
  project TEXT NOT NULL,
  revision TEXT NOT NULL,
  received_at INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'queued' CHECK (status = 'queued'),
  UNIQUE (project, revision)
);

CREATE INDEX runner_jobs_project_received ON runner_jobs (project, received_at);
