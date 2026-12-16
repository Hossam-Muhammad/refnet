import sqlite3, time
from pathlib import Path

DB = Path(__file__).parent / "data.db"


def cx():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c


def init():
    with cx() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS numbers(
            phone TEXT PRIMARY KEY, provider TEXT, state TEXT DEFAULT 'new',
            tries INTEGER DEFAULT 0, ts INTEGER);
        CREATE TABLE IF NOT EXISTS accounts(
            phone TEXT PRIMARY KEY, username TEXT, session TEXT,
            state TEXT, detail TEXT, ts INTEGER);
        CREATE TABLE IF NOT EXISTS providers(name TEXT PRIMARY KEY, ok INTEGER DEFAULT 0, fail INTEGER DEFAULT 0);
        """)


def add_numbers(provider, phones):
    n = 0
    with cx() as c:
        for p in phones:
            try:
                c.execute("INSERT INTO numbers(phone,provider,ts) VALUES(?,?,?)", (p, provider, int(time.time())))
                n += 1
            except sqlite3.IntegrityError:
                pass
    return n


def queue(limit):
    with cx() as c:
        rows = c.execute(
            "SELECT phone,provider FROM numbers WHERE state='new' AND tries<2 ORDER BY ts LIMIT ?",
            (limit,)).fetchall()
        for r in rows:
            c.execute("UPDATE numbers SET state='taken', tries=tries+1 WHERE phone=?", (r["phone"],))
    return rows


def mark(phone, state):
    with cx() as c:
        c.execute("UPDATE numbers SET state=? WHERE phone=?", (state, phone))


def save_account(phone, username, session, state, detail=""):
    with cx() as c:
        c.execute("INSERT OR REPLACE INTO accounts(phone,username,session,state,detail,ts) VALUES(?,?,?,?,?,?)",
                  (phone, username, session, state, detail, int(time.time())))


def bump(provider, ok):
    with cx() as c:
        c.execute(f"UPDATE providers SET {('ok' if ok else 'fail')}={('ok' if ok else 'fail')}+1 WHERE name=?", (provider,))
        c.execute("INSERT OR IGNORE INTO providers(name) VALUES(?)", (provider,))


def stats():
    with cx() as c:
        q = lambda s: c.execute(s).fetchone()[0]
        return {
            "new": q("SELECT COUNT(*) FROM numbers WHERE state='new'"),
            "taken": q("SELECT COUNT(*) FROM numbers WHERE state='taken'"),
            "done": q("SELECT COUNT(*) FROM accounts WHERE state='credited'"),
            "pending": q("SELECT COUNT(*) FROM accounts WHERE state='pending'"),
            "failed": q("SELECT COUNT(*) FROM accounts WHERE state NOT IN ('credited','pending')"),
        }