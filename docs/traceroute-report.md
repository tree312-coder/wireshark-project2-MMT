# Part 3 — UDP vs ICMP Traceroute (Experiments 10–13)

**Author:** Đoàn Khánh Như (Nhu Kei)

## Environment

Both traces targeted 8.8.8.8 from Ubuntu 26.04 LTS under WSL 2, using Linux traceroute 2.1.6. Wireshark 4.6.10 on Windows 11 25H2 recorded the physical Wi-Fi interface. The capture contains 124,502 frames. Packet timestamps are relative to capture start. The host appears as **192.168.110.19** on Wi-Fi.

**Hop numbering.** Throughout this report, hop numbers follow the Ubuntu `traceroute` output. Hop 1 is the WSL gateway (**172.22.32.1**). It forwards probes before they reach the Windows Wi-Fi interface, so a probe for hop 3 is captured there with TTL 2. Tables label this packet field **TTL observed on Wi-Fi**. For run A, whose console log is unavailable, probe hop numbers are inferred using the same convention.

**Commands and records.** Step 1 used `traceroute -p 53 8.8.8.8`. Step 2 used the Linux ICMP method `traceroute -I 8.8.8.8`. The saved stdout records the results but does not echo the shell invocation, so any privilege prefix or output redirection cannot be verified. The specification gives `sudo traceroute -I 8.8.8.8` for Linux. The command prefix actually typed is not logged. Full stdout for both steps appears below.

**Which UDP run matches the log?** Two bursts share the destination and the 32-byte payload pattern 0x40 through 0x5f. Run A has 85 outgoing probes (38641–41888) and 27 matched replies. Run B has 87 outgoing probes (47521–49543) and 27 matched replies. Only B contains the hop-6 router triplet in the saved order by probe port and the hop-12 reply from 72.14.215.180 (47595). Experiment 10 identifies the first probes in the file. Console comparisons in Experiments 11–13 use B. The ICMP run has identifier 1000 and outgoing sequences 4–52. The [per-probe data](traceroute-data/probe-matches.csv) give timestamps, addressing, TTL, IP identification, ports, ICMP fields and matched replies. A blank reply means no match at this interface.

## Experiment 10 — UDP traceroute probes

<a id="q10-1"></a>

### Q10.1 — Which probes appear first, and what does `-p 53` control?

`traceroute -p 53 8.8.8.8` used UDP (IPv4 protocol 17). The display filter `ip.dst == 8.8.8.8 && udp && !icmp` excludes UDP headers embedded in ICMP errors. Probe identification also used the payload pattern, datagram length and burst timing.

| Frame | Time (s) | Traceroute hop (inferred) | TTL observed on Wi-Fi | Source port | Destination port | UDP payload |
|---:|---:|---:|---:|---:|---:|---:|
| 38641 | 230.136782900 | 4 |3 | 51755 | 63 | 32 B |
| 38642 | 230.136783200 | 5 |4 | 51805 | 66 | 32 B |
| 38643 | 230.136953500 | 2 |1 | 51758 | 57 | 32 B |
| 38644 | 230.136975400 | 4 |3 | 51839 | 62 | 32 B |
| 38645 | 230.136975500 | 2 |1 | 51845 | 56 | 32 B |
| 38646 | 230.137571400 | 6 |5 | 51829 | 68 | 32 B |

The Ethernet frame is **74 bytes** here: a 14-byte link header plus a **60-byte IPv4 packet**. IPv4 has a 20-byte header and carries a **40-byte UDP datagram**. Its 8-byte header leaves **32 bytes of payload**. The hex pane begins the payload at frame offset 0x2a, with octets 40 through 5f. The six high source ports vary without a monotonic sequence. The manual defines the destination-port progression; it does not prescribe these source-port values. The installed Ubuntu manual (`man traceroute`, option `-p port, --port=port`) specifies a base destination port incremented per probe for the default UDP method. With three probes per originating TTL, ports 53–55 belong to hop 1, 56–58 to hop 2, and so on. The installed manual gives a default of 16 simultaneous queries (`-N`), so multiple TTL groups can be outstanding. Capture order interleaves those groups; the precise scheduling or queue that reordered a particular pair cannot be located here. The port sequence across logical probes agrees with the manual even though the first six rows are out of port order.

