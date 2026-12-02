# Day 01: Web Security Fundamentals
**Date:** 1 Dec 2026 · **Time:** 60 min
**Video:** HTTP and web security basics: <paste title/URL>

**Plan:** HTTP and web architecture (20 min) · requests, responses, cookies and headers (15 min) · DevTools practice (15 min) · notes and questions (10 min)

## Learn (20 min)

### How a web application works
```
1. Browser / client      requests a page or API
2. HTTP / HTTPS request  method, headers, cookies, body
3. Web server / backend  Node.js + Express: routing, auth, business logic
4. Database              MongoDB, MySQL, PostgreSQL
5. HTTP response         status code, headers, content (HTML / JSON)
```
In my MERN stack: **React** (client, runs in the user's browser) → **Express** (server) → **MongoDB** (data). The key security rule:

> **Anything that comes from the client can be changed by the user.** URLs, form fields, headers, cookies, JSON bodies, hidden inputs, even React's "disabled" buttons. Security decisions must be made **on the server**.

### Client vs server
| | Client (frontend) | Server (backend) |
|---|---|---|
| Runs where | In the user's browser (or mobile app) | On infrastructure I control |
| Examples | React, HTML, CSS, JavaScript | Node.js, Express, database |
| Trusted? | **Never** | Yes, if configured and patched correctly |
| Good for | UX, validation for convenience | Authentication, authorization, validation, data access |

### HTTP request and response (Week 2 recap)
```
POST /api/login HTTP/1.1                 <- request line: method, path, version
Host: shop.example.test                  <- headers
Content-Type: application/json
Cookie: session=abc123
                                         <- blank line
{"username":"alice","password":"..."}    <- body
```
```
HTTP/1.1 200 OK                          <- status line
Content-Type: application/json
Set-Cookie: session=xyz; HttpOnly        <- response headers
                                         <- blank line
{"ok":true}                              <- body
```
| | Request | Response |
|---|---|---|
| Sent by | Client | Server |
| Contains | Method, path, headers, cookies, optional body | Status code, headers, optional body |
| Security view | Everything here is **attacker-controlled input** | Everything here may **leak information** |

**Methods:** GET (read), POST (create/submit), PUT/PATCH (update), DELETE (remove). GET must not change state, because it can be triggered by links and images.
**Status codes:** 2xx success, 3xx redirect, 4xx client error (401 not authenticated, 403 not authorized, 404 not found, 429 too many requests), 5xx server error.

### Cookies, sessions and headers
**Cookie:** a small piece of data the server asks the browser to store (`Set-Cookie`), which the browser then **sends automatically** with every request to that site.

| Cookie attribute | Purpose |
|---|---|
| `HttpOnly` | JavaScript can't read it (limits cookie theft via XSS) |
| `Secure` | Sent only over HTTPS |
| `SameSite=Strict/Lax` | Limits cross-site sending (helps stop CSRF) |
| `Path`, `Domain` | Which URLs and hosts receive it |
| `Max-Age` / `Expires` | Lifetime |

**Session:** server-side state for a logged-in user, identified by a **session ID** stored in a cookie. Whoever holds the session ID **is** that user. (Week 6, Day 6 recap.)

**Security headers**
| Header | What it does |
|---|---|
| `Content-Security-Policy` | Limits where scripts, styles and frames can load from (XSS defense in depth) |
| `Strict-Transport-Security` (HSTS) | Forces HTTPS for future visits |
| `X-Content-Type-Options: nosniff` | Stops MIME-type sniffing |
| `X-Frame-Options` / CSP `frame-ancestors` | Blocks clickjacking |
| `Referrer-Policy` | Controls how much URL info leaks |
| `Permissions-Policy` | Limits browser features (camera, geolocation) |
| `Access-Control-Allow-Origin` (CORS) | Which other origins may read responses |

**Same-origin policy and CORS:** a page from origin A can't read responses from origin B unless B allows it with CORS headers. CORS is a **browser** rule. It doesn't stop a script or Burp from calling an API directly, so it is **not** an authentication or authorization control. `Access-Control-Allow-Origin: *` with credentials, or reflecting any origin, is a common misconfiguration.

### Web application attack surface
Everywhere a user (or attacker) can send input or see output:
| Area | Examples in a MERN app |
|---|---|
| Inputs | Forms, query strings, JSON bodies, headers, cookies, file uploads |
| Authentication | Login, signup, password reset, OAuth, JWT, sessions |
| API endpoints | `/api/users/:id`, hidden or forgotten endpoints, admin routes |
| Client code | React bundles (source maps, API keys, hardcoded secrets), `localStorage` |
| Data layer | MongoDB queries built from request data |
| Third parties | npm dependencies, CDN scripts, analytics |
| Infrastructure | CORS config, headers, error pages, debug mode, `.env` files, exposed ports |

### OWASP Top 10 (the map for this week)
| Category (2021 names) | This week |
|---|---|
| A01 Broken Access Control | Day 5 |
| A02 Cryptographic Failures (sensitive data exposure) | Day 2, 5 |
| A03 Injection (SQLi, NoSQLi, XSS in older lists) | Day 3, 4 |
| A04 Insecure Design | Day 1, 7 |
| A05 Security Misconfiguration | Day 5 |
| A06 Vulnerable and Outdated Components | `npm audit` (Day 7) |
| A07 Identification and Authentication Failures | Day 2 |
| A08 Software and Data Integrity Failures | Day 5 |
| A09 Logging and Monitoring Failures | Day 7 |
| A10 SSRF | TryHackMe room |

OWASP has published a newer edition (the Top 10 2025). Numbering and names changed a little, so check `owasp.org/www-project-top-ten` when you cite one in a report.

## Practice (30 min)

### 1. DevTools on a normal site (observe only)
Open any site you use, press F12 → **Network**. Click one request and record:
| Item | Observation |
|---|---|
| Method and status | GET 200 OK |
| Request headers (Host, Cookie, User-Agent) | https://www.youtube.com/,Mozilla|
| Response headers (Content-Type, Set-Cookie, security headers) | Done |
| Cookies in Application → Cookies: name and flags | Done |

### 2. Local lab walkthrough
```
python3 vuln-lab/app.py --mode vulnerable --port 8081
python3 vuln-lab/app.py --mode secure --port 8082
```
Log in as `alice / alice123` on **both** and compare in DevTools:
| Item | Vulnerable (8081) | Secure (8082) |
|---|---|---|
| Set-Cookie flags | No | yes  |
| Response headers | Less info |More Info |
| Session id format | Plain text | encoded |

Then run the header checker and compare:
```
python3 scripts/header_check.py http://127.0.0.1:8081/
python3 scripts/header_check.py http://127.0.0.1:8082/
```

### 3. Your Day 1 assignment: answer without looking things up first
1. What is the difference between an HTTP request and an HTTP response?
   - My answer: An HTTP request is a message sent by a client, such as a browser, to a server asking for a resource or performing an action. An HTTP response is the message returned by the server containing a status code, headers, and sometimes a body with the requested data.
2. What is the purpose of cookies in a web application?
   - My answer: Cookies are small pieces of data stored in the user's browser by a website. They are used to maintain sessions, authenticate users, store preferences, and track certain user activities. Secure cookies can use flags such as HttpOnly, Secure, and SameSite to improve security.
3. What is the difference between frontend and backend?
   - My answer: The frontend is the client-side part of a web application that users interact with, including the UI, buttons, forms, and pages. The backend is the server-side part responsible for business logic, authentication, database operations, APIs, and processing requests.
4. Why is HTTPS important?
   - My answer: HTTPS encrypts communication between the client and server using TLS. It helps protect sensitive information from interception or modification during transmission and verifies the server's identity through its certificate.
5. What is a web application attack surface?
   - My answer: A web application attack surface is the collection of entry points, features, endpoints, inputs, services, and components that an attacker could potentially target. Examples include login forms, APIs, file uploads, cookies, URL parameters, and exposed server services. Identifying the attack surface helps security testers find potential vulnerabilities.

## Practical attack labs for today
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | [HTTP in Detail](https://tryhackme.com/room/httpindetail) | 🟢 FREE |
| TryHackMe | [How Websites Work](https://tryhackme.com/room/howwebsiteswork) | 🟢 FREE |
| TryHackMe | [Web Application Basics](https://tryhackme.com/room/webapplicationbasics) | 🟢 FREE |
| TryHackMe | [Walking An Application](https://tryhackme.com/room/walkinganapplication) | 🟢 FREE |
| TryHackMe | Web Security Essentials (search by name) | 🟢 FREE (in TryHackMe's 2026 free guide) |
| PortSwigger | Learning path "Web Security Academy" → *Information disclosure* basics | Free |
| Local lab | `vuln-lab` exercise 12 (headers and misconfiguration) | Free |

Premium rooms are not needed today. Pick **one** TryHackMe room and finish it.

## Notes (10 min)

### 1. The request flow in my own words

1.  A user interacts with the frontend, such as clicking a button or
    submitting a form.
2.  The browser sends an HTTP request to the backend API. The request
    may contain a URL, HTTP method, headers, cookies, query parameters,
    and a request body.
3.  The Express server receives the request and runs middleware, such as
    logging, authentication checks, validation, and authorization.
4.  The relevant route handler processes the request and may read from
    or write to the database.
5.  The server sends an HTTP response containing a status code, response
    headers, and usually a response body.
6.  The browser receives the response and the React frontend updates the
    interface.

**Important:** The frontend initiates requests and displays results, but
the backend must enforce security rules before performing sensitive
operations.

### 2. Why the server must never trust the client

The client runs on a device controlled by the user. An attacker can
modify browser requests, change JavaScript, bypass frontend validation,
edit cookies or local storage, and send requests directly to the API
using tools such as Burp Suite or curl.

Therefore, the server must independently: - Validate all incoming data,
including type, format, length, and allowed values. - Authenticate the
user instead of trusting a user ID supplied by the browser. - Check
authorization for every protected action and resource. - Use
parameterized database operations or safe ORM methods to reduce
injection risks. - Apply sensible limits and handle unexpected input
safely.

**Example:** Hiding an Admin button in React does not prevent a user
from calling an admin API endpoint directly. Express must check the
user's role on the server before allowing the action.

### 3. Three things in my React/Express projects that belong to the attack surface

1.  **Authentication and session endpoints** -- Login, registration,
    password reset, refresh-token, and logout routes. Risks include weak
    authentication, session mishandling, and account enumeration.
2.  **API endpoints and user-controlled input** -- Express routes that
    accept request bodies, URL parameters, query strings, or uploaded
    files. Risks include broken access control, injection, and
    inadequate input validation.
3.  **Frontend-to-backend data and configuration** -- Cookies, browser
    storage, API requests, exposed client-side configuration, and CORS
    settings. Risks include sensitive data exposure, insecure cookie
    settings, and misconfigured access controls.

*Project-specific examples to inspect:* In a Trello-style app, check
board/task endpoints, role-based routes for Admin/Member/Viewer, and
authentication/session handling. A user should only be able to access or
modify boards and tasks they are authorized to use.

------------------------------------------------------------------------

## Self-check

### 1. What does `HttpOnly` protect against? What does `SameSite` protect against?

-   **`HttpOnly`:** Prevents JavaScript running in the browser from
    reading the cookie through APIs such as `document.cookie`. This
    reduces the chance of an XSS flaw stealing a session cookie
    directly. It does not prevent XSS itself or stop the browser from
    sending the cookie with eligible requests.
-   **`SameSite`:** Controls whether the browser sends a cookie with
    cross-site requests. It can reduce the risk of cross-site request
    forgery (CSRF), especially when set to `Lax` or `Strict`. It is not
    a complete replacement for CSRF tokens and other appropriate
    protections.

### 2. Why isn't CORS a security control against attackers?

CORS is a browser-enforced mechanism that controls whether JavaScript on
one origin can read responses from another origin. It is not an
authentication or authorization system. Attackers can send requests
using tools such as curl, scripts, or Burp Suite, which are not
constrained by browser CORS enforcement in the same way.

The server must still authenticate users, authorize actions, validate
input, and protect against CSRF where relevant. CORS should be
configured narrowly, but it does not make an API safe by itself.

### 3. Name three things the client controls that an attacker can change.

1.  **Request data:** Form fields, JSON body values, query parameters,
    URL paths, and HTTP methods.
2.  **Request metadata:** Headers, cookies, and values such as `Origin`
    or `Referer` (which must not be treated as proof of identity or
    permission).
3.  **Browser-side state and code:** Local storage, session storage,
    client-side JavaScript, and UI state.

**Key takeaway:** Treat everything received from the client as
untrusted. Enforce validation, authentication, and authorization on the
server.

## Mistake I fixed / still confusing
-
