# Day 5: Access Control and Other Web Vulnerabilities
**Date:** ____ · **Time:** 60 min
**Video:** IDOR, access control and CSRF: <paste title/URL>

## Learn (20 min)

### Broken access control
The server fails to enforce **what a user is allowed to do**. It is the **#1 category in the OWASP Top 10 (2021)**.
| Kind | Meaning | Example |
|---|---|---|
| **Horizontal** | Access another user's data at the same privilege level | Alice reads Bob's note |
| **Vertical** | A normal user performs admin actions | A user opens `/admin` |
| **Forced browsing** | Reaching pages not linked in the UI | `/admin`, `/backup`, `/api/internal` |
| **Client-side trust** | Server believes a cookie, hidden field or JWT claim the user can edit | `role=admin` cookie |
| **Method / path tricks** | Controls applied to one method or path form only | `GET` blocked but `POST` allowed |

**Principles of the fix**
- **Deny by default**: every route requires an explicit rule.
- Check **authentication and authorization on the server, on every request**.
- Derive the user from the **session or verified token**, never from request fields.
- Check **ownership** of each object.
- Log access-control failures.

### IDOR / Broken Object Level Authorization (BOLA)
**Insecure Direct Object Reference:** the app exposes an identifier (`/notes/2`, `?userId=17`, `{"orderId":991}`) and doesn't verify that the logged-in user may access that object. In APIs this is **BOLA**, the top API risk.

```js
// VULNERABLE: any logged-in user can read any note
app.get('/notes/:id', auth, async (req, res) => {
  res.json(await Note.findById(req.params.id));
});

// FIXED: ownership is part of the query
app.get('/notes/:id', auth, async (req, res) => {
  const note = await Note.findOne({ _id: req.params.id, owner: req.user.id });
  if (!note) return res.sendStatus(404);
  res.json(note);
});
```
Random IDs (UUIDs, ObjectIds) make guessing harder, but they are **not** access control.

```js
// Role check middleware (vertical access control)
const requireRole = (role) => (req, res, next) =>
  req.user?.role === role ? next() : res.sendStatus(403);
app.get('/admin', auth, requireRole('admin'), adminHandler);
```

### CSRF (Cross-Site Request Forgery)
Browsers **attach cookies automatically**, even to requests started by another site. If a state-changing endpoint relies only on the cookie, a malicious page can make the victim's browser send it.

```
Victim logged in to bank.test  ->  visits evil page  ->  evil page auto-submits
a form to bank.test/transfer  ->  browser attaches the bank cookie  ->  money moves
```
**Needs:** a cookie-authenticated, state-changing request that an attacker can predict.
**Defenses**
| Defense | Notes |
|---|---|
| `SameSite=Lax` or `Strict` cookies | Strong, modern default, not a complete replacement for tokens |
| **CSRF token** (synchronizer or double-submit) | Unpredictable per-session value required on every state-changing request |
| Check `Origin` / `Referer` | Extra layer |
| Require re-authentication for sensitive actions | |
| Don't change state with `GET` | |
| JSON APIs with bearer tokens in headers | Not auto-attached, so CSRF doesn't apply the same way |
Note: the old `csurf` package for Express is deprecated, so use a maintained alternative or implement the pattern and `SameSite` correctly.

### Security misconfiguration
| Misconfiguration | Fix |
|---|---|
| Default credentials, sample apps left installed | Remove, change |
| Verbose errors and stack traces | Generic errors, log details server-side |
| Debug mode in production (`NODE_ENV` not `production`) | Production config |
| Missing security headers (Day 1) | `helmet` |
| Directory listing, exposed `.git`, `.env`, backups, source maps | Block, don't deploy |
| Overly open CORS (`*`, reflecting origins with credentials) | Allowlist origins |
| Unneeded HTTP methods, open admin interfaces | Disable, restrict by network |
| Out-of-date dependencies (`npm audit`) | Patch regularly |
| Cloud storage left public (Week 7) | Block public access |

### Sensitive data exposure (cryptographic failures)
| Problem | Fix |
|---|---|
| No HTTPS or weak TLS | HTTPS + HSTS (Week 6) |
| Plaintext or weakly hashed passwords | bcrypt/argon2 (Day 2) |
| API returns too much (`passwordHash`, internal ids, tokens) | Return only needed fields (DTOs, `select`) |
| Secrets in code, Git, front-end bundles or logs | Environment variables, secrets manager, scanners |
| Sensitive data in URLs (logged, cached, in Referer) | Put it in the body or headers |
| Caching private responses | `Cache-Control: no-store` |

