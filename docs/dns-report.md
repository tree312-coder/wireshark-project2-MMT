# Part 1 — DNS over UDP and TCP

Thiên Trí (Treé) · Group 3 · Computer Networking, HCMUS · HK1 2026–2027

The recursive resolver returned the same three IPv4 addresses for `tuoitre.vn` over UDP and forced TCP. The root server returned a delegation to `.vn`. Its complete DNS message was **520 bytes**, eight bytes over this client's 512-byte UDP limit. The capture shows both the truncated UDP reply and the client's TCP retry.

## Evidence and measurement method

- **Capture.** Windows 11 build 26300, Windows `nslookup`, Wi-Fi, Ethernet encapsulation, Wireshark/TShark 4.6.10. Capture time was 1 December 2026 at 21:09:21 to 2 December at 16:52:32 (UTC+7). The full file contains 1,407,836 packets and 2,612,437,096 bytes. Packet numbers below refer directly to `Package/dns_udp_tcp.pcapng`. The file contains unrelated traffic. Display filters were used only for analysis. A cache flush before the original run could not be verified.
- **Two sets of evidence.** The original measurements use packets 728–873022. The original PowerShell transcript contains startup metadata only. A second, fully logged Windows session ran at 16:51:51 on 2 December while the same capture was still recording. Its input and complete output, including `set debug`, appear in the appendix. Packet mappings below identify that session separately. Windows was used in place of the Linux/macOS client specified in the brief. The capture demonstrates automatic fallback on this Windows host.
- **Units.** Frame size is Wireshark's `frame.len`. UDP Length includes its eight-byte header. TCP segment length counts TCP payload. DNS message length starts at the transaction ID and excludes the TCP length prefix. Times are differences on the client capture clock and include network transit. A DNS query-to-response interval and the time from connection setup to the answer measure different parts of the exchange.
- **Network change.** The client was `192.168.0.105` for the original resolver comparison and `192.168.110.207` for root discovery and fallback. Those captures used different Wi-Fi connections. Single-run timings describe these exchanges.

## Experiment 1 — DNS over UDP

**Exchange.** Frame **728** carries `192.168.0.105:57988 → 8.8.8.8:53`. Frame **729** reverses the endpoints. The client selected an ephemeral port to receive its reply and distinguish the exchange from other traffic. Port 53 identifies the DNS service. UDP required no connection setup. The recorded response arrived **47.1942 ms** after the query.

| DNS header field | Query 728 | Response 729 | Use |
|---|---:|---:|---|
| Transaction ID | 0x0003 | 0x0003 | Correlates the reply with an outstanding query, together with the endpoints and question |
| Flags | 0x0100 | 0x8180 | Encode the operation, status and recursion bits |
| Questions | 1 | 1 | Number of question entries |
| Answer RRs | 0 | 3 | Number of records answering the question |
| Authority RRs | 0 | 0 | Number of records describing authority for a zone |
| Additional RRs | 0 | 0 | Number of supplementary records |

**Question and encoding.** The question is `tuoitre.vn.`, type A (1), class IN (1). The last two values appear as `00 01 00 01`. At frame offsets 0x36–0x41, the name is `07 74 75 6f 69 74 72 65 02 76 6e 00`. The first octet declares the seven letters in `tuoitre`, `02` declares the two letters in `vn`, and `00` terminates the name at the root. The dotted text displayed by Wireshark is the decoded form.

![Figure 1a. Frame 728, client port, DNS question and QNAME bytes](../screenshots/dns/exp01_udp_query.png)

**Response flags in frame 729.** QR=1 identifies a reply. Opcode=0 identifies a standard query. AA=0 means the recursive resolver did not claim authority for the answer. TC=0 indicates a complete message. The client requested recursion (RD=1), the server echoed RD and advertised recursion availability (RA=1). RCODE=0 means NOERROR. The reserved Z, AD and CD bits were zero. The flags alone cannot reveal whether the resolver used its cache or queried upstream servers.

![Figure 1b. UDP length and response flags in frame 729](../screenshots/dns/exp01_udp_response_header.png)

