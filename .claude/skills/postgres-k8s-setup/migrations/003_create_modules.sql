-- Python curriculum modules and topics
CREATE TABLE IF NOT EXISTS modules (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    order_num INTEGER NOT NULL,
    topics JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_modules_order ON modules(order_num);

-- Seed initial LearnFlow curriculum
INSERT INTO modules (title, order_num, topics) VALUES
  ('Basics', 1, '["Variables", "Data Types", "Input/Output", "Operators", "Type Conversion"]'),
  ('Control Flow', 2, '["if/elif/else", "For Loops", "While Loops", "Break/Continue"]'),
  ('Data Structures', 3, '["Lists", "Tuples", "Dictionaries", "Sets"]'),
  ('Functions', 4, '["Defining Functions", "Parameters", "Return Values", "Scope"]'),
  ('OOP', 5, '["Classes & Objects", "Attributes & Methods", "Inheritance", "Encapsulation"]'),
  ('Files', 6, '["Reading/Writing Files", "CSV Processing", "JSON Handling"]'),
  ('Errors', 7, '["Try/Except", "Exception Types", "Custom Exceptions", "Debugging"]'),
  ('Libraries', 8, '["Installing Packages", "Working with APIs", "Virtual Environments"]')
ON CONFLICT DO NOTHING;
