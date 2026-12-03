# Part 3 · Traceroute

Đoàn Khánh Như (Nhu Kei) · Group 3 · Computer Networking · Experiments 10–13

**The UDP trace printed 30 hops and stopped receiving replies after hop 10. ICMP Echo first reached 8.8.8.8 at TTL 14.** At the same capture interface, the first gateway returned a Time Exceeded message for each method.

## Capture and measurement

Ubuntu 26.04 LTS in WSL2, kernel 6.18.33.1-microsoft-standard-WSL2, Linux traceroute 2.1.6. The route lookup returned `8.8.8.8 via 172.22.32.1 dev eth0 src 172.22.34.39`. Inside Ubuntu, dumpcap 4.6.4 recorded eth0 continuously with no capture filter. The two commands ran in order. A one-second buffer drain followed the second command before SIGINT. The full capture contains 232 frames, zero reported drops and 20.334268008 seconds between the first and last frames.


```text
traceroute -p 53 8.8.8.8
traceroute -I 8.8.8.8
```


All frame numbers refer to the complete `Package/traceroute.pcapng`. Times are seconds relative to frame 1; packet RTT is reply time minus probe time. For ICMP errors, the outer source and type/code identify the router and its response. The quoted inner IP header and UDP ports or Echo identifier/sequence identify the original probe. The full console logs follow the analysis.

## Experiment 10 · UDP probes

**Q1. First six probes.** IPv4 protocol 17 carries UDP. Each IPv4 packet is 60 bytes, with a 20-byte IP header, eight-byte UDP header and 32 payload bytes. The source port varies. The destination starts at 53 and increases by one for every probe, including probes with the same TTL. This matches the installed Linux `man traceroute` description of `-p` as the UDP destination-port base.

| Frame | TTL | Source port | Destination port | Payload (B) |
| --- | --- | --- | --- | --- |
| 1 | 1 | 40315 | 53 | 32 |
| 2 | 1 | 60901 | 54 | 32 |
| 3 | 1 | 54019 | 55 | 32 |
| 4 | 2 | 37592 | 56 | 32 |
| 5 | 2 | 43972 | 57 | 32 |
| 6 | 2 | 52259 | 58 | 32 |

![1. First six probes. UDP length 40 includes an eight-byte UDP header.](../screenshots/traceroute/wsl/first-six.png)

*1. First six probes. UDP length 40 includes an eight-byte UDP header.*


<!-- page -->

## Experiment 10 · Send order and DNS decoding

**Q2. Source and concurrency.** The source is **172.22.34.39**. In Step 1 there were three outgoing probes per TTL for TTL 1–30. Frames 1–16 were already sent when frame 17 returned from the first gateway. Frame 16 carried TTL 6. The program had several TTLs in flight while awaiting replies.

![2. Frame 16 (TTL 6) immediately precedes the first matching ICMP reply, frame 17.](../screenshots/traceroute/wsl/first-reply.png)

*2. Frame 16 (TTL 6) immediately precedes the first matching ICMP reply, frame 17.*

**Q3. DNS display filter.** The plain `dns` filter matched frames **1 and 17**. Only frame 1 was an outgoing probe; frame 17 contained the quoted copy. UDP destination port 53 selected the DNS dissector. The probe payload runs from hex 40 through 5f and Wireshark reports a malformed DNS packet; the bytes contain no valid DNS question. The remaining Step 1 probes used destination ports 54–142.

![3. Port 53 prompts a DNS decode; the payload is malformed as DNS.](../screenshots/traceroute/wsl/dns.png)

*3. Port 53 prompts a DNS decode; the payload is malformed as DNS.*

**Console, UDP hop 1.** The three printed RTTs correspond to the three initial probes.

```text
1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.655 ms  0.628 ms  0.621 ms
```



<!-- page -->

## Experiment 11 · Match the ICMP quotes

**Q1. Hop 1 and hop 3.** Both routers returned IPv4 ICMP **11/0** (Time Exceeded, TTL expired in transit). Frame 17 contains the entire original IPv4 datagram, including 32 payload bytes. Frame 27 contains the inner 20-byte IPv4 header and eight-byte UDP header. Its quoted header retains the original IP total-length field of 60, although the payload bytes themselves were not copied. Quoted TTL is 1 in both replies.

| Hop | Probe → reply | Router | Inner IP ID | Quoted UDP ports | ICMP |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 → 17 | 172.22.32.1 | 0x372c | 40315 → 53 | 11 / 0 |
| 3 | 7 → 27 | 100.117.0.1 | 0x2a08 | 52816 → 59 | 11 / 0 |

