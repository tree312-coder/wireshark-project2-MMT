# SMTP Analysis — Experiments 6–9

This report analyzes TCP stream 0 in the instructor-provided `smtp-2026.pcapng`. Packet numbers identify Wireshark frames. TCP sequence and acknowledgment numbers are relative.

## Experiment 6 — TCP connection and SMTP greeting

The client was `10.35.3.213:51319` and the server was `171.64.13.18:25`. SMTP used TCP to carry its commands, replies, and message data in a reliable, ordered byte stream. The client initiated the connection from port 51319 to the server's SMTP port 25.

| Frame | Direction | Observation |
|---|---|---|
| 1 | Client → server | SYN, client-advertised MSS = 1460 bytes |
| 2 | Server → client | SYN, ACK, server-advertised MSS = 1363 bytes |
| 3 | Client → server | ACK, completing the TCP three-way handshake |
| 4 | Server → client | SMTP `220` greeting from `smtp-unencrypted.stanford.edu` |

Frame 1 initiated TCP. The server sent the first SMTP message in frame 4, after the handshake.

![Frame 1 — Client SYN and MSS](../screenshots/smtp/exp06-packet-01.png)

![Frame 2 — Server SYN-ACK and MSS](../screenshots/smtp/exp06-packet-02.png)

![Frame 3 — Client ACK](../screenshots/smtp/exp06-packet-03.png)

![Frame 4 — SMTP greeting](../screenshots/smtp/exp06-packet-04.png)

## Experiment 7 — TCP sequence and acknowledgment numbers

TCP acknowledges the next byte it expects. For the three data segments below, the acknowledgment is the starting sequence number plus the TCP payload length.

| Data frame | SMTP data | Relative Seq | TCP payload (bytes) | ACK frame | Relative ACK |
|---|---|---:|---:|---:|---:|
| 4 | Server greeting `220` | 1 | 49 | 5 | 50 |
| 6 | Client command `HELO` | 1 | 30 | 7 | 31 |
| 8 | Server reply `250` | 50 | 35 | 9 | 85 |

Frame 5 is the first acknowledgment of the greeting. Its ACK is 50 because the server's SYN consumed one sequence number and the greeting added 49 data bytes. The client's own SYN also consumed one sequence number, so frame 5 has relative Seq 1. Frame 5 carries zero data bytes. The client sends its first application data, `HELO`, at Seq 1 in frame 6. The server acknowledges `1 + 30 = 31` in frame 7. The server's reply starts at Seq 50, and the client acknowledges `50 + 35 = 85` in frame 9.

![Frames 4–9 — ACK values in frames 5, 7, and 9](../screenshots/smtp/exp07-ack-overview.png)

![Frame 4 — TCP Seq 1 and payload length 49](../screenshots/smtp/exp07-packet-04-seq-len.png)

![Frame 6 — TCP Seq 1 and payload length 30](../screenshots/smtp/exp07-packet-06-seq-len.png)

![Frame 8 — TCP Seq 50 and payload length 35](../screenshots/smtp/exp07-packet-08-seq-len.png)

## Experiment 8 — SMTP dialogue and message data

The display filter `tcp.len > 0` shows 19 frames. The count includes frame 15, a retransmission of the `RCPT TO` segment. The table below lists SMTP exchanges and distinguishes that retransmission from a new command.

| Client frame(s) | Command or data | Server frame | Reply and meaning |
|---|---|---:|---|
| — | Server speaks first | 4 | `220` — SMTP service ready |
| 6 | `HELO mycomputer.stanford.edu` | 8 | `250` — greeting accepted |
| 10 | `MAIL FROM: ms.frizzle@MagicSchoolBus.com` | 12 | `250 2.1.0` — envelope sender accepted |
| 14, 15 | `RCPT TO: emarx1@stanford.edu` (frame 15 retransmits frame 14) | 18 | `250 2.1.5` — envelope recipient accepted |
| 20 | `DATA` | 22 | `354` — send the message data |
| 24, 26, 28, 30, 32, 34 | `From:`, `To:`, `Subject:`, blank line, body, and end-of-data marker | 36 | `250 2.0.0` — message accepted and queued |
| 38 | `QUIT` | 40 | `221 2.0.0` — server closes the SMTP session |

