# Day 6: Practical Network Security Lab
**Date:** ____ · **Time:** 60 min
**Video:** Wireshark beginner tutorial: <paste title/URL>

## Goal
Capture traffic with Wireshark, identify **TCP, UDP and DNS** traffic, inspect **TLS** connections, review **local listening ports**, check the **firewall configuration**, and practise **basic authorized scanning**. Document every lab in the format below.

> **Authorization and scope**
> - Capture only **my own traffic**. Scan only `127.0.0.1` or machines I own.
> - Don't commit `.pcap` files. Redact IPs, MACs, hostnames and usernames in screenshots.
> - Don't change firewall settings on my main system without understanding them.

## Report format (each lab)
Objective · Tool used · Commands executed · Screenshots · Observations · Security implications · What I learned. Template: [lab-report-template.md](lab-report-template.md).

---
## Lab 1: Check listening ports
**Objective:** see what services accept connections on my Kali machine.
**Tool:** `ss`
**Commands:**
```
ss -tulnp
sudo ss -tulnp
python3 scripts/ss_report.py --run
```
| Flag | Meaning |
|---|---|
| `-t` / `-u` | TCP / UDP |
| `-l` | Listening sockets |
| `-n` | Numeric (no name lookup) |
| `-p` | Show the owning process |

**Screenshot:** `screenshots/lab1-ss.png`

**Results**
| Port | Proto | Process | Listens on (all / local only) | Needed? | Action |
|---|---|---|---|---|---|
| | | | | | |

**Observations:**
**Security implications:** (every listening service is attack surface. `0.0.0.0` = reachable from the network)
**What I learned:**

---
## Lab 2: Check firewall status
**Objective:** find out whether a host firewall is active and what it allows.
**Tool:** UFW (Linux), Windows Defender Firewall
**Commands:**
```
sudo ufw status verbose
sudo iptables -L -n -v          # read only
```
Windows:
```
netsh advfirewall show allprofiles
```
> If UFW is installed, this shows its status and rules. **Don't change firewall settings on your main system without understanding the impact.** `Status: inactive` is common on Kali.

**Screenshot:** `screenshots/lab2-firewall.png`

| Item | Result |
|---|---|
| UFW status | |
| Default incoming / outgoing | |
| Number of rules | |
| Windows profiles on/off | |

**Observations:**
**Security implications:** (an inactive firewall plus listening services means they are exposed to the LAN)
**What I learned:**

---
## Lab 3: Capture network traffic
**Objective:** identify TCP, UDP, DNS, TLS and ICMP in my own traffic.
**Tool:** Wireshark
**Setup:** open Wireshark, choose the interface with activity (`eth0`, `wlan0`...), start the capture, then in another window:
```
nslookup example.com
ping -c 4 1.1.1.1
curl -I https://example.com
```
Stop the capture and try the display filters:

| Filter | Shows | What to look for |
|---|---|---|
| `dns` | DNS queries and replies | The query for `example.com` and its answer (UDP 53) |
| `tcp` | All TCP | The **three-way handshake**: SYN → SYN-ACK → ACK |
| `udp` | All UDP | DNS, QUIC, mDNS, DHCP |
| `tls` | TLS traffic | **ClientHello** (look for the SNI field) and **ServerHello** |
| `icmp` | Ping | Echo request and reply |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | New connection attempts | |
| `ip.addr == <my-ip>` | Traffic to or from me | |

Useful actions: **Statistics → Protocol Hierarchy**, **Statistics → Conversations**, right-click a packet → **Follow → TCP Stream**.

**Screenshots:** `screenshots/lab3-dns.png`, `lab3-tcp-handshake.png`, `lab3-tls.png`

**Results**
| Observation | Packet / filter used | Notes |
|---|---|---|
| DNS query and response found | `dns` | Query: `Standard query A example.com` from my IP to my DNS server (port 53). Response: `Standard query response ... A 93.184.215.14`. Both have the same Transaction ID. It is plain text, so anyone on the path could read it. |
| TCP handshake found | `tcp` (better: `tcp.flags.syn==1`) | Three packets to port 443: `[SYN]` from me, `[SYN, ACK]` from the server, `[ACK]` from me. Then TLS starts. A `[FIN, ACK]` exchange closes it at the end. |
| UDP traffic seen (what protocol?) | `udp` | **DNS**: the query and response use UDP port 53. Other UDP you may see: mDNS (5353), DHCP (67/68), NTP (123), QUIC (443) if a browser was open. |
| TLS ClientHello and SNI | `tls` (or `tls.handshake.type==1`) | `Client Hello` from me to the server. Expand **Transport Layer Security > Handshake > Extension: server_name** and it shows `example.com` in clear text (SNI). The rest of the traffic is encrypted `Application Data`. |
| ICMP echo pair | `icmp` | Four pairs: `Echo (ping) request` (type 8) from me to `1.1.1.1`, and `Echo (ping) reply` (type 0) back. Same ID, sequence numbers 1 to 4, round-trip time about 10 to 20 ms. |


