# Part 1 DNS — capture verification and frame correspondence

**Integration source.** Use `docs/dns-report.md` or `docs/dns-report.pdf` together with `submission/Package/dns_udp_tcp.pcapng`. Every primary measurement and all 16 marked screenshots in the report come from the Ubuntu recording. Frame numbers identify events in this specific capture.

## Verified files

| Item | Local path | Verification |
|---|---|---|
| Complete Ubuntu recording | `captures/dns-ubuntu/dns_udp_tcp.pcapng` | Ubuntu 26.04.1 LTS, WSL 2, WSL runtime 3.0.5.0, kernel 6.18.58.1-microsoft-standard-WSL2. Wireshark dumpcap 4.6.4, interface eth0. |
| Packaging copy | `submission/Package/dns_udp_tcp.pcapng` | Byte-for-byte equal to the working file. Opened in Wireshark 4.6.10. 51 complete Ethernet frames, 8,148 file bytes, 0.878988482 s between first and last packet. |
| Capture SHA-256 | Both paths above | `9fa77599ca11275e57338bfdf92c7e505eb7331143401ff8cb7ee5405b2df72d` |
| Terminal | `captures/dns-ubuntu/nslookup.txt` | Complete interactive BIND nslookup 9.20.24 session from first prompt through exit. Hash `b68b966a502eddca419fd02eebacbd6b6b4ae43ff280d1a38ee3ad65a0de4caf`. Appendix reproduces the transcript with text line endings normalized for publication. |
| Recorder log | `captures/dns-ubuntu/dumpcap.log` | 51 packets received, 51 captured, zero dropped. No capture filter. |
| Screenshots | `screenshots/dns/final/` | 16 annotated crops. Original Wireshark window screenshots are kept locally in `screenshots/dns/originals/ubuntu/`. |
| Report | `docs/dns-report.pdf` | 15 visually reviewed pages, 989,367 bytes. Rubric on page 12, full transcript on pages 13–15. |
| Local ZIP size test | `captures/dns-ubuntu/part1-size-check.zip` | PDF and unmodified capture, Deflate level 6. CRC verified and archived capture compared byte for byte. |

The capture began after a separate network/interface test and a successful Linux `resolvectl flush-caches`. Both UDP and TCP reached 8.8.8.8 from the guest. The official run followed the exact course command sequence in a single interactive process. The initial query type was left at the Linux client's default. After root discovery, the address returned by the A lookup supplied the direct server command.

## Primary frame correspondence

This table matches protocol events between two independent short recordings. The archived Windows analysis retains the older mapping back to the 1,407,836-frame historical recording. Different TCP segmentation, ACK timing and DNS IDs are real differences between the runs.

| Protocol event | Previous short Windows recording | Official Ubuntu recording |
|---|---|---|
| Google UDP A query / answer | 11 / 12 | 1 / 2, ID 0x4db4 |
| Default UDP AAAA query / reply | Initial Windows type was explicitly A | 3 / 4, ID 0x6517, empty Answer and one Authority SOA |
| Forced TCP A handshake | 13 / 14 / 15 | 5 / 6 / 7, stream 0 |
| Query length prefix and body | Separate prefix in 16, ACK 21, body 22 | Prefix and query together in 8, ID 0x048b |
| Query ACK and response | 23 / 24 | 9 / 10; additional client ACK in 11 |
| Client-first TCP close | 26 / 29 / 30 | 13 / 15 / 16 |
| Default TCP AAAA lookup | Initial Windows type was explicitly A | Stream 1: handshake 12 / 14 / 17, query 18, ACK 19, answer 20, ACK 21, close 22 / 24 / 25 |
| Root NS query / answer | 28 / 31 | 23 / 26, ID 0x5b51 |
| Chosen root-server A query / answer | 32 / 33 | 27 / 28, ID 0xe2c6 |
| Direct UDP A / truncated referral | 36 / 43, ID 0x0008 | 29 / 30, ID 0xa709 |
| Fallback handshake | 44 / 51 / 52 | 31 / 32 / 33, stream 2 |
| Retry prefix and DNS query | 53 and 61 | 34, ID 0x3096 |
| Complete referral | 63, ID 0x0008 | 35, ID 0x3096; ACKs 36 and 37 |
| Client-first fallback close | 64 / 68 / 69 | 38 / 40 / 41 |
| Debug UDP question and truncated reply | 65 / 66, ID 0x0009 | 39 / 42, ID 0x7214 |
| Debug TCP handshake | 67 / 70 / 71 | 43 / 44 / 45, stream 3 |
| Debug TCP question / full referral | 74 / 77, ID 0x0009 | 46 / 47, ID 0x0c5f |
| Debug stream close | 78 / 82 / 84 | 49 / 50 / 51 |

