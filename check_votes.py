"""Checks your Coffee Rating API (Task 3). Needs only Python.

    python check_votes.py                     sends 100 votes at the same moment to the first item
    python check_votes.py --votes 300
    python check_votes.py --after-restart     after you restart your server
    python check_votes.py --base http://127.0.0.1:5001"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000"
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")

PASSED = FAILED = TIPS = 0


def call(method, path, body=None, raw=None, timeout=15):
    """Sends one request. Returns (status, parsed JSON or None). HTTP errors are returned, not raised."""
    data, headers = None, {}
    if raw is not None:
        data, headers = raw.encode("utf-8"), {"Content-Type": "application/json"}
    elif body is not None:
        data, headers = json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            status, text = res.status, res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        status, text = err.code, err.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as err:
        print(f"Cannot reach {BASE} ({err}).")
        print("Start your server first, or give its address: --base http://127.0.0.1:5001")
        sys.exit(2)
    try:
        return status, json.loads(text)
    except ValueError:
        return status, None


def as_list(data, key):
    """Accepts a JSON list, or an object that holds the list under key."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get(key), list):
        return data[key]
    return None


def check(name, ok, detail=""):
    global PASSED, FAILED
    if ok:
        PASSED += 1
        print(f"PASS  {name}")
    else:
        FAILED += 1
        print(f"FAIL  {name}" + (f"  -> {detail}" if detail else ""))


def tip(name, ok, detail=""):
    """Good practice that the task does not strictly require: shown, but not counted as a failure."""
    global TIPS
    if ok:
        print(f"PASS  {name}")
    else:
        TIPS += 1
        print(f"TIP   {name}" + (f"  -> {detail}" if detail else ""))


def summary():
    print()
    print(f"{PASSED} passed, {FAILED} failed" + (f", {TIPS} tips" if TIPS else ""))
    sys.exit(1 if FAILED else 0)


from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MARKER = Path(__file__).with_name(".votes_check_marker")
VOTES = 100
if "--votes" in sys.argv:
    VOTES = int(sys.argv[sys.argv.index("--votes") + 1])


def items():
    status, data = call("GET", "/items")
    return status, as_list(data, "items")


def counts(lst):
    return {str(i["id"]): i["votes"] for i in lst or [] if isinstance(i, dict) and "id" in i and "votes" in i}


def main():
    status, lst = items()
    check("GET /items answers 200 with a list", status == 200 and lst is not None, f"status {status}")
    if not lst:
        summary()
    if "--after-restart" in sys.argv:
        if not MARKER.exists():
            sys.exit("Run python check_votes.py first (without --after-restart).")
        before = json.loads(MARKER.read_text(encoding="utf-8"))
        check("the votes are the same after the restart", counts(lst) == before, f"before {before}, now {counts(lst)}")
        summary()
    check("there are 4 to 6 items", 4 <= len(lst) <= 6, f"found {len(lst)}")
    check("every item has id, name and votes", all(isinstance(i, dict) and {"id", "name", "votes"} <= set(i) for i in lst))
    first = lst[0]
    start = first["votes"]
    status, data = call("POST", f"/items/{first['id']}/vote")
    check("POST /items/<id>/vote answers 200", status == 200, f"got {status}")
    tip("the vote reply holds the saved count", isinstance(data, dict) and data.get("votes") == start + 1, f"got {data}")

    print(f"...sending {VOTES} votes at the same moment")
    with ThreadPoolExecutor(max_workers=16) as pool:
        statuses = list(pool.map(lambda _: call("POST", f"/items/{first['id']}/vote")[0], range(VOTES)))
    ok = sum(1 for s in statuses if s == 200)
    check(f"all {VOTES} fast votes were answered with 200", ok == VOTES, f"{ok} answered 200; others: {sorted(set(statuses))}")
    _, lst2 = items()
    now = counts(lst2).get(str(first["id"]))
    check(f"all {VOTES} fast votes were counted", now == start + 1 + VOTES,
          f"expected {start + 1 + VOTES}, the server has {now}: use one UPDATE ... SET votes = votes + 1 (atomic_updates.md)")
    status, _ = call("POST", "/items/999999/vote")
    check("voting for an item that does not exist answers 404", status == 404, f"got {status}")
    MARKER.write_text(json.dumps(counts(lst2)), encoding="utf-8")
    print()
    print("Next: stop your server, start it again, then run:  python check_votes.py --after-restart")
    summary()


main()