![The six earliest UDP probes at the Wi-Fi interface. The selected IPv4 header belongs to frame 38641.](../screenshots/traceroute/audit/six-ports-marked.png)

*Figure 1. The six earliest UDP probes at the Wi-Fi interface. The selected IPv4 header belongs to frame 38641.* [Full original](../screenshots/traceroute/audit/six-ports-raw.png)

![The 40-byte UDP datagram includes an eight-byte header and 32 bytes of sequential data.](../screenshots/traceroute/audit/udp-payload-marked.png)

*Figure 2. The 40-byte UDP datagram includes an eight-byte header and 32 bytes of sequential data.* [Full original](../screenshots/traceroute/audit/udp-payload-tree-raw.png)

![Supplementary terminal record. The installed Linux manual describes an incrementing UDP base port.](../screenshots/traceroute/audit/manual-marked.png)

*Figure 3. Supplementary terminal record. The installed Linux manual describes an incrementing UDP base port.* [Full original](../screenshots/traceroute/exp10-04-man-traceroute.png)

![UDP destination port 68 triggers BOOTP decoding.](../screenshots/traceroute/part3-evidence/bootp-marked.png)

*Figure 4. UDP destination port 68 triggers BOOTP decoding.* [Full original](../screenshots/traceroute/part3-evidence/bootp-raw.png)

No separate stdout from run A was retained. The six frames above describe capture order at Wi-Fi. They cannot identify the first six datagrams created inside Ubuntu.

<a id="q10-2"></a>

### Q10.2 — What source, TTL groups and first response are visible on Wi-Fi?

The command sends **three probes per traceroute hop**. In run B, hop 1 has three gateway results in the console. Hops 2–30 each have three outgoing probes on Wi-Fi. In run A, the same groups each have three captured probes except hops 23 and 24, where two each were captured (ports 121 and 124 are absent). The capture cannot establish where those two went. In A, 13 probes (38641–38653) preceded the first matched response, 38654, from 192.168.110.1 for 38645. The last probe before that reply was 38653, for **hop 5** (TTL 4 on Wi-Fi). In B the count is also 13, ending at 47533 for **hop 5** (TTL 4 on Wi-Fi), before reply 47535. The first *terminal* reply, from the virtual gateway, is outside the capture.

The Windows Wi-Fi address is the forwarded source. The capture and stdout give the WSL gateway but do not give the guest's pre-NAT source address. A gateway address must not be reported as the guest address.

| Traceroute hop | TTL observed on Wi-Fi | Run A: Wi-Fi probes per hop | Run B: Wi-Fi probes per hop |
|---|---|---:|---:|
| 1 (WSL gateway) | — | 0 | 0 |
| 2–22 | 1–21 | 3 | 3 |
| 23–24 | 22–23 | 2 | 3 |
| 25–30 | 24–29 | 3 | 3 |

These are counts of matching outbound records grouped by `ip.ttl`. The pre-reply count uses the outbound signature plus `frame.number < 38654`. Frame 38654 carries outer TTL 64. It quotes IP ID 0x9e84, source port 51845 and destination port 56 from frame 38645. The quoted TTL 1 and the last outgoing TTL 4 answer different questions. The log for B begins at the gateway, then the LAN router:

**UDP console excerpt**

```text
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.690 ms  0.825 ms  1.998 ms
 2  192.168.110.1 (192.168.110.1)  4.026 ms  4.232 ms  3.046 ms
```

![The filter counts 13 outgoing probes before frame 38654. The last is a hop 5 probe with TTL 4 on Wi-Fi.](../screenshots/traceroute/audit/before-first-marked.png)

*Figure 5. The filter counts 13 outgoing probes before frame 38654. The last is a hop 5 probe with TTL 4 on Wi-Fi.* [Full original](../screenshots/traceroute/audit/before-first-raw.png)

