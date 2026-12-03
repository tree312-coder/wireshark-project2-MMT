# Part 1 — DNS over UDP and TCP

Thiên Trí (Treé) · Group 3 · Computer Networking, HCMUS · HK1 2026–2027

The recursive resolver returned three IPv4 addresses for **tuoitre.vn**. The root server instead returned a delegation for **vn.** Its full DNS message occupied 520 bytes, eight bytes above the classic UDP limit. Ubuntu nslookup retried the same question over TCP with a new transaction ID.

## Capture and measurement method

One interactive BIND nslookup 9.20.24 process ran in Ubuntu 26.04.1 LTS on WSL 2 (WSL 3.0.5.0, Linux 6.18.58.1). After `resolvectl flush-caches`, Wireshark dumpcap 4.6.4 recorded **eth0** without a capture filter. The client address at this interface was 172.21.27.127. An independent UDP/TCP connectivity test preceded the cache flush. The appendix preserves the prompts, commands and output of the measured session, including `set debug`.

The packaged file contains **51 frames and 8,148 bytes**. The first and last frames were timestamped 08:38:43.626509162 and 08:38:44.505497644 on 3 December 2026 (UTC+7), an interval of 0.878988482 s. Dumpcap reported zero drops. Frame numbers throughout identify the complete `Package/dns_udp_tcp.pcapng`.

Frame length includes the captured Ethernet header. IPv4 Total Length starts at the IP header. UDP Length includes its eight-byte header. TCP payload length excludes the TCP header. DNS message length starts at the transaction ID and excludes the TCP length prefix. All timings are client-side observations including network transit.

## Experiment 1 — DNS over UDP

**Q1. Service and endpoints.** Frame **1** carries an A query from 172.21.27.127:49765 to 8.8.8.8:53. Frame **2** reverses the endpoints. The client’s ephemeral port distinguishes outstanding traffic and receives the reply. The resolver listens on the well-known service port 53. The query was the first frame recorded and UDP required no handshake.

**Table 1. DNS header fields and their roles in the UDP A exchange.**

| Field | Query 1 | Reply 2 | Interpretation |
|---|---|---|---|
| Transaction ID | 0x4db4 | 0x4db4 | Matches an outstanding question together with the endpoints, question name, type and class. |
| Flags | 0x0100 | 0x8180 | Operation, direction, recursion and response status. |
| Questions | 1 | 1 | Number of entries in the Question section. |
| Answer RRs | 0 | 3 | Records answering the question. |
| Authority RRs | 0 | 0 | Records that describe authority for a zone. |
| Additional RRs | 0 | 0 | Supplementary records accompanying the reply. |

<!-- pagebreak -->

**Q2–Q3. Matching and encoding.** Figure 1a shows the same ID in both directions. The question is `tuoitre.vn.`, type A (1), class IN (1). At frame offsets 0x36–0x41, `07 74 75 6f 69 74 72 65 02 76 6e 00` encodes seven letters in “tuoitre”, two in “vn”, then the zero-length root label. The next four bytes, `00 01 00 01`, encode QTYPE and QCLASS.

![Figure 1a. The UDP endpoints reverse, the transaction ID matches, and the wire-format question spans two rows of the bytes pane.](../screenshots/dns/final/udp-query.png)

**Q4. Response flags.** QR=1 identifies a response and Opcode=0 a standard query. AA=0 means the resolver did not claim authority for this name. TC=0 identifies a complete message. The client set RD=1. Google echoed RD and set RA=1 to advertise recursion. RCODE=0 means NOERROR. Z, AD and CD were zero. The flags alone cannot establish whether Google used a cached answer.

![Figure 1b. Frame 2 shows QR, Opcode, AA, TC, RD, RA and RCODE in Wireshark’s flags tree.](../screenshots/dns/final/udp-flags.png)

<!-- pagebreak -->

**Q5. Resource records, lengths and time.** All three answer records have owner `tuoitre.vn.`, type A, class IN, TTL 300 s and four bytes of RDATA. The TTL bounds how long the client or resolver may retain each result in cache. One IPv4 address is carried per record.