### File upload security
Uploads are risky: attackers upload scripts, oversized files or disguised files.
| Control | Detail |
|---|---|
| Allowlist **extensions and MIME**, and verify content (magic bytes), not only the name | |
| **Rename** files with random names | No attacker-chosen paths (prevents path traversal) |
| Store **outside the web root** (or in object storage) and serve through a handler | Uploaded files must never execute |
| Limit **size and count** | Avoids storage and DoS abuse |
| Set `Content-Type` and `X-Content-Type-Options: nosniff`, serve downloads with `Content-Disposition` | |
| Scan for malware where appropriate | |
| Don't trust images: re-encode them | Strips hidden payloads |
```js
const upload = multer({
  dest: '/var/uploads',                       // outside the public folder
  limits: { fileSize: 2 * 1024 * 1024 },
  fileFilter: (req, file, cb) => cb(null, ['image/png', 'image/jpeg'].includes(file.mimetype)),
});
```
(Still verify content server-side. The MIME type from the client can be faked.)

### Vulnerability cards
**Card: IDOR / BOLA**
| Field | Details |
|---|---|
| How it works | Changing an ID returns another user's object |
| Root cause | No per-object ownership check |
| Impact | Mass data exposure or modification (C, I) |
| Identify (lab) | Log in as user A, note an object id, request ids that belong to user B (two test accounts) |
| Remediation | Check ownership on every request, deny by default |
| Evidence | |

**Card: Broken access control**
| Field | Details |
|---|---|
| How it works | Restricted functions reachable by lower-privileged users |
| Root cause | Missing or client-side authorization checks |
| Impact | Privilege escalation, full admin takeover |
| Identify (lab) | Compare what each role can request. Try admin URLs and methods as a normal user, modify role cookies or claims |
| Remediation | Server-side role checks, centralised policy, deny by default |
| Evidence | |

**Card: CSRF**
| Field | Details |
|---|---|
| How it works | Victim's browser sends a forged state-changing request with their cookie |
| Root cause | No unpredictable token, cookies without `SameSite` |
| Impact | Unwanted actions as the victim (change email or password, transfers) |
| Identify (lab) | Check state-changing requests for a token and for `SameSite` on the cookie |
| Remediation | CSRF tokens, `SameSite`, Origin checks, re-auth |
| Evidence | |

**Card: Security misconfiguration / data exposure / file upload**
(Copy [vulnerability-template.md](vulnerability-template.md) for each finding you document.)

## Practice (30 min)

### 1. Local lab (vuln-lab exercises 9, 10, 11, 12, 13)
| Test | Vulnerable (8081) | Secure (8082) |
|---|---|---|
| Alice opens `/my-notes`, then `/notes/2` (Bob's note) | | |
| `/admin` with only a `role=admin` cookie set in DevTools (not logged in) | | |
| Does the profile form contain a CSRF token? Submit it with a missing or wrong token | | |
| `python3 scripts/header_check.py <url>`: findings | | |
| Passwords in the database: plaintext or hashed? (read `init_db()`) | | |

For CSRF: create a plain HTML file with a form posting to `http://127.0.0.1:8081/profile/email`, serve it from a **different local port** (`python3 -m http.server 9000`), log in to the lab in the same browser and submit it. Then try against 8082.

### 2. Self-test
```
python3 vuln-lab/selftest.py
```

### 3. Review your own app
In a project of yours, list every route and answer: who may call it? Where is that checked? What happens if I change the id?
| Route | Intended user | Check present? |
|---|---|---|
| | | |

## Practical attack labs for today
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | IDOR (search by name) | 🟡 CHECK (free in the Sept 2026 community roadmap, premium in older lists) |
| TryHackMe | IDOR - Santa's Little IDOR (search by name) | 🟢 FREE (listed in a recent community roadmap) |
| TryHackMe | [OWASP Broken Access Control](https://tryhackme.com/room/owaspbrokenaccesscontrol) | 🟢 FREE |
| TryHackMe | [CSRF](https://tryhackme.com/room/csrfV2) | 🟢 FREE |
| TryHackMe | [SSRF](https://tryhackme.com/room/ssrfhr) | 🟢 FREE |
| TryHackMe | [File Inclusion](https://tryhackme.com/room/filepathtraversal) (path traversal) | 🟢 FREE |
| TryHackMe | [Vulnversity](https://tryhackme.com/room/vulnversity) (file upload bypass, own lab) | 🟢 FREE |
| TryHackMe | [RootMe](https://tryhackme.com/room/rrootme) (upload bypass) | 🟢 FREE |
| TryHackMe | XXE Injection, Insecure Deserialization, Race Conditions, API Testing | 🔴 PREMIUM → free alternative: PortSwigger labs on the same topics |
| PortSwigger | Access control, CSRF, File upload, SSRF, Information disclosure labs | Free |
| Local lab | `vuln-lab` exercises 9 to 13 | Free |

Do **Broken Access Control + CSRF** today, then one PortSwigger access-control lab.

## Notes (10 min)
- IDOR in one sentence, with an example from an app I could build:
- Why SameSite alone doesn't replace CSRF tokens:
- Three upload controls I'd add to an Express app:

## Self-check
1. Why are random IDs not access control?
2. What's the difference between horizontal and vertical access control failures?
3. Why do cookies make CSRF possible?
4. Why must file uploads be stored outside the web root?

## Mistake I fixed / still confusing
-