![Capture order at the first observed UDP response.](../screenshots/traceroute/part3-evidence/first-reply-marked.png)

*Figure 6. Capture order at the first observed UDP response.* [Full original](../screenshots/traceroute/part3-evidence/first-reply-raw.png)

![Frame 38654 quotes the datagram sent as frame 38645.](../screenshots/traceroute/audit/first-quote-marked.png)

*Figure 7. Frame 38654 quotes the datagram sent as frame 38645.* [Full original](../screenshots/traceroute/audit/first-quote-tree-raw.png)

<a id="q10-3"></a>

### Q10.3 — Which probes does Wireshark decode as DNS?

The literal filter `dns` displays 805 packets across the complete file. Frame 38660 is an ordinary PTR lookup for `1.110.168.192.in-addr.arpa` sent to **192.168.110.1:53**. A UDP port associated with DNS can cause Wireshark to try that dissector; a syntactically invalid body may then be flagged as malformed. A separate full-file search for outbound UDP to **8.8.8.8:53** returns zero.

No outgoing traceroute probe appears under `dns`. Intersecting that display filter with the outbound probe signature yields zero. Neither run shows an outgoing Wi-Fi probe to port 53. Other port-based dissectors still activate: 38646 goes to UDP 68 and Wireshark labels its sequential payload malformed BOOTP. A dissector label alone does not establish application traffic. These probe bytes contain no DNS question for the resolver.

![A genuine DNS lookup asks the local resolver for a reverse name during the trace.](../screenshots/traceroute/audit/dns-only-marked.png)

*Figure 8. A genuine DNS lookup asks the local resolver for a reverse name during the trace.* [Full original](../screenshots/traceroute/audit/dns-only-raw.png)

![No outgoing UDP packet on Wi-Fi addressed both 8.8.8.8 and destination port 53.](../screenshots/traceroute/audit/port53-marked.png)

*Figure 9. No outgoing UDP packet on Wi-Fi addressed both 8.8.8.8 and destination port 53.* [Full original](../screenshots/traceroute/audit/port53-raw.png)

![The DNS dissector matches no outgoing traceroute payload.](../screenshots/traceroute/part3-evidence/dns-marked.png)

*Figure 10. The DNS dissector matches no outgoing traceroute payload.* [Full original](../screenshots/traceroute/part3-evidence/dns-raw.png)

## Experiment 11 — ICMP Time Exceeded and UDP responses

<a id="q11-1"></a>

### Q11.1 — Which routers answered at hops 1 and 3, and what did their errors quote?

| Traceroute hop | Router source | Captured evidence |
|---|---|---|
| 1 | 172.22.32.1 | Three replies in stdout. TTL expiry implies ICMP Time Exceeded, type 11/code 0, but the type/code cannot be measured on Wi-Fi for this hop. |
| 2 (first router seen on Wi-Fi) | 192.168.110.1 | Frames 47535, 47536 and 47538, all type 11/code 0. |
| 3 | 192.168.1.1 | Frames 47542, 47543 and 47545, all type 11/code 0. |

In 47542 the **outer** IPv4 packet runs from 192.168.1.1 to 192.168.110.19, TTL 63, protocol 1, ID 0x4718. ICMP carries the original IPv4 header and UDP header, enough to identify the probe. The **quoted** packet runs from 192.168.110.19 to 8.8.8.8, protocol 17, ID 0xa9fe, with ports 65417 → 59. For hop 3, frame 47521 shows the outgoing probe with TTL 2 on Wi-Fi. Frame 47542 quotes that probe with TTL 1 at expiry; its outer TTL 63 belongs to the router's returning packet. Some errors carry payload beyond the UDP header. For an ICMP probe, the analogous match uses Echo identifier and sequence: frame 117723 quotes identifier 1000, sequence 4, from request 117710.

**UDP console excerpt**

```text
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.690 ms  0.825 ms  1.998 ms
 3  192.168.1.1 (192.168.1.1)  4.805 ms  6.316 ms  5.286 ms
```

