# Day 4: Network Attacks and Defenses
**Date:** 29 · **Time:** 60 min
**Video:** Common network attacks: <paste title/URL>

> **Scope:** this day is **conceptual**. Learn how the attacks work, what they harm, and how to **detect and prevent** them. Don't run spoofing, MitM or DoS tools against any network except an isolated lab you fully own. Doing so on real networks is illegal.

## Learn (20 min)

### Why these attacks exist
Many core protocols were designed when networks were trusted. **ARP, DNS and DHCP have no built-in authentication**, so a device on the same network can often lie to others. Encryption (TLS, SSH) and network controls are what limit the damage.

### 1. ARP spoofing (ARP poisoning)
**Recap (Week 2):** ARP maps an IPv4 address to a MAC address on the local network. Hosts accept ARP replies, even ones they didn't ask for, and cache them.

**How it works (concept):** an attacker on the **same LAN** sends **forged ARP replies**, claiming "the gateway's IP is at *my* MAC". Victims update their ARP cache, send their traffic to the attacker, and the attacker can read it, change it, or drop it.
```
Normal:   Victim ----> Gateway ----> Internet
Spoofed:  Victim ----> Attacker ----> Gateway ----> Internet
```
- **Needs:** local network access (same broadcast domain). It doesn't work across routers.
- **Impact:** eavesdropping, session hijacking, MitM, DoS (traffic dropped). Mainly Confidentiality and Integrity.

**Detection**
- Run `arp -a` / `ip neigh` regularly: the gateway's MAC suddenly changing, or **two IPs sharing one MAC**, is a warning sign. (Use `scripts/arp_table_check.py`.)
- Wireshark filter `arp`: look for floods of unsolicited replies (gratuitous ARP) and warnings like "duplicate IP address detected".
- Tools: ARP monitoring (arpwatch), IDS rules.

**Defense**
- **Dynamic ARP Inspection (DAI)** with DHCP snooping on managed switches
- **Port security** and network segmentation (VLANs)
- Static ARP entries for critical hosts such as the gateway
- **Encryption everywhere** (HTTPS, SSH, VPN) so intercepted traffic is unreadable
- Don't use untrusted public Wi-Fi without a VPN

### 2. DNS spoofing (DNS cache poisoning)
**Recap (Week 2):** DNS turns names into IPs, and plain DNS answers aren't authenticated.

**How it works (concept):** an attacker gets a **forged DNS answer** accepted, so a victim's resolver or device maps a real domain (like a bank) to the **attacker's IP**. The victim types the right name but lands on a fake site. This can happen by poisoning a resolver's cache, by intercepting DNS on the local network (often combined with ARP spoofing), by tampering with a router's DNS settings, or via malware editing the `hosts` file.

- **Impact:** phishing at scale, credential theft, malware delivery. Confidentiality and Integrity.

