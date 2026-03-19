-- Student topic mastery scores
CREATE TABLE IF NOT EXISTS progress (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_id INTEGER NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
    mastery_score NUMERIC(5,2) NOT NULL DEFAULT 0 CHECK (mastery_score >= 0 AND mastery_score <= 100),
    exercise_score NUMERIC(5,2) DEFAULT 0,  -- 40% weight
    quiz_score NUMERIC(5,2) DEFAULT 0,       -- 30% weight
    code_quality_score NUMERIC(5,2) DEFAULT 0, -- 20% weight
    streak_score NUMERIC(5,2) DEFAULT 0,     -- 10% weight
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, module_id)
);

CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id);
CREATE INDEX IF NOT EXISTS idx_progress_module ON progress(module_id);
CREATE INDEX IF NOT EXISTS idx_progress_mastery ON progress(mastery_score);
