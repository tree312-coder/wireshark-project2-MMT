"""Capture supplementary Windows Wireshark exhibits for the Part 3 audit."""
from pathlib import Path
import sys
from screens import ROOT, UDP, capture, frames
base=ROOT/"screenshots/traceroute/audit"
base.mkdir(parents=True,exist_ok=True)
common=[("No.","%m"),("Time","%t"),("Source","%s"),("Destination","%d")]
lengths=[("TTL","ip.ttl"),("Frame B","frame.len"),("IP B","ip.len"),("UDP B","udp.length"),("Src port","udp.srcport"),("Dst port","udp.dstport"),("Info","%i")]
quotes=[("IP ID(s)","ip.id"),("TTL(s)","ip.ttl"),("Type","icmp.type"),("Code","icmp.code"),("Src port","udp.srcport"),("Dst port","udp.dstport"),("Info","%i")]
echo=[("TTL","ip.ttl"),("Type","icmp.type"),("Code","icmp.code"),("Identifier","icmp.ident"),("Seq","icmp.seq"),("Info","%i")]
views=[
("six-ports",frames(*range(38641,38647)),38641,lengths,2),
("udp-payload",frames(38641),38641,lengths,3),
("first-quote",frames(38645,38654),38654,quotes,4),
("before-first",UDP+" && frame.number < 38654",38653,None,False),
("dns-only","dns",38660,None,False),
("port53","ip.dst == 8.8.8.8 && udp.dstport == 53 && !icmp",0,None,False),
("gateway","ip.addr == 172.22.32.1",0,None,False),
("hop3-quote",frames(47521,47542),47542,quotes,4),
("routers",frames(47530,47540,47541,47559,47560,47563),47560,quotes,False),
("requests",frames(117710,117711,117712,117713),117710,echo,3),
("echo-ip",frames(117710,117711,117712,117713),117710,echo,2),
("final",frames(117800,117801,117802,117814,117815,117816),117814,echo,4),
]
def format_columns(cols):
    entries=[]
    for label,field in common+cols:
        fmt=field if field.startswith("%") else "%Cus:"+field+":0:U"
        entries.extend([f'"{label}"',f'"{fmt}"'])
    return ",".join(entries)
if __name__=="__main__":
    for name,filt,frame,cols,expand in views:
        if name+"-tree" in sys.argv[1:]:
            if not (base/(name+"-tree-raw.png")).exists():
                capture(name+"-tree",filt,frame,output=base,columns=format_columns(cols),expand=expand)
            continue
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        if not (base/(name+"-raw.png")).exists():
            capture(name,filt,frame,output=base,columns=format_columns(cols) if cols else None,expand=expand)