**Table 2. The three records in frame 2, in wire order.**

| Owner / type / class | TTL (s) | IPv4 RDATA |
|---|---:|---|
| tuoitre.vn. / A / IN | 300 | 14.225.199.147 |
| tuoitre.vn. / A / IN | 300 | 14.225.10.24 |
| tuoitre.vn. / A / IN | 300 | 123.30.151.125 |

The query and response were **70/118 frame bytes**, **56/104 IPv4 bytes**, **36/84 UDP bytes** and **28/76 DNS bytes**. The observed query-to-reply interval was **60.624316 ms**.

![Figure 1c. Frame 2 contains all three IPv4 addresses, the expanded first record and Wireshark’s response time.](../screenshots/dns/final/udp-answers.png)

**Console excerpt · frames 1–2**

```text
Name:	tuoitre.vn
Address: 14.225.199.147
Name:	tuoitre.vn
Address: 14.225.10.24
Name:	tuoitre.vn
Address: 123.30.151.125
```

## Experiment 2 — Forced DNS over TCP

**Q1. Setup and close.** After `set vc`, the A lookup used stream 0, from 172.21.27.127:49201 to 8.8.8.8:53. Frames **5, 6 and 7** carry SYN, SYN-ACK and ACK. Frame **8** carries the DNS query, **9** acknowledges it, **10** returns the DNS answer and **11** acknowledges it. The **client** sent FIN-ACK first (13), followed by server FIN-ACK (15) and the final client ACK (16). A separate connection for AAAA began at frame 12 while stream 0 was closing.

<!-- pagebreak -->

![Figure 2a. Stream 0 shows both SYNs, the query and response, and the client-first FIN sequence. Source and destination ports appear in Info.](../screenshots/dns/final/tcp-stream.png)

**Q2. DNS message boundaries.** Frame 8 carries 30 TCP payload bytes: a two-byte big-endian prefix `00 1c` (28) followed by the 28-byte DNS query. Frame 10 carries 78 TCP payload bytes: `00 4c` (76) followed by a 76-byte DNS response. TCP provides an ordered byte stream, so the receiver reads the length to delimit each DNS message even if segments split or combine messages. UDP preserves its datagram boundaries.

![Figure 2b. The highlighted query prefix 00 1c in frame 8 is immediately followed by DNS ID 04 8b.](../screenshots/dns/final/tcp-prefix-query.png)

![Figure 2c. Frame 10 begins its TCP payload with 00 4c. Wireshark decodes the DNS response length as 76.](../screenshots/dns/final/tcp-prefix-reply.png)

**Q3. Application versus transport.** DNS uses service port 53 on both transports. Frames 8/10 used ID 0x048b, distinct from 0x4db4 in 1/2. The A/IN question, flags (0x0100/0x8180), section counts, answer set, TTLs and DNS lengths agree. The addresses appear in a different order. The DNS response followed the completed query by 48.109613 ms. Frame sizes were 96/144 bytes, IPv4 lengths 82/130 bytes, and both data segments carried a 32-byte TCP header. The result exposed to the user is a DNS record set independent of transport.

**Console excerpt · frames 8–10**

```text
Name:	tuoitre.vn
Address: 14.225.10.24
Name:	tuoitre.vn
Address: 123.30.151.125
Name:	tuoitre.vn
Address: 14.225.199.147
```

<!-- pagebreak -->

## Experiment 3 — UDP and TCP side by side

**Q1. Counting boundaries.** Table 3 measures the A question through its answer and then through close. It also shows the cost of each complete default nslookup command, which sent A and AAAA. “Through answer” begins at the first UDP query or TCP SYN. “Through close” includes ACK and teardown. Byte totals sum the captured Ethernet frames, excluding preambles, physical-layer gaps and unrecorded FCS bytes.

**Table 3. Recorded exchange costs. Header bytes include IPv4 plus UDP or TCP.**

