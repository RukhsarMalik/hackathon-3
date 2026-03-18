-- Struggle detection events for teacher alerts
CREATE TYPE struggle_type AS ENUM (
    'repeated_error',      -- same error 3+ times
    'timeout',             -- stuck > 10 minutes
    'low_quiz_score',      -- quiz < 50%
    'explicit',            -- "I don't understand"
    'execution_failures'   -- 5+ failed executions
);

CREATE TABLE IF NOT EXISTS struggles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_id INTEGER REFERENCES modules(id),
    type struggle_type NOT NULL,
    count INTEGER NOT NULL DEFAULT 1,
    context JSONB,          -- additional context (error message, quiz answers, etc.)
    alerted_at TIMESTAMP,   -- when teacher was notified
    resolved_at TIMESTAMP,
    detected_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_struggles_user ON struggles(user_id);
CREATE INDEX IF NOT EXISTS idx_struggles_type ON struggles(type);
CREATE INDEX IF NOT EXISTS idx_struggles_unresolved ON struggles(user_id) WHERE resolved_at IS NULL;
