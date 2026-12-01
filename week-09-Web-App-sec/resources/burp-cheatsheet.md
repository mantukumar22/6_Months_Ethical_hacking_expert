# Burp Suite Community: quick reference (authorized targets only)

## Setup
1. Start Burp, choose **Temporary project**, default settings.
2. **Proxy → Intercept → Open browser** (built-in browser, already proxied).
3. Keep **Intercept off** while browsing to build the history.
4. If you use your own browser, set its proxy to `127.0.0.1:8080` and install Burp's CA certificate. Use a separate browser profile for testing.

## Main tools
| Tool | Use |
|---|---|
| **Proxy → HTTP history** | Every request and response. Filter by host, method, status |
| **Proxy → Intercept** | Pause a request, edit it, then Forward or Drop |
| **Repeater** | Resend one request with changes and compare responses (your main tool) |
| **Decoder** | Base64, URL, hex, HTML encode and decode |
| **Comparer** | Diff two responses |
| **Target → Site map / Scope** | Limit Burp to your lab host |
| **Intruder** (Community) | Repeats requests with payloads, but is rate-limited in the free edition |

## Workflow
1. Set **Scope** to your lab host only (e.g. `127.0.0.1:3000`).
2. Browse every feature to build the site map.
3. Right-click an interesting request → **Send to Repeater**.
4. Change **one thing at a time** (a parameter, an id, a header, a cookie), then **Send** and compare status, length and body.
5. Record the exact request in your notes and redact tokens before sharing.

## What to look for in each response
| Look at | Why |
|---|---|
| Status and length | Different values reveal different server behaviour |
| `Set-Cookie` flags | HttpOnly, Secure, SameSite |
| Security headers | CSP, nosniff, frame protection |
| Error text | Stack traces, SQL errors, versions |
| IDs in URLs and JSON | IDOR candidates |
| Tokens (JWT) | Decode in Decoder. Check `alg`, `exp`, claims |
| Hidden fields and comments | Client-side trust |

## OWASP ZAP equivalent
Proxy and HUD ↔ Burp Proxy · "Manual Request Editor" ↔ Repeater · Passive scan ↔ built-in issue detection. ZAP is free and open source, and its scanner is more capable in the free edition.

## Rules
- Test only in scope and with authorization.
- Don't send payloads that harm real users or real data.
- Close the project without saving if it contains real session data.