| Scope / endpoint | Frames counted | Packets | Frame bytes | Header bytes | Elapsed (ms) |
|---|---|---:|---:|---:|---:|
| UDP A, reply / end | 1–2 | 2 | 188 | 56 | 60.624316 |
| TCP A, reply | 5–10 | 6 | 520 | 328 | 93.458663 |
| TCP A, close | Stream 0 through 16 | 10 | 784 | 536 | 140.902345 |
| UDP A + AAAA, last reply / end | 1–4 | 4 | 393 | 112 | 109.371383 |
| TCP A + AAAA, last reply | 5–20 | 16 | 1,321 | 864 | 186.037852 |
| TCP A + AAAA, both closed | 5–22, 24–25 | 20 | 1,585 | 1,072 | 234.864972 |

**Q2. Overhead.** Through the A answer, TCP added **4 packets, 332 frame bytes (+176.6%) and 32.834347 ms (+54.2%)** relative to UDP. UDP used two 28-byte IPv4+UDP headers. TCP used two 60-byte IPv4+TCP headers on the SYNs and four 52-byte headers thereafter. The 332 extra bytes are 272 extra IP/transport bytes, 56 extra Ethernet bytes and four prefix bytes. Through close, stream 0 added 8 packets and 596 frame bytes (+317.0%) over UDP. The standalone ACK and FIN exchange account for the four TCP packets after the response. The SYN-to-final-ACK clock ends at 16.

**Q3. What nslookup showed.** Both commands printed the same three IPv4 addresses, in different orders. Frames 4 and 20 answered the separate AAAA questions with NOERROR, zero answers and an SOA in Authority. Neither command printed an IPv6 address. TCP setup and teardown affect cost while leaving the visible A record set intact.

![Figure 3. A and AAAA are distinct lookups. Frames 2 and 10 return three A records. Frames 4 and 20 return zero AAAA answers.](../screenshots/dns/final/command-scope.png)

<!-- pagebreak -->

## Experiment 4 — Root discovery and automatic TCP fallback

**Q1. Discovering a root server.** After `set novc` and `set type=ns`, the client sent an NS/IN question for the root to 8.8.8.8. The single zero-length label `00` encodes the root. Its complete question section is `00 00 02 00 01`. The answer listed 13 root nameservers. After `set type=a`, nslookup resolved the chosen name, `a.root-servers.net.`, to **198.41.0.4**.

**Table 4. Discovery via UDP to 8.8.8.8:53. Both replies have zero Authority and Additional records.**

| Question | Frames / ID | Client port | Frame bytes | DNS bytes | Answer / time |
|---|---|---:|---:|---:|---|
| Root NS | 23 / 26 · 0x5b51 | 54770 | 59 / 270 | 17 / 228 | 13 NS, TTL 87,203 s. 48.490793 ms. |
| Root-server A | 27 / 28 · 0xe2c6 | 50129 | 78 / 94 | 36 / 52 | One A, TTL 259,197 s. 50.097350 ms. |

![Figure 4a. The root question in frame 23 starts with 00 before QTYPE NS and QCLASS IN. Frame 28 identifies the chosen server.](../screenshots/dns/final/root-discovery.png)

**Console excerpt · frame 28**

```text
Name:	a.root-servers.net
Address: 198.41.0.4
```

**Q2. Direct root lookup.** The next command sent an A/IN query to the selected root server. Frame 30 signaled truncation. Ubuntu opened stream 2 and repeated the same question. The UDP pair used ID 0xa709 and client port 33590. The TCP pair used a fresh ID, 0x3096, and client port 40032. The QNAME, QTYPE, QCLASS, server address, chronology and console link the retry to the initial question.

![Figure 4b. Frames 29–35 show the UDP attempt, TCP handshake and retry. Stream 2 closes in 38, 40 and 41.](../screenshots/dns/final/root-fallback.png)

<!-- pagebreak -->

**Table 5. Timeline for the first direct root lookup. Times are seconds since the first captured frame.**

