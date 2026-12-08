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
- Reading a vote count, adding 1 in Python, and writing it back loses votes when two requests run at the same time; running `UPDATE items SET votes = votes + 1 WHERE id = ?` in SQLite keeps every vote.
- Checking `cursor.rowcount == 0` right after the `UPDATE` detects missing item IDs so the API can return `404` without an extra query.
- Updating the page from the server's JSON reply instead of counting clicks in JavaScript keeps the UI matched to the real database count.
- Votes stay saved across server restarts because each committed vote is stored in the `coffee.db` SQLite file on disk (with `timeout=10` and WAL mode helping concurrent requests wait cleanly instead of failing with lock errors).

## Credits
- Starter template, database seed schema, `check_votes.py`, coffee descriptions (`coffees.json`), and SVG coffee cup icons (`static/icons/`) provided by VirtualWorks Full Stack Development internship (Task 3).
