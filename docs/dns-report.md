# Part 1 — DNS over UDP and TCP

Thiên Trí (Treé) · Group 3 · Computer Networking, HCMUS · HK1 2026–2027

The recursive resolver returned the same three IPv4 addresses for `tuoitre.vn` over UDP and forced TCP. The root server returned a delegation to `.vn`. Its complete DNS message was **520 bytes**, eight bytes over this client's 512-byte UDP limit. The capture shows both the truncated UDP reply and the client's TCP retry.

## Capture and measurement method

On 2 December 2026 the client (192.168.110.207) cleared its DNS cache with `Clear-DnsClientCache`. Wireshark’s dumpcap recorded the active Wi-Fi interface without a capture filter. One Windows `nslookup.exe` process then received the commands listed in the appendix. `set nosearch` suppressed suffix expansion and the initial `set type=A` selected IPv4. Capture and console cover the same run on the same Wi-Fi network.

The first and last packets were recorded at 17:39:13.9744297 and 17:39:23.9407706 (UTC+7). The complete 9.9663409-second file contains 294 frames and occupies 141,048 bytes. All frame numbers refer to `Package/dns_udp_tcp.pcapng`. The course specifies a Linux/macOS client or WSL. This run used Windows, where frames 36–63 and 65–77 demonstrate the required automatic retry. The appendix preserves the Windows wording.

Frame bytes include the captured link header and any captured padding. IPv4 Total Length starts at the IP header. UDP Length includes its eight-byte header. TCP payload length excludes its header. DNS message length begins with the transaction ID and excludes the two-byte TCP prefix. All elapsed times use the client capture clock.

## Experiment 1 — DNS over UDP

Frame **11** carries `192.168.110.207:57512 → 8.8.8.8:53`. Frame **12** reverses the endpoints. Port 53 identifies the DNS service. The client uses an ephemeral source port to receive and demultiplex replies. UDP needs no connection handshake.

**Table 1. DNS header fields in the UDP exchange.**

| DNS header field | Query 11 | Response 12 | Use |
|---|---:|---:|---|
| Transaction ID | 0x0003 | 0x0003 | Correlates the reply with an outstanding query, together with the endpoints and question |
| Flags | 0x0100 | 0x8180 | Encode the operation, status and recursion bits |
| Questions | 1 | 1 | Number of question entries |
| Answer RRs | 0 | 3 | Number of records answering the question |
| Authority RRs | 0 | 0 | Number of records describing authority for a zone |
| Additional RRs | 0 | 0 | Number of supplementary records |

<!-- pagebreak -->

**Question and encoding.** The question is `tuoitre.vn.`, type A (1), class IN (1). The last two values appear as `00 01 00 01`. At frame offsets 0x36–0x41, the name is `07 74 75 6f 69 74 72 65 02 76 6e 00`. The first octet declares the seven letters in `tuoitre`, `02` declares the two letters in `vn`, and `00` terminates the name at the root. The dotted text displayed by Wireshark is the decoded form.

![Figure 1a. Frames 11–12 show reversed UDP ports and a matching ID. The question in frame 11 ends in a zero octet, followed by QTYPE and QCLASS.](../screenshots/dns/final/udp-query.png)

**Response flags in frame 12.** QR=1 identifies a reply. Opcode=0 identifies a standard query. AA=0 means the recursive resolver did not claim authority for the answer. TC=0 indicates a complete message. The client requested recursion (RD=1), the server echoed RD and advertised recursion availability (RA=1). RCODE=0 means NOERROR. The reserved Z, AD and CD bits were zero. The flags alone cannot reveal whether the resolver used its cache or queried upstream servers.

![Figure 1b. The resolver echoes RD, sets RA and returns NOERROR in frame 12.](../screenshots/dns/final/udp-flags.png)

<!-- pagebreak -->

**Table 2. IPv4 answers and remaining cache lifetimes in frame 12.**

| Owner | Type | Class | TTL (s) | RDATA |
|---|---|---|---:|---|
| tuoitre.vn | A | IN | 300 | 14.225.199.147 |
| tuoitre.vn | A | IN | 300 | 14.225.10.24 |
| tuoitre.vn | A | IN | 300 | 123.30.151.125 |