| Owner | Type | Class | TTL (s) | RDATA |
|---|---|---|---:|---|
| tuoitre.vn | A | IN | 300 | 14.225.199.147 |
| tuoitre.vn | A | IN | 300 | 14.225.10.24 |
| tuoitre.vn | A | IN | 300 | 123.30.151.125 |

Each record supplies one four-byte IPv4 address. The advertised TTL permits caching for up to 300 more seconds. Query and response were **70 and 118 frame bytes**, **36 and 84 UDP bytes**, and **28 and 76 DNS bytes**, respectively. In the logged session the same command returned the same address set in frames 1405936/1405937. The console lists these under `Non-authoritative answer`.

![Figure 1c. Three A records, TTL and response time in frame 729](../screenshots/dns/exp01_udp_response_answers.png)

## Experiment 2 — Forced DNS over TCP

After `set vc`, the client opened TCP stream **100** from `192.168.0.105:64928` to `8.8.8.8:53`. The DNS server uses service port 53 on both transports.

| Frame(s) | Direction | Observation |
|---|---|---|
| 19182 / 19183 / 19184 | Client / server / client | SYN, SYN-ACK, ACK. Each SYN has a 32-byte TCP header including options. |
| 19185 | Client → server | Two payload bytes, `00 1c`, announce a 28-byte DNS query. |
| 19186 / 19187 | Server → client | ACK of the prefix, then a duplicate ACK with the same relative acknowledgment number, 3. |
| 19188 / 19189 | Client / server | The client sends the 28-byte A query. The server acknowledges it. |
| 19190 | Server → client | A 78-byte TCP payload starts with `00 4c` (76), followed by the complete DNS response. |
| 19191 / 19192 / 19193 | Client / server / client | The client closes first with FIN-ACK. The server acknowledges and sends its FIN, then the client sends the final ACK. |

![Figure 2a. Full forced-TCP exchange including teardown](../screenshots/dns/exp02_tcp_overview.png)

TCP delivers an ordered byte stream. A receiver reads the two-byte big-endian length to find the end of each DNS message, even when a sender splits the prefix and body across segments as in 19185/19188. UDP preserves the datagram boundary. Frame **19188** is 82 bytes and contains just the query body in its TCP payload. Frame **19190** is 132 bytes and contains the prefix and response body together. Both data-bearing frames have a 20-byte IPv4 header and a 20-byte TCP header. [Prefix segment](../screenshots/dns/exp02_tcp_length_prefix.png) · [Query transport](../screenshots/dns/exp02_tcp_query_transport.png) · [Response transport](../screenshots/dns/exp02_tcp_response_transport.png)

![Figure 2b. Reassembly, length 28 and transaction ID in frame 19188](../screenshots/dns/exp02_tcp_query_dns.png)

**Application-layer comparison.** The new ID is `0x0004`. The query flags (0x0100), response flags (0x8180), A/IN question, section counts, TTLs and all three addresses in their original order match Experiment 1. Both transports carried a 28-byte DNS query and a 76-byte DNS reply. The DNS reply followed the complete query by **37.7240 ms**. In the logged session, `set vc` followed by `tuoitre.vn` produced another non-authoritative three-address result (1405974/1405981).

![Figure 2c. Length 76, flags and three answers in frame 19190](../screenshots/dns/exp02_tcp_response_dns.png)

## Experiment 3 — UDP and TCP side by side

The primary count stops when the answer reaches the client. The full-exchange count also includes teardown. Each total sums exactly the listed frames, including the duplicate ACK Wireshark recorded in stream 100. The byte total is the sum of captured frame lengths, excluding physical-layer preambles and inter-frame gaps.

