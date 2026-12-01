# Day 4: Cross-Site Scripting (XSS)
**Date:** ____ · **Time:** 60 min
**Video:** Cross-site scripting explained: <paste title/URL>

## Learn (20 min)

### What is XSS?
**Cross-Site Scripting** happens when an application includes **untrusted data in a page without proper encoding**, so an attacker's **script runs in another user's browser** with that site's privileges.

**Why it's serious:** the script runs as the victim on the real site, so it can read page data, perform actions, steal non-HttpOnly cookies and tokens, modify the page, or redirect. **Root cause:** treating user data as HTML or JavaScript instead of text.

### The three types
| Type | Where the payload lives | Who is hit | Example |
|---|---|---|---|
| **Reflected** | In the request (URL, form) and echoed in the response | A victim who opens a crafted link | Search page prints `You searched for: <q>` |
| **Stored** (persistent) | Saved on the server (comments, profile, messages) | **Everyone** who views it | A comment that runs for every reader |
| **DOM-based** | Client-side JavaScript writes untrusted data into the DOM (`innerHTML`) without the server being involved | A victim whose browser runs the page's script | `el.innerHTML = location.hash` |

### Output encoding: the main defense
Encode data **for the context where it's placed**:
| Context | Encoding |
|---|---|
| HTML body | HTML-encode `< > & " '` |
| HTML attribute | HTML-attribute encode and always quote attributes |
| JavaScript string | JS string escape (or avoid inserting data in scripts, send JSON) |
| URL | URL-encode, and allowlist schemes (`https:`, never `javascript:`) |
| CSS | Avoid, or CSS-encode |

```js
// Express: output encoding with a template engine that escapes by default (EJS <%= %>, Handlebars {{ }}, Pug #{})
// Never build HTML with string concatenation of user data.
```
**Input validation** helps, but **output encoding is the control that stops XSS**.

### React and XSS
React **escapes values in JSX by default**, which makes it safer. Common ways developers reintroduce XSS:
| Risky pattern | Safer approach |
|---|---|
| `dangerouslySetInnerHTML={{__html: userHtml}}` | Don't. If rich text is needed, sanitize with **DOMPurify** first |
| `<a href={userUrl}>` with `javascript:` URLs | Allowlist `http:`/`https:` before rendering |
| `element.innerHTML = ...` (refs, third-party widgets) | Use `textContent` |
| `eval`, `new Function`, `document.write` with data | Avoid |
| Putting tokens in `localStorage` | An XSS can read them: prefer `HttpOnly` cookies |
| Server-side rendering that concatenates HTML | Use escaping templates |

### Content Security Policy (CSP)
A response header that tells the browser which sources of script, style, images and frames are allowed. It's **defense in depth**: if encoding is missed, CSP can stop injected inline scripts from running.
```
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'
```
- Avoid `'unsafe-inline'` and `'unsafe-eval'`.
- Use nonces or hashes if inline scripts are unavoidable.
- In Express: the `helmet` package sets security headers including CSP.
- Related: `HttpOnly` cookies (JS can't read the session), `X-Content-Type-Options: nosniff`.

### Safe testing in labs
- Test **only** in practice apps (vuln-lab, Juice Shop, TryHackMe, PortSwigger) or your own app.
- Use a **harmless marker** first, for example `<b>test</b>` or `<i>x</i>`, and check whether it renders as HTML. If it does, the output isn't encoded.
- A proof of concept is an `alert(1)` or `console.log` in a lab. **Never** use payloads that steal real cookies, redirect real users, or run on real sites.
- Never post a payload in a place other real people can see (stored XSS on a live site harms real users).
- Check **where** the data lands: HTML text, attribute, script, URL. The context decides what works.

### Vulnerability cards
**Card: Reflected XSS**
| Field | Details |
|---|---|
| How it works | Input in the request is echoed unencoded into the response |
| Root cause | Missing output encoding |
| Impact | Session or data theft, actions as the victim (needs the victim to open a crafted link) |
| Identify (lab) | Put a marker in each parameter and see if it appears unencoded in the response source |
| Remediation | Context-aware output encoding, CSP, HttpOnly cookies |
| Evidence | |

**Card: Stored XSS**
| Field | Details |
|---|---|
| How it works | Payload saved in the database and served to other users |
| Root cause | Missing encoding when rendering stored data |
| Impact | Affects every viewer, including admins. Often the most severe XSS |
| Identify (lab) | Submit a marker in comments, profile, filenames, then view as another user |
| Remediation | Encode on output everywhere, sanitize rich text with an allowlist library, CSP |
| Evidence | |

**Card: DOM-based XSS**
| Field | Details |
|---|---|
| How it works | Client-side JS writes attacker-controlled data (URL hash, `postMessage`, storage) into a dangerous sink |
| Root cause | `innerHTML`, `document.write`, `eval` and similar sinks fed from sources |
| Impact | Same as other XSS, but may never touch the server logs |
| Identify (lab) | Read the JS: find **sources** (`location.hash`, `location.search`) flowing into **sinks** (`innerHTML`) |
| Remediation | Use `textContent`, avoid dangerous sinks, sanitize, CSP / Trusted Types |
| Evidence | |

## Practice (30 min)

### 1. Local lab (vuln-lab exercises 6, 7, 8)
Use **vulnerable** mode (8081), then **secure** (8082).
| Test | Vulnerable | Secure |
|---|---|---|
| `/search?q=<b>test</b>`: view page source. Is the `<b>` encoded? | | |
| Post a comment containing `<i>x</i>`, reload `/comments` | | |
| `/dom#<b>hi</b>`: how does `dom.js` write it? | | |
| Response headers (CSP?) | | |

Open `http://127.0.0.1:8081/dom.js` and find the **source** and the **sink**. Then compare with 8082's `dom.js`.

### 2. Read the fix
In `vuln-lab/app.py`, find `self.esc(` and `html.escape`. Which lines are different in secure mode?

### 3. Run the self-test
```
python3 vuln-lab/selftest.py
```

### 4. React review (own project)
Search a React project of yours for `dangerouslySetInnerHTML`, `innerHTML`, `href={`, `localStorage.setItem(`. Which are risky? How would you fix each?

## Practical attack labs for today
| Where | Room or lab | Label |
|---|---|---|
| TryHackMe | [XSS](https://tryhackme.com/room/axss) | 🟢 FREE |
| TryHackMe | [How Websites Work](https://tryhackme.com/room/howwebsiteswork) (first XSS) | 🟢 FREE |
| TryHackMe | [OWASP Top 10 - 2021](https://tryhackme.com/room/owasptop102021) (XSS task) | 🟢 FREE |
| TryHackMe | [DVWA](https://tryhackme.com/room/dvwa) (XSS modules) | 🟢 FREE |
| PortSwigger | Cross-site scripting labs (reflected, stored, DOM) | Free |
| Juice Shop | Beginner XSS challenges (via the Score Board) | Free (local) |
| Local lab | `vuln-lab` exercises 6, 7, 8 | Free |

No premium room is needed for XSS.

## Notes (10 min)
- Three XSS types in one line each:
- Why output encoding beats input filtering:
- What CSP adds on top:

## Self-check
1. Which XSS type affects every visitor?
2. Why is React safer by default, and what breaks that?
3. Why store session cookies as `HttpOnly`?
4. What is a source and a sink in DOM XSS?

## Mistake I fixed / still confusing
-