![No IPv4 frame on this interface contains the WSL gateway address.](../screenshots/traceroute/audit/gateway-marked.png)

*Figure 11. No IPv4 frame on this interface contains the WSL gateway address.* [Full original](../screenshots/traceroute/audit/gateway-raw.png)

![The hop-3 response quotes the same IP identification and UDP port pair as the outbound probe.](../screenshots/traceroute/audit/hop3-quote-marked.png)

*Figure 12. The hop-3 response quotes the same IP identification and UDP port pair as the outbound probe.* [Full original](../screenshots/traceroute/audit/hop3-quote-tree-raw.png)

<a id="q11-2"></a>

### Q11.2 — Which probe caused reply 47542, and how does its RTT compare?

For the first probe of hop 3 (port 59), Wi-Fi RTT = (308.618011300 − 308.613712100) × 1000 = **4.2992 ms**. The console prints **4.805 ms** at that position, 0.5058 ms longer. The process times the round trip inside WSL, while the Wi-Fi timestamps exclude travel between WSL and the physical interface. Scheduling and timestamp placement can also contribute.

**UDP console excerpt**

```text
 3  192.168.1.1 (192.168.1.1)  4.805 ms  6.316 ms  5.286 ms
```

![Two capture timestamps for the hop-3 RTT.](../screenshots/traceroute/part3-evidence/hop3-rtt-marked.png)

*Figure 13. Two capture timestamps for the hop-3 RTT.* [Full original](../screenshots/traceroute/part3-evidence/hop3-rtt-raw.png)

<a id="q11-3"></a>

### Q11.3 — Did any ICMP error quote one of the three probes for the silent hop?

**UDP console excerpt**

```text
 9  * * *
```

Both logs show three unanswered probes at **hop 9**. In UDP run B, those probes have **TTL 8 on Wi-Fi**. Frames 47567, 47569 and 47572 have port pairs 65359 → 77, 65376 → 78 and 65333 → 79. Searching the entire file for ICMP type 3 and type 11 quoting each exact pair and destination 8.8.8.8 gives zero matches for both types. There is no arrival timestamp to compare with a deadline for these three probes. Hop 10 answered, so the missing replies at hop 9 do not establish a break in forwarding.

![Three outgoing probes for the silent hop.](../screenshots/traceroute/audit/hop9-probes-marked.png)

*Figure 14. Three outgoing probes for the silent hop.* [Full original](../screenshots/traceroute/part3-evidence/hop9-probes-raw.png)

![No matching Destination Unreachable for hop 9.](../screenshots/traceroute/part3-evidence/hop9-unreachable-marked.png)

*Figure 15. No matching Destination Unreachable for hop 9.* [Full original](../screenshots/traceroute/part3-evidence/hop9-unreachable-raw.png)

![No matching Time Exceeded for hop 9.](../screenshots/traceroute/part3-evidence/hop9-expired-marked.png)

*Figure 16. No matching Time Exceeded for hop 9.* [Full original](../screenshots/traceroute/part3-evidence/hop9-expired-raw.png)

Hop 5 illustrates a different case. Its first probe (47524, port 65) has a matching response from 172.16.0.2 in 47582 after **26.7471 ms**, despite the first console position showing a star. The capture proves arrival at Wi-Fi. The log does not give a per-probe deadline or show whether WSL delivered that error to traceroute. An adaptive timeout or loss before the application received the reply could explain the discrepancy; the timestamps alone cannot distinguish them.

<a id="q11-4"></a>

### Q11.4 — Which router answered each probe at the same hop?

Hop 6 has three distinct responders for three probes with the same outgoing Wi-Fi TTL of 5. The original IP ID and port pair inside each error identify the corresponding outbound probe.

