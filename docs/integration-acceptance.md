# Group 3 · Integration acceptance matrix

Review copy dated 3 December 2026. Page references use the continuous numbering in `submission/Group3-integration-draft.pdf`. The instructor’s 100-point rubric supplies the weights. PASS indicates that the available evidence supports the criterion. INCOMPLETE identifies a missing measurement or required detail. BLOCKED identifies a submission requirement that the current artifacts cannot satisfy. Only the instructor awards points.

| Criterion | Weight | Answer in group PDF | Frames and marked evidence | Capture | Status |
|---|---:|---|---|---|---|
| P1 capture and console | 6 | pp. 3, 14, 47–49 | Complete eth0 session, frames 1–51; appendix includes interactive commands through debug and exit. Both local copies match. | DNS | PASS |
| E1. Roles, ports, header, ID, question encoding, resource records, lengths and RTT | 7 | pp. 3–5, Tables 1–2 | 1/2 (A), 3/4 (AAAA); Figs. 1a–c. A response contains 3 A records. | DNS | PASS |
| E2. Handshake, forced TCP, message framing, closure and content comparison | 7 | pp. 5–6 | 5–7 handshake; 8/10 A exchange; 13/15/16 close; Figs. 2a–c. Prefixes 28 and 76 bytes. | DNS | PASS |
| E3. Counts, frame bytes, IP + transport headers, time and overhead | 6 | p. 7, Table 3 | 1–2 vs. 5–10 through A answer; 2/188/56 vs. 6/520/328 (frames/frame bytes/header bytes); 60.624316 vs. 93.458663 ms. Separate command and teardown scopes; Fig. 3. | DNS | PASS |
| E4. Root discovery, encoding, referral, flags, timing and retry | 6 | pp. 8–11, Tables 4–6 | 23/26, 27/28; 29/30 TC=1; 31–33 handshake; 34/35 TC=0; Figs. 4a–f. First UDP query to full reply 198.393517 ms. | DNS | PASS |
| E5. Referral counts and glue, size budget, debug and encryption | 4 | pp. 11–14, Tables 7–9 | 30 vs. 35, 39/42 and 46/47; Figs. 5a–c. TCP AN/NS/AR = 0/8/16. | DNS | PASS |
| E6. Service port, transport, handshake, MSS and greeting | 6 | pp. 15–17, Table 6a | 1–4; MSS 1460/1363; server greeting at 4; Figs. 6a–d. | SMTP | PASS |
| E7. ACK of greeting, SYN sequence space, both directions | 6 | pp. 18–20, Table 7a | 4/5, 6/7, 8/9; ACKs 50, 31, 85; Figs. 7a–d. | SMTP | PASS |
| E8. Payload count, dialogue, classes, envelope/headers, IMF, terminator and TLS | 9 | pp. 21–24, Table 8a | 19 payload frames; 4–40; 10/14 envelope, 24/26 headers, 32/34 delimiter, 34 IMF, 36 queue acceptance; Figs. 8a–d. | SMTP | PASS |
| E9. Retransmission, duplicate ACK, timestamp echoes and close | 6 | pp. 25–28, Tables 9a–b | 14/15 same 30 bytes; 16/17 both ACK 103, echo 997623249/997623294; 40 then 42–45; Figs. 9a–g. Fig. 9g is a new Wireshark view of the instructor trace. | SMTP | PASS |
| P3 capture and console | 5 | pp. 29, 44–45 | Both methods verified in the private original. Complete UDP B and ICMP stdout are in the PDF. Command methods are identified; the original stdout omits the typed privilege prefix. The original capture exceeds the ZIP limit. | TR | BLOCKED |
| E10. Six probes, host address at observation point, ports/TTL, first reply, DNS decoding | 6 | pp. 29–34, Q10.1–3 | 38641–38646, 38653/38654, 38645 quoted, 38660 PTR; Figs. 1–10 in Part 3. 13 outbound probes before first matched reply, last Wi-Fi TTL 4; zero outbound port-53 probes to target. Guest source is unobservable at physical Wi-Fi. | TR | PASS for the measured Wi-Fi interface |
| E11. Hop sources/types, quoted probe, RTT, silent and multipath hops | 6 | pp. 34–40, Q11.1–4 | 47521/47542 type 11/0 from 192.168.1.1, RTT 4.2992 ms; 47567/69/72 and zero matching type 3/11; 47530/60, 47540/63, 47541/59; Figs. 11–19. Hop 1 gateway address and three RTTs appear in stdout; Wi-Fi contains zero IPv4 frames with that address. | TR | INCOMPLETE |
| E12. Echo fields, destination response, hop count and Windows equivalent | 5 | pp. 40–42, Q12.1–3 | 117710–117713, 117710/117723, 117800–117802/117814–117816, 117812/117826; Figs. 20–22. Destination reached at printed hop 15. | TR | PASS |
| E13. Cross-method comparison and destination/service interpretation | 5 | pp. 42–44, Q13.1–3 | 47521–49543, 47580/47595; 117710–117826; Figs. 23–24. 87 UDP B probes/27 replies; 49 Echo probes/46 replies; 30/15 console hops. | TR | PASS |
| Report quality and submission format | 10 | pp. 1–49 | One review PDF, contents, bookmarks, numbered pages, marked figures, references and original logs. Trial archive extracted to exactly one PDF and two pcaps; all three hashes matched. Real ID-based naming and a ZIP below 20 MB remain open. | DNS + TR | BLOCKED |

