# Day 2: Authentication and Session Security
**Date:** ____ · **Time:** 60 min
**Video:** Session and JWT security: <paste title/URL>

## Learn (20 min)

### Authentication vs authorization
| | Authentication (AuthN) | Authorization (AuthZ) |
|---|---|---|
| Question | Who are you? | What are you allowed to do? |
| Typical failure | Weak login, stolen session | IDOR, missing role check (Day 5) |
| HTTP code | 401 | 403 |

### Login security
**Common login flaws and fixes**
| Flaw | Why it's bad | Fix |
|---|---|---|
| No brute-force protection | Unlimited password guessing, credential stuffing | Rate limiting, lockout or delay, CAPTCHA, MFA |
| **Username enumeration** ("Unknown user" vs "Wrong password"; different timing) | Attackers learn valid accounts | One generic message, same response time and status |
| Weak password policy | Easily guessed passwords | Length (12+), check against breached lists, no composition-only rules |
| Passwords in logs, URLs or GET requests | Leaks | POST only, never log secrets |
| No HTTPS | Credentials sniffed (Week 2 and 8) | HTTPS everywhere + HSTS |
| Insecure password reset (guessable tokens, no expiry, tells if email exists) | Account takeover | Long random one-time tokens, short expiry, generic messages |
| Default or hardcoded credentials | Instant takeover | Remove, force change |

### Password storage (Week 6 recap)
- **Never** store plaintext or fast hashes (MD5, SHA-256 alone).
- Use a **slow, salted, adaptive** hash: **bcrypt**, **scrypt**, **Argon2id** or PBKDF2.
- Salt is unique per password and stored with the hash.
- Compare in constant time (the library does this).
```js
const bcrypt = require('bcrypt');
const hash = await bcrypt.hash(password, 12);          // store this, not the password
const ok   = await bcrypt.compare(password, user.hash); // login check
```
(Compare with `vuln-lab/app.py`: vulnerable mode stores plaintext, secure mode stores salted PBKDF2.)

### Session IDs and cookies
After login, the server issues a **session ID**, and the browser sends it on every request. If an attacker gets it, they **are** the user.
| Requirement | Why |
|---|---|
| Long and random (CSPRNG, 128+ bits) | Can't be guessed (`sess-1001`, `sess-1002` is a flaw) |
| `HttpOnly` | JavaScript (XSS) can't read it |
| `Secure` | HTTPS only |
| `SameSite=Strict` or `Lax` | Reduces CSRF |
| **New ID after login** | Prevents session fixation |
| Idle and absolute timeout, destroyed on logout | Limits stolen-session lifetime |
| Server-side invalidation | Logout really logs out |
```js
res.cookie('session', token, {
  httpOnly: true, secure: true, sameSite: 'strict', maxAge: 30 * 60 * 1000,
});
```

### JWT security basics
A **JSON Web Token** is `header.payload.signature`, Base64URL-encoded (Week 6, Day 6).
- The payload is **encoded, not encrypted**. Anyone can read it. Never put secrets in it.
- The signature stops tampering **if the server verifies it correctly**.

| JWT pitfall | Impact | Fix |
|---|---|---|
| Accepting `alg: none` or trusting the header's algorithm | Forged tokens | Pin the algorithm on verify |
| Weak or guessable signing secret (HS256) | Attacker signs their own tokens | Long random secret in env, or use RS256/ES256 |
| No expiry (`exp`) or very long life | Stolen token works forever | Short access tokens (minutes) + refresh tokens |
| Trusting claims like `role` from a token you didn't verify | Privilege escalation | Verify, and re-check permissions server-side |
| Token in `localStorage` | Readable by any XSS | `HttpOnly` cookie (or accept the XSS risk knowingly) |
| No revocation | Can't log out or ban | Short life, deny-list, token versioning |
```js
const jwt = require('jsonwebtoken');
const token = jwt.sign({ sub: user.id, role: user.role }, process.env.JWT_SECRET,
                       { algorithm: 'HS256', expiresIn: '15m' });
const claims = jwt.verify(token, process.env.JWT_SECRET, { algorithms: ['HS256'] });
```