| Traceroute hop | TTL observed on Wi-Fi | UDP ports | Quoted IP ID | Probe → reply | Router | Wi-Fi RTT | Console RTT |
|---:|---:|---|---|---|---|---:|---:|
| 6 | 5 | 65377 → 68 | 0x9ecc | 47530 → 47560 | 27.68.210.34 | 11.9771 ms | 13.307 ms |
| 6 | 5 | 65384 → 69 | 0xef8b | 47540 → 47563 | 27.68.209.197 | 11.0324 ms | 11.560 ms |
| 6 | 5 | 65375 → 70 | 0xb8fa | 47541 → 47559 | 27.68.208.70 | 8.2177 ms | 8.716 ms |

Equal-cost paths can distribute flows by IP addresses, protocol and transport ports. Changing the UDP ports changes that input. The addresses establish multiple responding interfaces at this distance; the data do not identify a router's actual selection algorithm.

**UDP console excerpt**

```text
 6  localhost (27.68.210.34)  13.307 ms localhost (27.68.209.197)  11.560 ms localhost (27.68.208.70)  8.716 ms
```

![Supplementary console record. Saved UDP stdout shown in a Windows console; the three addresses occur on one hop line.](../screenshots/traceroute/audit/console-hop6-marked.png)

*Figure 17. Supplementary console record. Saved UDP stdout shown in a Windows console; the three addresses occur on one hop line.* [Full original](../screenshots/traceroute/audit/console-hop6-raw.png)

![Each of the three hop-6 replies can be paired by quoted ports and IP ID.](../screenshots/traceroute/audit/routers-marked.png)

*Figure 18. Each of the three hop-6 replies can be paired by quoted ports and IP ID.* [Full original](../screenshots/traceroute/audit/routers-detail-raw.png)

![ICMP type 11/code 0 quotes the first hop-6 probe.](../screenshots/traceroute/part3-evidence/multipath-marked.png)

*Figure 19. ICMP type 11/code 0 quotes the first hop-6 probe.* [Full original](../screenshots/traceroute/part3-evidence/multipath-raw.png)

## Experiment 12 — ICMP Echo traceroute

<a id="q12-1"></a>

### Q12.1 — Which Echo Request fields stay constant or change?

The `-I` probes are ICMP Echo Requests, type 8/code 0, IPv4 protocol 1. Identifier 1000 (0x03e8) stays constant. Sequence increases by one per probe. For hop 2, frames 117710–117712 have sequences 4–6 and TTL 1 on Wi-Fi. Frame 117713 begins hop 3 with sequence 7 and TTL 2 on Wi-Fi. Intermediate routers can send type 11/code 0, quoting the original Echo header.

The measured identifier and sequence are the big-endian fields on Wi-Fi. No guest-side capture is available to test whether NAT rewrote the identifier. The text “no response found” in the request list refers to a direct Echo Reply; the early request 117710 did receive a quoted Time Exceeded in 117723.

**ICMP console excerpt**

```text
 2  192.168.110.1 (192.168.110.1)  3.324 ms  3.322 ms  3.322 ms
 3  192.168.1.1 (192.168.1.1)  5.847 ms  5.969 ms  5.968 ms
```

![The Echo identifier stays constant as the sequence advances and TTL changes between groups.](../screenshots/traceroute/audit/requests-marked.png)

*Figure 20. The Echo identifier stays constant as the sequence advances and TTL changes between groups.* [Full original](../screenshots/traceroute/audit/requests-tree-raw.png)

![The IPv4 header of Echo Request 117710 on the physical interface.](../screenshots/traceroute/audit/echo-ip-marked.png)

*Figure 21. The IPv4 header of Echo Request 117710 on the physical interface.* [Full original](../screenshots/traceroute/audit/echo-ip-raw.png)

<a id="q12-2"></a>

### Q12.2 — How does the ICMP trace end, and how many hops are there?

At hop 15, requests 117800–117802 were captured on Wi-Fi with TTL **14** and sequences 43–45. Frames 117814–117816 returned directly from 8.8.8.8 as Echo Replies (type 0/code 0), with the same identifier and corresponding sequences. The return IPv4 TTL was **113**. The destination occupies hop **15**, after 14 preceding hop positions including the WSL gateway and silent hop 9. For sequence 43, (818.977061000 − 818.951453200) × 1000 = **25.6078 ms** at Wi-Fi, compared with the first console RTT of **25.973 ms**.