| Metric | UDP · frames 728–729 | Forced TCP · stream 100 | TCP minus UDP |
|---|---:|---:|---:|
| Packets through the answer | 2 | 9 (19182–19190) | +7 |
| Frame bytes through the answer | 188 | 618 | +430 |
| IPv4 + transport header bytes through the answer | 56 | 384 | +328 |
| First packet to answer (ms) | 47.1942 | 133.4363 | +86.2421 |
| DNS query body to answer (ms) | 47.1942 | 37.7240 | −9.4702 |
| Packets in the full exchange | 2 | 12 (19182–19193) | +10 |
| Frame bytes in the full exchange | 188 | 780 | +592 |
| IPv4 + transport header bytes in the full exchange | 56 | 504 | +448 |

UDP used two 28-byte IP+UDP headers. TCP used two 52-byte IP+TCP headers on the SYNs and seven 40-byte headers through the answer, giving **384 bytes**. Teardown added three further 40-byte headers. Every frame in these two exchanges also had a 14-byte Ethernet header. TCP carried four extra application-framing bytes across the two directions. These sums account for the 430-byte difference through the answer: 328 extra IP/transport bytes + 98 extra Ethernet bytes + 4 length-prefix bytes.

UDP delivered the answer sooner in this run. TCP spent time on the handshake and the separately transmitted length prefix before the complete query was sent. Its shorter query-body-to-answer interval therefore coexisted with a longer user-visible exchange. Figures 1a–1c and 2a–2c identify the counted packets. The client initiated both lookups for the same name. In the logged session both commands printed the same three IPv4 addresses, although the address order changed. The console did not expose the transport framing. The original packet responses even preserved the same address order.

## Experiment 4 — Root discovery, truncated UDP and automatic fallback

**Root discovery through the recursive resolver.** After `set novc` and `set type=ns`, the question `.` used QTYPE NS (2), QCLASS IN (1) and a single zero octet for the root name. The complete question bytes were `00 00 02 00 01`. The client then used `set type=A` and looked up `a.root-servers.net`.

| Question | Query → response | ID / client UDP port | Frame bytes | DNS bytes | Result / time |
|---|---|---|---|---|---|
| NS for the root | 547465 → 547466 | 0x0005 / 53003 | 59 → 270 | 17 → 228 | 13 root NS records, TTL 87203 s, 84.3704 ms |
| A for a.root-servers.net | 848484 → 848485 | 0x0006 / 53634 | 78 → 94 | 36 → 52 | 198.41.0.4, TTL 259194 s, 42.1858 ms |

Both pairs use `192.168.110.207 ↔ 8.8.8.8`. Both responses have zero Authority and Additional records. The logged session prints `(root) nameserver = a.root-servers.net` among the 13 answers (1405983/1405988), followed by `Address: 198.41.0.4` (1405991/1405998). The original screenshot filenames beginning with `exp03_root` refer to this discovery step. [Root query](../screenshots/dns/exp03_root_ns_query.png) · [Root response header](../screenshots/dns/exp03_root_ns_response_header.png) · [Root NS list, first portion](../screenshots/dns/exp03_root_ns_response_answers_01.png) · [Remaining root NS entries](../screenshots/dns/exp03_root_ns_response_answers_02.png)

![Figure 4a. Address of the selected root server in frame 848485](../screenshots/dns/exp03_root_a_response.png)

**Direct query to the root.** The client selected `server 198.41.0.4` and queried `tuoitre.vn` with UDP enabled. The following timeline uses the Wireshark capture-relative clock. Both transports used ID **0x0008**. The UDP client port was **54162** and the TCP client port was **55278** (stream 2181). The server port was 53 throughout.

| Frame | Seconds since capture start | Event |
|---:|---:|---|
| 872981 | 57335.759464300 | Client sends the A/IN question over UDP. |
| 872982 | 57335.862518500 | Root replies over UDP with TC=1. |
| 872983 | 57335.862977200 | Client sends SYN. |
| 872986 | 57335.954606300 | Root sends SYN-ACK. |
| 872987 | 57335.954688400 | Client completes handshake with ACK. |
| 872988 | 57335.954750300 | Client sends the two-byte TCP prefix. |
| 872989 | 57336.086359100 | Root acknowledges the prefix. |
| 872990 | 57336.086377100 | Client sends the 28-byte DNS question. |
| 872993 | 57336.176663200 | Root acknowledges the query. |
| 872994 | 57336.176664300 | Root sends the complete referral. |
| 872995 | 57336.180135000 | Client sends FIN-ACK. |
| 873001 | 57336.270018600 | Root sends FIN-ACK. |
| 873002 | 57336.270058300 | Client sends the final ACK. |

