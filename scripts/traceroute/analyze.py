"""Export traceroute probes and their quoted replies from a complete IPv4 capture."""

import argparse
import csv
import io
import subprocess
from decimal import Decimal
from pathlib import Path


def analyze(capture, tshark, destination="8.8.8.8"):
    fields = (
        "frame.number frame.time_relative ip.src ip.dst ip.ttl ip.id udp.srcport udp.dstport "
        "udp.length udp.payload icmp.type icmp.code icmp.ident icmp.seq _ws.col.Protocol"
    ).split()
    cmd = [tshark, "-n", "-r", str(capture), "-Y", f"ip.addr == {destination}"]
    cmd += ["-T", "fields"] + [arg for f in fields for arg in ("-e", f)]
    rows = csv.DictReader(
        io.StringIO(subprocess.check_output(cmd, encoding="utf-8")),
        fields,
        delimiter="\t",
    )
    probes = {}
    for row in rows:

        def outer(f):
            return row[f].split(",")[0]

        def inner(f):
            return row[f].split(",")[-1]

        typ, sport = outer("icmp.type"), row["udp.srcport"]
        if sport:
            key = ("UDP", sport, row["udp.dstport"], inner("ip.id"))
        else:
            key = ("ICMP", inner("icmp.ident"), inner("icmp.seq"))
        outgoing = outer("ip.dst") == destination and (
            typ == "8"
            or (
                not typ
                and row["udp.length"] == "40"
                and row["udp.payload"] == bytes(range(64, 96)).hex()
            )
        )
        if outgoing:
            probes[key] = dict(
                run=key[0],
                frame=row["frame.number"],
                seconds=row["frame.time_relative"],
                ttl=outer("ip.ttl"),
                source=outer("ip.src"),
                destination=destination,
                ip_id=outer("ip.id"),
                sport=sport,
                dport=row["udp.dstport"],
                payload_bytes=32 if sport else "",
                echo_id=inner("icmp.ident"),
                seq=inner("icmp.seq"),
                decoded=row["_ws.col.Protocol"],
                reply="",
                reply_seconds="",
                router="",
                reply_type="",
                reply_code="",
                quoted_ttl="",
                rtt_ms="",
            )
        elif typ in {"0", "3", "11"} and key in probes:
            p = probes[key]
            if outer("ip.dst") != p["source"] or (
                typ in {"3", "11"} and inner("ip.dst") != destination
            ):
                continue
            if p["reply"]:
                raise ValueError(f"Multiple replies to {key}; inspect capture")
            p.update(
                reply=row["frame.number"],
                reply_seconds=row["frame.time_relative"],
                router=outer("ip.src"),
                reply_type=typ,
                reply_code=outer("icmp.code"),
                quoted_ttl=inner("ip.ttl") if typ != "0" else "",
                rtt_ms=str(
                    (Decimal(row["frame.time_relative"]) - Decimal(p["seconds"])) * 1000
                ),
            )
    return list(probes.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--tshark", default="tshark")
    args = parser.parse_args()
    probes = analyze(args.capture, args.tshark)
    with args.output.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=probes[0])
        w.writeheader()
        w.writerows(probes)