**ICMP console excerpt**

```text
15  dns.google (8.8.8.8)  25.973 ms  25.971 ms  25.969 ms
```

![The three replies from the destination echo sequences 43–45 of the three printed final-hop probes.](../screenshots/traceroute/audit/final-marked.png)

*Figure 22. The three replies from the destination echo sequences 43–45 of the three printed final-hop probes.* [Full original](../screenshots/traceroute/audit/final-tree-raw.png)

The last reply **in capture order** is 117826 (sequence 51). Its request was 117812. It is one of the already outstanding probes beyond the last printed hop.

<a id="q12-3"></a>

### Q12.3 — Which Linux method corresponds to Windows tracert?

Windows `tracert 8.8.8.8` uses ICMP Echo probes, corresponding to the Linux `-I` method. It has no option for the incrementing UDP destination ports of Step 1. Starting on Windows also changes the source vantage point by omitting the WSL gateway.

## Experiment 13 — UDP vs ICMP comparison

<a id="q13-1"></a>

### Q13.1 — What did the two trace methods actually report and send?

| Metric | UDP (run B) | ICMP Echo |
|---|---|---|
| Hops shown by traceroute | 30 | 15 |
| Last responding traceroute hop | 12, 72.14.215.180 (47595) | 15, 8.8.8.8 (117814–117816 for the printed hop) |
| Fully unanswered lines | 19: hop 9 and hops 13–30 | 1: hop 9 |
| Probe positions printed | 90 (30 × 3) | 45 (15 × 3) |
| Outbound probes captured on Wi-Fi | 87, destination ports 56–142 | 49, sequences 4–52 |
| Total sent, inferred including WSL hop 1 | 90 (87 + 3 gateway probes) | 52 (49 + 3 gateway probes) |
| Matched responses on Wi-Fi | 27 Time Exceeded | 36 Time Exceeded and 10 Echo Replies |
| End condition | 30-hop limit; no matching reply from the destination | Destination reached; console ends with three Echo RTTs |

The ICMP logger prints three positions through hop 15, yet **seven additional requests** (sequences 46–52, outgoing TTLs 15–17 on Wi-Fi) were already outbound before the first Echo Reply arrived. All seven also received replies. Concurrent probing explains how 52 probes could be sent while only 45 positions were printed. The three local probes in each inferred total come from the gateway line and the port/sequence gap, not from frames on Wi-Fi.

**UDP console excerpt**

```text
12  * 72.14.215.180 (72.14.215.180)  29.709 ms *
30  * * *
```

**ICMP console excerpt**

```text
 9  * * *
15  dns.google (8.8.8.8)  25.973 ms  25.971 ms  25.969 ms
```

![UDP B outgoing count.](../screenshots/traceroute/part3-evidence/udp-count-marked.png)

*Figure 23. UDP B outgoing count.* [Full original](../screenshots/traceroute/part3-evidence/udp-count-raw.png)

![ICMP outgoing count.](../screenshots/traceroute/part3-evidence/echo-count-marked.png)

*Figure 24. ICMP outgoing count.* [Full original](../screenshots/traceroute/part3-evidence/echo-count-raw.png)

<a id="q13-2"></a>

### Q13.2 — What does the UDP trace establish about the destination and DNS?

A UDP probe to a closed destination port normally elicits ICMP Destination Unreachable, type 3/code 3. In B, the last observed response was **Time Exceeded** from 72.14.215.180, quoting 47580. No matching Port Unreachable or UDP reply established arrival at 8.8.8.8. None of the first six probes targeted DNS port 53. Under the observed port progression, the base-port probe belonged to the hop 1 group and could expire at the WSL gateway. None of the traceroute probes provides evidence of reaching the DNS service. Silence cannot distinguish an outbound drop, silent destination, return-path filtering or ICMP rate limiting.

<a id="q13-3"></a>

### Q13.3 — Which method is useful for tracing the path to a DNS server?

