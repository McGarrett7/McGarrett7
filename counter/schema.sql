-- Starts from the last count of komarev.com. Running this file again keeps the current count.
CREATE TABLE IF NOT EXISTS counter (id INTEGER PRIMARY KEY CHECK (id = 1), views INTEGER NOT NULL);
INSERT OR IGNORE INTO counter (id, views) VALUES (1, 2129);
