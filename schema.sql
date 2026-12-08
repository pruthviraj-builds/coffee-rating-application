-- Coffee Rating database. app.py runs this file at every start; it is safe to run many times.
CREATE TABLE IF NOT EXISTS items (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL UNIQUE,
    votes INTEGER NOT NULL DEFAULT 0 CHECK (votes >= 0)
);

-- INSERT OR IGNORE skips a coffee that is already there (name is UNIQUE), so restarts add no copies.
INSERT OR IGNORE INTO items (name) VALUES ('Filter Kaapi');
INSERT OR IGNORE INTO items (name) VALUES ('Espresso');
INSERT OR IGNORE INTO items (name) VALUES ('Cappuccino');
INSERT OR IGNORE INTO items (name) VALUES ('Cold Brew');
INSERT OR IGNORE INTO items (name) VALUES ('Cafe Mocha');
INSERT OR IGNORE INTO items (name) VALUES ('Iced Latte');