Each A record carries four address bytes. The 300-second TTL limits the remaining cache lifetime of each record. Query and response occupy 70 and 118 frame bytes, 56 and 104 IPv4 bytes, 36 and 84 UDP bytes, and 28 and 76 DNS bytes. Frame 12 arrived **34.2190 ms** after frame 11, including transit in both directions.

![Figure 1c. Frame 12 contains three A records. Wireshark expands the first record’s TTL and links the response time to request 11.](../screenshots/dns/final/udp-answers.png)

**Console excerpt · UDP result, frame 12**

```text
Name:    tuoitre.vn
Addresses:  14.225.199.147
	  14.225.10.24
	  123.30.151.125
```

## Experiment 2 — Forced DNS over TCP

After `set vc`, the client opened stream 1 from `192.168.110.207:56363` to `8.8.8.8:53`. DNS used the same server port as in Experiment 1.

**Table 3. The eleven frames in forced TCP stream 1.**

| Frame(s) | Direction | Observation |
|---|---|---|
| 13 / 14 / 15 | Client / server / client | SYN, SYN-ACK, ACK. Each SYN has a 32-byte TCP header. |
| 16 / 21 | Client / server | Two payload bytes announce a 28-byte DNS query. Server acknowledges the prefix. |
| 22 / 23 | Client / server | Client sends the 28-byte A query. Server acknowledges it. |
| 24 | Server → client | A 78-byte TCP payload contains the two-byte prefix and the 76-byte DNS response. |
| 26 / 29 / 30 | Client / server / client | Client closes first with FIN-ACK. Server sends FIN-ACK. Client sends the final ACK. |

<!-- pagebreak -->

![Figure 2a. The packet list shows the handshake, query and reply, and client-first close. Wireshark reassembles frames 16 and 22.](../screenshots/dns/final/tcp-stream.png)

TCP delivers an ordered byte stream. The two-byte big-endian length delimits each DNS message even when the prefix and body arrive separately. UDP already preserves datagram boundaries. Frames 22 and 24 occupy 82 and 132 frame bytes, including IPv4 packets of 68 and 118 bytes. Both have 20-byte IPv4 and TCP headers.

![Figure 2b. The only TCP payload in frame 16 is 00 1c (28). The query body follows in frame 22.](../screenshots/dns/final/tcp-prefix-query.png)

![Figure 2c. The TCP payload in frame 24 begins with 00 4c (76), immediately before DNS ID 00 04.](../screenshots/dns/final/tcp-prefix-reply.png)

**Application-layer comparison.** The ID changed from 0x0003 to 0x0004. The query/response flags (0x0100/0x8180), question, section counts, TTLs, address set and DNS lengths (28/76 bytes) agree. The last two addresses changed order. The DNS body-to-answer interval was 35.9381 ms.

**Console excerpt · forced TCP result, frame 24**

```text
Name:    tuoitre.vn
Addresses:  14.225.199.147
	  123.30.151.125
	  14.225.10.24
```

<!-- pagebreak -->

## Experiment 3 — UDP and TCP side by side

The time-to-answer comparison starts at the UDP query or TCP SYN and ends at the DNS response. Rows labeled “full exchange” also count TCP teardown. Only the frames in Figures 1a and 2a enter the sums. Interleaved traffic from other exchanges is excluded. Captured frame bytes exclude physical-layer preambles and inter-frame gaps.

**Table 4. Cost of resolving the same name through 8.8.8.8.**

| Metric | UDP · 11 and 12 | TCP · stream 1 | TCP minus UDP |
|---|---:|---:|---:|
| Packets through the answer | 2 | 8 | +6 |
| Frame bytes through the answer | 188 | 576 | +388 |
| IPv4 + transport header bytes through the answer | 56 | 344 | +288 |
| First packet to answer (ms) | 34.2190 | 97.2259 | +63.0069 |
| Query body to answer (ms) | 34.2190 | 35.9381 | +1.7191 |
| First packet to final packet (ms) | 34.2190 | 128.4411 | +94.2221 |
| Packets in full exchange | 2 | 11 | +9 |
| Frame bytes in full exchange | 188 | 738 | +550 |
| IPv4 + transport header bytes in full exchange | 56 | 464 | +408 |

