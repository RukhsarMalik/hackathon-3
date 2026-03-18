-- Code submissions and quiz answers
CREATE TYPE submission_type AS ENUM ('code', 'quiz');
CREATE TYPE submission_status AS ENUM ('pending', 'passed', 'failed', 'error');

CREATE TABLE IF NOT EXISTS submissions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_id INTEGER REFERENCES modules(id),
    type submission_type NOT NULL DEFAULT 'code',
    code TEXT,
    result JSONB,
    status submission_status NOT NULL DEFAULT 'pending',
    execution_time_ms INTEGER,
    submitted_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_submissions_user ON submissions(user_id);
CREATE INDEX IF NOT EXISTS idx_submissions_module ON submissions(module_id);
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);