The prior short Windows console printed the delegated servers under `Served by:`. Ubuntu printed `Truncated, retrying in TCP mode.` and `Can't find tuoitre.vn: No answer`. Its debug output displayed all records. The protocols agree on the outcome: the recursive service returned three A records, while the root provided a delegation for vn. with eight NS records and sixteen glue addresses after retry. Windows retained the query ID across transports; Ubuntu generated a fresh ID. Ubuntu sent each two-byte prefix together with the question body. The previous Windows client split them. The clients, capture interfaces, time of day, source addresses and query defaults differed; timing differences cannot be attributed to the operating system alone.

## Measurement and submission checks

- Decoded the packaged PCAPNG independently to verify its block lengths, all captured lengths, DNS payload lengths, query bytes, IDs, flags, counts, TTLs and compressed record sizes. The 51 frame numbers are consecutive. The 20 DNS messages are identified in the tables above.
- Recomputed the six rows of Table 3 from raw Ethernet lengths, IPv4 and transport header lengths, and nanosecond timestamps. Step 2 uses frames 1–4, Step 3 uses streams 0 and 1. Counts for the isolated A lookup and for the full default command are reported separately.
- Checked the fallback boundaries against the packet timestamps. Direct UDP-to-TCP total was 198.393517 ms. The 104.934854 ms difference versus forced TCP includes the different destination and response. The measured pre-TCP interval at the root was 61.871137 ms.
- Compared the ordered Additional sections of frames 30 and 35 against the Ubuntu capture. The 15 UDP records match TCP records 1–15 by owner, type, class and address. Both include h.dns-servers.vn A (202.47.142.105). TCP alone includes its AAAA (2001:dc8:6000::105) as record 16. Figure 5c (PDF p. 11) places the two Wireshark record lists side by side.
- Matched the debug session’s final two console lines on p. 9 to the original log after the glue listing and before exit. Frame 47 has RCODE 0, AN=0, NS=8 and AR=16. The full debug listing remains in the appendix.
- Checked all 16 figure references, PDF text, terminal appendix and rendered pages. Table 9 covers the capture/console criterion and all 20 questions in Experiments 1–5, totaling 36 available points.
- Trial archive size was **911,379 bytes**. The compressed PDF member occupied 908,646 bytes and the DNS member occupied 2,399 bytes. This leaves **18,088,621 bytes to the 19,000,000-byte working target** before integrating SMTP, Traceroute and the traceroute capture. Final filenames and PDF integration can change the result.
- The SMTP branch has its report on commit `1241e16`. The Traceroute branch has a report, questionnaire evidence and a 2,525,952-byte Part 3 PDF on `3112b3c`. The group-level package test and the original Traceroute capture audit are recorded in the acceptance matrix on integration/final-submission (PR #8). The trial size above covers Part 1 only. The assignment requires the ZIP, top-level folder and combined PDF to carry the group’s student IDs, with the two captures under Package.

For the final group package, Nhu Kei’s evidence manifest identifies the expected traceroute capture by SHA-256 `c40ce3f422bf43ac66676c99356967772ce5e55eec01cde827fff5dd422be4e1`. This identifies the source behind the Part 3 frame numbers.

## Windows backups held locally

The short Windows capture, console, previous reports and previous marked screenshots are archived under `captures/dns-archive/windows-short-bae7426/`. Its 141,048-byte capture has SHA-256 `f30857c5b1276ff673ae27283fbac0a5646ad032eccd8ee0d8ed7ea84dd60482`. The older full recording remains at `captures/dns_udp_tcp.pcapng` with its duplicate under `captures/dns-archive/package-original/` (2,612,437,096 bytes; SHA-256 `1fffd651fbbb49b11ad72db5e7330f39cbead3dc794003b92aeca7c2bb5e902b`). The backup directories and raw Ubuntu capture/log files are excluded from Git.