**Q2. RTT from the wire.** For hop 3, frame 27 (0.007131557 s) minus frame 7 (0.000041432 s) gives **7.090125 ms**. Traceroute printed **7.090 ms** in its first slot, the same at displayed precision. For hop 1, frames 1 → 17 give 0.641290 ms versus 0.655 ms in the console. Console and capture use different timing points. Echo error matching works similarly: frames 129 → 157 carry ID 502 and sequence 7, with router 100.117.0.1 returning 11/0.

![4. Original probes and quoted replies. Compare sender, inner IP ID, type/code and UDP ports.](../screenshots/traceroute/wsl/routers.png)

*4. Original probes and quoted replies. Compare sender, inner IP ID, type/code and UDP ports.*


```text
1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.655 ms  0.628 ms  0.621 ms
3  100.117.0.1 (100.117.0.1)  7.090 ms  7.086 ms *
5  * static.vnpt.vn (113.171.49.121)  7.063 ms static.vnpt.vn (113.171.50.101)  7.059 ms
```


**Q4. Multipath.** At UDP hop 5 the console printed two different addresses. Probe 13 (44598 → 65) had no matched reply. Probe 14 (45850 → 66) matched frame 29 from 113.171.49.121; probe 15 (60696 → 67) matched frame 30 from 113.171.50.101. Both had outgoing TTL 5. A router can hash flows across equal-cost paths; changing UDP ports can change the chosen next hop. This explains a possible mechanism; the routing configuration is not observable here.


<!-- page -->

## Experiment 11 · A silent hop

**Q3. UDP hop 7.** The console printed three timeouts. The outgoing filter `ip.ttl == 7 && ip.dst == 8.8.8.8 && udp && !icmp` selects frames 25, 34 and 35. To find replies we searched the complete capture for each original source/destination port pair inside ICMP. Restricting ICMP replies to outer TTL 7 would miss replies returning from a router.

![5. The three UDP probes with outgoing TTL 7 and distinct port pairs.](../screenshots/traceroute/wsl/silent-probes.png)

*5. The three UDP probes with outgoing TTL 7 and distinct port pairs.*

![6. Destination Unreachable filter for the three port pairs; zero displayed.](../screenshots/traceroute/wsl/silent-type3.png)

*6. Destination Unreachable filter for the three port pairs; zero displayed.*

![7. Time Exceeded filter for the same port pairs; zero displayed.](../screenshots/traceroute/wsl/silent-type11.png)

*7. Time Exceeded filter for the same port pairs; zero displayed.*


```text
7  * * *
```


No matching type 3 or type 11 packet arrived in this recording, including after the hop was printed. There is no late-reply RTT to compare. A timeout alone cannot distinguish forwarding loss, ICMP rate limiting, filtering, or a lost return packet.


<!-- page -->

## Experiment 12 · ICMP Echo probes

**Q1. Probe fields.** The second command used IPv4 protocol 1, ICMP Echo Request **8/0**. Frames 123–125 have TTL 1, identifier **502**, and sequences 1–3. The identifier stayed fixed; sequence advanced with every request. TTL advanced for successive groups of three. Intermediate Time Exceeded messages quote the original Echo header, preserving its identifier and sequence.

**Q2. Destination.** Frame 195 was sent at TTL 14 with sequence 40. Frame 203 came directly from 8.8.8.8 with **Echo Reply 0/0**, identifier 502 and sequence 40. The elapsed time was 32.556057 ms (console 32.556 ms). The destination occupies hop 14, after 13 intermediate hop positions. The capture contains requests up to TTL 19 because probes were already in flight. Frames 207/208 also answered sequences 41/42, despite the two stars in the last printed console row. Printed slots and captured replies are recorded separately.

![8. Echo identifier, sequence, TTL and outer/quoted type. Frame 203 is the first target reply.](../screenshots/traceroute/wsl/target.png)

*8. Echo identifier, sequence, TTL and outer/quoted type. Frame 203 is the first target reply.*


```text
1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.766 ms  0.746 ms  0.746 ms
3  100.117.0.1 (100.117.0.1)  7.949 ms  8.137 ms  8.136 ms
14  dns.google (8.8.8.8)  32.556 ms * *
```


**Q3. Windows equivalent.** Windows IPv4 `tracert` uses ICMP Echo Requests with increasing TTL, corresponding to Step 2. It has no option to send the Step 1 UDP probes or increment a UDP destination port from 53.


<!-- page -->

## Experiment 13 · What each method measured

**Q1. Comparison.** A star line below means a line with three stars. Partially answered lines are included in the printed hop count. Totals count outgoing packets in the complete file; they exclude quoted inner packets.

| Measurement | Step 1 · UDP | Step 2 · ICMP Echo |
| --- | --- | --- |
| Printed hops | 30 | 14 |
| Last printed responder | Hop 10 · 113.171.33.31 | Hop 14 · 8.8.8.8 |
| All-star lines | 21 (7 and 11–30) | 0 |
| Outgoing probes | 90 (TTL 1–30) | 55 (TTL 1–19) |
| Matched replies | 23 Time Exceeded | 39 Time Exceeded + 16 Echo Replies |
| End condition | 30-hop limit, target unconfirmed | First target reply at TTL 14 |