The first FIN came from the client. A separate exchange with ID 0x0009 began at frame 872996 before stream 2181 finished closing. Its UDP reply is 873003 and its full TCP reply is 873018. It is excluded from the first exchange's timing.

![Figure 4b. Original UDP request, fallback and TCP close](../screenshots/dns/exp04_root_overview.png)

| Field | UDP query 872981 | UDP response 872982 | TCP query 872990 | TCP response 872994 |
|---|---:|---:|---:|---:|
| Frame bytes | 70 | 534 | 82 | 576 |
| IPv4 / transport header bytes | 20 / 8 | 20 / 8 | 20 / 20 | 20 / 20 |
| UDP length or TCP payload bytes | 36 | 500 | 28 | 522 |
| DNS message bytes | 28 | 492 | 28 | 520 |
| TCP length prefix | — | — | 00 1c in 872988 | 02 08 in 872994 |
| Flags | 0x0100 | 0x8300 | 0x0100 | 0x8100 |
| QR / Opcode / AA / TC | 0 / 0 / 0 / 0 | 1 / 0 / 0 / **1** | 0 / 0 / 0 / 0 | 1 / 0 / 0 / **0** |
| RD / RA / RCODE | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| Question / Answer / Authority / Additional | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 15 | 1 / 0 / 0 / 0 | 1 / 0 / 8 / 16 |

The root SYN and SYN-ACK had TCP headers of 32 and 24 bytes, respectively. The ACK and both DNS-carrying segments used 20 bytes. Z, AD and CD were clear in both replies. The client requested recursion from both servers. Google advertised RA=1 and returned final addresses. The root advertised RA=0 and returned a delegation with AA=0 for this question. An iterative resolver can next contact one of the delegated servers for `.vn` and continue toward the owner of `tuoitre.vn`. [UDP query](../screenshots/dns/exp04_root_udp_query.png) · [TCP handshake](../screenshots/dns/exp04_root_tcp_handshake.png) · [TCP query reassembly](../screenshots/dns/exp04_root_tcp_query.png)

![Figure 4c. UDP response, TC=1, 492 DNS bytes and 15 additional records](../screenshots/dns/exp04_root_udp_truncated.png)

![Figure 4d. TCP response, TC=0, 520 DNS bytes and 16 additional records](../screenshots/dns/exp04_root_tcp_response_header.png)

**Who selected TCP and what did it cost?** In Step 3 the user's `set vc` selected TCP before the query. In Step 5 the server signaled truncation, then the client opened TCP **0.4587 ms** after receiving frame 872982. The initial UDP round trip took **103.0542 ms**, and the interval from SYN to complete referral was **313.6871 ms**. The DNS-only interval 872990→872994 was **90.2872 ms**. From the very first packet to the complete reply, Step 5 took **417.2000 ms** against **133.4363 ms** for Step 3, an observed difference of **283.7637 ms**. The first UDP attempt and the transition to SYN account for **103.5129 ms** within Step 5. The cross-step difference also includes the changed network, server, response size and TCP path timing.

## Experiment 5 — Referral size and DNS privacy

**What the client saw.** The assignment's macOS example prints “No answer” because the requested A RRset is absent from the Answer section. The original root reply 872994 has RCODE=0, **zero answers**, **eight authority records** and **16 additional records**. The root successfully referred the client to the delegated zone. The logged Windows client printed `truncated answer`, then `Served by:` with the delegated servers. Its debug header for `tuoitre.vn` shows decimal ID 14, NOERROR, 0/8/16 (frame **1406084**, ID 0x000e). Its preceding NXDOMAIN concerns the separate search-suffix name `tuoitre.vn.lan` in frame 1406067.

