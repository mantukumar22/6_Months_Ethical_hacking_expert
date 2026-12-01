# Week 9: Web Application Security

**7 days · 1 hour/day**

Goal: learn how web applications become vulnerable, how to identify common weaknesses, and how to perform basic web security testing in **authorized labs**. Since I build with React, Node.js, Express and MongoDB, this week focuses on securing **the same technologies I build with**, not on memorising attack names.

> **Safety and legal rules**
> - Test **only** deliberately vulnerable training apps (OWASP Juice Shop on localhost, `vuln-lab/` here, TryHackMe and PortSwigger labs) or systems I own.
> - Never test a real website, a client, my college or an employer without **written authorization** and a defined scope.
> - Burp/ZAP projects, HAR files and captures hold cookies and tokens, so they're git-ignored. Redact tokens, cookies, IPs and account details in screenshots.
> - `vuln-lab/app.py` is vulnerable **on purpose**. It binds to `127.0.0.1` only. Never deploy it, expose it, or copy its code into a real project.

## Roadmap

| Day | Topic | File |
|---|---|---|
| 1 | Web Security Fundamentals | [day1-web-security-fundamentals.md](day1-web-security-fundamentals.md) |
| 2 | Authentication and Session Security | [day2-authentication-sessions.md](day2-authentication-sessions.md) |
| 3 | Injection Vulnerabilities | [day3-injection.md](day3-injection.md) |
| 4 | Cross-Site Scripting (XSS) | [day4-xss.md](day4-xss.md) |
| 5 | Access Control, CSRF and Web Vulnerabilities | [day5-access-control-csrf.md](day5-access-control-csrf.md) |
| 6 | Practical Web Security Lab | [day6-web-security-lab.md](day6-web-security-lab.md) |
| 7 | Revision, Assessment and Report | [day7-assessment-report.md](day7-assessment-report.md) |

Each day: **20 min** learn → **30 min** practice → **10 min** notes (Day 6 is a lab, Day 7 is the report).

## Three practice layers
| Layer | What | Where |
|---|---|---|
| **1. Local lab (own machine)** | A tiny vulnerable web app **and** its fixed twin, to see each flaw and its fix side by side | [vuln-lab/](vuln-lab/README.md) |
| **2. TryHackMe** | Guided attack rooms, each labelled 🟢 free / 🟡 check badge / 🔴 premium | [resources/tryhackme-labs.md](resources/tryhackme-labs.md) and each day file |
| **3. PortSwigger Web Security Academy** | Free, deep, deliberately vulnerable labs. The primary resource this week | [resources/links.md](resources/links.md) |

## TryHackMe label key
| Label | Meaning |
|---|---|
| 🟢 **FREE** | Listed as free in TryHackMe's own free guide or the Sept 2026 community roadmap |
| 🟡 **CHECK** | Sources disagree, or the room moved recently. Look at the badge on the room page |
| 🔴 **PREMIUM** | Subscription room. A free alternative is given |

Room status changes. **The badge on the room page is the final word.**

## Tools
| Tool | Purpose |
|---|---|
| Burp Suite Community | Intercept and analyse HTTP requests and responses |
| OWASP Juice Shop | Intentionally vulnerable modern web app |
| OWASP ZAP | Free proxy and scanner (alternative to Burp) |
| Browser DevTools | Cookies, storage, headers, requests |
| `scripts/header_check.py` | Checks security headers and cookie flags (localhost by default) |

## Quick start: the local lab
```
python3 vuln-lab/app.py --mode vulnerable --port 8081     # terminal 1
python3 vuln-lab/app.py --mode secure     --port 8082     # terminal 2
python3 scripts/header_check.py http://127.0.0.1:8081/
python3 vuln-lab/selftest.py                              # proves each flaw and each fix
```
Demo accounts: `alice / alice123`, `bob / bob123`, `admin / admin-secret`.

## What to document for every vulnerability
Name · How it works · Root cause · Impact · How to identify it in an authorized lab · Remediation · Screenshot or evidence. Use [vulnerability-template.md](vulnerability-template.md).

> A vulnerability report with **evidence and remediation** is worth more in a portfolio than screenshots of tools running with no explanation.

## Folder layout
```
week9/
├── README.md
├── checklist.md
├── day1-web-security-fundamentals.md
├── day2-authentication-sessions.md
├── day3-injection.md
├── day4-xss.md
├── day5-access-control-csrf.md
├── day6-web-security-lab.md
├── day7-assessment-report.md
├── interview-questions.md
├── vulnerability-template.md
├── screenshots/
├── vuln-lab/          vulnerable app + fixed twin + selftest
├── scripts/           header_check.py
└── resources/         tryhackme-labs.md, links.md, mern-secure-coding.md, burp-cheatsheet.md
```
The files named in the plan are included. The rest are extras. Drop the whole `week9/` folder into the cybersecurity learning repo.

## Progress
See [checklist.md](checklist.md). **0/7** done.