### MFA
Add a second factor: TOTP app, hardware key (FIDO2/WebAuthn, strongest and phishing-resistant), push, or SMS (weakest, SIM-swap risk). Offer MFA at least for admins and sensitive actions.

### Vulnerability cards
**Card: Weak authentication / brute force**
| Field | Details |
|---|---|
| How it works | Attacker repeatedly submits guessed or leaked credentials |
| Root cause | No rate limiting or lockout, weak passwords, no MFA |
| Impact | Account takeover (Confidentiality) |
| Identify (lab) | Submit many failed logins: no throttling or lockout? Messages reveal valid users? |
| Remediation | Rate limit, MFA, generic errors, breached-password check, monitoring |
| Evidence | |

**Card: Session management flaws**
| Field | Details |
|---|---|
| How it works | Attacker predicts, steals or fixes a session ID |
| Root cause | Predictable IDs, missing cookie flags, no regeneration or timeout |
| Impact | Session hijacking, impersonation |
| Identify (lab) | Compare IDs across logins, inspect `Set-Cookie`, check if the ID changes at login and logout |
| Remediation | Random IDs, HttpOnly/Secure/SameSite, regenerate on login, timeouts |
| Evidence | |

**Card: JWT misconfiguration**
| Field | Details |
|---|---|
| How it works | Weak verification or secrets allow forged or reused tokens |
| Root cause | Unpinned algorithm, weak secret, no expiry |
| Impact | Authentication bypass, privilege escalation |
| Identify (lab) | Decode the token, read claims and `alg` and `exp`, test behaviour with a modified token in a lab |
| Remediation | Pin algorithm, strong secret, short expiry, server-side checks |
| Evidence | |

## Practice (30 min)

### 1. Local lab: authentication exercises (vuln-lab 2, 3, 4, 5)
With `vuln-lab` vulnerable on 8081 and secure on 8082:
| Test | Vulnerable | Secure |
|---|---|---|
| Message for a real user + wrong password vs a fake user | | |
| Session id format after two logins | | |
| Cookie flags in DevTools | | |
| Behaviour after 6 wrong passwords for `bob` | | |
In Burp (or DevTools → Network) find the `POST /login` request and read the response and `Set-Cookie`.

### 2. Decode a sample JWT (lab only)
Use a sample token from a training site (never a real one):
```python
import base64, json
def b64url(part): return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))
header, payload, signature = "<h>.<p>.<s>".split(".")
print(json.loads(b64url(header)), json.loads(b64url(payload)))
```
What claims are inside? Is there an `exp`? Which algorithm?

### 3. Fix on paper
Rewrite `login()` from `vuln-lab/app.py` as an Express route using `bcrypt`, a generic error, rate limiting and a secure cookie (see [resources/mern-secure-coding.md](resources/mern-secure-coding.md)).

## Practical attack labs for today
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | Authentication Bypass (search by name) | 🟡 CHECK (free in the Sept 2026 community roadmap, premium in older lists) |
| TryHackMe | [Hydra](https://tryhackme.com/room/hydra) (brute-forcing logins, own lab only) | 🟢 FREE |
| TryHackMe | [Crack the Hash](https://tryhackme.com/room/crackthehash) (why weak hashes fail) | 🟢 FREE |
| TryHackMe | [Encryption - Crypto 101](https://tryhackme.com/room/encryptioncrypto101) | 🟢 FREE |
| TryHackMe | Enumeration & Brute Force | 🟡 CHECK (sources disagree) |
| TryHackMe | Broken Authentication (2025 module) | 🔴 PREMIUM → free alternative: **PortSwigger "Authentication" and "JWT" labs** |
| PortSwigger | Authentication labs (username enumeration, 2FA, password reset) | Free |
| PortSwigger | JWT labs | Free |
| Local lab | `vuln-lab` exercises 2, 3, 4, 5 | Free |

## Notes (10 min)
- Why must login errors be generic:
- Cookie vs JWT, one advantage and one risk each:
- How I would store passwords in Node:

## Self-check
1. Why does a session ID need to be unpredictable?
2. Why is `localStorage` risky for tokens?
3. What does it mean that a JWT payload isn't encrypted?
4. Which hash would you choose for passwords, and why not SHA-256?

## Mistake I fixed / still confusing
-