![Figure 5a. Debug ID 14, NOERROR and section counts in the verified supplementary reply](../screenshots/dns/exp05_debug_referral.png)

**Delegation and glue.** Each Authority NS record names a server for `vn.`. Each Additional A or AAAA record supplies the IPv4 or IPv6 address of one of those servers. All eight server names are below `.vn`. The addresses let the resolver contact the child zone without first asking that same zone how to reach its servers. All 24 records in frame 872994 have class IN and TTL 172800 s (two days).

| Delegated NS in frame 872994 | A glue | AAAA glue |
|---|---|---|
| c.dns-servers.vn | 203.119.38.105 | 2001:dc8:c000:7::105 |
| a.dns-servers.vn | 194.0.1.18 | 2001:678:4::12 |
| e.dns-servers.vn | 203.119.60.105 | 2001:dc8:1000:2::105 |
| g.dns-servers.vn | 204.61.216.115 | 2001:500:14:6115:ad::1 |
| b.dns-servers.vn | 203.119.73.105 | 2001:dc8:1:2::105 |
| d.dns-servers.vn | 203.119.44.105 | 2001:dc8:8000:2::105 |
| f.dns-servers.vn | 203.119.68.105 | 2001:dc8:d000:2::105 |
| h.dns-servers.vn | 202.47.142.105 | 2001:dc8:6000::105 |

![Figure 5b. Eight NS records in the Authority section, including an expanded TTL](../screenshots/dns/exp04_root_authority_records.png)

![Figure 5c. The sixteen glue addresses in frame 872994](../screenshots/dns/exp04_root_additional_records.png)