A `2xx` reply indicates success. A `3xx` reply indicates an intermediate success and requests more input. A `4xx` reply indicates a temporary failure. A `5xx` reply indicates a permanent failure for the request as issued.

The SMTP envelope consists of the `MAIL FROM` address in frame 10 and the `RCPT TO` address in frame 14. The server uses the envelope recipient to route delivery and the envelope sender as the return address for delivery failures. The `From:` and `To:` fields in frames 24 and 26 are message headers that the recipient's mail client can display. The two address pairs match in this capture.

Frame 34 carries the three payload bytes `2e 0d 0a` (`.\r\n`). Together with the trailing line break in frame 32, they form the end-of-data delimiter `\r\n.\r\n`. Wireshark displays the reassembled SMTP message as Internet Message Format (IMF) in frame 34, where the message headers and body can be inspected.

The capture exposes SMTP commands, replies, envelope addresses, message headers, and the body in plaintext. STARTTLS upgrades the SMTP connection to TLS, protecting the subsequent exchange after successful negotiation. SMTP relay typically uses TCP port 25. Authenticated message submission typically uses TCP port 587 with STARTTLS or TCP port 465 with implicit TLS. Authentication verifies the submitting client's identity, while TLS encrypts the connection.

![The TCP payload filter displays 19 frames](../screenshots/smtp/exp08-payload-count.png)

![SMTP conversation in Follow TCP Stream](../screenshots/smtp/exp08-smtp-stream.png)

![Frame 34 — End-of-data bytes 2e 0d 0a](../screenshots/smtp/exp08-end-of-data.png)

![Frame 34 — Reassembled IMF headers](../screenshots/smtp/exp08-imf.png)

## Experiment 9 — Retransmission, duplicate ACK, and connection teardown

| Frame | Direction | Seq | ACK | TCP payload (bytes) | Timestamp evidence |
|---|---|---:|---:|---:|---|
| 14 | Client → server | 73 | 99 | 30 | TSval = 997623249 |
| 15 | Client → server | 73 | 99 | 30 | TSval = 997623294 |
| 16 | Server → client | 99 | 103 | 0 | TSecr = 997623249 |
| 17 | Server → client | 99 | 103 | 0 | TSecr = 997623294 |

Frame 15 is a TCP retransmission of frame 14. Both carry the same 30-byte segment beginning at Seq 73. Frame 16 acknowledges through the end of that segment with ACK 103 and echoes the original timestamp from frame 14. This shows the original segment reached the server. Frame 15 appears in the capture before frame 16. After receiving the retransmitted segment, the server sends frame 17, a duplicate ACK. It retains ACK 103 because the second copy adds no new bytes, and it echoes the timestamp from frame 15.

![Frames 14–17 — Retransmission and duplicate ACK](../screenshots/smtp/exp09-retransmission.png)

![Frame 14 — Original segment TSval](../screenshots/smtp/exp09-packet-14-TS.png)

![Frame 15 — Retransmission TSval](../screenshots/smtp/exp09-packet-15-TS.png)

![Frame 16 — TSecr echoes frame 14](../screenshots/smtp/exp09-packet-16-TS.png)

![Frame 17 — TSecr echoes frame 15](../screenshots/smtp/exp09-packet-17-TS.png)

The server sends the first FIN in frame 42 after its SMTP `221` reply in frame 40. Frame 41 acknowledges the reply data. The TCP teardown proceeds as follows.

| Frame | Direction | TCP flags |
|---|---|---|
| 42 | Server → client | FIN, ACK |
| 43 | Client → server | ACK |
| 44 | Client → server | FIN, ACK |
| 45 | Server → client | ACK |

![Frames 40–45 — SMTP 221 reply and TCP teardown](../screenshots/smtp/exp09-teardown.png)

## References

- [RFC 5321 — Simple Mail Transfer Protocol](https://www.rfc-editor.org/rfc/rfc5321)
- [RFC 3207 — SMTP Service Extension for Secure SMTP over TLS](https://www.rfc-editor.org/rfc/rfc3207)
- [RFC 6409 — Message Submission for Mail](https://www.rfc-editor.org/rfc/rfc6409)
- [RFC 8314 — TLS for Email Submission and Access](https://www.rfc-editor.org/rfc/rfc8314)
