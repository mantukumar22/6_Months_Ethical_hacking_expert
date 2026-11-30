# Week 8: Interview Questions

## 1. What is network security?

**My answer:** Network security is the set of policies, tools and practices that protect a network and the data crossing it from unauthorized access, misuse, modification and disruption. Its goals are the **CIA triad** (confidentiality, integrity, availability), plus **authentication** (who are you?) and **accountability** (who did what, through logs). It works best as **layered defense**: firewalls, segmentation, encryption, access control and monitoring, so one failure doesn't expose everything. For example, a company might combine a firewall, TLS, MFA for VPN logins and an IDS, so an attacker who gets past one layer still faces the others.

## 2. What is the difference between TCP and UDP?

**My answer:** **TCP** is connection-oriented and reliable. It uses a three-way handshake (SYN, SYN-ACK, ACK), numbers packets, retransmits lost ones and keeps them in order, so it suits web, SSH and email. **UDP** is connectionless and fast, with no handshake, no delivery guarantee and no ordering, so it suits DNS, video calls and gaming. Each has a security implication: TCP is vulnerable to **SYN floods**, which fill the half-open connection table, while UDP is easy to **spoof** and abuse for **amplification** attacks (DNS, NTP) because there is no handshake to verify the source. For example, a file download uses TCP because every byte matters, while a live call uses UDP because a late packet is worse than a lost one.

## 3. What is a firewall?

**My answer:** A firewall filters network traffic using rules based on source and destination IP, port, protocol and connection state, and decides to allow or deny each packet. The best practice is **default deny**: block everything and allow only what is needed. A **host firewall** (like `ufw`) protects one machine, while a **network firewall** protects a whole segment at the perimeter. For example, a web server's firewall allows 443 from anywhere and SSH only from the admin's IP, and drops the rest. A firewall can't stop attacks that arrive through allowed traffic, such as a malicious web request on port 443.

## 4. What is the difference between a stateful and a stateless firewall?

**My answer:** A **stateful** firewall tracks connections in a state table, so replies to connections started from inside are allowed automatically. A **stateless** firewall judges each packet on its own, with no memory, so you must write explicit rules for return traffic as well. Stateful filtering is easier to manage and safer, while stateless filtering is faster and simpler. In AWS, a **Security Group** is stateful and a **Network ACL** is stateless. For example, if my browser connects to a website on port 443, a stateful firewall lets the reply in without a rule, but a NACL needs an inbound rule for the high ephemeral ports.

## 5. What are IDS and IPS?

