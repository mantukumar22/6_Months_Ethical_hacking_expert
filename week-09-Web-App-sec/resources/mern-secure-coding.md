# Securing the MERN stack: quick reference
Code snippets show the idea. Check each package's current documentation before using it, and adapt to your project.

## Express baseline
```js
const express = require('express');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');

const app = express();
app.disable('x-powered-by');                 // don't advertise the framework
app.use(helmet());                           // security headers (CSP, nosniff, frameguard, ...)
app.use(express.json({ limit: '100kb' }));   // limit body size

app.use('/api/login', rateLimit({ windowMs: 15 * 60 * 1000, max: 10 }));   // slow brute force
```

## Authentication and sessions
```js
// Passwords
const hash = await bcrypt.hash(password, 12);
const ok = await bcrypt.compare(password, user.passwordHash);

// Generic error: same message and status for unknown user and wrong password
if (!user || !ok) return res.status(401).json({ error: 'Invalid credentials' });

// Session cookie
res.cookie('session', token, { httpOnly: true, secure: true, sameSite: 'strict', maxAge: 30 * 60 * 1000 });

// JWT: pin the algorithm, short expiry, secret from env
jwt.sign({ sub: user.id }, process.env.JWT_SECRET, { algorithm: 'HS256', expiresIn: '15m' });
jwt.verify(token, process.env.JWT_SECRET, { algorithms: ['HS256'] });
```
Generate secrets with a CSPRNG (`crypto.randomBytes(32).toString('hex')`) and keep them in environment variables or a secrets manager, never in Git.

## Injection (MongoDB / SQL / shell)
```js
// Validate shape and types
const { z } = require('zod');
const body = z.object({ username: z.string().max(50), password: z.string().max(100) }).parse(req.body);

// Mongoose: reject operator objects in filters
mongoose.set('sanitizeFilter', true);
// or: app.use(require('express-mongo-sanitize')());

// SQL: parameterized
await pool.query('SELECT * FROM users WHERE email = $1', [email]);

// Shell: no string concatenation
execFile('ping', ['-c', '1', host]);   // after validating host with net.isIP()
```

## Access control
```js
const auth = (req, res, next) => req.user ? next() : res.sendStatus(401);
const requireRole = (role) => (req, res, next) => req.user?.role === role ? next() : res.sendStatus(403);

// Ownership inside the query (prevents IDOR)
const doc = await Note.findOne({ _id: req.params.id, owner: req.user.id });
if (!doc) return res.sendStatus(404);

// Return only needed fields
const user = await User.findById(id).select('name email -_id');
```
Deny by default: add `auth` to the router, and open specific public routes deliberately.

## CORS and CSRF
```js
const cors = require('cors');
app.use(cors({ origin: ['https://app.example.com'], credentials: true }));   // allowlist, never '*' with credentials
```
- Cookie-based sessions: `SameSite=Strict` or `Lax` + a CSRF token for state-changing routes. Check `Origin`.
- `csurf` is deprecated: use a maintained library or implement the synchronizer/double-submit pattern.
- Bearer-token APIs (token in the `Authorization` header) aren't affected by CSRF in the same way, but then protect the token from XSS.

## React
```jsx
// Safe: React escapes this
<p>{comment.text}</p>

// Risky: only with a sanitizer
import DOMPurify from 'dompurify';
<div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(html) }} />

// Allowlist URL schemes
const safeUrl = /^https?:\/\//i.test(url) ? url : '#';
<a href={safeUrl}>link</a>
```
Don't put session tokens in `localStorage`. Don't ship secrets or API keys in the bundle: **anything in React code is public**. Disable production source maps if they reveal sensitive logic.

## Files
```js
const multer = require('multer');
const upload = multer({
  dest: '/var/uploads',                                  // outside public folder
  limits: { fileSize: 2 * 1024 * 1024, files: 1 },
  fileFilter: (req, file, cb) => cb(null, ['image/png', 'image/jpeg'].includes(file.mimetype)),
});
```
Rename files, verify content (magic bytes), serve with `nosniff`.

## Dependencies, config and logging
- `npm audit`, lockfiles, update regularly, review new packages (typosquatting).
- `NODE_ENV=production`. Generic error responses, with details only in server logs.
- Never log passwords, tokens or full request bodies.
- `.env` in `.gitignore`. Scan the repo with a secrets scanner (gitleaks).
- Log failed logins, access-control denials and validation failures, and alert on spikes.

## Checklist before you ship
- [ ] helmet + CSP
- [ ] Rate limiting on auth and expensive routes
- [ ] Input validation on every body, query and param
- [ ] Parameterized queries / sanitized filters
- [ ] Ownership and role checks on every route
- [ ] Secure cookies, short-lived tokens
- [ ] CORS allowlist
- [ ] Hashed passwords (bcrypt/argon2)
- [ ] `npm audit` clean or reviewed
- [ ] No secrets in Git or in the front-end bundle