DNS = `dns_udp_tcp.pcapng` (Ubuntu). SMTP = the instructor’s `smtp-2026.pcapng`, analyzed separately. TR = Nhu Kei’s original `traceroute.pcapng`. The rubric covers 36 DNS, 27 SMTP, 27 Traceroute and 10 report/submission points. A new Traceroute session requires a new Part 3 acceptance review with its own packet numbers, figures and page references.

## Original capture audit

| Artifact | Bytes | Frames | SHA-256 |
|---|---:|---:|---|
| Ubuntu DNS | 8,148 | 51 | `9fa77599ca11275e57338bfdf92c7e505eb7331143401ff8cb7ee5405b2df72d` |
| Instructor SMTP | 5,408 | 45 | `684a817c2637110b057f8b1dec510316a6d37b2400875ae2e687f408efa91642` |
| Nhu Kei’s Wi-Fi trace | 244,906,608 | 124,502 | `c40ce3f422bf43ac66676c99356967772ce5e55eec01cde827fff5dd422be4e1` |

The traceroute digest matches the Part 3 evidence manifest. Its 873.828783-second duration spans 14 min 33.829 s. All 124,502 stored frame lengths equal their reported wire lengths. TShark decoded the entire file. The comparison covered all 221 CSV rows and every matched reply, including original and quoted IDs, transport fields, timestamps and RTTs. Independent matching yielded 100 replies. The UDP A, UDP B and ICMP runs had 85/27, 87/27 and 49/46 outgoing probes/matched replies respectively. The 24 marked Traceroute images match their manifest digests; both console transcripts were matched to the PDF. The private original remains the source of the current report.

| TShark protocol hierarchy entry | Frames | Frame bytes |
|---|---:|---:|
| All Ethernet frames | 124,502 | 240,802,391 |
| Ethernet → IPv4 → TCP | 45,938 | 164,976,139 |
| Ethernet → IPv4 → UDP | 16,961 | 6,292,839 |
| Ethernet → VLAN → IPv4 → TCP | 5,000 | 1,943,306 |
| Ethernet → VLAN → IPv4 → UDP | 54,636 | 67,366,663 |
| Ethernet → VLAN → IPv4 → UDP → QUIC | 30,962 | 36,786,748 |
| Identified traceroute probes and matched responses, both UDP runs and ICMP | 321 | 27,054 |

The QUIC row is included in its parent UDP row. Traceroute frames account for about 0.011% of all frame bytes. These figures describe the identifiable probe/reply traffic; they do not count related reverse lookups. The large capture principally records other traffic on the physical interface over nearly fifteen minutes.

## Trial packaging

A temporary ZIP used DEFLATE level 9 and three 8-digit placeholder IDs for the path-length test. Extraction reproduced the SHA-256 of all three source files. The extracted PDF reopened with 49 pages, and TShark read both extracted captures. The review PDF occupies 6,038,343 bytes. In ZIP it occupies 4,687,293 bytes, DNS occupies 2,381 bytes, and Traceroute occupies 236,902,021 bytes. Total including ZIP metadata is **241,592,269 bytes**, exceeding the 20,000,000-byte limit by **221,592,269 bytes**. No official ZIP was issued. With this PDF and comparable archive paths the Traceroute compressed member needs to be below approximately 14.31 MB for the group's 19 MB target. Recheck after replacing figures and entering final IDs.

The report can be rebuilt on Windows with Python, Pillow, pypdf and ReportLab by running `python scripts/integration/build_review.py` at the repository root after fetching the contributor branches. Run `python scripts/integration/verify_traceroute.py PATH_TO_ORIGINAL --tshark PATH_TO_TSHARK` to repeat the packet audit. The verifier is pinned to the original evidence digest.