For path discovery to this server, ICMP Echo provided the more complete trace in this run. Firewalls can apply separate policies to Echo, UDP ports and returning ICMP errors; routers may also limit error generation while continuing to forward traffic. Service reachability is a separate measurement: a valid DNS query to port 53 with a matching DNS response would demonstrate it. Neither an Echo Reply nor a UDP port sweep establishes that result.

## Console records

**Step 1 — Ubuntu/WSL, UDP.** [Original stdout](traceroute-data/udp-traceroute.txt)

```text
traceroute to 8.8.8.8 (8.8.8.8), 30 hops max, 60 byte packets
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.690 ms  0.825 ms  1.998 ms
 2  192.168.110.1 (192.168.110.1)  4.026 ms  4.232 ms  3.046 ms
 3  192.168.1.1 (192.168.1.1)  4.805 ms  6.316 ms  5.286 ms
 4  10.133.0.2 (10.133.0.2)  8.961 ms  8.956 ms  13.358 ms
 5  * 172.16.0.24 (172.16.0.24)  7.258 ms 172.16.0.26 (172.16.0.26)  11.838 ms
 6  localhost (27.68.210.34)  13.307 ms localhost (27.68.209.197)  11.560 ms localhost (27.68.208.70)  8.716 ms
 7  10.0.245.97 (10.0.245.97)  5.604 ms  5.598 ms  7.155 ms
 8  10.0.245.98 (10.0.245.98)  9.319 ms  9.308 ms  9.303 ms
 9  * * *
10  125.234.123.31.hcm.viettel.vn (125.234.123.31)  25.187 ms 125.234.123.39.hcm.viettel.vn (125.234.123.39)  29.050 ms  26.861 ms
11  * localhost (27.68.250.170)  24.903 ms localhost (27.68.250.208)  25.912 ms
12  * 72.14.215.180 (72.14.215.180)  29.709 ms *
13  * * *
14  * * *
15  * * *
16  * * *
17  * * *
18  * * *
19  * * *
20  * * *
21  * * *
22  * * *
23  * * *
24  * * *
25  * * *
26  * * *
27  * * *
28  * * *
29  * * *
30  * * *
```

**Step 2 — Ubuntu/WSL, ICMP.** [Original stdout](traceroute-data/icmp-traceroute.txt)

```text
traceroute to 8.8.8.8 (8.8.8.8), 30 hops max, 60 byte packets
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.523 ms  0.497 ms  0.495 ms
 2  192.168.110.1 (192.168.110.1)  3.324 ms  3.322 ms  3.322 ms
 3  192.168.1.1 (192.168.1.1)  5.847 ms  5.969 ms  5.968 ms
 4  10.133.0.2 (10.133.0.2)  18.861 ms  19.053 ms  19.052 ms
 5  172.16.0.24 (172.16.0.24)  9.062 ms  9.061 ms  10.440 ms
 6  localhost (27.68.208.72)  12.017 ms  8.432 ms  8.211 ms
 7  10.0.245.97 (10.0.245.97)  5.866 ms  8.917 ms *
 8  10.0.245.98 (10.0.245.98)  8.867 ms * *
 9  * * *
10  125.234.123.39.hcm.viettel.vn (125.234.123.39)  37.162 ms  37.160 ms  37.166 ms
11  125.234.123.137.hcm.viettel.vn (125.234.123.137)  30.771 ms  30.767 ms  28.146 ms
12  142.251.203.150 (142.251.203.150)  38.631 ms  38.628 ms  29.487 ms
13  108.170.235.75 (108.170.235.75)  24.396 ms  24.385 ms  24.384 ms
14  72.14.232.101 (72.14.232.101)  29.506 ms  29.495 ms  29.493 ms
15  dns.google (8.8.8.8)  25.973 ms  25.971 ms  25.969 ms
```

## Self-review checklist

- [x] Both methods are present in the same capture.
- [x] Complete stdout from each WSL run is included.
- [x] Probe numbers and matches use the original frame numbering.
- [x] Each figure links to the original Windows Wireshark screenshot and marks the evidence on a copy.
