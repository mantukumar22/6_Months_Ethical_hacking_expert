# Week 9: Interview Questions
Answer each **out loud first**, then write 3 to 5 sentences with an example. The hints show what to cover, not the answers.

## Fundamentals

### 1. How does a web application work?
*Cover:* browser sends an HTTP request, the server runs application logic and queries the database, then returns a response. Front end vs back end, stateless HTTP, cookies and sessions to remember users.

**My answer:**

### 2. What is the difference between HTTP and HTTPS?
*Cover:* clear text vs TLS, confidentiality, integrity, server authentication, what is still visible, HSTS.

**My answer:**

### 3. What is the difference between a client and a server?
*Cover:* the client requests (browser, mobile app), the server responds. Where logic runs, and why you never trust the client for security decisions.

**My answer:**

### 4. What are cookies and sessions?
*Cover:* cookie = small data the browser stores and sends. Session = server-side state identified by a session ID in a cookie. Flags: HttpOnly, Secure, SameSite.

**My answer:**

## Vulnerabilities

### 5. What is SQL Injection?
*Cover:* untrusted input changes a query's structure, impact (read, modify, bypass login), root cause, parameterized queries, least-privilege DB accounts.

**My answer:**

### 6. What is XSS and what are its types?
*Cover:* attacker script runs in a victim's browser. Reflected, stored, DOM-based. Output encoding, CSP, HttpOnly cookies.

**My answer:**

### 7. What is IDOR?
*Cover:* direct object reference (an ID) with no ownership check, example `/notes/2`, impact, fix with server-side authorization on every request.

**My answer:**

### 8. What is broken access control?
*Cover:* users act outside their permissions, horizontal vs vertical, forced browsing, trusting client-side data, deny by default.

**My answer:**

### 9. What is CSRF?
*Cover:* a logged-in browser is tricked into sending a state-changing request. Why cookies are sent automatically, CSRF tokens, SameSite cookies, checking Origin.

**My answer:**

### 10. What is security misconfiguration?
*Cover:* default credentials, verbose errors, missing headers, debug mode, open CORS, unnecessary services. Detect with scanners and review, fix with hardening baselines.

**My answer:**

## Security and testing

### 11. What is Burp Suite used for?
*Cover:* an intercepting proxy. Proxy, Repeater, Intruder, Decoder, Target. What you do with it, and the authorization requirement.

**My answer:**

### 12. What is the difference between authentication and authorization?
*Cover:* who you are vs what you may do, order, 401 vs 403, an example of each failing.

**My answer:**

### 13. How do you secure a login system?
*Cover:* hashed and salted passwords (bcrypt/argon2), generic errors, rate limiting or lockout, MFA, secure session cookies, HTTPS, breached-password checks, logging.

**My answer:**

### 14. How do you prevent SQL Injection?
*Cover:* parameterized queries or prepared statements, ORMs used correctly, input validation, least privilege, no verbose errors, WAF as a backup. Mention NoSQL operator injection for MongoDB.

**My answer:**

### 15. How do you report a vulnerability to a developer?
*Cover:* clear title, severity, affected URL and parameter, **steps to reproduce**, evidence (redacted), impact in business terms, suggested fix, respectful tone, responsible disclosure and scope.

**My answer:**

---
## Self-assessment
| Questions | Confident (Y/N) | Needs review |
|---|---|---|
| 1-4 | | |
| 5-7 | | |
| 8-10 | | |
| 11-15 | | |
