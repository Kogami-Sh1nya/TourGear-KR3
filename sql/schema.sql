PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS equipment (
 id INTEGER PRIMARY KEY,
 name TEXT NOT NULL CHECK(length(trim(name)) > 0),
 inventory_code TEXT NOT NULL UNIQUE,
 weight_grams INTEGER NOT NULL CHECK(weight_grams > 0),
 daily_price INTEGER NOT NULL CHECK(daily_price >= 0),
 is_usable INTEGER NOT NULL DEFAULT 1 CHECK(is_usable IN (0,1))
);
CREATE TABLE IF NOT EXISTS tourists (
 id INTEGER PRIMARY KEY,
 name TEXT NOT NULL CHECK(length(trim(name)) > 0),
 email TEXT NOT NULL UNIQUE COLLATE NOCASE
);
CREATE TABLE IF NOT EXISTS loans (
 id INTEGER PRIMARY KEY,
 equipment_id INTEGER NOT NULL REFERENCES equipment(id) ON DELETE RESTRICT,
 tourist_id INTEGER NOT NULL REFERENCES tourists(id) ON DELETE RESTRICT,
 loan_date TEXT NOT NULL CHECK(length(loan_date) = 10),
 status TEXT NOT NULL DEFAULT 'active'
  CHECK(status IN ('active','cancelled','completed'))
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_active_equipment_day
 ON loans(equipment_id, loan_date) WHERE status = 'active';
CREATE INDEX IF NOT EXISTS idx_loans_date ON loans(loan_date);