**Inspect TLS:** open a ClientHello and expand it: TLS version, cipher suites offered, **server_name (SNI)**. Open a ServerHello: chosen version and cipher. In **TLS 1.2** you can see the server certificate in the capture. In **TLS 1.3** the certificate is encrypted, so you won't see it.

**Observations:**
**Security implications:** (what an eavesdropper sees even with HTTPS: IPs, SNI, DNS)
**What I learned:**

---
## Lab 4: Localhost port scan (authorized)
**Objective:** see what an attacker could learn from the network about my own machine.
**Tool:** Nmap
**Commands (own machine only):**
```
nmap -sT -sV 127.0.0.1
```
- `-sT`: TCP connect scan (completes the handshake, no special privileges needed)
- `-sV`: try to identify services and versions
- `127.0.0.1`: loopback, my own machine

Compare the Nmap result with Lab 1 (`ss`). They should agree for TCP.

**Optional (still my own machine):**
```
nmap -sT -p 22,80,443,8000 127.0.0.1
nmap -sU --top-ports 20 127.0.0.1        # UDP scan needs sudo and is slower
```
Start a test service so there is something to find: `python3 -m http.server 8000` (then stop it).

**Screenshot:** `screenshots/lab4-nmap.png`

| Port | State | Service / version | Matches `ss`? |
|---|---|---|---|
| | | | |

**Port states:** `open` (a service accepts connections), `closed` (reachable, nothing listening), `filtered` (no response, likely a firewall).

**Scanning rules:**
- Only scan targets you own or have **written permission** to test.
- Scanning is not harmless on other people's networks. It can be illegal and can trigger alerts.
- Keep scope small and note the date, target and purpose in the report.

**Observations:**
**Security implications:** (version info helps attackers match known vulnerabilities, so close or patch what you don't need)
**What I learned:**

---
## Bonus labs (if time allows)
**Bonus A: spot clear text vs encryption**
On loopback, run `python3 -m http.server 8000`, capture `lo`, filter `http`, then `curl http://127.0.0.1:8000/`. Compare it with the `tls` capture in Lab 3.

**Bonus B: ARP in Wireshark**
Filter `arp`, flush your neighbor table (`sudo ip neigh flush all`), `ping` your gateway and find the request and reply. Run `scripts/arp_table_check.py` on your `ip neigh` output.

**Bonus C: brute-force detection**
Run `scripts/failed_logins.py` on the sample log and on your own `/var/log/auth.log`.

---
## Summary of findings (document findings)
| # | Finding | Lab | Severity | Recommended fix |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

## Cleanup
- [ ] Stopped `http.server` and any test services
- [ ] Re-enabled or confirmed the firewall state I started with
- [ ] No `.pcap` files committed (they're git-ignored)
- [ ] Screenshots redacted

## Reflection
## 1. Which lab showed me the most about my machine's exposure?

**The listening-ports audit (`sudo ss -tulpn`)** told me the most, with the firewall checks (`ufw status verbose` and `iptables -L -n`) as a close second.

**Why `ss -tulpn` stands out:**
- It lists **every service actually listening**, which is the machine's real attack surface. Everything else only describes rules *around* it.
- It shows **which process** owns each port, so I can tell a normal service (containerd) from something unexpected.
- The **local address** shows who can reach it: `0.0.0.0` or `[::]` means every network (exposed), while `127.0.0.1` means local only. For example, `containerd` on `127.0.0.1:38551` is not exposed, but `sshd` on `0.0.0.0:22` is.

## 2. How does this prepare me for interview question 15 (securing a network)?

I don't have the exact wording of question 15, so I'm assuming it is something like *"How would you secure a network?"* If it is different, send me the text and I'll adjust.

The labs map onto a layered ("defense in depth") answer:

| Step | Interview point | Lab that backs it up |
|---|---|---|
| 1. **Know what you have** | Inventory devices and listening services, and reduce the attack surface | `ss -tulpn` audit: stop or disable unneeded services, bind internal ones to localhost |
| 2. **Control traffic** | Firewall with **default deny**, allow only what is needed, restrict SSH to known IPs | `ufw` / `iptables` review, plus the paper ruleset for the web server and database (5432 only from the web server) |
| 3. **Segment** | Separate zones (DMZ, servers, guests, IoT) to limit lateral movement | Web/DB design, plus Security Groups vs NACLs |
| 4. **Encrypt** | HTTPS/TLS, SSH keys, VPN, DNSSEC/DoH, and never click through certificate warnings | Wireshark clear text vs TLS lab, SSH and TLS notes |
| 5. **Control access** | Strong authentication (keys, MFA), least privilege, patching | SSH keys vs passwords, IAM and least-privilege notes |
| 6. **Detect and respond** | IDS/IPS, logging and monitoring (failed logons 4625, SYN-RECV spikes, ARP changes) | Snort rules, `ss -tan state syn-recv`, ARP baseline in Wireshark |
| 7. **Test and improve** | Regular audits, vulnerability scans, review rules, incident plan | The audit labs themselves (`ss`, `nmap`, comparing DNS answers) |