**Where the bytes went.** The eight TCP frames through the answer are 13, 14, 15, 16, 21, 22, 23 and 24. They contain two 52-byte IP+TCP headers and six 40-byte headers. The two UDP frames each carry a 28-byte IP+UDP header. The 388 extra frame bytes consist of 288 extra IP/transport header bytes, 84 extra Ethernet header bytes, 12 padding bytes (six each in frames 21 and 23), and four DNS length-prefix bytes. Teardown adds frames 26, 29 and 30, each 54 bytes.

**Where the time went.** TCP added 206.4% in frame bytes and 184.1% in elapsed time through the answer relative to UDP. Including teardown, the frame-byte increase was 292.6%. Setup and transmission of the separate prefix preceded the query body. The DNS body-to-answer intervals differed by only 1.7191 ms. These are single-lookup observations on this network.

**What the user saw.** Both console excerpts list the same three IPv4 addresses, with the last two reversed. DNS presents the same A record set through either transport. Connection setup, acknowledgments, framing and close are visible in the capture.

<!-- pagebreak -->

## Experiment 4 — Root discovery and automatic TCP fallback

**Root discovery through the recursive resolver.** After `set novc` and `set type=ns`, the question `.` used QTYPE NS (2), QCLASS IN (1) and a single zero octet for the root name. The complete question bytes were `00 00 02 00 01`. The client then used `set type=A` and looked up `a.root-servers.net`.

**Table 5. Root discovery through the recursive resolver at 8.8.8.8.**

| Question | Query → response | ID / client UDP port | Frame bytes | DNS bytes | Result / time |
|---|---|---|---|---|---|
| NS for the root | 28 → 31 | 0x0005 / 57513 | 59 → 270 | 17 → 228 | 13 root NS records. TTL 87,203 s. 40.3618 ms. |
| A for a.root-servers.net | 32 → 33 | 0x0006 / 57514 | 78 → 94 | 36 → 52 | 198.41.0.4. TTL 259,185 s. 27.6625 ms. |

Both responses contain zero Authority and Additional records. Selecting the root server also caused an ancillary PTR lookup (34–35).

![Figure 4a. Frames 28–33 identify the root NS question, its 13 answers and the selected server address. The boxed root label in frame 28 precedes QTYPE NS and QCLASS IN.](../screenshots/dns/final/root-discovery.png)

**Console excerpt · address in frame 33**

```text
Name:    a.root-servers.net
Address:  198.41.0.4
```

**Direct query to the root.** With UDP enabled, the client queried `198.41.0.4:53` from UDP port 57516. After receiving TC=1 it opened TCP from port 56364. Transaction ID 0x0008 and the question match across the two transports.

![Figure 4b. The first two rows are the UDP exchange. Stream 6 follows with its handshake, repeated question, complete referral and close.](../screenshots/dns/final/root-fallback.png)

<!-- pagebreak -->

**Table 6. First direct root lookup (0x0008), with seconds relative to capture start.**

| Frame | Relative time (s) | Event |
|---:|---:|---|
| 36 | 0.274524900 | UDP A/IN query for tuoitre.vn. |
| 43 | 0.372682500 | Truncated UDP referral. |
| 44 | 0.372955700 | Client SYN, starting TCP stream 6. |
| 51 | 0.470477300 | Root SYN-ACK. |
| 52 | 0.470571700 | Client ACK completes the handshake. |
| 53 | 0.470629000 | Client sends prefix 00 1c. |
| 60 | 0.613519500 | Root acknowledges the prefix. |
| 61 | 0.613563900 | Client sends the 28-byte DNS query. |
| 62 | 0.711781800 | Root acknowledges the query. |
| 63 | 0.711782700 | Root returns the complete referral. |
| 64 | 0.711878400 | Client sends FIN-ACK first. |
| 68 | 0.812390700 | Root sends FIN-ACK. |
| 69 | 0.812445100 | Client sends final ACK. |

