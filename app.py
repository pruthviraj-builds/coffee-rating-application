"""Coffee Rating web application using Flask and SQLite."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request

HERE = Path(__file__).parent
DB_PATH = Path(os.environ.get("COFFEE_DB", HERE / "coffee.db"))

app = Flask(__name__)


def get_db():
    """Open a SQLite connection with Row mapping and a 10-second busy timeout."""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the items table and seed initial coffees if not already present."""
    schema = (HERE / "schema.sql").read_text(encoding="utf-8")
    with closing(get_db()) as conn, conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.executescript(schema)


@app.get("/")
def home():
    """Serve the Coffee Rating frontend page."""
    return app.send_static_file("index.html")


@app.get("/items")
def list_items():
    """Return every coffee item sorted by highest votes first, then by name."""
    with closing(get_db()) as conn:
        rows = conn.execute(
            "SELECT id, name, votes FROM items ORDER BY votes DESC, name ASC"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/items/<int:item_id>/vote")
def vote(item_id):
    """Atomically increment an item's vote count in SQL and return the updated item."""
    with closing(get_db()) as conn, conn:
        cur = conn.execute(
            "UPDATE items SET votes = votes + 1 WHERE id = ?",
            (item_id,),
        )
        if cur.rowcount == 0:
            return jsonify({"error": f"Item {item_id} not found"}), 404
        row = conn.execute(
            "SELECT id, name, votes FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()
        item = dict(row)
    return jsonify(item)


@app.errorhandler(404)
def handle_not_found(err):
    """Return JSON 404 responses for unknown API endpoints under /items."""
    if request.path.startswith("/items"):
        return jsonify({"error": "Item not found"}), 404
    return err


init_db()

if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0") != "0"
    app.run(debug=debug, port=int(os.environ.get("PORT", "5000")))
