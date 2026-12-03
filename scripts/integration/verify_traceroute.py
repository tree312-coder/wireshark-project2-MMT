"""Verify the contributor's original capture against the published packet evidence. Read-only."""
import argparse
import csv
import hashlib
import io
import re
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path

SOURCE = "3112b3cdcff3ba44d5c1ab84c0395a0c954132d6"
ROOT = Path(__file__).resolve().parents[2]

def source(path):
    return subprocess.check_output(["git", "show", SOURCE + ":docs/" + path], cwd=ROOT).decode("utf-8-sig")

def check(capture, tshark):
    with capture.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    assert digest == "c40ce3f422bf43ac66676c99356967772ce5e55eec01cde827fff5dd422be4e1", digest
    fields = ("frame.number frame.len frame.cap_len frame.time_relative frame.protocols ip.src ip.dst ip.ttl ip.proto ip.id "
              "udp.srcport udp.dstport udp.length udp.payload icmp.type icmp.code icmp.ident icmp.seq dns.qry.name _ws.col.Protocol").split()
    command = [tshark, "-n", "-r", str(capture), "-T", "fields"]
    for field in fields:
        command.extend(["-e", field])
    total_bytes = 0
    dns_count = gateway_frames = dns_probes = target_53 = truncated = 0
    packets, probes, expected_replies = {}, set(), set()
    first_times = {}
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True, encoding="utf8") as process:
        for n, values in enumerate(csv.reader(process.stdout, delimiter="\t",quoting=csv.QUOTE_NONE),1):
            row = dict(zip(fields, values))
            assert int(row["frame.number"]) == n
            total_bytes += int(row["frame.len"])
            truncated += row["frame.cap_len"] != row["frame.len"]
            first_times.setdefault("start", row["frame.time_relative"])
            first_times["end"] = row["frame.time_relative"]
            src, dst = row["ip.src"].split(","), row["ip.dst"].split(",")
            dns = "dns" in row["frame.protocols"].split(":")
            dns_count += dns
            gateway_frames += "172.22.32.1" in src+dst
            types = row["icmp.type"]
            target_53 += dst == ["8.8.8.8"] and not types and row["udp.dstport"] == "53"
            signature = row["udp.payload"] == bytes(range(64,96)).hex() and not types
            echo = types == "8" and row["icmp.ident"] == "1000"
            if dst == ["8.8.8.8"] and (signature or echo):
                probes.add(n)
                dns_probes += dns
            if "8.8.8.8" in src+dst or n == 38660:
                packets[n] = row
    assert process.returncode == 0
    assert (n,total_bytes,truncated)==(124502,240802391,0)
    assert Decimal(first_times["end"])-Decimal(first_times["start"])==Decimal("873.828783000")
    assert (dns_count,gateway_frames,target_53,dns_probes)==(805,0,0,0)
    published=list(csv.DictReader(io.StringIO(source("traceroute-data/probe-matches.csv"))))
    assert {int(r["frame"]) for r in published}==probes
    counters=Counter()
    for record in published:
        frame=int(record["frame"])
        row=packets[frame]
        mapping={"seconds":"frame.time_relative","ttl":"ip.ttl","ip_id":"ip.id","protocol":"ip.proto","source":"ip.src",
                 "destination":"ip.dst","sport":"udp.srcport","dport":"udp.dstport","udp_length":"udp.length",
                 "payload":"udp.payload","type":"icmp.type","code":"icmp.code","echo_id":"icmp.ident","seq":"icmp.seq"}
        for field,key in mapping.items(): assert record[field]==row[key],(frame, field)
        if record["reply"]:
            rn=int(record["reply"])
            ans=packets[rn]
            expected_replies.add(rn)
            for field,key in {"router":"ip.src","reply_type":"icmp.type","reply_code":"icmp.code","outer_ttl":"ip.ttl",
                              "reply_seconds":"frame.time_relative"}.items():
                assert record[field]==ans[key].split(",")[0],(rn,field)
            is_error=ans["icmp.type"].split(",")[0] in {"3","11"}
            for field,key in [("quoted_ttl","ip.ttl"),("quoted_ip_id","ip.id")]:
                assert record[field]==(ans[key].split(",")[-1] if is_error else "")
            if is_error: assert ans["ip.id"].split(",")[-1]==row["ip.id"]
            if record["sport"]:
                assert (ans["udp.srcport"],ans["udp.dstport"])==(record["sport"],record["dport"])
            else: assert (ans["icmp.ident"],ans["icmp.seq"])==(record["echo_id"],record["seq"])
            assert Decimal(record["rtt_ms"])==(Decimal(ans["frame.time_relative"])-Decimal(row["frame.time_relative"]))*1000
            counters[record["run"],record["reply_type"]]+=1
    # Independently discover all matching errors and echo replies, including those absent from the CSV.
    udp_keys={(packets[k]["ip.id"],packets[k]["udp.srcport"],packets[k]["udp.dstport"]) for k in probes if packets[k]["udp.srcport"]}
    echo_keys={(packets[k]["icmp.ident"],packets[k]["icmp.seq"]) for k in probes if packets[k]["icmp.ident"]}
    found=set()
    for k,row in packets.items():
        kind=row["icmp.type"].split(",")[0]
        if kind in {"3","11"} and (row["ip.id"].split(",")[-1],row["udp.srcport"],row["udp.dstport"]) in udp_keys:found.add(k)
        if kind in {"0","3","11"} and (row["icmp.ident"],row["icmp.seq"]) in echo_keys:found.add(k)
    assert found==expected_replies
    lookup={int(r["frame"]):r for r in published}
    for a,b,rtt in [(47521,47542,"4.2992"),(47524,47582,"26.7471"),(47530,47560,"11.9771"),
                    (47540,47563,"11.0324"),(47541,47559,"8.2177"),(117800,117814,"25.6078")]:
        assert int(lookup[a]["reply"])==b and Decimal(lookup[a]["rtt_ms"])==Decimal(rtt)
    assert packets[47542]["ip.id"].split(",")==["0x4718","0xa9fe"]
    assert all(packets[k]["ip.src"].split(",")[0]=="192.168.1.1" and packets[k]["icmp.type"]=="11" and packets[k]["icmp.code"]=="0" for k in (47542,47543,47545))
    assert packets[38660]["dns.qry.name"]=="1.110.168.192.in-addr.arpa"
    assert "bootp" in (packets[38646]["frame.protocols"]+packets[38646]["_ws.col.Protocol"]).lower() or "dhcp" in packets[38646]["frame.protocols"]
    for run,a,b in [("UDP A",38653,38654),("UDP B",47533,47535)]:
        selected=[r for r in published if r["run"]==run]
        assert max(int(r["frame"]) for r in selected if int(r["frame"])<b)==a
        assert sum(int(r["frame"])<b for r in selected)==13
        print(run,"latest matched reply in time",max(int(r["reply"]) for r in selected if r["reply"]))
    for k in (47567,47569,47572):assert lookup[k]["reply"]==""
    assert packets[47595]["ip.src"].split(",")[0]=="72.14.215.180"
    for a,b in zip(range(117800,117803),range(117814,117817)):assert lookup[a]["reply"]==str(b) and lookup[a]["outer_ttl"]=="113"
    assert lookup[117812]["reply"]=="117826"
    assert [(int(lookup[k]["ttl"]),int(lookup[k]["sport"]),int(lookup[k]["dport"])) for k in range(38641,38647)]==[
        (3,51755,63),(4,51805,66),(1,51758,57),(3,51839,62),(1,51845,56),(5,51829,68)]
    assert all(int(packets[k]["frame.len"])==74 and lookup[k]["udp_length"]=="40" for k in range(38641,38647))
    for group in ["UDP A","UDP B"]:
        group_rows=[r for r in published if r["run"]==group]
        counts=Counter(int(r["ttl"]) for r in group_rows)
        assert counts=={k:2 if group=="UDP A" and k in (22,23) else 3 for k in range(1,30)}
        ports={int(r["dport"]) for r in group_rows}
        assert ports==set(range(56,143))-({121,124} if group=="UDP A" else set())
    assert lookup[38645]["reply"]=="38654" and lookup[38645]["outer_ttl"]=="64"
    assert lookup[47580]["reply"]=="47595"
    assert all(lookup[k]["reply_type"]=="0" for k in probes if lookup[k]["run"]=="ICMP" and int(lookup[k]["seq"])>=43)
    assert {int(r["seq"]) for r in published if r["run"]=="ICMP"}==set(range(4,53))
    for name,hops,stars in [("udp",30,19),("icmp",15,1)]:
        lines=source("traceroute-data/"+name+"-traceroute.txt").strip().splitlines()[1:]
        assert len(lines)==hops and sum(bool(re.fullmatch(r"\s*\d+\s+\*\s+\*\s+\*\s*",line)) for line in lines)==stars
        assert "172.22.32.1" in lines[0] and "192.168.1.1" in lines[2]
    report=source("traceroute-report.md")
    # Enumerate all five- and six-digit frame candidates that appear in this report.
    candidates={int(x) for x in re.findall(r"(?<![.\w])(\d{5,6})(?![.\w])",report)}
    port_values={int(r[k]) for r in published for k in ["sport","dport"] if r[k]}
    assert not candidates-set(packets)-port_values-{124502}, candidates-set(packets)-port_values
    print("Verified",len(probes),"outgoing frames and",len(found),"matched responses;",n,"frames;",total_bytes,"wire bytes; counts",dict(counters))
    print("DNS display",dns_count,"WSL gateway",gateway_frames,"outbound target port 53",target_53,"and DNS-decoded probes",dns_probes)
    print("Probe/reply wire bytes",sum(int(packets[k]["frame.len"]) for k in probes|found))
    print("SHA-256",digest)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("capture",type=Path)
    parser.add_argument("--tshark",default="tshark")
    args=parser.parse_args()
    check(args.capture,args.tshark)
