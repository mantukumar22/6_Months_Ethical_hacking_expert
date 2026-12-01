# Day 3: Injection Vulnerabilities
**Date:** ____ · **Time:** 60 min
**Video:** SQL Injection fundamentals: <paste title/URL>

## Learn (20 min)

### What is injection?
**Injection** happens when untrusted input is sent to an interpreter (a SQL database, a MongoDB query, an OS shell, an LDAP server...) **as part of a command**, so the input can change the command's meaning.

**Root cause:** mixing **code** and **data**. The fix is always the same idea: keep them **separate**.

### SQL Injection (SQLi)
**Vulnerable code (Node + a SQL database):**
```js
const sql = `SELECT * FROM users WHERE email = '${email}' AND password = '${password}'`;
db.query(sql);
```
If `email` contains SQL syntax (for example a quote and a comment marker), the query's logic changes, and the login can be bypassed. In `vuln-lab` this is exercise 1.

**Types**
| Type | Idea |
|---|---|
| **In-band** (error-based, UNION) | Results or errors come back in the page |
| **Blind** (boolean, time-based) | No output, but behaviour (true/false, delay) reveals data |
| **Second-order** | Input is stored safely, then used unsafely later |

**Impact:** read other users' data, bypass login, modify or delete data, sometimes more (Confidentiality, Integrity, Availability).

**How to identify (authorized lab):** submit a single quote `'` and look for errors or a changed response. Compare responses for logically true and false conditions. Watch for verbose SQL errors.

**Fix: parameterized queries (prepared statements)**
```js
const { rows } = await pool.query(
  'SELECT id, password_hash FROM users WHERE email = $1', [email]);   // data never becomes code
```
- The driver sends the query and the values **separately**.
- ORMs help (Sequelize, Prisma) but raw-query escape hatches can still be injectable.
- Also: least-privilege DB account, generic error messages, input validation, WAF as extra layer. **Escaping by hand is not a fix.**

### NoSQL injection (MongoDB, my stack)
MongoDB queries are objects. If a request body is passed straight into a query, an attacker can send **operators** instead of strings.
```js
// VULNERABLE: req.body is {"username":"alice","password":{"$ne":null}}
const user = await User.findOne({ username: req.body.username, password: req.body.password });
```
`{"$ne": null}` means "not equal to null", which matches any password, so the check passes. Operators like `$gt`, `$regex`, `$where` are used the same way.

**Fix**
```js
// 1. Validate types and shape (zod / joi)
const schema = z.object({ username: z.string().max(50), password: z.string().max(100) });
const { username, password } = schema.parse(req.body);

// 2. Query by username only, then compare the hash
const user = await User.findOne({ username });
const ok = user && await bcrypt.compare(password, user.passwordHash);

// 3. Defense in depth
mongoose.set('sanitizeFilter', true);   // or express-mongo-sanitize middleware
```
Also never use `$where` or `eval`-style queries with user input.

### Command injection
When the app builds an **OS command** from input.
```js
// VULNERABLE: host = "8.8.8.8; cat /etc/passwd"
exec('ping -c 1 ' + host, callback);
```
**Fix**
```js
const net = require('net');
if (!net.isIP(host)) return res.status(400).send('Invalid host');
execFile('ping', ['-c', '1', host], callback);   // no shell, arguments kept separate
```
Prefer **libraries** over shelling out, and never use `shell: true` with user input. (Week 4 recap: fixed commands and argument lists.)

### Input validation and secure coding practices
| Practice | Meaning |
|---|---|
| **Allowlist validation** | Accept only what is expected (type, length, format, range), reject the rest |
| **Parameterize** | Use APIs that separate data from commands |
| **Encode output** for its context (Day 4) | |
| **Least privilege** | DB user can't `DROP`, app doesn't run as root |
| **Generic errors** | No stack traces, no SQL in responses |
| **Server-side validation** | Client-side checks are only for UX |
| **Keep dependencies updated** | `npm audit` |
| **Log and alert** | Repeated odd input is an early warning |

