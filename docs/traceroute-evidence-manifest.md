# Part 3 evidence manifest · Ubuntu eth0

SHA-256 5a83b844c87672399f7c051b0a83594c474c19eb8bbdd80a51b586484f5e287d
232 frames; 0 drops; 28,252 capture bytes; 5,436 ZIP bytes.


Capture interface and direction: WSL2 eth0, 172.22.34.39 via 172.22.32.1 to 8.8.8.8. One unfiltered dumpcap session includes both commands. The private handoff folder `captures/part3-handoff/` contains the PCAPNG, both complete console logs, route, command boundary times, dumpcap log, verification file and a ZIP containing only the original PCAPNG. Copy the PCAPNG directly into the group's Package folder.

The report, PDF, figures and [probe CSV](traceroute-data/probe-matches.csv) all use this same hash. The former Wi-Fi recording and the extracted capture are superseded. The published pictures are marked crops of actual Wireshark packet list views. The two empty filters include the original status bar. Original window snapshots remain private under `captures/wsl-part3-zEPEamjZ/windows/`.

| Figure | Original screenshot SHA-256 | Published PNG SHA-256 |
| --- | --- | --- |
| [first-six](../screenshots/traceroute/wsl/first-six.png) | 4e7c444024f9905eb6efc9198308c0696184e5cc7e437dc51e60cb6f3a1c78c9 | c460543eaff6475dd716693db8e04deff42a2e95c7f49c74ff2738e3f77ec847 |
| [first-reply](../screenshots/traceroute/wsl/first-reply.png) | 03176b24d7216a121ad735511b8b6699a7ef8e9e306d96873bdffca639ea6438 | 760d5175653a3554a91349be3a46ea9935d089a2e81eff2e686368633482496c |
| [dns](../screenshots/traceroute/wsl/dns.png) | 36c0dc69dc532d871641efca3e3575f7324672a97333e5a0fe582960aaefc05c | b5e2db9c889278eac86e412421bcdc3bebaf912dd2c2300794fe8aacaf610e80 |
| [routers](../screenshots/traceroute/wsl/routers.png) | 737c3f7f81876175fe71f8aa263b9f19b6535bf178868ea997da32b264cf04d0 | 9b5cf770773156355dbca29b481079eb3addd072bf9775c3102ba66c3182166b |
| [silent-probes](../screenshots/traceroute/wsl/silent-probes.png) | c6c560200f67ade2d012f345cfde5e84b1ae01b87c8845b4375d2b11ca1e14b1 | 190355272e01bb418d18ad08d98be9a1c47987cd3ed3ae8bece4c6a9c005ba32 |
| [silent-type3](../screenshots/traceroute/wsl/silent-type3.png) | eef8ab4fadb063e26b2c19cbbf40f1203de7f2884dcf619faa74e2ddb0a594c9 | 7cdfa4c97f2fb311af753b0e2788f62b7b052f575229a4f5ab345fabfac45f6f |
| [silent-type11](../screenshots/traceroute/wsl/silent-type11.png) | ff54161fe0390dd3cb5de987056a155d5593c93c92788bf7778671cc1e07fa03 | 0b6472ab4f8c5a3f228fbf6b6a48dae1f7e351033c6fae9f2eb5da175b2d3bd9 |
| [target](../screenshots/traceroute/wsl/target.png) | cce7bd4074e3d0a330027f9ffc0570ee7b1c906550782c8398cda370568074e7 | 0506f3b525a85efcb0cca94859da12b1532646ea052c3b939134b291f64b9c71 |
| [udp-total](../screenshots/traceroute/wsl/udp-total.png) | 06b8038f72bcd973d08adabb89f14bf5a3d9809eed133134dc2a6b33b8bb9de2 | 2b121804bd020601cf76f2de86094ef290be39ed3c49760b3d9a28f9cb92680a |
| [echo-total](../screenshots/traceroute/wsl/echo-total.png) | 6e824500df31e02f553a4ed83df00c47ef0b604b5b5bb9cdb9bca93b933d3635 | d99a5412825e9dffd11829ceba662d2ab5099be829a767e66f6e842dcda4087a |

## Reproduce the packet table

Use Python 3 and a Wireshark installation with TShark available on PATH. Run from the repository root with the private handoff present.

```sh
python scripts/traceroute/analyze.py captures/part3-handoff/traceroute.pcapng probe-check.csv
```

Compare the output with `docs/traceroute-data/probe-matches.csv`. Empty reply cells mean that the capture contained no matching response. The CSV excludes unrelated traffic. The private PCAPNG retains every frame.