| Frame | Relative time (s) | Event |
|---|---:|---|
| 29 | 0.407376812 | Client sends A/IN question over UDP to 198.41.0.4. |
| 30 | 0.468868239 | Root returns a truncated UDP referral. |
| 31 | 0.469247949 | Client sends TCP SYN. |
| 32 | 0.544009149 | Root sends SYN-ACK. |
| 33 | 0.544055908 | Client ACK completes handshake. |
| 34 | 0.544139860 | Client sends the repeated DNS question with its length prefix. |
| 35 | 0.605770329 | Root sends the complete DNS referral. |
| 36 / 37 | 0.605770579 / 0.605793202 | Standalone ACK from the server, then client ACK. Wireshark marks 36 as a duplicate ACK. |
| 38 | 0.606539552 | Client initiates close with FIN-ACK. |
| 40 / 41 | 0.675442856 / 0.675469787 | Server FIN-ACK and final client ACK. |

**Table 6. Sizes and flags before and after fallback. The section counts are QD / AN / NS / AR.**

| Measurement | UDP query 29 | UDP reply 30 | TCP query 34 | TCP reply 35 |
|---|---:|---:|---:|---:|
| Captured frame bytes | 70 | 534 | 96 | 588 |
| IPv4 total bytes | 56 | 520 | 82 | 574 |
| IPv4 / transport header bytes | 20 / 8 | 20 / 8 | 20 / 32 | 20 / 32 |
| UDP Length or TCP payload bytes | 36 | 500 | 30 | 522 |
| DNS message bytes | 28 | 492 | 28 | 520 |
| TCP prefix | — | — | 00 1c | 02 08 |
| DNS flags | 0x0100 | 0x8300 | 0x0100 | 0x8100 |
| QD / AN / NS / AR | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 15 | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 16 |

**Q3–Q4. Truncation and delegation.** Both root replies have QR=1, Opcode=0, AA=0, RD=1, RA=0 and RCODE=0. TC changes from 1 in frame 30 to 0 in frame 35. The client requested recursion from both servers. Google advertised recursion availability and returned the requested A RRset (frame 2). The root served a delegation for the enclosing zone and offered no recursion. An iterative resolver can use the supplied addresses to query a .vn server and continue toward the authoritative server for tuoitre.vn.

<!-- pagebreak -->

![Figure 4c. Frame 30 sets TC and RD, clears AA and RA, and carries 15 additional records over UDP.](../screenshots/dns/final/root-tc.png)

![Figure 4d. Frame 35 clears TC, retains AA=0 and RA=0, and carries all 16 additional records.](../screenshots/dns/final/root-tcp-flags.png)

**Q5. Who chose TCP and what did it cost?** In Step 3 the user selected TCP before the lookup with `set vc`. In Step 5 the client retried over TCP after receiving TC=1. The initial UDP round trip took **61.491427 ms** and the UDP-reply-to-SYN gap took **0.379710 ms**. Together they account for **61.871137 ms** before TCP started. From SYN to full referral took **136.522380 ms**. Total fallback time was **198.393517 ms** (29→35), **104.934854 ms longer** than forced TCP to Google (5→10, 93.458663 ms). Different endpoints, paths and reply sizes also contribute to this cross-server difference.

**Console excerpt · UDP frame 30 and full TCP response 35**

```text
;; Truncated, retrying in TCP mode.
```

<!-- pagebreak -->

**Matching the retry across transports.** Within each pair, the reply matches its own query ID. Across transports, the unchanged A/IN question and server identify the retry despite the changed ID. Both requests have one question and empty Answer, Authority and Additional sections.

![Figure 4e. Frame 29 sends tuoitre.vn A/IN to 198.41.0.4 over UDP with ID 0xa709.](../screenshots/dns/final/root-udp-query.png)

![Figure 4f. Frame 34 sends the same A/IN question to the same server over TCP with ID 0x3096.](../screenshots/dns/final/root-tcp-query.png)

