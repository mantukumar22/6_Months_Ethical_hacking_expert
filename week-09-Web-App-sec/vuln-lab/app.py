#!/usr/bin/env python3
"""Mini Web App: a deliberately vulnerable TRAINING app (and its fixed twin).

Run (always bound to 127.0.0.1 only):
  python3 vuln-lab/app.py --mode vulnerable --port 8081
  python3 vuln-lab/app.py --mode secure     --port 8082

WARNING: vulnerable mode contains real security flaws ON PURPOSE.
Never expose it to a network, never deploy it, never reuse its code.
Standard library only (http.server + sqlite3). Data lives in memory.

Demo accounts: alice/alice123, bob/bob123, admin/admin-secret
"""
import argparse
import hashlib
import hmac
import html
import secrets
import sqlite3
import sys
from http import cookies
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

MODE = "vulnerable"
CONN = None
SESSIONS = {}          # token -> {"uid": int, "username": str, "role": str, "csrf": str}
COUNTER = [1000]       # used for predictable session ids in vulnerable mode
FAILS = {}             # username -> failed attempts (secure mode lockout)
MAX_FAILS = 5
ITERATIONS = 100_000


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    salt_hex, digest_hex = stored.split("$")
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), ITERATIONS)
    return hmac.compare_digest(candidate.hex(), digest_hex)


def init_db():
    global CONN
    CONN = sqlite3.connect(":memory:", check_same_thread=False)
    CONN.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT, email TEXT)")
    CONN.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT, body TEXT)")
    CONN.execute("CREATE TABLE comments (id INTEGER PRIMARY KEY, author TEXT, text TEXT)")
    users = [
        (1, "alice", "alice123", "user", "alice@example.test"),
        (2, "bob", "bob123", "user", "bob@example.test"),
        (3, "admin", "admin-secret", "admin", "admin@example.test"),
    ]
    for uid, name, pw, role, email in users:
        stored = pw if MODE == "vulnerable" else hash_password(pw)   # plaintext in vulnerable mode
        CONN.execute("INSERT INTO users VALUES (?,?,?,?,?)", (uid, name, stored, role, email))
    CONN.executemany("INSERT INTO notes VALUES (?,?,?,?)", [
        (1, 1, "Alice shopping list", "milk, eggs, bread"),
        (2, 2, "Bob private note", "Bob's secret: the wifi password is hunter2"),
        (3, 3, "Admin note", "Admin only: backup key is TRAINING-ONLY-123"),
    ])
    CONN.commit()


def page(title, body, user=None):
    who = f"Logged in as <b>{html.escape(user['username'])}</b> ({html.escape(user['role'])}) | <a href='/logout'>logout</a>" if user else "Not logged in | <a href='/login'>login</a>"
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title></head><body>"
            f"<h2>Mini Web App [{MODE.upper()} mode]</h2><p>{who}</p>"
            "<p><a href='/'>home</a> | <a href='/search?q=hello'>search</a> | <a href='/comments'>comments</a> | "
            "<a href='/my-notes'>my notes</a> | <a href='/profile'>profile</a> | <a href='/admin'>admin</a> | <a href='/dom'>dom</a></p><hr>"
            f"{body}</body></html>")


