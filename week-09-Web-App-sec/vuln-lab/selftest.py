#!/usr/bin/env python3
"""Checks that the training app behaves as expected in each mode.

  python3 vuln-lab/selftest.py            # starts both servers itself and tests them
It talks only to 127.0.0.1. Use it to confirm the lab works, and to see the
vulnerable and fixed behaviour side by side.
"""
import http.client
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlencode

APP = Path(__file__).with_name("app.py")
PORTS = {"vulnerable": 8081, "secure": 8082}


def request(port, method, path, body=None, cookie=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {}
    if cookie:
        headers["Cookie"] = cookie
    payload = None
    if body is not None:
        payload = urlencode(body)
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    conn.request(method, path, payload, headers)
    resp = conn.getresponse()
    text = resp.read().decode(errors="replace")
    set_cookies = [v for k, v in resp.getheaders() if k.lower() == "set-cookie"]
    hdrs = {k.lower(): v for k, v in resp.getheaders()}
    conn.close()
    return resp.status, hdrs, set_cookies, text


def login(port, user, password):
    status, _, set_cookies, _ = request(port, "POST", "/login", {"username": user, "password": password})
    jar = "; ".join(c.split(";")[0] for c in set_cookies if not c.split(";")[0].endswith("="))
    return status, jar, set_cookies


def run_checks(mode):
    port = PORTS[mode]
    vuln = mode == "vulnerable"
    results = []

    def check(name, flaw_present, expect_flaw):
        ok = flaw_present == expect_flaw
        label = "flaw present" if flaw_present else "blocked"
        results.append((ok, f"{name}: {label}"))

    # 1. SQL injection login bypass
    status, jar, _ = login(port, "admin' --", "anything")
    check("SQL injection login bypass", status == 302 and "session=" in jar, vuln)

    # 2. Reflected XSS
    _, _, _, body = request(port, "GET", "/search?q=" + "%3Cscript%3Ealert(1)%3C/script%3E")
    check("Reflected XSS (raw <script> in response)", "<script>alert(1)</script>" in body, vuln)

    # 3. Stored XSS
    request(port, "POST", "/comments", {"text": "<img src=x onerror=alert(1)>"})
    _, _, _, body = request(port, "GET", "/comments")
    check("Stored XSS (raw <img onerror> stored and served)", "<img src=x onerror=alert(1)>" in body, vuln)

    # 4. IDOR: alice reads bob's note (id 2)
    _, jar, _ = login(port, "alice", "alice123")
    status, _, _, body = request(port, "GET", "/notes/2", cookie=jar)
    check("IDOR (alice reads bob's note)", status == 200 and "hunter2" in body, vuln)

    # 5. Broken access control: admin page via client-controlled cookie
    status, _, _, body = request(port, "GET", "/admin", cookie="role=admin")
    check("Broken access control (/admin via role cookie)", status == 200 and "ADMIN PANEL" in body, vuln)

    # 6. CSRF: change email without a token
    status, _, _, _ = request(port, "POST", "/profile/email", {"email": "evil@example.test"}, cookie=jar)
    check("CSRF (state change without token)", status == 302, vuln)

    # 7. Cookie flags
    _, _, set_cookies, _ = request(port, "POST", "/login", {"username": "bob", "password": "bob123"})
    flags_missing = not any("httponly" in c.lower() for c in set_cookies)
    check("Session cookie missing HttpOnly", flags_missing, vuln)

    # 8. Predictable session ids
    tokens = []
    for _ in range(2):
        _, _, cs = login(port, "bob", "bob123")
        for c in cs:
            if c.startswith("session="):
                tokens.append(c.split(";")[0].split("=")[1])
    check("Predictable session ids (sess-N)", all(re.fullmatch(r"sess-\d+", t) for t in tokens), vuln)

    # 9. Security headers
    _, hdrs, _, _ = request(port, "GET", "/")
    check("No Content-Security-Policy header", "content-security-policy" not in hdrs, vuln)

    # 10. Username enumeration
    _, _, _, b1 = request(port, "POST", "/login", {"username": "alice", "password": "wrong"})
    _, _, _, b2 = request(port, "POST", "/login", {"username": "nobody", "password": "wrong"})
    check("Username enumeration (different messages)", ("Wrong password" in b1) and ("Unknown username" in b2), vuln)

    return results


def main():
    procs = []
    try:
        for mode, port in PORTS.items():
            procs.append(subprocess.Popen([sys.executable, str(APP), "--mode", mode, "--port", str(port)],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        time.sleep(1.2)
        failures = 0
        for mode in PORTS:
            print(f"\n=== {mode.upper()} mode (expect flaws: {mode == 'vulnerable'}) ===")
            for ok, text in run_checks(mode):
                print(("  PASS  " if ok else "  FAIL  ") + text)
                failures += 0 if ok else 1
        print("\nAll checks behaved as expected." if not failures else f"\n{failures} unexpected result(s).")
        return 1 if failures else 0
    finally:
        for p in procs:
            p.terminate()


if __name__ == "__main__":
    sys.exit(main())
