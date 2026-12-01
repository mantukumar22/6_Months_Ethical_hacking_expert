# vuln-lab: a vulnerable app and its fixed twin

A tiny web app (Python standard library only) that runs in two modes:

| Mode | Port (suggested) | What it is |
|---|---|---|
| `vulnerable` | 8081 | Has real flaws **on purpose**, so I can find and exploit them in a safe place |
| `secure` | 8082 | The **same app with every flaw fixed**, to compare behaviour and read the diff |

> **Safety:** it binds to `127.0.0.1` only (the code refuses anything else). Never expose it, deploy it, or reuse its code. Data is in memory and resets on restart. Use only your own browser and Burp against it.

## Run
```
python3 vuln-lab/app.py --mode vulnerable --port 8081
python3 vuln-lab/app.py --mode secure     --port 8082
python3 vuln-lab/selftest.py       # starts both itself and checks every flaw and fix
```
Accounts: `alice / alice123` · `bob / bob123` · `admin / admin-secret`.
Open `http://127.0.0.1:8081` in the browser. To use Burp, set the browser or Burp's built-in browser to proxy through Burp.

## Method for every exercise
1. **Observe** the normal behaviour (DevTools or Burp).
2. **Identify** the flaw (what looks wrong?).
3. **Confirm** it in vulnerable mode.
4. **Find the root cause** by reading the matching code in `app.py` (search for `MODE ==`).
5. **Repeat in secure mode** and note what blocks it.
6. **Write a vulnerability card** ([../vulnerability-template.md](../vulnerability-template.md)).

## Exercises
| # | Flaw | Where | Day | What to try (vulnerable mode) | What fixes it (secure mode) |
|---|---|---|---|---|---|
| 1 | **SQL injection** (login bypass) | `POST /login` | 3 | Log in as `admin' --` with any password. Also try a lone `'` and read the verbose error | Parameterized query, hashed passwords, generic error |
| 2 | **Username enumeration** | `POST /login` | 2 | Compare the messages for a real user and a fake user | Same message for both |
| 3 | **Predictable session ids** | cookie `session` | 2 | Log in twice and compare tokens (`sess-1001`, `sess-1002`) | `secrets.token_urlsafe(32)` |
| 4 | **Weak cookie flags** | `Set-Cookie` | 2, 5 | Inspect cookies in DevTools: no HttpOnly, no SameSite | `HttpOnly; SameSite=Strict` |
| 5 | **No brute-force protection** | `POST /login` | 2 | Many wrong guesses are accepted, with no limit | Lockout after 5 failures (HTTP 429) |
| 6 | **Reflected XSS** | `GET /search?q=` | 4 | Put a harmless marker like `<b>test</b>` in `q` and view the source, then `<script>alert(1)</script>` | `html.escape` output encoding + CSP |
| 7 | **Stored XSS** | `/comments` | 4 | Post a comment with an HTML tag and reload | Output encoding on every render |
| 8 | **DOM XSS** | `/dom#...` | 4 | Add `#<b>hi</b>` to `/dom` and look at how `dom.js` writes it | `textContent` instead of `innerHTML` |
| 9 | **IDOR / BOLA** | `/notes/<id>` | 5 | Log in as alice, open `/my-notes`, then change the id in the URL to `2` | Ownership check, 403 |
| 10 | **Broken access control (client-side trust)** | `/admin` | 5 | Visit `/admin` without logging in but with a cookie `role=admin` (set it in DevTools) | Server-side role check from the session |
| 11 | **CSRF** | `POST /profile/email` | 5 | Notice the form has no token. Submit it from a page you host on a different local port | CSRF token + `SameSite=Strict` |
| 12 | **Security misconfiguration** | headers, errors | 1, 5 | Run `python3 scripts/header_check.py http://127.0.0.1:8081/` and read the errors | Security headers, generic errors, no version banner |
| 13 | **Sensitive data exposure** | the database | 5 | Read `init_db()`: plaintext passwords in vulnerable mode | PBKDF2 hashes with salt |

> The vulnerable-mode exercises are meant to be solved by **looking and thinking**. Hints: Burp's Proxy history shows every request. Change one thing at a time. If stuck, read the code for that route.

## Stretch ideas
- Add a new flaw (for example open redirect or missing rate limit) and its fix. Writing the flaw is the best way to learn the root cause.
- Rewrite the secure version of one route in Express with `helmet`, `express-rate-limit`, `bcrypt` and parameterized queries (see [../resources/mern-secure-coding.md](../resources/mern-secure-coding.md)).
- Write a script (Week 4 skills) that logs in and checks whether `/notes/1..3` are readable by alice.
