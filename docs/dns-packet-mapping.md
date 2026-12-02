# DNS capture verification and frame correspondence

The PDF and all 13 figures in `screenshots/dns/final/` use the independent short session. The numbers below identify equivalent protocol events in separate recordings. The first recording retains its original numbering and both complete copies.

| Capture | Local files | Packets | File bytes | Duration | SHA-256 |
|---|---|---:|---:|---:|---|
| Historical | `captures/dns_udp_tcp.pcapng` and `captures/dns-archive/package-original/dns_udp_tcp.pcapng` | 1,407,836 | 2,612,437,096 | 70,990.8950526 s | `1fffd651fbbb49b11ad72db5e7330f39cbead3dc794003b92aeca7c2bb5e902b` |
| Short session | `captures/dns-final/dns_udp_tcp.pcapng` and `submission/Package/dns_udp_tcp.pcapng` | 294 | 141,048 | 9.9663409 s | `f30857c5b1276ff673ae27283fbac0a5646ad032eccd8ee0d8ed7ea84dd60482` |

The two historical copies matched before the packaging copy was moved into the archive. The two short copies match byte for byte. The short capture started without a capture filter on Wi-Fi. It includes ambient TLS, multicast and ARP frames. Figures show only relevant DNS exchanges and TCP streams. The unchanged source screenshots are retained locally in `screenshots/dns/originals/short/`.

## Packet correspondence

Numbers within a cell follow the same event order across columns. The historical primary and supplementary lookups both occurred in the long capture.

| Event | Historical primary frames | Short-session frames |
|---|---|---|
| Recursive UDP question and answer | 728, 729 | 11, 12 |
| Forced TCP handshake | 19182, 19183, 19184 | 13, 14, 15 |
| Query length prefix and its ACK | 19185, 19186 | 16, 21 |
| Additional duplicate ACK | 19187 | No counterpart |
| Forced TCP DNS question, ACK, response | 19188, 19189, 19190 | 22, 23, 24 |
| Forced TCP close | 19191, 19192, 19193 | 26, 29, 30 |
| Root NS question and response | 547465, 547466 | 28, 31 |
| Root-server A question and response | 848484, 848485 | 32, 33 |
| First direct root question and truncated reply | 872981, 872982 | 36, 43 |
| Fallback handshake | 872983, 872986, 872987 | 44, 51, 52 |
| Prefix, ACK, question, ACK, full referral | 872988, 872989, 872990, 872993, 872994 | 53, 60, 61, 62, 63 |
| Fallback close | 872995, 873001, 873002 | 64, 68, 69 |
| Second direct UDP question and truncated reply | 872996, 873003 | 65, 66 |
| Second fallback handshake | 873004, 873005, 873006 | 67, 70, 71 |
| Second prefix, ACK, question, ACK, full referral | 873007, 873008, 873009, 873017, 873018 | 72, 73, 74, 76, 77 |
| Second fallback close | 873019, 873021, 873022 | 78, 82, 84 |

| Historical supplementary console result | Historical supplementary frames | Short-session frames |
|---|---|---|
| Recursive UDP and forced TCP | 1405936/1405937 and 1405974/1405981 | 11/12 and 22/24 |
| Root NS and root-server A | 1405983/1405988 and 1405991/1405998 | 28/31 and 32/33 |
| First root UDP and TCP | 1406010/1406019 and 1406040/1406055 | 36/43 and 61/63 |
| Logged debug UDP and TCP | 1406068/1406073 and 1406079/1406084 (ID 14) | 65/66 and 74/77 (ID 9) |

The historical primary PowerShell transcript contains startup metadata only. Its second lookup has no contemporaneous console transcript. The historical supplementary log is `captures/dns_console_supplement.txt`. Its search-suffix traffic has no equivalent in the short run. The earlier Wi-Fi change affected the historical primary run. The new PDF uses only `captures/dns-final/nslookup.txt`, from the same process and network as its packet evidence. In the new capture, root discovery at frame 28 overlaps the forced TCP teardown. The second root lookup at frame 65 likewise overlaps the first fallback teardown. Each stream was counted independently.

## PDF and submission checks

Table 10 in the PDF maps each of the 20 questions and the capture/console criterion to evidence across all 36 Part 1 points. The complete transcript begins on page 12. The 15 rendered pages contain 13 marked screenshots. Screenshot crops preserve the captured packet numbers and the embedded images retain the crop dimensions. PDF size is 942,307 bytes.

A test ZIP with the Part 1 PDF and packaging capture used Deflate level 6 and passed CRC verification. The DNS member compressed to 118,249 bytes and the PDF member to 925,788 bytes. With the specification's example folder and PDF names, the two-member archive measured **1,044,467 bytes**. Headroom to 19,000,000 bytes is **17,955,533 bytes** before adding the traceroute member and replacing the DNS PDF with the integrated report. The long DNS capture alone measured 2,512,884,000 compressed bytes.

The local Package currently contains the short DNS capture. The group ZIP still needs the completed three-part PDF and `Package/traceroute.pcapng` inside the folder named with the three student IDs. The supplied SMTP capture is excluded by the assignment. Measure the actual three-member ZIP after integration.

## Platform requirement

Section 1.2 specifies nslookup on Linux/macOS or WSL. The current host has no WSL installation. The Windows recording demonstrates both automatic retries and its console matches the trace, but strict platform compliance remains open. If the course requires a new run on the specified client, use a fresh, empty directory. Keep the two verified recordings while capturing the replacement.

On an Ubuntu host with a working Wireshark installation, capture permission and BIND nslookup, use two terminals. In terminal 1:

```bash
mkdir -p ~/dns-rerun && cd ~/dns-rerun
sudo resolvectl flush-caches
dumpcap -D
read -rp 'Active capture interface number: ' iface
test ! -e dns_udp_tcp.pcapng && dumpcap -i "$iface" -w dns_udp_tcp.pcapng
```

In terminal 2, after dumpcap starts, run `cd ~/dns-rerun && script -q -c nslookup nslookup.txt`. Enter each line below interactively. Use the IPv4 address printed by the A lookup for the direct server command. The address below was returned in the Windows recording.

```text
server 8.8.8.8
tuoitre.vn
set vc
tuoitre.vn
set novc
set type=ns
.
set type=a
a.root-servers.net
server 198.41.0.4
tuoitre.vn
set debug
tuoitre.vn
exit
```

After the transcript closes, stop dumpcap with Ctrl+C and run `capinfos dns_udp_tcp.pcapng`. A third run requires fresh screenshots, timings and frame references before substitution in the report.
