# Day 7: Revision, Mini Assessment and Vulnerability Report
**Date:** ____ · **Time:** 60 min

## Plan
| Part | Time | Task |
|---|---|---|
| Revise | 10 min | Vulnerability cards from Days 2 to 5, then answer interview questions aloud |
| Mini assessment | 25 min | Test the lab app like a client engagement (target: `vuln-lab`, vulnerable mode) |
| Write report | 20 min | Fill in the report below, with evidence and remediation |
| Publish | 5 min | Redact, commit and push |

## 1. Quick revision (from memory)
| Vulnerability | Root cause (one line) | Best fix (one line) |
|---|---|---|
| SQL injection | | |
| NoSQL injection | | |
| XSS (3 types) | | |
| IDOR / BOLA | | |
| Broken access control | | |
| CSRF | | |
| Weak authentication / sessions | | |
| Security misconfiguration | | |
| Sensitive data exposure | | |
| File upload | | |

## 2. Mini web security assessment
**Target:** `vuln-lab` in vulnerable mode (`http://127.0.0.1:8081`). It is mine and deliberately vulnerable.

### Rules of engagement (write them first, as in a real test)
| Item | Value |
|---|---|
| Target | `http://127.0.0.1:8081` |
| Authorization | I own it (training app) |
| In scope | All routes of `vuln-lab` |
| Out of scope | Anything not on 127.0.0.1 |
| Allowed | Manual testing, Burp, `header_check.py` |
| Test accounts | alice / bob / admin (training) |
| Dates | |

### Method (a simple web testing flow)
1. **Map**: browse every page, list routes, methods, parameters and cookies (Burp history).
2. **Passive checks**: headers, cookie flags, error messages (`scripts/header_check.py`).
3. **Authentication and session tests** (Day 2).
4. **Input handling tests**: injection and XSS in each parameter (Days 3 and 4).
5. **Access control tests**: two users, role changes, direct object access (Day 5).
6. **State-changing requests**: CSRF protection (Day 5).
7. **Rate findings** (likelihood x impact), **write remediation**, **retest** in secure mode.

### Test log
| # | Area | Test | Result |
|---|---|---|---|
| 1 | Auth | Login error messages | |
| 2 | Auth | Session id and cookie flags | |
| 3 | Auth | Brute-force protection | |
| 4 | Injection | `'` in login fields | |
| 5 | XSS | Marker in `/search`, `/comments`, `/dom` | |
| 6 | Access | `/notes/<id>` as alice | |
| 7 | Access | `/admin` with a role cookie | |
| 8 | CSRF | `/profile/email` token | |
| 9 | Config | `header_check.py` | |

Retest in **secure** mode (`:8082`) and note what changed.

## 3. Vulnerability report

---
# Web Application Security Assessment Report
**Application:** Mini Web App (`vuln-lab`, vulnerable mode)
**Tester:** <my name> · **Date:** ____ · **Version:** 1.0
**Classification:** Training (no real systems tested)

## 3.1 Executive summary
(3 to 5 sentences for a non-technical reader: what was tested, how many issues, the most serious one and its business impact, and the overall recommendation.)

## 3.2 Scope and methodology
- **Scope:** (from the rules above)
- **Approach:** manual testing with browser DevTools, Burp Suite Community and a header checker, aligned with the OWASP Top 10.
- **Limitations:** (what was not tested)

## 3.3 Risk rating
Severity = **Likelihood x Impact** (Week 5).
| Rating | Meaning |
|---|---|
| Critical | Easy to exploit with severe impact (full takeover, mass data loss) |
| High | Serious impact or easy exploitation |
| Medium | Limited impact or needs specific conditions |
| Low | Minor issue or hardening |
| Info | Observation |

## 3.4 Summary of findings
| ID | Title | OWASP category | Severity | Status |
|---|---|---|---|---|
| F-01 | | | | Open |
| F-02 | | | | Open |
| F-03 | | | | Open |
| F-04 | | | | Open |
| F-05 | | | | Open |

## 3.5 Detailed findings

### Worked example: F-01 SQL Injection in login (use this level of detail)
| Field | Details |
|---|---|
| **Severity** | **Critical** (high likelihood, full authentication bypass) |
| **Category** | A03 Injection (CWE-89) |
| **Location** | `POST /login`, parameter `username` |
| **Description** | The login query is built by string concatenation, so characters typed in the username change the SQL structure. |
| **Root cause** | `SELECT ... WHERE username='<input>' AND password='<input>'` is built with an f-string instead of a parameterized query. |
| **Impact** | An unauthenticated user can log in as any account, including the administrator, by manipulating the username. Confidentiality, Integrity and Availability are all at risk. |
| **Steps to reproduce** | 1. Open `/login`. 2. Enter `admin' --` as the username and any text as the password. 3. Submit. 4. Observe a redirect and a `Set-Cookie: session=...` for the admin account. |
| **Evidence** | Burp request and response (cookie redacted). `screenshots/f01-sqli.png` |
| **Remediation** | Use a parameterized query (`WHERE username = ?`), store salted password hashes and compare in application code, return a generic error, run the DB with least privilege. |
| **Verification** | Same input in secure mode returns 401 with "Invalid credentials". |
| **References** | OWASP A03:2021, CWE-89, OWASP SQL Injection Prevention Cheat Sheet |

### F-02 (title)
| Field | Details |
|---|---|
| Severity | |
| Category | |
| Location | |
| Description | |
| Root cause | |
| Impact | |
| Steps to reproduce | 1. 2. 3. |
| Evidence | |
| Remediation | |
| Verification | |

### F-03 (title)
| Field | Details |
|---|---|
| Severity | |
| Category | |
| Location | |
| Description | |
| Root cause | |
| Impact | |
| Steps to reproduce | |
| Evidence | |
| Remediation | |
| Verification | |

### F-04, F-05 (copy the table above)

## 3.6 Remediation priorities
| Priority | Action | Findings |
|---|---|---|
| 1 (immediate) | | |
| 2 (short term) | | |
| 3 (hardening) | | |

## 3.7 Conclusion and retest
(What was retested in secure mode, and what the results show.)

## Appendix
- Tools and versions used:
- Full request and response samples (redacted):
---

## 4. How to report a vulnerability to a developer (interview question 15)
| Do | Why |
|---|---|
| Use a **clear title** with the issue and place ("Stored XSS in comments") | Easy to triage |
| State **severity and impact** in business terms ("any user can read other users' private notes") | Gets priority |
| Give **exact steps to reproduce**, with URL, parameter and request | Developers can fix what they can reproduce |
| Attach **redacted evidence** (request, response, screenshot) | Proves it, safely |
| Explain the **root cause** and suggest a **concrete fix** (a code example if you can) | Saves their time |
| Mention **affected versions or scope** and anything you did **not** test | Honest scope |
| Stay **respectful and factual**, with no threats or public posting | Builds trust |
| Follow **responsible disclosure** and the program's rules, and test only in scope | Keeps you legal |
| Offer to **retest** after the fix | Closes the loop |

## 5. Interview practice
Answer the 15 questions in [interview-questions.md](interview-questions.md), out loud first.

## 6. Publish to GitHub
- [ ] All plan files committed (`day1` to `day7`, `screenshots/`, `README.md`)
- [ ] Report finished with **evidence and remediation** for each finding
- [ ] **No tokens, cookies, real emails, IPs or `.burp`/`.har` files** (`git status`)
- [ ] README links to the report