![9. Outgoing UDP probe signature and Wireshark displayed count.](../screenshots/traceroute/wsl/udp-total.png)

*9. Outgoing UDP probe signature and Wireshark displayed count.*

![10. Outgoing Echo Requests excluding ICMP error quotes; displayed count.](../screenshots/traceroute/wsl/echo-total.png)

*10. Outgoing Echo Requests excluding ICMP error quotes; displayed count.*

**Q2. Did UDP reach DNS?** A closed UDP port normally elicits ICMP Destination Unreachable **3/3**. No such reply from 8.8.8.8 was observed. Frames 55–57 are type 11/0 from the last responding UDP hop. Only frame 1 addressed UDP port 53: TTL 1 expired at the guest gateway (frame 17). No probe in this run reached a **confirmed DNS service**. Later probes targeted other ports; silence does not establish where they were discarded.

**Q3. Choosing a trace.** Routers and firewalls can handle Echo Requests, changing UDP destination ports and ICMP error messages under different filtering and rate-limit policies. This capture demonstrates different outcomes but cannot identify a specific device policy. For reachability to this host, Echo reached the destination. To investigate the path used by DNS specifically, use a fixed-destination UDP/53 trace and verify service availability with a real DNS query; an Echo Reply alone says nothing about UDP/53.


<!-- page -->

## Console · Step 1

Ubuntu 26.04 LTS · WSL2 · `traceroute -p 53 8.8.8.8`

```text
traceroute to 8.8.8.8 (8.8.8.8), 30 hops max, 60 byte packets
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.655 ms  0.628 ms  0.621 ms
 2  192.168.1.1 (192.168.1.1)  2.625 ms  2.620 ms  2.614 ms
 3  100.117.0.1 (100.117.0.1)  7.090 ms  7.086 ms *
 4  172.17.10.138 (172.17.10.138)  8.654 ms *  8.643 ms
 5  * static.vnpt.vn (113.171.49.121)  7.063 ms static.vnpt.vn (113.171.50.101)  7.059 ms
 6  * static.vnpt.vn (113.171.49.209)  4.272 ms static.vnpt.vn (113.171.50.45)  3.859 ms
 7  * * *
 8  static.vnpt.vn (113.171.143.29)  28.914 ms static.vnpt.vn (113.171.17.205)  32.190 ms static.vnpt.vn (113.171.17.193)  32.181 ms
 9  static.vnpt.vn (113.171.146.65)  8.361 ms static.vnpt.vn (113.171.147.182)  8.356 ms static.vnpt.vn (113.171.146.65)  8.350 ms
10  static.vnpt.vn (113.171.33.31)  32.389 ms  35.653 ms  32.848 ms
11  * * *
12  * * *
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


<!-- page -->

## Console · Step 2

Ubuntu 26.04 LTS · WSL2 · `traceroute -I 8.8.8.8`

```text
traceroute to 8.8.8.8 (8.8.8.8), 30 hops max, 60 byte packets
 1  DESKTOP-N50LPVE.mshome.net (172.22.32.1)  0.766 ms  0.746 ms  0.746 ms
 2  192.168.1.1 (192.168.1.1)  2.628 ms  2.628 ms *
 3  100.117.0.1 (100.117.0.1)  7.949 ms  8.137 ms  8.136 ms
 4  172.17.10.130 (172.17.10.130)  7.321 ms  7.320 ms  7.319 ms
 5  static.vnpt.vn (113.171.49.121)  7.318 ms  7.317 ms  7.316 ms
 6  static.vnpt.vn (113.171.49.193)  7.920 ms  3.649 ms  3.621 ms
 7  static.vnpt.vn (123.29.12.19)  3.847 ms * *
 8  static.vnpt.vn (113.171.143.29)  29.256 ms  29.251 ms  32.836 ms
 9  static.vnpt.vn (113.171.146.65)  10.809 ms  10.806 ms  10.804 ms
10  static.vnpt.vn (113.171.33.31)  35.858 ms  35.855 ms  35.853 ms
11  72.14.221.80 (72.14.221.80)  34.159 ms  36.112 ms  36.080 ms
12  209.85.244.201 (209.85.244.201)  35.643 ms  39.668 ms  39.652 ms
13  216.239.43.61 (216.239.43.61)  33.095 ms  33.083 ms  33.081 ms
14  dns.google (8.8.8.8)  32.556 ms * *
```

**Private handoff.** Complete original PCAPNG, 28,252 bytes, 232 frames. Archive containing just the unmodified capture: 5,436 bytes.

SHA-256: `5a83b844c87672399f7c051b0a83594c474c19eb8bbdd80a51b586484f5e287d`