class Handler(BaseHTTPRequestHandler):
    def version_string(self):
        return f"{self.server_version} {self.sys_version}" if MODE == "vulnerable" else "web"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (MODE, fmt % args))

    # ---------- helpers ----------
    def cookies(self):
        jar = cookies.SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie", ""))
        except cookies.CookieError:
            pass
        return {k: v.value for k, v in jar.items()}

    def session(self):
        return SESSIONS.get(self.cookies().get("session", ""))

    def send(self, status, body="", ctype="text/html; charset=utf-8", extra=None):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        if MODE == "secure":
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
        for key, value in (extra or []):
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, extra=None):
        self.send(302, "", extra=[("Location", location)] + (extra or []))

    def form(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(min(length, 10_000)).decode(errors="replace")
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

    def esc(self, text):
        """Output encoding: ONLY applied in secure mode."""
        return html.escape(text) if MODE == "secure" else text

    # ---------- GET ----------
    def do_GET(self):
        url = urlparse(self.path)
        path, query = url.path, parse_qs(url.query)
        user = self.session()

        if path == "/":
            self.send(200, page("Home", "<p>Training app for the Week 9 web security lab.</p>", user))
        elif path == "/login":
            self.send(200, page("Login", LOGIN_FORM, user))
        elif path == "/logout":
            token = self.cookies().get("session")
            SESSIONS.pop(token, None)
            self.redirect("/", [("Set-Cookie", "session=; Max-Age=0; Path=/"), ("Set-Cookie", "role=; Max-Age=0; Path=/")])
        elif path == "/search":
            q = query.get("q", [""])[0]
            self.send(200, page("Search", f"<p>You searched for: {self.esc(q)}</p>", user))
        elif path == "/comments":
            rows = CONN.execute("SELECT author, text FROM comments ORDER BY id").fetchall()
            items = "".join(f"<li><b>{self.esc(a)}</b>: {self.esc(t)}</li>" for a, t in rows) or "<li>(none yet)</li>"
            form = "<form method='POST' action='/comments'><input name='text'><button>Post</button></form>"
            self.send(200, page("Comments", f"<ul>{items}</ul>{form}", user))
        elif path == "/my-notes":
            if not user:
                return self.redirect("/login")
            rows = CONN.execute("SELECT id, title FROM notes WHERE owner_id=?", (user["uid"],)).fetchall()
            items = "".join(f"<li><a href='/notes/{i}'>{html.escape(t)}</a> (id {i})</li>" for i, t in rows)
            self.send(200, page("My notes", f"<ul>{items}</ul>", user))
        elif path.startswith("/notes/"):
            self.note(path.rsplit("/", 1)[-1], user)
        elif path == "/profile":
            if not user:
                return self.redirect("/login")
            email = CONN.execute("SELECT email FROM users WHERE id=?", (user["uid"],)).fetchone()[0]
            token = f"<input type='hidden' name='csrf' value='{user['csrf']}'>" if MODE == "secure" else ""
            form = f"<form method='POST' action='/profile/email'>{token}<input name='email'><button>Change email</button></form>"
            self.send(200, page("Profile", f"<p>Email: {html.escape(email)}</p>{form}", user))
        elif path == "/admin":
            self.admin(user)
        elif path == "/dom":
            self.send(200, page("DOM", "<div id='out'>(nothing yet)</div><p>Try adding #something to the URL.</p><script src='/dom.js'></script>", user))
        elif path == "/dom.js":
            js = ("var h = decodeURIComponent(location.hash.slice(1));\n"
                  + ("document.getElementById('out').innerHTML = h;\n" if MODE == "vulnerable"
                     else "document.getElementById('out').textContent = h;\n"))
            self.send(200, js, "application/javascript")
        else:
            self.send(404, page("Not found", "<p>404</p>", user))

    def note(self, raw_id, user):
        if not user:
            return self.redirect("/login")
        if not raw_id.isdigit():
            return self.send(400, page("Bad request", "<p>Invalid id</p>", user))
        row = CONN.execute("SELECT id, owner_id, title, body FROM notes WHERE id=?", (int(raw_id),)).fetchone()
        if not row:
            return self.send(404, page("Not found", "<p>No such note</p>", user))
        if MODE == "secure" and row[1] != user["uid"] and user["role"] != "admin":
            return self.send(403, page("Forbidden", "<p>Not your note</p>", user))
        # vulnerable mode: any logged-in user can read any note id (IDOR / BOLA)
        self.send(200, page(row[2], f"<h3>{html.escape(row[2])}</h3><p>{html.escape(row[3])}</p>", user))

    def admin(self, user):
        if MODE == "vulnerable":
            allowed = self.cookies().get("role") == "admin"        # trusts a client-controlled cookie
        else:
            allowed = bool(user) and user["role"] == "admin"         # server-side check
        if not allowed:
            return self.send(403, page("Admin", "<p>Access denied</p>", user))
        users = CONN.execute("SELECT id, username, role, email FROM users").fetchall()
        rows = "".join(f"<tr><td>{i}</td><td>{html.escape(n)}</td><td>{r}</td><td>{html.escape(e)}</td></tr>" for i, n, r, e in users)
        self.send(200, page("Admin", f"<h3>ADMIN PANEL</h3><table border=1>{rows}</table>", user))

    # ---------- POST ----------
    def do_POST(self):
        path = urlparse(self.path).path
        user = self.session()
        data = self.form()

        if path == "/login":
            self.login(data.get("username", ""), data.get("password", ""))
        elif path == "/comments":
            author = user["username"] if user else "anonymous"
            CONN.execute("INSERT INTO comments (author, text) VALUES (?,?)", (author, data.get("text", "")[:500]))
            CONN.commit()
            self.redirect("/comments")
        elif path == "/profile/email":
            if not user:
                return self.redirect("/login")
            if MODE == "secure" and not hmac.compare_digest(data.get("csrf", ""), user["csrf"]):
                return self.send(403, page("Forbidden", "<p>Invalid CSRF token</p>", user))
            CONN.execute("UPDATE users SET email=? WHERE id=?", (data.get("email", "")[:100], user["uid"]))
            CONN.commit()
            self.redirect("/profile")
        else:
            self.send(404, page("Not found", "<p>404</p>", user))

    def login(self, username, password):
        if MODE == "vulnerable":
            # FLAW: string-built SQL (SQL injection), plaintext passwords,
            # verbose errors, username enumeration, predictable session id.
            sql = f"SELECT id, username, role FROM users WHERE username='{username}' AND password='{password}'"
            try:
                row = CONN.execute(sql).fetchone()
            except sqlite3.Error as error:
                return self.send(500, page("Error", f"<pre>SQL error: {html.escape(str(error))}\nQuery: {html.escape(sql)}</pre>"))
            if not row:
                known = CONN.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone()
                msg = "Wrong password for that user" if known else "Unknown username"
                return self.send(200, page("Login", f"<p style='color:red'>{msg}</p>{LOGIN_FORM}"))
            COUNTER[0] += 1
            token = f"sess-{COUNTER[0]}"
            SESSIONS[token] = {"uid": row[0], "username": row[1], "role": row[2], "csrf": ""}
            return self.redirect("/", [("Set-Cookie", f"session={token}; Path=/"), ("Set-Cookie", f"role={row[2]}; Path=/")])

        # secure mode: parameterized query, hashed passwords, generic error, lockout, random id
        if FAILS.get(username, 0) >= MAX_FAILS:
            return self.send(429, page("Locked", "<p>Too many attempts. Try again later.</p>"))
        row = CONN.execute("SELECT id, username, role, password FROM users WHERE username=?", (username,)).fetchone()
        if not row or not verify_password(password, row[3]):
            FAILS[username] = FAILS.get(username, 0) + 1
            return self.send(401, page("Login", f"<p style='color:red'>Invalid credentials</p>{LOGIN_FORM}"))
        FAILS.pop(username, None)
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = {"uid": row[0], "username": row[1], "role": row[2], "csrf": secrets.token_urlsafe(24)}
        self.redirect("/", [("Set-Cookie", f"session={token}; Path=/; HttpOnly; SameSite=Strict")])


LOGIN_FORM = ("<form method='POST' action='/login'>Username <input name='username'> "
              "Password <input name='password' type='password'> <button>Login</button></form>")


def main():
    global MODE
    parser = argparse.ArgumentParser(description="Deliberately vulnerable training app (localhost only)")
    parser.add_argument("--mode", choices=["vulnerable", "secure"], default="vulnerable")
    parser.add_argument("--port", type=int, default=8081)
    args = parser.parse_args()
    MODE = args.mode
    init_db()
    server = HTTPServer(("127.0.0.1", args.port), Handler)    # loopback only, by design
    print(f"[{MODE}] listening on http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    if MODE == "vulnerable":
        print("WARNING: intentionally vulnerable. Localhost only. Never expose or deploy this.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
