# TryHackMe labs for Week 9 (free and premium)

## How to read the labels
| Label | Meaning |
|---|---|
| 🟢 **FREE** | Listed as free in TryHackMe's own free-training guides or in the Sept 2026 community free-vs-premium roadmap |
| 🟡 **CHECK** | Sources disagree, or the room has moved between free and premium. Look at the badge on the room page |
| 🔴 **PREMIUM** | Subscription room. A free alternative is listed |

> **Where this comes from:** TryHackMe's own free-training guide plus community-maintained roadmaps (updated Sept 2026, with older lists for comparison). I couldn't check the badge on every room page myself. **The badge on the room page is the final word.** Rooms with no link are given by name: search for them on TryHackMe.

## Working on the free tier
- Each room page shows a **Free** or **Subscription** badge, and the room search has a free filter.
- The built-in **AttackBox** has a daily time limit on the free tier. You can connect **your own Kali VM over OpenVPN** to work longer.
- When you reach a premium room, **skip it** and use the free alternative below.
- Use **only** the machines TryHackMe gives you. Never point tools at anything else.

## Day-by-day lab list

### Day 1: Web fundamentals
| Room | Label | Topic |
|---|---|---|
| [HTTP in Detail](https://tryhackme.com/room/httpindetail) | 🟢 FREE | Requests, responses, headers, cookies |
| [How Websites Work](https://tryhackme.com/room/howwebsiteswork) | 🟢 FREE | HTML/JS and a first XSS |
| [Web Application Basics](https://tryhackme.com/room/webapplicationbasics) | 🟢 FREE | URLs, headers, methods, status codes |
| [Walking An Application](https://tryhackme.com/room/walkinganapplication) | 🟢 FREE | Manual recon with DevTools |
| [Putting it all together](https://tryhackme.com/room/puttingitalltogether) | 🟢 FREE | Load balancers, CDN, WAF |
| Web Security Essentials | 🟢 FREE | In TryHackMe's 2026 free-training guide |

### Day 2: Authentication and sessions
| Room | Label | Topic |
|---|---|---|
| Authentication Bypass | 🟡 CHECK | Username enumeration, logic flaws |
| [Hydra](https://tryhackme.com/room/hydra) | 🟢 FREE | Brute-forcing logins (lab targets only) |
| [Crack the Hash](https://tryhackme.com/room/crackthehash) | 🟢 FREE | Why weak password hashes fail |
| [Encryption - Crypto 101](https://tryhackme.com/room/encryptioncrypto101) | 🟢 FREE | Hashing, keys, RSA |
| Enumeration & Brute Force | 🟡 CHECK | Sources disagree |
| Broken Authentication (2025 module) | 🔴 PREMIUM | Free alternative: PortSwigger **Authentication** and **JWT** labs |

### Day 3: Injection
| Room | Label | Topic |
|---|---|---|
| [SQL Injection](https://tryhackme.com/room/sqlinjectionlm) | 🟢 FREE | In-band, blind, union |
| [SQL Injection Lab](https://tryhackme.com/room/sqlilab) | 🟢 FREE | Step-by-step SQLi lab |
| [Advanced SQL Injection](https://tryhackme.com/room/advancedsqlinjection) | 🟢 FREE | Second-order, out-of-band |
| [NoSQL Injection](https://tryhackme.com/room/nosqlinjectiontutorial) | 🟢 FREE | MongoDB injection (matches my stack) |
| Command Injection | 🟡 CHECK | OS command injection |
| [OWASP Top 10 - 2021](https://tryhackme.com/room/owasptop102021) | 🟢 FREE | All ten categories, hands-on |
| SQLMap: The Basics | 🔴 PREMIUM | Free alternative: the SQL Injection rooms + sqlmap's own documentation (labs only) |

### Day 4: XSS
| Room | Label | Topic |
|---|---|---|
| [XSS](https://tryhackme.com/room/axss) | 🟢 FREE | Reflected, stored, DOM |
| [How Websites Work](https://tryhackme.com/room/howwebsiteswork) | 🟢 FREE | First XSS |
| [DVWA](https://tryhackme.com/room/dvwa) | 🟢 FREE | XSS practice modules |
| [OWASP Top 10](https://tryhackme.com/room/owasptop10) | 🟢 FREE | Older version, extra XSS practice |

### Day 5: Access control, CSRF and others
| Room | Label | Topic |
|---|---|---|
| IDOR | 🟡 CHECK | Insecure direct object references |
| IDOR - Santa's Little IDOR | 🟢 FREE | Accessing another user's data |
| [OWASP Broken Access Control](https://tryhackme.com/room/owaspbrokenaccesscontrol) | 🟢 FREE | Access control bypass |
| [CSRF](https://tryhackme.com/room/csrfV2) | 🟢 FREE | Cross-site request forgery |
| [SSRF](https://tryhackme.com/room/ssrfhr) | 🟢 FREE | Server-side request forgery |
| [File Inclusion](https://tryhackme.com/room/filepathtraversal) | 🟢 FREE | LFI/RFI, path traversal |
| [Vulnversity](https://tryhackme.com/room/vulnversity) | 🟢 FREE | File upload bypass, full chain |
| [RootMe](https://tryhackme.com/room/rrootme) | 🟢 FREE | Upload bypass |
| XXE Injection | 🔴 PREMIUM | Free alternative: PortSwigger **XXE** labs |
| Insecure Deserialization | 🔴 PREMIUM | Free alternative: PortSwigger **Insecure deserialization** labs |
| Race Conditions | 🔴 PREMIUM | Free alternative: PortSwigger **Race conditions** labs |
| API Testing | 🔴 PREMIUM | Free alternative: PortSwigger **API testing** labs, OWASP crAPI |

### Day 6: Tools and practice apps
| Room | Label | Topic |
|---|---|---|
| [OWASP Juice Shop](https://tryhackme.com/room/owaspjuiceshop) | 🟢 FREE | Hosted Juice Shop |
| [Burp Suite: The Basics](https://tryhackme.com/room/burpsuitebasics) | 🟢 FREE | Proxy, target, intercept |
| [Burp Suite: Repeater](https://tryhackme.com/room/burpsuiterepeater) | 🟢 FREE | Modify and resend requests |
| [Introduction to OWASP ZAP](https://tryhackme.com/room/learnowaspzap) | 🟢 FREE | Free Burp alternative |
| [OWASP Mutillidae II](https://tryhackme.com/room/owaspmutillidae) | 🟢 FREE | Older community list, verify the badge |
| [WebGOAT](https://tryhackme.com/room/webgoat) | 🟢 FREE | Practice playground |
| Burp Suite: Intruder / Other Modules / Extensions | 🔴 PREMIUM | Free alternative: PortSwigger's Burp labs |
| [Overpass](https://tryhackme.com/room/overpass), [Bolt](https://tryhackme.com/room/bolt), [Pickle Rick](https://tryhackme.com/room/picklerick) | 🟢 FREE | Web CTFs |

### Day 7: Assessment practice
| Room | Label | Topic |
|---|---|---|
| OWASP Top 10 2025: IAAA Failures, Application Design Flaws, Insecure Data Handling | 🟢 FREE | Recent community roadmap lists them as free |
| Web application pentesting capstones | 🔴 PREMIUM | Free alternative: a web CTF from Day 6 + the report from `day7-assessment-report.md` |

## Suggested minimum (7 rooms)
1. HTTP in Detail (Day 1)
2. Crack the Hash or Authentication Bypass (Day 2)
3. SQL Injection + NoSQL Injection (Day 3)
4. XSS (Day 4)
5. OWASP Broken Access Control + CSRF (Day 5)
6. OWASP Juice Shop + Burp Suite: The Basics (Day 6)
7. One web CTF (Day 7)

## Log your rooms
| Day | Room | Label | Done | One lesson learned |
|---|---|---|---|---|
| | | | | |
(Don't publish flags or answers. Write what you learned in your own words.)