### Vulnerability cards
**Card: SQL Injection**
| Field | Details |
|---|---|
| How it works | Input becomes part of the SQL command |
| Root cause | String-built queries |
| Impact | Data theft, auth bypass, data loss |
| Identify (lab) | `'` causes error or odd behaviour. True/false conditions change the response |
| Remediation | Parameterized queries, least-privilege DB user, validation, generic errors |
| Evidence | |

**Card: NoSQL Injection (MongoDB)**
| Field | Details |
|---|---|
| How it works | Operator objects (`$ne`, `$gt`) in JSON change the query |
| Root cause | `req.body` passed directly into queries, no type validation |
| Impact | Login bypass, data extraction |
| Identify (lab) | Send JSON with an operator object instead of a string and compare responses |
| Remediation | Schema validation, `sanitizeFilter`, hash comparison, no `$where` |
| Evidence | |

**Card: Command Injection**
| Field | Details |
|---|---|
| How it works | Input is concatenated into an OS command |
| Root cause | `exec()` with string concatenation |
| Impact | Remote command execution on the server |
| Identify (lab) | Add a command separator to a field that feeds a system tool and look for extra output or delay |
| Remediation | `execFile` with args, allowlist validation, avoid shell |
| Evidence | |

## Practice (30 min)

### 1. Local lab (vuln-lab exercise 1)
In **vulnerable** mode:
1. Log in with username `alice` and a wrong password. Note the error.
2. Enter a single `'` as the username. What does the page show? Is the **SQL query** visible? (verbose error, itself a flaw)
3. Log in as `admin' --` with any password. What changed? Why does the rest of the query disappear?
4. In Burp, send the login request to **Repeater** and compare responses.
Then repeat in **secure** mode and read the code difference in `login()`.

| Step | Vulnerable | Secure |
|---|---|---|
| `'` as username | | |
| `admin' --` | | |
| Error detail shown | | |

### 2. Fix it yourself
Write the corrected Node version of the vulnerable query (parameterized) and the corrected Mongo login (validate, find by username, `bcrypt.compare`).

### 3. Run the self-test to see injection blocked
```
python3 vuln-lab/selftest.py
```

## Practical attack labs for today
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | [SQL Injection](https://tryhackme.com/room/sqlinjectionlm) | 🟢 FREE |
| TryHackMe | [SQL Injection Lab](https://tryhackme.com/room/sqlilab) | 🟢 FREE |
| TryHackMe | [Advanced SQL Injection](https://tryhackme.com/room/advancedsqlinjection) | 🟢 FREE |
| TryHackMe | [NoSQL Injection](https://tryhackme.com/room/nosqlinjectiontutorial) (MongoDB, my stack) | 🟢 FREE |
| TryHackMe | Command Injection (search by name) | 🟡 CHECK |
| TryHackMe | [OWASP Top 10 - 2021](https://tryhackme.com/room/owasptop102021) (injection task) | 🟢 FREE |
| TryHackMe | SQLMap: The Basics | 🔴 PREMIUM → free alternative: the SQL Injection rooms above + sqlmap's documentation (use on labs only) |
| PortSwigger | SQL injection labs | Free |
| PortSwigger | NoSQL injection labs | Free |
| PortSwigger | OS command injection labs | Free |
| Local lab | `vuln-lab` exercise 1 | Free |

Do **one SQLi room + the NoSQL room** today, then 3 PortSwigger SQLi labs if time allows.

## Notes (10 min)
- Root cause of injection in one sentence:
- Why parameterized queries work:
- How NoSQL injection differs from SQL injection:

## Self-check
1. Why doesn't escaping quotes by hand fix SQLi?
2. What does `{"$ne": null}` do in a Mongo login query?
3. Why use `execFile` instead of `exec`?
4. Name three defenses that work together.

## Mistake I fixed / still confusing
-
