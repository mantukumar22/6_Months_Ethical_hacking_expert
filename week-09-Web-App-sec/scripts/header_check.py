#!/usr/bin/env python3
"""Check a web response for common security-header and cookie problems.

  python3 scripts/header_check.py http://127.0.0.1:8081/         # your own lab
  python3 scripts/header_check.py --file saved-headers.txt       # offline (curl -I output)

Makes ONE ordinary GET request (like a browser). By default only loopback and
private addresses are allowed. For anything else you must pass --authorized
to confirm you own it or have written permission to test it.
"""
import argparse
import http.client
import ipaddress
import socket
import ssl
import sys
from pathlib import Path
from urllib.parse import urlparse

CHECKS = [
    ("content-security-policy", "MEDIUM", "No CSP: XSS has fewer barriers"),
    ("x-content-type-options", "LOW", "Missing 'nosniff': MIME sniffing possible"),
    ("referrer-policy", "LOW", "No Referrer-Policy: URLs may leak in Referer"),
]


def is_local(host):
    if host == "localhost":
        return True
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    return all(ipaddress.ip_address(i[4][0]).is_loopback or ipaddress.ip_address(i[4][0]).is_private for i in infos)


def fetch(url):
    parts = urlparse(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    if parts.scheme == "https":
        conn = http.client.HTTPSConnection(parts.hostname, port, timeout=8, context=ssl.create_default_context())
    else:
        conn = http.client.HTTPConnection(parts.hostname, port, timeout=8)
    conn.request("GET", parts.path or "/", headers={"User-Agent": "header-check/1.0"})
    resp = conn.getresponse()
    resp.read()
    headers = [(k, v) for k, v in resp.getheaders()]
    conn.close()
    return resp.status, headers, parts.scheme == "https"


def parse_file(path):
    headers = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line and not line.upper().startswith("HTTP/"):
            k, v = line.split(":", 1)
            headers.append((k.strip(), v.strip()))
    return headers


def analyse(headers, https):
    lower = {}
    for k, v in headers:
        lower.setdefault(k.lower(), []).append(v)
    findings = []
    for name, severity, message in CHECKS:
        if name not in lower:
            findings.append((severity, message))
    csp = " ".join(lower.get("content-security-policy", []))
    if "x-frame-options" not in lower and "frame-ancestors" not in csp:
        findings.append(("MEDIUM", "No clickjacking protection (X-Frame-Options or CSP frame-ancestors)"))
    if https and "strict-transport-security" not in lower:
        findings.append(("MEDIUM", "No HSTS on an HTTPS site"))
    if not https:
        findings.append(("INFO", "Served over plain HTTP (fine for localhost labs, not for real sites)"))
    for header in ("server", "x-powered-by"):
        if header in lower:
            findings.append(("LOW", f"'{header}' discloses technology: {lower[header][0]}"))
    for cookie in lower.get("set-cookie", []):
        name = cookie.split("=")[0]
        c = cookie.lower()
        if "httponly" not in c:
            findings.append(("MEDIUM", f"Cookie '{name}' lacks HttpOnly (readable by JavaScript)"))
        if "samesite" not in c:
            findings.append(("MEDIUM", f"Cookie '{name}' lacks SameSite (CSRF protection weaker)"))
        if https and "secure" not in c:
            findings.append(("MEDIUM", f"Cookie '{name}' lacks Secure on an HTTPS site"))
    if "access-control-allow-origin" in lower and "*" in lower["access-control-allow-origin"]:
        findings.append(("MEDIUM", "CORS allows any origin (*): confirm no sensitive data is exposed"))
    return findings


def main():
    parser = argparse.ArgumentParser(description="Security header and cookie check")
    parser.add_argument("url", nargs="?")
    parser.add_argument("--file", help="read saved response headers instead of making a request")
    parser.add_argument("--authorized", action="store_true",
                        help="I own this target or have written permission to test it")
    args = parser.parse_args()

    if args.file:
        headers, https = parse_file(args.file), False
        print(f"Parsed {len(headers)} headers from {args.file}")
    elif args.url:
        host = urlparse(args.url).hostname
        if not host:
            raise SystemExit("Give a full URL, e.g. http://127.0.0.1:8081/")
        if not is_local(host) and not args.authorized:
            raise SystemExit("Refusing: target isn't loopback/private. Use --authorized ONLY if you own it "
                             "or have written permission.")
        try:
            status, headers, https = fetch(args.url)
        except (OSError, ssl.SSLError, http.client.HTTPException) as error:
            raise SystemExit(f"Request failed: {error}")
        print(f"GET {args.url} -> {status}")
    else:
        raise SystemExit(__doc__)

    findings = analyse(headers, https)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "INFO": 3}
    if not findings:
        print("No issues found by these checks (still review manually).")
        return 0
    for severity, message in sorted(findings, key=lambda f: order[f[0]]):
        print(f"  {severity:7} {message}")
    return 1 if any(s in ("HIGH", "MEDIUM") for s, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