## Experiment 5 — Referral size and DNS privacy

**Q1. Interpreting “No answer”.** After UDP 39/42 (ID 0x7214) and handshake 43–45, frame 46 retried over TCP. Frame 47 (ID 0x0c5f, RCODE 0 / NOERROR) returned a .vn referral with 8 NS records and 16 glue addresses. Its empty Answer section supplied no A record for tuoitre.vn, so nslookup printed “No answer”. Frames 49–51 closed the connection. Frame 39 is excluded from the preceding stream’s totals.

**Console excerpt · frames 46–47 (record listings omitted at the ellipsis)**

```text
    QUESTIONS:
	tuoitre.vn, type = A, class = IN
    ANSWERS:
    AUTHORITY RECORDS:
    [...]
Non-authoritative answer:
*** Can't find tuoitre.vn: No answer
```

<!-- pagebreak -->

![Figure 5a. The initial and debug lookups each gain one additional record after retry. QD, AN, NS and AR are the four DNS section counts.](../screenshots/dns/final/root-counts.png)

**Q2. Delegation and glue.** Each Authority NS record names a server for vn. The eight names are all inside the delegated zone. Additional A records supply IPv4 addresses and AAAA records supply IPv6 addresses, letting a resolver contact a delegated server without first resolving its name through the same zone. All 24 records in frames 35 and 47 are class IN with TTL 172800 s (two days).

**Table 7. Authority targets and their glue in wire order, TCP frames 35 and 47.**

| NS target | A glue | AAAA glue |
|---|---|---|
| c.dns-servers.vn | 203.119.38.105 | 2001:dc8:c000:7::105 |
| a.dns-servers.vn | 194.0.1.18 | 2001:678:4::12 |
| e.dns-servers.vn | 203.119.60.105 | 2001:dc8:1000:2::105 |
| g.dns-servers.vn | 204.61.216.115 | 2001:500:14:6115:ad::1 |
| b.dns-servers.vn | 203.119.73.105 | 2001:dc8:1:2::105 |
| d.dns-servers.vn | 203.119.44.105 | 2001:dc8:8000:2::105 |
| f.dns-servers.vn | 203.119.68.105 | 2001:dc8:d000:2::105 |
| h.dns-servers.vn | 202.47.142.105 | 2001:dc8:6000::105 |

![Figure 5b. Frame 35 names the eight .vn servers in Authority.](../screenshots/dns/final/root-ns.png)

<!-- pagebreak -->

![Figure 5c. Frame 30 (left) ends with the A record for h.dns-servers.vn. Frame 35 (right) has the same first 15 glue records, then the AAAA record for that server, 2001:dc8:6000::105. The bottom detail shows both addresses.](../screenshots/dns/final/root-glue.png)

**Q3. Why the referral exceeded 512 bytes.** The root-directed UDP query contained zero Additional records and no EDNS OPT. The classic 512-byte DNS limit therefore applied. EDNS(0) permits a client to advertise a larger UDP payload size in OPT. Table 8 includes the name compression observed in these messages.

**Table 8. DNS wire-format budget for the recursive answer and complete referral.**

| Section | Recursive A reply 2 | Full root referral 35 |
|---|---|---|
| Header + repeated question | 12 + 16 = 28 B | 12 + 16 = 28 B |
| Answer | Three A × 16 = 48 B | 0 B |
| Authority | 0 B | First NS 28 B + seven NS × 16 B = 140 B |
| Additional | 0 B | Eight A × 16 B + eight AAAA × 28 B = 352 B |
| Total DNS bytes | 76 B | 520 B |

A glue RR has a two-byte compressed owner, ten fixed bytes, then four IPv4 or sixteen IPv6 data bytes. The 492-byte UDP DNS reply had 20 bytes left under 512, insufficient for the final 28-byte AAAA record. The complete referral exceeds 512 by eight bytes. Google’s 76-byte recursive A reply fit with 436 bytes to spare.

<!-- pagebreak -->