**Table 7. Lengths, flags and section counts across the retry.**

| Field | UDP query 36 | UDP response 43 | TCP query 61 | TCP response 63 |
|---|---:|---:|---:|---:|
| Frame bytes | 70 | 534 | 82 | 576 |
| IPv4 total bytes | 56 | 520 | 68 | 562 |
| IPv4 / transport header bytes | 20 / 8 | 20 / 8 | 20 / 20 | 20 / 20 |
| UDP length or TCP payload bytes | 36 | 500 | 28 | 522 |
| DNS message bytes | 28 | 492 | 28 | 520 |
| TCP length prefix | — | — | 00 1c in 53 | 02 08 in 63 |
| Flags | 0x0100 | 0x8300 | 0x0100 | 0x8100 |
| QR / Opcode / AA / TC | 0 / 0 / 0 / 0 | 1 / 0 / 0 / **1** | 0 / 0 / 0 / 0 | 1 / 0 / 0 / **0** |
| RD / RA / RCODE | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| Question / Answer / Authority / Additional | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 15 | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 16 |

**Recursive and iterative resolution.** Both queries requested recursion (RD=1). Google returned final A records with RA=1. The root returned a delegation with RA=0 and AA=0 for this question. An iterative resolver would use the supplied addresses to contact a .vn nameserver and continue toward the authoritative server for tuoitre.vn. The root SYN and SYN-ACK used 32- and 24-byte TCP headers. The subsequent DNS-bearing segments used 20-byte TCP headers. Z, AD and CD were clear in both root replies.

<!-- pagebreak -->

![Figure 4c. Frame 43 sets TC and RD, clears AA and RA, and contains 0 answers, 8 authority records and 15 additional records.](../screenshots/dns/final/root-tc.png)

![Figure 4d. Frame 63 clears TC and returns the full 520-byte DNS response, with one more additional record.](../screenshots/dns/final/root-tcp-flags.png)

**Forced TCP versus automatic retry.** In Step 3 the user selected TCP with `set vc`. In Step 5 the client chose TCP after the root signaled truncation. The UDP round trip took 98.1576 ms (36→43). The SYN followed 0.2732 ms later (43→44), so the first attempt added **98.4308 ms** before TCP began. From SYN to complete referral took 338.8270 ms (44→63), including 98.2188 ms after the query body (61→63). The entire fallback took **437.2578 ms** (36→63), **340.0319 ms longer** than forced TCP to Google (13→24, 97.2259 ms). These two lookups share a Wi-Fi connection but use different servers, routes and response sizes. Only the 98.4308 ms interval directly measures the initial attempt and switch in this fallback.

<!-- pagebreak -->

## Experiment 5 — Referral size and DNS privacy

**What “No answer” means.** The root replied successfully (NOERROR) but had no final A record for tuoitre.vn. The macOS example prints “No answer”. Windows printed `Served by:` with the delegated servers. With `set debug`, the same process also printed `truncated answer` and the full referral header. The second lookup used ID 0x0009. Frames 65/66 are its UDP exchange. Frames 67/70/71 establish TCP, 72 supplies the prefix, 74/77 carry the question and reply, and 78/82/84 close the connection.

**Console excerpt · debug lookup, TCP response 77**

```text
truncated answer
------------
Got answer:
    HEADER:
	opcode = QUERY, id = 9, rcode = NOERROR
	header flags:  response, want recursion
	questions = 1,  answers = 0,  authority records = 8,  additional = 16

    QUESTIONS:
	tuoitre.vn, type = A, class = IN
```

![Figure 5a. IDs 0x0008 and 0x0009 each receive 15 additional records over UDP and 16 over TCP. Frame 77 matches decimal ID 9 in the console.](../screenshots/dns/final/root-counts.png)

