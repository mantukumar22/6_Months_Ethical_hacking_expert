# Day 6: Practical Web Security Lab
**Date:** ____ · **Time:** 60 min
**Video:** OWASP Juice Shop and Burp Suite beginner lab: <paste title/URL>

## Goal
Use **OWASP Juice Shop** and **Burp Suite Community Edition** to inspect requests and responses, identify security issues in a **training application**, and **document each vulnerability with root cause and remediation**.

> **Scope and safety**
> - Juice Shop runs **on my own machine only**. Bind it to `127.0.0.1`.
> - Configure Burp to proxy only my own lab traffic. Don't browse real accounts through Burp.
> - Don't publish tokens, cookies or admin credentials you discover in the lab, even though it's a training app. Redact them.

## Setup (10 min)
**Juice Shop with Docker**
```
sudo systemctl start docker
sudo docker run -d --name juice-shop -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```
Open `http://127.0.0.1:3000`. Remove it afterwards:
```
sudo docker stop juice-shop && sudo docker rm juice-shop
```
(Alternative if Docker isn't available: the TryHackMe Juice Shop room runs it for you.)

**Burp Suite Community**
1. Start Burp, choose a **temporary project**.
2. **Proxy → Intercept → Open browser**. Burp's built-in browser is already configured to use the proxy, with no certificate setup.
3. Browse `http://127.0.0.1:3000` in that browser, with Intercept **off** at first.
4. **Proxy → HTTP history** now lists every request. Click one to see the request and response.
5. Right-click a request → **Send to Repeater** to modify and resend it.
See [resources/burp-cheatsheet.md](resources/burp-cheatsheet.md).

## Lab steps (35 min)

### A. Map the application (10 min)
Use the app as a normal user and watch Burp's history.
| Item | Notes |
|---|---|
| Main features (login, register, search, basket, reviews, upload, feedback) | |
| API endpoints seen (paths, methods) | |
| How is authentication carried? (cookie / `Authorization: Bearer` header) | |
| Token format (decode a JWT, if present) | |
| Security headers and cookie flags (run `scripts/header_check.py http://127.0.0.1:3000/`) | |

### B. Test by vulnerability class (20 min)
Work through **beginner (1-star) challenges** on Juice Shop's **Score Board** (find the page yourself, since this is the first challenge). For each class, record what you tested, what you saw, and what the fix is.
| Class | What to look at | Day |
|---|---|---|
| Injection (SQLi) | Login form, search parameters, error messages | 3 |
| XSS | Search, feedback, product reviews | 4 |
| Broken access control / IDOR | Basket ids, user ids and order ids in API calls | 5 |
| Authentication and sessions | Login behaviour, token contents, password reset | 2 |
| Sensitive data exposure | Files and directories, API responses with too much data, hidden pages | 5 |
| Security misconfiguration | Error pages, headers, exposed folders | 5 |
Tips: change **one thing at a time** in Repeater. Compare responses (status, length). Keep notes of the exact request. If you use a hint or a guide, write down what you learned and the root cause. The free *Pwning OWASP Juice Shop* companion guide has the intended solutions.

### C. Optional extras
- Intercept a request, modify it, and forward it (Proxy → Intercept on).
- Use **Decoder** to decode Base64 and URL-encoded values.
- Compare two similar responses with **Comparer**.
- Try **OWASP ZAP** passive scan on the same app and compare what it finds with manual testing.

## Document findings (15 min): at least 3
Use the same structure for each. A report of *what I saw, why it matters and how to fix it* is worth more than screenshots of tools.

### Finding 1
| Field | Details |
|---|---|
| Vulnerability name | |
| OWASP category | |
| Location (URL / parameter) | |
| How it works | |
| Root cause | |
| Impact (C / I / A) | |
| How I identified it | (steps and Burp request) |
| Evidence | `screenshots/day6-finding1.png` (tokens redacted) |
| Remediation | |
| Severity (Likelihood x Impact) | |

### Finding 2
| Field | Details |
|---|---|
| Vulnerability name | |
| OWASP category | |
| Location | |
| How it works | |
| Root cause | |
| Impact | |
| How I identified it | |
| Evidence | `screenshots/day6-finding2.png` |
| Remediation | |
| Severity | |

### Finding 3
| Field | Details |
|---|---|
| Vulnerability name | |
| OWASP category | |
| Location | |
| How it works | |
| Root cause | |
| Impact | |
| How I identified it | |
| Evidence | `screenshots/day6-finding3.png` |
| Remediation | |
| Severity | |

## More practical attack labs (pick based on time)
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | [OWASP Juice Shop](https://tryhackme.com/room/owaspjuiceshop) (hosted, no Docker needed) | 🟢 FREE |
| TryHackMe | [Burp Suite: The Basics](https://tryhackme.com/room/burpsuitebasics) | 🟢 FREE |
| TryHackMe | [Burp Suite: Repeater](https://tryhackme.com/room/burpsuiterepeater) | 🟢 FREE |
| TryHackMe | [Introduction to OWASP ZAP](https://tryhackme.com/room/learnowaspzap) | 🟢 FREE |
| TryHackMe | [OWASP Mutillidae II](https://tryhackme.com/room/owaspmutillidae) | 🟢 FREE (older community list, verify the badge) |
| TryHackMe | [WebGOAT](https://tryhackme.com/room/webgoat), [DVWA](https://tryhackme.com/room/dvwa) | 🟢 FREE |
| TryHackMe | Burp Suite: Intruder / Other Modules / Extensions | 🔴 PREMIUM → free alternative: PortSwigger Burp labs |
| TryHackMe | Web CTFs: [Overpass](https://tryhackme.com/room/overpass), [Bolt](https://tryhackme.com/room/bolt), [Pickle Rick](https://tryhackme.com/room/picklerick) | 🟢 FREE |
| PortSwigger | Any 3 labs (SQLi, XSS, access control) | Free |
| Local lab | Repeat `vuln-lab` as a Burp exercise: send each route to Repeater | Free |

**Free-account tip:** on the free tier the in-browser AttackBox has a daily time limit, so connect **my own Kali VM** with OpenVPN to use rooms for longer. Check the current limits on TryHackMe.

## Cleanup
- [ ] Docker container stopped and removed
- [ ] Burp temporary project closed (nothing saved with cookies or tokens)
- [ ] Screenshots redacted (tokens, cookies, emails, IPs)
- [ ] No `.burp`, `.har` or `.pcap` files committed

## What I learned
-

## Reflection
- Which finding did I find fastest, and what in the request gave it away?
- How does this prepare me for interview question 15 (reporting to a developer)?
