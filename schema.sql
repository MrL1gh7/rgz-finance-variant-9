CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS operations (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    sum NUMERIC(12, 2) NOT NULL CHECK (sum > 0),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type_operation VARCHAR(10) NOT NULL CHECK (type_operation IN ('income', 'expense')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_operations_user_date
    ON operations (user_id, date);