**Delegation and glue.** Each Authority NS record names a server for `vn.`. Each Additional A or AAAA record supplies the IPv4 or IPv6 address of one of those servers. All eight server names are below `.vn`. The addresses let the resolver contact the child zone without first asking that same zone how to reach its servers. All 24 records in frame 63 have class IN and TTL 172800 s (two days).

**Table 8. Delegation and glue in frame 63.**

| Delegated NS in frame 63 | A glue | AAAA glue |
|---|---|---|
| c.dns-servers.vn | 203.119.38.105 | 2001:dc8:c000:7::105 |
| a.dns-servers.vn | 194.0.1.18 | 2001:678:4::12 |
| e.dns-servers.vn | 203.119.60.105 | 2001:dc8:1000:2::105 |
| g.dns-servers.vn | 204.61.216.115 | 2001:500:14:6115:ad::1 |
| b.dns-servers.vn | 203.119.73.105 | 2001:dc8:1:2::105 |
| d.dns-servers.vn | 203.119.44.105 | 2001:dc8:8000:2::105 |
| f.dns-servers.vn | 203.119.68.105 | 2001:dc8:d000:2::105 |
| h.dns-servers.vn | 202.47.142.105 | 2001:dc8:6000::105 |

<!-- pagebreak -->

![Figure 5b. All eight Authority entries in frame 63 delegate vn. to nameservers.](../screenshots/dns/final/root-ns.png)

![Figure 5c. Frame 63 supplies an A/AAAA pair for each server, including the final IPv6 record omitted by frame 43.](../screenshots/dns/final/root-glue.png)

<!-- pagebreak -->