**Detection**
- Same domain resolving to **different or unexpected IPs** (`nslookup`/`dig` against different resolvers)
- **Certificate warnings** (the fake site can't present a valid certificate for the real domain)
- Unexpected changes in router DNS settings or the `hosts` file
- DNS monitoring and logs, Wireshark filter `dns`

**Defense**
- **HTTPS with certificate validation** (and HSTS) so a fake server is detected
- **DNSSEC** (proves DNS answers are authentic), **DoT / DoH** (encrypts DNS)
- Randomized source ports and query IDs, patched resolvers
- Secure router admin access and firmware, trusted resolvers only

### 3. Man-in-the-Middle (MitM)
**What it is:** an attacker **secretly positions between two parties**, relaying and possibly altering their communication, while both believe they are talking directly.

**Common ways to get in the middle (concept):** ARP spoofing on a LAN, DNS spoofing, **rogue / evil-twin Wi-Fi access points**, a compromised router, rogue DHCP server, malicious proxies, SSL stripping (downgrading HTTPS to HTTP).

**Impact:** stolen credentials and sessions, altered data, injected content.

**Detection:** certificate warnings, unexpected certificate issuers, duplicate MACs, unknown access points, unusual latency or routes (`tracert`/`traceroute`).

**Defense**
- **TLS/HTTPS with proper certificate validation**, HSTS, certificate pinning where used
- **Never click through certificate warnings**
- Use SSH and VPNs, mutual authentication
- Secure Wi-Fi (WPA3/WPA2-Enterprise), network access control
- The same switch features as for ARP (DAI, DHCP snooping, port security)

### 4. DoS and DDoS
**DoS** (Denial of Service): making a service unavailable by overwhelming or crashing it. **DDoS:** the same, from **many sources** (often a botnet). Target: **Availability**.

| Type | Idea | Example |
|---|---|---|
| **Volumetric** | Flood the target with huge traffic | UDP floods, **reflection/amplification** (spoofed requests to DNS/NTP servers) |
| **Protocol** | Exhaust connection tables or devices | **SYN flood** (Day 1 and Week 2: the TCP handshake) |
| **Application layer** | Many expensive requests | HTTP request floods |

**Detection:** sudden traffic spikes, many half-open connections (`ss -s`, `netstat`), a single IP or many IPs sending many requests, service slowness, monitoring graphs and IDS alerts.

**Defense**
- **Rate limiting** and connection limits, SYN cookies
- **DDoS protection services** (CDN, scrubbing, cloud shields like AWS Shield)
- **Anti-spoofing filters** (ingress/egress filtering), disable open resolvers and unneeded UDP services
- Load balancing, redundancy and autoscaling
- An incident plan and an upstream ISP contact

### Summary table
| Attack | Layer | Needs | Main CIA impact | Best defenses |
|---|---|---|---|---|
| ARP spoofing | 2 | Same LAN | C, I (A) | DAI, port security, segmentation, encryption |
| DNS spoofing | 7 (DNS) | Resolver or LAN position | C, I | DNSSEC, DoH/DoT, HTTPS and HSTS |
| MitM | Various | A position in the path | C, I | TLS, VPN, secure Wi-Fi, validation |
| DoS / DDoS | 3 to 7 | Resources or a botnet | A | Rate limiting, CDN/scrubbing, redundancy |

## Practice (30 min)
Everything here **observes**. Nothing attacks.

### 1. Baseline your ARP table
```
ip neigh            # Linux   (or: arp -a)
arp -a              # Windows
```
Note the gateway IP and its MAC (redact in your notes). Run it again later and compare. Then test the checker:
```
python3 scripts/arp_table_check.py samples/arp-sample.txt
```
It flags **two IPs with the same MAC**. Explain one innocent reason and one malicious reason for that.

### 2. Watch normal ARP in Wireshark
Capture on your interface with the filter `arp`. Run `ping <gateway>` after clearing the entry if you can (`sudo ip neigh flush all`, which is safe on your own machine). Find a request ("Who has...?") and a reply ("... is at ...").

### 3. Compare DNS answers
```
nslookup example.com
nslookup example.com 1.1.1.1
nslookup example.com 8.8.8.8
```
Do they agree? (Large sites can legitimately return different IPs, so differences alone don't prove spoofing.) IPs differ but look related (same range, or a few IPs from one provider) Partly. Large sites use CDNs and load balancing, so the answer depends on who asks and where from:

### 4. Check SYN-state connections (defender view)
```
ss -s
ss -tan state syn-recv
```
What would a SYN flood look like here?
## Short answer

A SYN flood shows up as a **large, persistent number of connections in `SYN-RECV`** (half-open connections), usually all aimed at **one listening port**, often from **many different source IPs**, while the number of **established** connections stays flat or drops.

## Normal vs. SYN flood

| | Normal | SYN flood |
|---|---|---|
| `ss -tan state syn-recv` | Empty, or a few lines that vanish within milliseconds | **Hundreds or thousands** of lines that keep refilling |
| Source IPs | A few known clients | **Many different (often spoofed) IPs**, or one IP sending in bulk |
| Destination port | Varies | Usually **one port** (80, 443 or 22) |
| `ss -s` | `estab` is much larger than the half-open count | Half-open count **grows** while `estab` stays flat or **drops** |
| Legitimate users | Connect fine | Slow, time out or get refused |

## Example output during a flood

```
$ ss -tan state syn-recv | head
Recv-Q Send-Q   Local Address:Port    Peer Address:Port
0      0        10.0.1.10:443         185.23.77.14:51022
0      0        10.0.1.10:443         91.204.5.201:34881
0      0        10.0.1.10:443         203.0.113.77:60190
0      0        10.0.1.10:443         45.9.120.3:12345
...    (hundreds more, all to port 443, all from different sources)
```

### 5. Write defenses
| Attack | Two preventive controls | One way to detect |
|---|---|---|
| ARP spoofing | Encryption everywhere & Port security | Run arp -a / ip neigh |
| DNS spoofing | HTTPS with certificate validation & Secure router admin access  | Certificate warnings |
| MitM | TLS/HTTPS with proper certificate validation & Secure Wi-Fi  |  certificate warnings, unexpected certificate issuers |
| DDoS | sudden traffic spikes & many half-open connections (ss -s, netstat) | Rate limiting and connection limits, SYN cookies |

# Network Attacks Notes

## Notes (10 min)

- **ARP spoofing in my own words:** ARP has no authentication, so any device on the LAN can claim "the gateway's IP is at *my* MAC address," and other devices will believe it and update their ARP cache. The attacker's machine then receives traffic meant for the gateway, and can read it, change it, or forward it so the victim doesn't notice. This makes the attacker a man in the middle (MitM). Example: Sonu's laptop starts sending its traffic to Monu's machine, thinking Monu is the router.

- **Why HTTPS limits the damage of MitM:** With HTTPS the attacker can still intercept the packets, but they only see **encrypted data** (TLS), so passwords and page content stay confidential. Any change to the data is detected (integrity), and the attacker can't pretend to be the real site because they can't present a valid certificate for it signed by a trusted CA. The browser shows a warning instead. The attacker may still learn which server you contacted and how much data was sent, and HTTPS doesn't help if the user clicks through the certificate warning or the attacker strips HTTP down (HSTS helps prevent that).

- **DoS vs DDoS:**

  | | DoS | DDoS |
  |---|---|---|
  | Meaning | Denial of Service | **Distributed** Denial of Service |
  | Attack source | **One** machine | **Many** machines (a botnet) |
  | Blocking it | Easy: block one IP | Hard: traffic comes from thousands of IPs |
  | Power | Limited by one connection | Can reach hundreds of Gbps |

  Both aim to make a service unavailable by overwhelming it.

## Self-check

### 1. Why does ARP spoofing only work on the same local network?

ARP works only **within one broadcast domain** (the same LAN or VLAN). The broadcast request ("Who has...?") is not forwarded by routers, and ARP replies are only used for devices directly connected on that segment. So the attacker must be on the **same subnet** as the victim, for example the same Wi-Fi or switch. A remote attacker on the internet cannot send ARP packets to your LAN (they would need to compromise a device on it first). Defenses include Dynamic ARP Inspection (DAI), static ARP entries, port security and network segmentation.

### 2. What does DNSSEC protect, and what doesn't it protect?

DNSSEC adds **digital signatures** to DNS records.

| | |
|---|---|
| **Protects** | **Authenticity and integrity:** the answer really came from the domain's owner and wasn't changed, which prevents DNS spoofing and cache poisoning. |
| **Does NOT protect** | **Privacy/confidentiality:** queries and answers are still plain text, so anyone on the path can see which domains you look up. |
| **Also doesn't protect** | Against DDoS, or against a malicious website itself. It only proves the IP answer is genuine. |

For privacy use **DNS over HTTPS (DoH)** or **DNS over TLS (DoT)**. Remember: DNSSEC = *signed*, not *encrypted*.

### 3. Name two ways an attacker can become a man in the middle.

1. **ARP spoofing/poisoning** on a LAN, redirecting traffic through the attacker's machine.
2. **Rogue (evil twin) Wi-Fi access point**, where the victim connects to a fake hotspot with a familiar name.

Other ways: **DNS spoofing** (sending victims to a fake IP), a malicious **DHCP server** (hands out a fake gateway/DNS), **rogue proxy or compromised router**, and **BGP hijacking** at internet scale.

### 4. Which CIA principle does DDoS attack?

**Availability.** DDoS doesn't steal or change data. It makes the service slow or unreachable for legitimate users. (By contrast, eavesdropping attacks confidentiality, and tampering attacks integrity.)

### 5. Why should you never click through a certificate warning?

A certificate warning means the browser **could not verify** the site's identity (expired, wrong domain, untrusted CA, or self-signed). One possible cause is that a **man in the middle is presenting a fake certificate**. If you click "proceed", the TLS protection you rely on is gone: the attacker can decrypt and read your passwords and data, while the page looks normal. Even if the cause turns out to be harmless (an expired certificate), you can't tell the difference from the warning alone. The safe response is to **stop, leave the site**, and report it if it's your organization's site. Never enter credentials on a page with a certificate warning.

## Mistake I fixed / still confusing
-