**My answer:** An **IDS** (Intrusion Detection System) monitors traffic or logs for suspicious activity and raises alerts. An **IPS** (Intrusion Prevention System) does the same but sits inline and can block the malicious traffic. Both come as **network-based** (NIDS/NIPS, watching traffic on a segment) or **host-based** (HIDS/HIPS, watching one machine's files and logs). Detection uses signatures for known attacks, or anomaly detection for unusual behavior. For example, Snort or Suricata can alert on a port scan as an IDS, or drop the scanner's packets in IPS mode.

## 6. What is the difference between IDS and IPS?

**My answer:** An IDS **detects**, and an IPS **prevents**. An IDS is placed **out of band** (on a SPAN port or TAP) and receives a copy of the traffic, so it can't disrupt anything but it also can't stop an attack by itself. An IPS is placed **inline**, so it sees traffic first and can drop it, but a **false positive** can block legitimate users, and it can become a single point of failure. In control terms, an IDS is a **detective** control and an IPS is a **preventive** one. For example, I would start a new IPS rule in alert-only mode, tune out false positives, and then switch it to block.

## 7. What is a VPN?

**My answer:** A VPN (Virtual Private Network) creates an **encrypted tunnel** between a device and a VPN server or network. **Remote-access** VPNs connect one user to a private network, and **site-to-site** VPNs connect two networks, such as two offices. Common protocols are **IPsec**, **OpenVPN** and **WireGuard**. It protects traffic from eavesdropping on untrusted networks like public Wi-Fi and hides your IP from sites, but it does not make you anonymous (the provider can see traffic), and it doesn't protect against malware, phishing or a compromised device. For example, an employee on hotel Wi-Fi connects to the company VPN with MFA before opening internal systems.

## 8. What is a Man-in-the-Middle attack?

**My answer:** In a Man-in-the-Middle (MitM) attack, the attacker secretly sits between two parties, relaying and possibly reading or altering their communication while both believe they are talking directly. Attackers get into the path through **ARP spoofing**, **DNS spoofing**, a **rogue Wi-Fi access point** (evil twin) or a malicious DHCP server. The impact includes stolen passwords and session cookies, and altered data. The main defenses are **TLS with proper certificate validation**, HSTS, a VPN on untrusted networks, and never clicking through certificate warnings. For example, on a fake café hotspot, HTTPS stops the attacker from reading traffic, and the browser warns the user if a fake certificate is presented.

## 9. What is ARP spoofing?

**My answer:** ARP spoofing (poisoning) means sending forged ARP replies so that other devices map an IP address, often the gateway's, to the attacker's MAC address. It works because ARP has **no authentication**, and it only works on the **same local network** since ARP broadcasts don't cross routers. The result is that traffic flows through the attacker, enabling MitM, sniffing or DoS. It can be detected by **duplicate IP/MAC alerts** in Wireshark, tools like `arpwatch`, or a gateway MAC that suddenly changes in `ip neigh`. Defenses include **Dynamic ARP Inspection (DAI)**, port security, static ARP entries for critical hosts, segmentation, and end-to-end encryption.

## 10. What is DNS spoofing?

**My answer:** DNS spoofing or cache poisoning means giving a victim a forged DNS answer, so a real domain name resolves to an attacker's IP address. The user types the correct site name but lands on a fake server that can steal credentials or serve malware. It can be done by poisoning a resolver's cache, by a MitM on the local network, or by compromising a router. Detection includes comparing answers from different resolvers (`nslookup` against 1.1.1.1 and 8.8.8.8), unexpected IPs, and certificate warnings. Defenses include **DNSSEC** (signed answers), **DoH/DoT** (encrypted lookups), and **HTTPS with HSTS**, since a fake server can't present a valid certificate for the real domain.

## 11. What is network segmentation?

**My answer:** Network segmentation splits a network into separate zones, such as VLANs or subnets, and controls traffic between them with firewalls or ACLs. It **limits lateral movement**, reduces the attack surface and blast radius, and makes monitoring and compliance easier. Typical zones are guest Wi-Fi, staff, servers, IoT and management. For example, if a smart camera on the IoT VLAN is hacked, it still cannot reach the database server in the server VLAN. In the cloud, this is the same idea as a **VPC** with public and private subnets, where the database sits in a private subnet and only the web tier's Security Group can reach port 5432.

## 12. What is Wireshark used for?

**My answer:** Wireshark is a packet analyzer that captures network traffic and shows it in detail, protocol by protocol. I use **capture filters** to limit what is recorded and **display filters** (like `dns`, `tcp.flags.syn==1`, `tls`) to focus on what I need. It is used for troubleshooting (slow connections, failed handshakes) and for security work such as spotting ARP spoofing, port scans or clear-text credentials. For example, I used it to compare a clear-text HTTP request, where I could read the URL and headers, with an HTTPS connection, where only the handshake and server name were visible. It must only be used on **networks and traffic I own or am authorized to capture**, because captures can contain private data and unauthorized sniffing is illegal.

## 13. What does `ss -tulnp` show?

**My answer:** It lists the **listening** TCP and UDP sockets on a Linux machine: `-t` is TCP, `-u` is UDP, `-l` is listening, `-n` is numeric addresses and ports, and `-p` shows the owning process (run it with `sudo`). The local address shows exposure: `0.0.0.0` or `[::]` means the service listens on **all interfaces** (reachable from the network), while `127.0.0.1` means **local only**. It matters because every service on all interfaces is part of the **attack surface**. For example, `sshd` on `0.0.0.0:22` is exposed and should be restricted or disabled if unused, while `containerd` on `127.0.0.1:38551` is not reachable from outside.

## 14. What is the difference between HTTP and HTTPS?

**My answer:** HTTP sends everything in **clear text**, so anyone on the path can read or modify it. HTTPS is HTTP inside **TLS**, which provides encryption (confidentiality), integrity and **authentication** of the server through a certificate signed by a trusted CA. HTTP uses port **80** and HTTPS uses port **443**. What is still visible with HTTPS is the destination **IP address, port and domain name (SNI)**, plus traffic size and timing, but not the URL path, headers, cookies or content. For example, on public Wi-Fi a login over HTTP exposes the password to a sniffer, while over HTTPS the attacker sees only encrypted data. HTTPS doesn't make the site itself safe from phishing or vulnerabilities.

## 15. How would you secure a network?

**My answer:** I would use a layered approach. First I'd **inventory** the assets, data and threats so I know what needs protection, and I'd close or stop unneeded services (checking with `ss -tulnp`). Then I'd **segment** the network into guest, staff, server, IoT and management zones, and use **firewalls** with default deny, least-privilege rules and egress filtering. For access, I'd require a **VPN with MFA** and SSH keys, and keep RDP and admin interfaces off the internet. I'd **encrypt** with TLS everywhere, WPA3 or WPA2-Enterprise Wi-Fi, and disable clear-text protocols like Telnet and FTP, and I'd **harden and patch** devices and change default credentials. Finally, I'd **monitor** with logs, an IDS/IPS and a SIEM with alerts, and **prepare** with backups, an incident response plan, staff training and regular authorized tests. For example, for a small office I would put the database in a private subnet reachable only from the web server on port 5432, limit SSH to one admin IP, and alert on repeated failed logins (Windows event 4625).


---
## Self-assessment
| Questions | Confident (Y/N) | Needs review |
|---|---|---|
| 1-3 | | |
| 4-6 | | |
| 7-9 | | |
| 10-12 | | |
| 13-15 | | |
