"""Export one row per observed outgoing traceroute probe from the original PCAPNG."""
import csv
import io
import subprocess
from decimal import Decimal
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
capture = ROOT / "captures/traceroute.pcapng"
fields = "frame.number frame.time_relative ip.src ip.dst ip.ttl ip.proto ip.id udp.srcport udp.dstport udp.length udp.payload icmp.type icmp.code icmp.ident icmp.seq _ws.col.Protocol".split()
cmd = [r"C:\Program Files\Wireshark\tshark.exe","-n","-r",str(capture),"-Y","ip.addr == 8.8.8.8 && (udp || icmp)","-T","fields"]
for field in fields:
    cmd.extend(["-e",field])
records = list(csv.DictReader(io.StringIO(subprocess.check_output(cmd,encoding="utf-8")),fieldnames=fields,delimiter="\t"))
probes = {}
out = []
for row in records:
    num = int(row["frame.number"])
    typ = row["icmp.type"]
    src = row["udp.srcport"]
    dst = row["udp.dstport"]
    ident = row["icmp.ident"]
    seq = row["icmp.seq"]
    ipid = row["ip.id"].split(",")[-1]
    key = (src,dst,ipid) if src else (ident,seq)
    if (not typ and row["udp.payload"] == bytes(range(64,96)).hex() and row["ip.dst"]=="8.8.8.8") or (typ=="8" and ident=="1000" and row["ip.dst"]=="8.8.8.8"):
        run = "ICMP" if typ else "UDP A" if num<47521 else "UDP B"
        probe = dict(run=run,frame=num,seconds=row["frame.time_relative"],ttl=row["ip.ttl"],ip_id=ipid,protocol=row["ip.proto"],source=row["ip.src"],destination=row["ip.dst"],sport=src,dport=dst,udp_length=row["udp.length"],payload=row["udp.payload"],type=typ,code=row["icmp.code"],echo_id=ident,seq=seq,reply="",router="",reply_seconds="",reply_type="",reply_code="",outer_ttl="",quoted_ttl="",quoted_ip_id="",rtt_ms="")
        probes[key]=probe
        out.append(probe)
    elif typ in {"11","3","11,8","3,8","0"} and key in probes:
        p = probes[key]
        t = row["frame.time_relative"]
        p.update(reply=num,router=row["ip.src"].split(",")[0],reply_seconds=t,reply_type=typ.split(",")[0],reply_code=row["icmp.code"].split(",")[0],outer_ttl=row["ip.ttl"].split(",")[0],quoted_ttl=row["ip.ttl"].split(",")[-1] if "," in row["ip.ttl"] else "",quoted_ip_id=ipid if "," in row["ip.id"] else "",rtt_ms=(Decimal(t)-Decimal(p["seconds"]))*1000)
target=ROOT/"docs/traceroute-data"
target.mkdir(exist_ok=True)
with (target/"probe-matches.csv").open("w",newline="",encoding="utf-8") as stream:
    writer=csv.DictWriter(stream,fieldnames=out[0])
    writer.writeheader()
    writer.writerows(out)
for run in ("UDP A","UDP B","ICMP"):
    group=[p for p in out if p["run"]==run]
    print(run,len(group),"observed;",sum(bool(p["reply"]) for p in group),"matched")

