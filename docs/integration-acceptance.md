# Group 3 · Final acceptance matrix

Page references use continuous group-report numbering. Each PASS records the checks on the delivered evidence. Figure numbers belong to the indicated part.

| Criterion | Weight | Answer in group PDF | Frames and marked evidence | Capture | Status |
|---|---:|---|---|---|---|
| P1 capture and console | 6 | pp. 3, 14, 38–40 | Complete eth0 session, frames 1–51; appendix includes interactive commands through debug and exit. Both local copies match. | DNS | PASS |
| E1. Roles, ports, header, ID, question encoding, resource records, lengths and RTT | 7 | pp. 3–5, Tables 1–2 | 1/2 (A), 3/4 (AAAA); Figs. 1a–c. A response contains 3 A records. | DNS | PASS |
| E2. Handshake, forced TCP, message framing, closure and content comparison | 7 | pp. 5–6 | 5–7 handshake; 8/10 A exchange; 13/15/16 close; Figs. 2a–c. Prefixes 28 and 76 bytes. | DNS | PASS |
| E3. Counts, frame bytes, IP + transport headers, time and overhead | 6 | p. 7, Table 3 | 1–2 vs. 5–10 through A answer; 2/188/56 vs. 6/520/328 (frames/frame bytes/header bytes); 60.624316 vs. 93.458663 ms. Separate command and teardown scopes; Fig. 3. | DNS | PASS |
| E4. Root discovery, encoding, referral, flags, timing and retry | 6 | pp. 8–11, Tables 4–6 | 23/26, 27/28; 29/30 TC=1; 31–33 handshake; 34/35 TC=0; Figs. 4a–f. First UDP query to full reply 198.393517 ms. | DNS | PASS |
| E5. Referral counts and glue, size budget, debug and encryption | 4 | pp. 11–14, Tables 7–9 | 30 vs. 35, 39/42 and 46/47; Figs. 5a–c. TCP AN/NS/AR = 0/8/16. | DNS | PASS |
| E6. Service port, transport, handshake, MSS and greeting | 6 | pp. 15–17, Table 6a | 1–4; MSS 1460/1363; server greeting at 4; Figs. 6a–d. | SMTP | PASS |
| E7. ACK of greeting, SYN sequence space, both directions | 6 | pp. 18–20, Table 7a | 4/5, 6/7, 8/9; ACKs 50, 31, 85; Figs. 7a–d. | SMTP | PASS |
| E8. Payload count, dialogue, classes, envelope/headers, IMF, terminator and TLS | 9 | pp. 21–24, Table 8a | 19 payload frames; 4–40; 10/14 envelope, 24/26 headers, 32/34 delimiter, 34 IMF, 36 queue acceptance; Figs. 8a–d. | SMTP | PASS |
| E9. Retransmission, duplicate ACK, timestamp echoes and close | 6 | pp. 25–28, Tables 9a–b | 14/15 same 30 bytes; 16/17 both ACK 103, echo 997623249/997623294; 40 then 42–45; Figs. 9a–g. Fig. 9g is a new Wireshark view of the instructor trace. | SMTP | PASS |
| P3 capture and console | 5 | pp. 29, 35–36 | One Ubuntu eth0 session; both commands and their complete logs. 232 full-length frames, zero interface drops and 20.334268008 s. | TR | PASS |
| E10. First six probes, ports, TTL, send order and DNS decoding | 6 | pp. 29–30 | Figs. 1–3; frames 1–6, 16/17. Three probes per TTL for TTL 1–30. Destination ports 53–142. Frame 1 and its quote in 17 match the DNS display filter. | TR | PASS |
| E11. Hop sources, error quotes, RTT, silent hop and multipath | 6 | pp. 31–32 | Figs. 4–7; 1/17 and 7/27 both 11/0. RTTs 0.641290 and 7.090125 ms. Frames 25/34/35 receive no matching type 3 or 11. At TTL 5, 14/29 and 15/30 have different responders. | TR | PASS |
| E12. Echo fields, destination, hop count and Windows equivalent | 5 | p. 33 | Fig. 8; 123–125 (ID 502), 129/157 and 195/203. First destination reply is 0/0 at hop 14, 32.556057 ms. Replies 207/208 match sequences 41/42. | TR | PASS |
| E13. Cross-method comparison and reachability | 5 | p. 34 | Figs. 9–10; 90 UDP probes, 23 Time Exceeded replies (ICMP 11/0); 55 Echo probes, 39 Time Exceeded and 16 Echo Replies. Console prints 30 vs. 14 hops and 21 vs. 0 entirely silent rows. UDP port 53 expires at the first gateway. | TR | PASS |
| Group report and submission structure | 10 | pp. 1–40 | Confirmed roster, bookmarks, contents, marked figures and console appendices. ZIP extraction reproduced the PDF and both captures byte-for-byte; CRC passed, PDF reopened, TShark read both captures; exactly three files under the student-ID folder. | DNS + TR | PASS |

## Packet and package checks

DNS is the reviewed Ubuntu PCAPNG (51 frames, 8,148 bytes; SHA-256 `9fa77599ca11275e57338bfdf92c7e505eb7331143401ff8cb7ee5405b2df72d`). SMTP uses the instructor capture outside the submission. TR is the complete Ubuntu traceroute PCAPNG (232 frames, 28,252 bytes; SHA-256 `5a83b844c87672399f7c051b0a83594c474c19eb8bbdd80a51b586484f5e287d`).

The private traceroute handoff ZIP was 5,436 bytes and its single member matched the standalone capture. Direct TShark decoding reproduced the 145 probe rows and all 78 recorded replies. Three frame timestamps are slightly earlier than the preceding frame in file order (149, 151 and 153). The RTTs above use the timestamps of each matched pair. All ten published traceroute screenshot digests match the manifest.

The complete local package was 2,909,343 bytes, below 19,000,000 bytes. Its only members were the group PDF, Package/dns_udp_tcp.pcapng and Package/traceroute.pcapng. The PDF and private roster remain local to the submission. The instructor assigns the grade; the weights above cover all 100 points.

| Local release artifact | Bytes | SHA-256 |
|---|---:|---|
| Group PDF, 40 pages | 3,728,347 | `5bc691fc205d19ba176f28f5a68f6516cf8cb222947c955c244450ccd59bab38` |
| Moodle ZIP | 2,909,343 | `f85af62d90a13d97b21fd9b9dac892d3e3c3219099957d8fd9fa683caee8c3a7` |

The archive sits directly under `submission/` and uses the three student IDs in cover order. The same directory contains its unpacked student-ID folder. To regenerate the report locally, run `python scripts/integration/build_review.py --roster <private-roster.json> --output <new-output.pdf>` on Windows with Pillow, pypdf and ReportLab. Each roster row contains the member name, eight-digit ID and responsibility. The digests above identify the delivered files. To regenerate the traceroute probe table, run `python scripts/traceroute/analyze.py <traceroute.pcapng> <new-output.csv> --tshark <tshark-executable>` and compare its rows with `docs/traceroute-data/probe-matches.csv`.
