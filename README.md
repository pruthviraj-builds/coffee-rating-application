# Coffee Rating

A full-stack coffee voting web application where every vote is atomically persisted in SQLite, sorted live by vote count, and highlighted for the current leader. Built for anyone running a quick team or café poll where fast repeated clicks must never drop votes.

![Coffee Rating Screenshot](screenshot.png)

## Built with
Python, Flask, SQLite, HTML, CSS, JavaScript (`fetch`)

## Run it on your computer
Requirements: Python 3.10 or newer.

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

macOS / Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Open http://127.0.0.1:5000

## API
| Method | Path | What it does |
|---|---|---|
| GET | `/` | Serves the Coffee Rating web page |
| GET | `/items` | Returns all coffees with their vote counts, sorted by highest votes first |
| POST | `/items/<id>/vote` | Atomically adds one vote and returns the saved item; returns `404` if the id does not exist |

## How I tested it
Start the server in one terminal, then run `python check_votes.py` in another terminal. Stop and restart the server, then run `python check_votes.py --after-restart`:

```text
$ python check_votes.py
PASS  GET /items answers 200 with a list
PASS  there are 4 to 6 items
PASS  every item has id, name and votes
PASS  POST /items/<id>/vote answers 200
PASS  the vote reply holds the saved count
...sending 100 votes at the same moment
PASS  all 100 fast votes were answered with 200
PASS  all 100 fast votes were counted
PASS  voting for an item that does not exist answers 404

Next: stop your server, start it again, then run:  python check_votes.py --after-restart

7 passed, 0 failed

$ python check_votes.py --after-restart
PASS  GET /items answers 200 with a list
PASS  the votes are the same after the restart

2 passed, 0 failed
```

I also ran `python check_votes.py --votes 300` (all 300 concurrent votes counted with 0 failures) and verified the UI in a real browser (clicking rapidly, sorting updates, `Leader` badge/highlight, reload persistence, and zero console/network errors).

## Project structure
```text
app.py            Flask server, SQLite initialization, and API routes
schema.sql        SQLite schema and initial 6-coffee seed data
requirements.txt  Python dependencies (flask>=3.0)
check_votes.py    Concurrency, 404, and restart persistence verification script
screenshot.png    Screenshot of the running application
static/
  index.html      Page layout
  app.js          Fetch API calls, sorting, leader highlighting, and DOM updates
  style.css       Responsive card and leader styling
  coffees.json    Coffee descriptions and icon paths
  icons/          SVG coffee cup icons
```

## What I learned
- Performing a read-modify-write (`SELECT` then `UPDATE`) in Python drops concurrent votes under parallel requests; using a single atomic SQL statement (`UPDATE items SET votes = votes + 1 WHERE id = ?`) serializes updates inside SQLite so no votes are lost.
- Checking `cursor.rowcount == 0` right after the `UPDATE` cleanly detects missing item IDs and returns `404` without an extra existence query.
- Updating UI state strictly from the server's JSON response (and guarding against out-of-order responses during rapid clicking) ensures the page always reflects the true persisted count.
- Enabling SQLite WAL mode alongside a `timeout=10` busy handler keeps concurrent reads and writes responsive while surviving server restarts cleanly.

## Credits
- Starter template, database seed schema, `check_votes.py`, coffee descriptions (`coffees.json`), and SVG coffee cup icons (`static/icons/`) provided by VirtualWorks Full Stack Development internship (Task 3).