**Why 512 bytes mattered.** The original UDP query had zero Additional records, so it advertised no EDNS OPT record and no larger UDP payload allowance. The 512-byte limit here applies to the DNS message inside UDP. Compression is already accounted for in the sizes below. [RFC 1035, §§4.1–4.2](https://www.rfc-editor.org/rfc/rfc1035)

| Part of DNS response | Recursive response 729 | Full root referral 872994 |
|---|---:|---:|
| Header and repeated question | 12 + 16 = 28 B | 12 + 16 = 28 B |
| Answer | 3 A × 16 = 48 B | 0 B |
| Authority | 0 B | First NS 28 B + seven NS × 16 B = 140 B |
| Additional | 0 B | Eight A × 16 B + eight AAAA × 28 B = 352 B |
| **DNS message** | **76 B** | **520 B** |

Each glue RR uses a two-byte compressed owner name and ten fixed RR bytes, followed by four address bytes for A or sixteen for AAAA. With **20 bytes** left after the 492-byte UDP response, the remaining **28-byte AAAA for h.dns-servers.vn** could not fit. The root omitted that whole record and set TC=1. The complete message exceeds 512 by eight bytes. The Google response had 436 bytes to spare.

**Privacy.** A passive observer can read the same QNAME in UDP frame 728 and in TCP frame 19188. TCP adds framing, reliable delivery and ordering. Both exchanges expose the DNS contents in plaintext. DNS over TLS (DoT) encrypts the client–resolver connection, normally over TCP port 853. DNS over HTTPS (DoH) carries the DNS query and reply inside HTTPS, normally on port 443. A passive observer on that link can still see the resolver endpoint, message sizes and timing. The chosen resolver sees the query. [RFC 7858](https://www.rfc-editor.org/rfc/rfc7858) · [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484)

## Deliverables against the grading rubric

| Criterion | Points | Evidence in the submission | Verification |
|---|---:|---|---|
| Capture and console | 6 | Full `Package/dns_udp_tcp.pcapng`; complete supplementary console below | Both runs in the same file. Original console body unavailable. |
| Experiment 1 | 7 | 728/729; Figures 1a–1c | Endpoints, header, wire encoding, RR fields, UDP sizes and timing verified. |
| Experiment 2 | 7 | 19182–19193; Figures 2a–2c | Handshake, split prefix, reply prefix, close order and application-layer comparison verified. |
| Experiment 3 | 6 | Side-by-side table; Figures 1a–1c and 2a–2c | Totals checked for both answer arrival and teardown. |
| Experiment 4 | 6 | 547465/547466, 848484/848485, 872981–873002; Figures 4a–4d | Root lookup, flags, timeline, referral and fallback timing verified. |
| Experiment 5 | 4 | 872982/872994 and debug reply 1406084; Figures 5a–5c | Complete RR sizes, missing AAAA, privacy and Windows output verified. |
| Team report and submission format | 10 shared | Marked DNS figures and console ready for the team PDF | Add this section to the group PDF named with all student IDs. Place the PDF beside `Package/` inside the same-named ZIP folder. Submit only the two project captures inside `Package/`. |

The working copy is `captures/dns_udp_tcp.pcapng`. The local packaging copy is `submission/Package/dns_udp_tcp.pcapng`. Both match the stopped capture with SHA-256 `1fffd651fbbb49b11ad72db5e7330f39cbead3dc794003b92aeca7c2bb5e902b`. The full capture stays local. The marked figures are excerpts from the original Wireshark screenshots; narrow gaps separate crops from the same image. The original PNGs are retained locally. [Official project specification, §§1.1–1.6 and grading rubric](https://docs.google.com/document/d/1h2oMBkwOj8eCEbsXihTSYP41So9YVs8p/edit)

## Appendix — Complete recorded console from the supplementary session

The input block lists the exact lines sent to one Windows `nslookup.exe` process. The subsequent block preserves its combined standard output and error in order, including the prompts. This run supplies the console evidence and does not replace the original packet measurements.

| Console operation | Matching supplementary frames |
|---|---|
| A for tuoitre.vn over UDP and forced TCP | 1405936/1405937 and 1405974/1405981 |
| Root NS and chosen root A | 1405983/1405988 and 1405991/1405998 |
| Direct root query | UDP 1406010/1406019, TCP 1406040/1406055 |
| Debug search-suffix lookup | 1406057/1406067, ID 13 |
| Debug query for tuoitre.vn | UDP 1406068/1406073, TCP 1406079/1406084, ID 14 |

```text
Supplementary Windows nslookup session
Started 2026-12-02T16:51:51.269861+07:00
Executable: nslookup.exe
Standard input (exact lines sent):
server 8.8.8.8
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

> > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

Name:    tuoitre.vn
Addresses:  14.225.10.24
	  14.225.199.147
	  123.30.151.125

> > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

Name:    tuoitre.vn
Addresses:  123.30.151.125
	  14.225.10.24
	  14.225.199.147

> > > Non-authoritative answer:

Server:  dns.google
Address:  8.8.8.8

(root)	nameserver = j.root-servers.net
(root)	nameserver = g.root-servers.net
(root)	nameserver = e.root-servers.net
(root)	nameserver = a.root-servers.net
(root)	nameserver = d.root-servers.net
(root)	nameserver = l.root-servers.net
(root)	nameserver = m.root-servers.net
(root)	nameserver = h.root-servers.net
(root)	nameserver = b.root-servers.net
(root)	nameserver = i.root-servers.net
(root)	nameserver = c.root-servers.net
(root)	nameserver = k.root-servers.net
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

------------
Got answer:
    HEADER:
	opcode = QUERY, id = 13, rcode = NXDOMAIN
	header flags:  response, auth. answer, want recursion
	questions = 1,  answers = 0,  authority records = 1,  additional = 0

    QUESTIONS:
	tuoitre.vn.lan, type = A, class = IN
    AUTHORITY RECORDS:
    ->  (root)
	ttl = 86400 (1 day)
	primary name server = a.root-servers.net
	responsible mail addr = nstld.verisign-grs.com
	serial  = 2026120200
	refresh = 1800 (30 mins)
	retry   = 900 (15 mins)
	expire  = 604800 (7 days)
	default TTL = 86400 (1 day)

------------
truncated answer
------------
Got answer:
    HEADER:
	opcode = QUERY, id = 14, rcode = NOERROR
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