**Q4. DNS privacy.** Wireshark reads tuoitre.vn in UDP frame 1 and TCP frame 8. Reliable ordering and length framing add no confidentiality. DNS over TLS (DoT) encrypts the client–resolver link, normally on TCP port 853. DNS over HTTPS (DoH) carries DNS messages over HTTPS, normally on port 443. A passive observer can still see the resolver endpoint and traffic timing and size. The resolver itself can read the DNS question.

**Protocol references.** [DNS message format and transport (RFC 1035)](https://www.rfc-editor.org/rfc/rfc1035) · [DNS over TCP (RFC 7766)](https://www.rfc-editor.org/rfc/rfc7766) · [EDNS(0) (RFC 6891)](https://www.rfc-editor.org/rfc/rfc6891) · [DoT (RFC 7858)](https://www.rfc-editor.org/rfc/rfc7858) · [DoH (RFC 8484)](https://www.rfc-editor.org/rfc/rfc8484).

## Deliverables against the grading rubric

**Table 9. Evidence for the 36 Part 1 points. Q numbers follow the official question order.**

| Criterion | Points | Coverage and evidence |
|---|---:|---|
| Capture and console | 6 | Complete unfiltered eth0 capture, Linux client, cache flush, same-session terminal transcript including debug (appendix). |
| Experiment 1 | 7 | Q1 service and ephemeral ports, no setup (1–2). Q2 six fields and matching (Table 1). Q3 name encoding (Fig. 1a). Q4 flags and recursion (Fig. 1b). Q5 RRs, TTL, UDP lengths and RTT (Table 2, Fig. 1c). |
| Experiment 2 | 7 | Q1 handshake, exchange and client-first close (Fig. 2a). Q2 both prefixes and stream framing (Figs. 2b–2c). Q3 port, IDs, flags, RRset and layering (1/2 vs. 8/10). |
| Experiment 3 | 6 | Q1 packets, frame bytes, header bytes and timings, with explicit endpoints (Table 3). Q2 absolute and relative overhead. Q3 address set, order and AAAA lookups (Fig. 3 and console). |
| Experiment 4 | 6 | Q1 root encoding and address (Table 4, Fig. 4a). Q2 sequence and timestamps (Table 5, Fig. 4b). Q3 flags, lengths and counts (Table 6, Figs. 4c–4d). Q4 RD/RA and referral. Q5 trigger, initiator, elapsed cost and changed ID (29–35, Figs. 4e–4f). |
| Experiment 5 | 4 | Q1 successful referral, zero answers and debug (39/42, 46/47, Fig. 5a). Q2 zone, types and glue (Table 7, Figs. 5b–5c). Q3 record-size budget (Table 8). Q4 plaintext DNS, DoT and DoH. |

The figures are marked crops of Wireshark views of this capture. White gaps separate regions of the same screen. Table 3 separates the A lookup from the entire default command. Timings describe this single session from the guest interface. [Official project specification and grading rubric](https://docs.google.com/document/d/1h2oMBkwOj8eCEbsXihTSYP41So9YVs8p/edit)

<!-- pagebreak -->

## Appendix — Complete Ubuntu console session

The transcript starts at the prompt of a single interactive `nslookup` process and ends with its `exit` command. Frame pairs 1/2 and 8/10 supply the printed IPv4 sets, 23/26 and 27/28 supply root discovery, and 29/30 → 34/35 and 39/42 → 46/47 supply the two direct-root results. The debug output lists the records; the transaction IDs and counts in the analysis come from the capture.

Capture SHA-256 (two consecutive halves):

```text
9fa77599ca11275e57338bfdf92c7e50
5eb7331143401ff8cb7ee5405b2df72d
```

```text
> server 8.8.8.8
Default server: 8.8.8.8
Address: 8.8.8.8#53
> tuoitre.vn
Server:		8.8.8.8
Address:	8.8.8.8#53

Non-authoritative answer:
Name:	tuoitre.vn
Address: 14.225.199.147
Name:	tuoitre.vn
Address: 14.225.10.24
Name:	tuoitre.vn
Address: 123.30.151.125
> set vc
> tuoitre.vn
Server:		8.8.8.8
Address:	8.8.8.8#53

Non-authoritative answer:
Name:	tuoitre.vn
Address: 14.225.10.24
Name:	tuoitre.vn
Address: 123.30.151.125
Name:	tuoitre.vn
Address: 14.225.199.147
> set novc
> set type=ns
> .
Server:		8.8.8.8
Address:	8.8.8.8#53

Non-authoritative answer:
.	nameserver = c.root-servers.net.
.	nameserver = h.root-servers.net.
.	nameserver = l.root-servers.net.
.	nameserver = b.root-servers.net.
.	nameserver = f.root-servers.net.
.	nameserver = j.root-servers.net.
.	nameserver = k.root-servers.net.
.	nameserver = m.root-servers.net.
.	nameserver = a.root-servers.net.
.	nameserver = d.root-servers.net.
.	nameserver = g.root-servers.net.
.	nameserver = i.root-servers.net.
.	nameserver = e.root-servers.net.

Authoritative answers can be found from:
> set type=a
> a.root-servers.net
Server:		8.8.8.8
Address:	8.8.8.8#53

Non-authoritative answer:
Name:	a.root-servers.net
Address: 198.41.0.4
> server 198.41.0.4
Default server: 198.41.0.4
Address: 198.41.0.4#53
> tuoitre.vn
;; Truncated, retrying in TCP mode.
Server:		198.41.0.4
Address:	198.41.0.4#53

Non-authoritative answer:
*** Can't find tuoitre.vn: No answer
> set debug
> tuoitre.vn
;; Truncated, retrying in TCP mode.
Server:		198.41.0.4
Address:	198.41.0.4#53

------------
    QUESTIONS:
	tuoitre.vn, type = A, class = IN
    ANSWERS:
    AUTHORITY RECORDS:
    ->  vn
	nameserver = c.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = a.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = e.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = g.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = b.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = d.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = f.dns-servers.vn.
	ttl = 172800
    ->  vn
	nameserver = h.dns-servers.vn.
	ttl = 172800
    ADDITIONAL RECORDS:
    ->  c.dns-servers.vn
	internet address = 203.119.38.105
	ttl = 172800
    ->  c.dns-servers.vn
	has AAAA address 2001:dc8:c000:7::105
	ttl = 172800
    ->  a.dns-servers.vn
	internet address = 194.0.1.18
	ttl = 172800
    ->  a.dns-servers.vn
	has AAAA address 2001:678:4::12
	ttl = 172800
    ->  e.dns-servers.vn
	internet address = 203.119.60.105
	ttl = 172800
    ->  e.dns-servers.vn
	has AAAA address 2001:dc8:1000:2::105
	ttl = 172800
    ->  g.dns-servers.vn
	internet address = 204.61.216.115
	ttl = 172800
    ->  g.dns-servers.vn
	has AAAA address 2001:500:14:6115:ad::1
	ttl = 172800
    ->  b.dns-servers.vn
	internet address = 203.119.73.105
	ttl = 172800
    ->  b.dns-servers.vn
	has AAAA address 2001:dc8:1:2::105
	ttl = 172800
    ->  d.dns-servers.vn
	internet address = 203.119.44.105
	ttl = 172800
    ->  d.dns-servers.vn
	has AAAA address 2001:dc8:8000:2::105
	ttl = 172800
    ->  f.dns-servers.vn
	internet address = 203.119.68.105
	ttl = 172800
    ->  f.dns-servers.vn
	has AAAA address 2001:dc8:d000:2::105
	ttl = 172800
    ->  h.dns-servers.vn
	internet address = 202.47.142.105
	ttl = 172800
    ->  h.dns-servers.vn
	has AAAA address 2001:dc8:6000::105
	ttl = 172800
------------
Non-authoritative answer:
*** Can't find tuoitre.vn: No answer
> exit
```