**Why 512 bytes mattered.** The root-directed UDP query had zero Additional records, so it advertised no EDNS OPT record and no larger UDP payload allowance. The 512-byte limit here applies to the DNS message inside UDP. An EDNS(0) client can advertise its UDP payload size in the CLASS field of an OPT pseudo-record. This query contained no OPT. Table 9 uses the observed compressed name lengths. [RFC 6891, §6.2.3](https://www.rfc-editor.org/rfc/rfc6891#section-6.2.3) [RFC 1035, §§4.1–4.2](https://www.rfc-editor.org/rfc/rfc1035)

**Table 9. Wire-size budget for the two DNS replies.**

| Part of DNS response | Recursive response 12 | Full root referral 63 |
|---|---:|---:|
| Header and repeated question | 12 + 16 = 28 B | 12 + 16 = 28 B |
| Answer | 3 A × 16 = 48 B | 0 B |
| Authority | 0 B | First NS 28 B + seven NS × 16 B = 140 B |
| Additional | 0 B | Eight A × 16 B + eight AAAA × 28 B = 352 B |
| **DNS message** | **76 B** | **520 B** |

Each glue RR uses a two-byte compressed owner name and ten fixed RR bytes, followed by four address bytes for A or sixteen for AAAA. With **20 bytes** left after the 492-byte UDP response, the remaining **28-byte AAAA for h.dns-servers.vn** could not fit. The root omitted that whole record and set TC=1. The complete message exceeds 512 by eight bytes. The Google response had 436 bytes to spare.

**Privacy.** A passive observer can read the same QNAME in UDP frame 11 and in TCP frame 22. TCP adds framing, reliable delivery and ordering. Both exchanges expose the DNS contents in plaintext. DNS over TLS (DoT) encrypts the client–resolver connection, normally over TCP port 853. DNS over HTTPS (DoH) carries the DNS query and reply inside HTTPS, normally on port 443. A passive observer on that link can still see the resolver endpoint, message sizes and timing. The chosen resolver sees the query. [RFC 7858](https://www.rfc-editor.org/rfc/rfc7858) · [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484)

## Deliverables against the grading rubric

**Table 10. Coverage of the 36 Part 1 points. Question numbers follow the order in the specification.**

| Criterion | Points | Questions and evidence |
|---|---:|---|
| Capture and console | 6 | Complete unfiltered file and same-run transcript (appendix). Steps 1–5 include both transports, truncation and automatic retry. The Windows client choice is documented under Capture and measurement method. |
| Experiment 1 | 7 | Q1 service/client ports and connectionless exchange (11–12, Fig. 1a). Q2 header fields and matching (Table 1). Q3 question and label bytes (Fig. 1a). Q4 flags and recursion (Fig. 1b). Q5 RR fields, TTL, UDP lengths and time (Table 2, Fig. 1c). |
| Experiment 2 | 7 | Q1 handshake, query, response and client-first close (Table 3, Fig. 2a). Q2 stream framing and both prefixes (Figs. 2b–2c). Q3 port 53, flags, IDs and answer comparison (11–12, 22–24). |
| Experiment 3 | 6 | Q1 frame counts, byte and timing boundaries (Table 4). Q2 absolute and percentage overhead with header, padding and prefix breakdown. Q3 same answer set, different ordering (console for 12 and 24). |
| Experiment 4 | 6 | Q1 root discovery and root label (Table 5, Fig. 4a). Q2 numbered timeline (Table 6, Fig. 4b). Q3 flags, lengths and counts (Table 7, Figs. 4c–4d). Q4 recursive versus iterative resolution (12, 43, 63). Q5 selection, trigger and timing (13→24 versus 36→63). |
| Experiment 5 | 4 | Q1 successful referral, console and counts (Fig. 5a). Q2 zone, NS/A/AAAA, and glue (Table 8, Figs. 5b–5c). Q3 DNS byte budget and EDNS (Table 9). Q4 plaintext DNS, DoT and DoH (11, 22). |

<!-- pagebreak -->

## Appendix — Complete console session

**Evidence files.** All figures are marked crops of offline Wireshark views of the submitted DNS capture. White gutters separate crops from the same screen. The full transcript appears below. SHA-256 of the capture, shown in two consecutive halves:

```text
f30857c5b1276ff673ae27283fbac0a5
646ad032eccd8ee0d8ed7ea84dd60482
```

[Official project specification, Part 1 and grading rubric](https://docs.google.com/document/d/1h2oMBkwOj8eCEbsXihTSYP41So9YVs8p/edit)

The transcript records the exact lines supplied to one Windows nslookup process, then its complete combined standard output and standard error. The input block preserves commands that the process did not echo when reading redirected input. Frames 11–12, 22–24, 28–33, 36–63 and 65–77 correspond to the consecutive lookup results.

```text
Windows Wi-Fi session
Cache command: Clear-DnsClientCache
Started 2026-12-02T17:39:13.960286+07:00
Finished 2026-12-02T17:39:15.123444+07:00
Executable: nslookup.exe
Standard input (exact lines sent):
server 8.8.8.8
set nosearch
set type=A
tuoitre.vn
set vc
tuoitre.vn
set novc
set type=ns
.
set type=A
a.root-servers.net
server 198.41.0.4
tuoitre.vn
set debug
tuoitre.vn
exit

Combined standard output and standard error:
Default Server:  UnKnown
Address:  192.168.110.1

> Default Server:  dns.google
Address:  8.8.8.8

> > > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

Name:    tuoitre.vn
Addresses:  14.225.199.147
	  14.225.10.24
	  123.30.151.125

> > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

Name:    tuoitre.vn
Addresses:  14.225.199.147
	  123.30.151.125
	  14.225.10.24

> > > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

(root)	nameserver = d.root-servers.net
(root)	nameserver = i.root-servers.net
(root)	nameserver = l.root-servers.net
(root)	nameserver = h.root-servers.net
(root)	nameserver = b.root-servers.net
(root)	nameserver = a.root-servers.net
(root)	nameserver = k.root-servers.net
(root)	nameserver = c.root-servers.net
(root)	nameserver = g.root-servers.net
(root)	nameserver = j.root-servers.net
(root)	nameserver = e.root-servers.net
(root)	nameserver = m.root-servers.net
(root)	nameserver = f.root-servers.net
> > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

Name:    a.root-servers.net
Address:  198.41.0.4

> Default Server:  a.root-servers.net
Address:  198.41.0.4

> Server:  a.root-servers.net
Address:  198.41.0.4

Name:    tuoitre.vn
Served by:
- c.dns-servers.vn
	  203.119.38.105
	  2001:dc8:c000:7::105
	  vn
- a.dns-servers.vn
	  194.0.1.18
	  2001:678:4::12
	  vn
- e.dns-servers.vn
	  203.119.60.105
	  2001:dc8:1000:2::105
	  vn
- g.dns-servers.vn
	  204.61.216.115
	  2001:500:14:6115:ad::1
	  vn
- b.dns-servers.vn
	  203.119.73.105
	  2001:dc8:1:2::105
	  vn
- d.dns-servers.vn
	  203.119.44.105
	  2001:dc8:8000:2::105
	  vn
- f.dns-servers.vn
	  203.119.68.105
	  2001:dc8:d000:2::105
	  vn
- h.dns-servers.vn
	  202.47.142.105
	  2001:dc8:6000::105
	  vn


> > Server:  a.root-servers.net
Address:  198.41.0.4

truncated answer
------------
Got answer:
    HEADER:
	opcode = QUERY, id = 9, rcode = NOERROR
	header flags:  response, want recursion
	questions = 1,  answers = 0,  authority records = 8,  additional = 16

    QUESTIONS:
	tuoitre.vn, type = A, class = IN
    AUTHORITY RECORDS:
    ->  vn
	nameserver = c.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = a.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = e.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = g.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = b.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = d.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = f.dns-servers.vn
	ttl = 172800 (2 days)
    ->  vn
	nameserver = h.dns-servers.vn
	ttl = 172800 (2 days)
    ADDITIONAL RECORDS:
    ->  c.dns-servers.vn
	internet address = 203.119.38.105
	ttl = 172800 (2 days)
    ->  c.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:c000:7::105
	ttl = 172800 (2 days)
    ->  a.dns-servers.vn
	internet address = 194.0.1.18
	ttl = 172800 (2 days)
    ->  a.dns-servers.vn
	AAAA IPv6 address = 2001:678:4::12
	ttl = 172800 (2 days)
    ->  e.dns-servers.vn
	internet address = 203.119.60.105
	ttl = 172800 (2 days)
    ->  e.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:1000:2::105
	ttl = 172800 (2 days)
    ->  g.dns-servers.vn
	internet address = 204.61.216.115
	ttl = 172800 (2 days)
    ->  g.dns-servers.vn
	AAAA IPv6 address = 2001:500:14:6115:ad::1
	ttl = 172800 (2 days)
    ->  b.dns-servers.vn
	internet address = 203.119.73.105
	ttl = 172800 (2 days)
    ->  b.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:1:2::105
	ttl = 172800 (2 days)
    ->  d.dns-servers.vn
	internet address = 203.119.44.105
	ttl = 172800 (2 days)
    ->  d.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:8000:2::105
	ttl = 172800 (2 days)
    ->  f.dns-servers.vn
	internet address = 203.119.68.105
	ttl = 172800 (2 days)
    ->  f.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:d000:2::105
	ttl = 172800 (2 days)
    ->  h.dns-servers.vn
	internet address = 202.47.142.105
	ttl = 172800 (2 days)
    ->  h.dns-servers.vn
	AAAA IPv6 address = 2001:dc8:6000::105
	ttl = 172800 (2 days)

------------
Name:    tuoitre.vn
Served by:
- c.dns-servers.vn
	  203.119.38.105
	  2001:dc8:c000:7::105
	  vn
- a.dns-servers.vn
	  194.0.1.18
	  2001:678:4::12
	  vn
- e.dns-servers.vn
	  203.119.60.105
	  2001:dc8:1000:2::105
	  vn
- g.dns-servers.vn
	  204.61.216.115
	  2001:500:14:6115:ad::1
	  vn
- b.dns-servers.vn
	  203.119.73.105
	  2001:dc8:1:2::105
	  vn
- d.dns-servers.vn
	  203.119.44.105
	  2001:dc8:8000:2::105
	  vn
- f.dns-servers.vn
	  203.119.68.105
	  2001:dc8:d000:2::105
	  vn
- h.dns-servers.vn
	  202.47.142.105
	  2001:dc8:6000::105
	  vn


>
```
