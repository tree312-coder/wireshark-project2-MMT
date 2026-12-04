"""Build the group review PDF from the exact reviewed Git objects, without uploading captures."""
import argparse
import json
import html
import io
import re
import subprocess
from pathlib import Path

from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[2]
DNS = "1553ea2a10f32bc4556ca0679c53243c4c584571"
SMTP = "1241e165990856b2e5931684a0f10061951bb171"
TRACE = "515a13ea5298b47e0adb10bb767002fbd38ad542"
W, H = A4
LEFT, WIDTH = 44, W - 88
INK, TEAL = "#173644", "#205d6c"
for key, font in [("UI", "segoeui"), ("Bold", "segoeuib"), ("Code", "consola")]:
    pdfmetrics.registerFont(TTFont(key, "C:/Windows/Fonts/" + font + ".ttf"))

def blob(commit, path):
    return subprocess.check_output(["git", "show", commit + ":" + path], cwd=ROOT)

def inline(value):
    value = html.escape(value, quote=False)
    value = re.sub(r"\x60([^\x60]+)\x60", r'<font name="Code">\1</font>', value)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<link href="\2" color="#205d6c">\1</link>', value)

def para(value, size=10.6, bold=False, color=INK):
    return Paragraph(inline(value), ParagraphStyle("text", fontName="Bold" if bold else "UI",
        fontSize=size, leading=size*1.39, textColor=colors.HexColor(color)))

def draw(c, y, value, size=10.6, bold=False, color=INK):
    p = para(value, size, bold, color)
    _, h = p.wrap(WIDTH, H)
    p.drawOn(c, LEFT, y-h)
    return y-h-9

def heading(c, label, title):
    c.setFillColor(colors.HexColor(TEAL))
    c.setFont("Bold", 9)
    c.drawString(LEFT, H-53, label)
    return draw(c, H-71, title, 23, True)-8

def table(c, y, rows, ratios):
    data = [[para(v,9, i==0, "#ffffff" if i==0 else INK) for v in row] for i,row in enumerate(rows)]
    t = Table(data, colWidths=[WIDTH*f for f in ratios])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(TEAL)),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#eef4f4")]),
        ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    _,h=t.wrap(WIDTH,H)
    t.drawOn(c,LEFT,y-h)
    return y-h-14

def render_smtp():
    stream = io.BytesIO()
    c = Canvas(stream,pagesize=A4)
    source = blob(SMTP,"docs/smtp-report.md").decode("utf-8-sig")
    source = source.split("## References")[0]
    sections = re.split(r"^## Experiment (\d+) — (.+)$",source,flags=re.M)
    page=1
    starts={}
    for off in range(1,len(sections),3):
        n,title,body=sections[off:off+3]
        starts[int(n)] = page
        y=heading(c,"PART 2    /    SMTP","Experiment "+n+" — "+title)
        if n=="6":
            y=draw(c,y,"All frames below belong to TCP stream 0 in the instructor’s smtp-2026.pcapng. Sequence and acknowledgment numbers are relative.")
        figs=[]
        pending=[]
        table_index=0
        for line in body.splitlines()+[""]:
            line=line.strip()
            if line.startswith("|"):
                if not re.fullmatch(r"[|:\s-]+",line):
                    pending.append([v.strip() for v in line.strip("|").split("|")])
                continue
            if pending:
                table_index+=1
                name={"6":"Connection establishment","7":"Application bytes and cumulative acknowledgments","8":"SMTP commands and replies","9":"Timestamp echoes" if table_index==1 else "Closing the connection"}[n]
                y=draw(c,y,f"Table {n}{chr(96+table_index)}. {name}",9,True)
                ratios={3:[.14,.22,.64],4:[.12,.40,.12,.36],6:[.14,.20,.12,.17,.15,.22]}[len(pending[0])]
                y=table(c,y,pending,ratios)
                pending=[]
            if line.startswith("!["):
                caption,path=re.fullmatch(r"!\[(.*?)\]\((.*?)\)",line).groups()
                figs.append((caption,path.removeprefix("../")))
            elif line:
                y=draw(c,y,line)
        if y<40:
            raise ValueError(f"SMTP analysis overflows experiment {n}: {y}")
        # Place packet context and a native-resolution crop of the existing annotation together.
        if n=="9":
            figs.append(("Frames 14–17. TSecr in frame 16 echoes TSval from frame 14. Frame 17 echoes frame 15 while ACK stays at 103.", "screenshots/integration/smtp-timestamp-echoes.png"))
        for j,(caption,path) in enumerate(figs):
            source_image=ROOT/path if path.startswith("screenshots/integration/") else io.BytesIO(blob(SMTP,path))
            im=Image.open(source_image).convert("RGB")
            w,h=im.size
            key=Path(path).stem
            if key in {"exp09-packet-16-TS", "exp09-packet-17-TS"}:
                number=key.split("-")[2]
                caption=f"Frame {number}. The marked field is the ACK sender’s own TSval. Figure 9g shows the echoed timestamp."
            regions=[im]
            if (w,h)==(1810,1284):
                if "payload-count" in key:
                    regions=[im.crop((0,145,1810,961)), im.crop((1080,1217,1660,1284))]
                else:
                    last_row=475 if "seq-len" in key else 411
                    detail=(0,735,922,1040)
                    if "end-of-data" in key: detail=(910,669,1740,875)
                    if "imf" in key: detail=(0,842,895,1120)
                    if "-TS" in key: detail=(0,897,916,1170)
                    regions=[im.crop((0,145,1810,last_row)),im.crop(detail)]
            elif "smtp-stream" in key:
                regions=[im.crop((0,0,w,h))]
            label=f"Figure {n}{chr(97+j)}. {caption}"
            cap=para(label,10,True,TEAL)
            _,ch=cap.wrap(WIDTH,H)
            sizes=[]
            for pic in regions:
                scale=min(WIDTH/pic.width,460/pic.height,.82)
                sizes.append((pic.width*scale,pic.height*scale))
            need=ch+sum(hh+5 for ww,hh in sizes)+20
            if y-need<48:
                c.showPage()
                page+=1
                y=heading(c,f"PART 2    /    EXPERIMENT {n}","Packet evidence")
            cap.drawOn(c,LEFT,y-ch)
            y-=ch+4
            for pic,(ww,hh) in zip(regions,sizes):
                c.drawImage(ImageReader(pic),LEFT,y-hh,ww,hh)
                y-=hh+5
            y-=14
        c.showPage()
        page+=1
    c.save()
    return PdfReader(stream), starts

def review(roster, output):
    dns=PdfReader(io.BytesIO(blob(DNS,"docs/dns-report.pdf")))
    trace=PdfReader(io.BytesIO(blob(TRACE,"output/pdf/Part-3-Traceroute.pdf")))
    smtp,starts=render_smtp()
    # Cover and contents occupy two pages; the DNS transcript follows the overall discussion.
    d,s,t=3,15,15+len(smtp.pages)
    discussion=t+len(trace.pages)
    appendix=discussion+1
    pages=[d,d+2,d+4,d+5,d+8]+[s+starts[k]-1 for k in range(6,10)]+[t,t+2,t+4,t+5]
    titles=["DNS over UDP","Forced DNS over TCP","UDP and TCP overhead","Truncation and TCP fallback","Referral and DNS privacy",
            "TCP connection and SMTP greeting","Sequence and acknowledgment numbers","SMTP dialogue and message data","Retransmission and teardown",
            "UDP traceroute probes","Time Exceeded replies","ICMP Echo probes","UDP and ICMP comparison"]
    stream=io.BytesIO()
    c=Canvas(stream,pagesize=A4)
    y=heading(c,"VIET NAM NATIONAL UNIVERSITY HO CHI MINH CITY    /    UNIVERSITY OF SCIENCE","Wireshark Project 2")
    y=draw(c,y,"Computer Networking · Semester 1, 2026–2027 · Group 3",14)
    y=draw(c,y-22,"DNS transport, SMTP delivery and traceroute",20,True)
    y=table(c,y-12,[["Group member","Student ID","Responsibility"],*roster],[.36,.25,.39])
    y=draw(c,y-8,"Introduction",15,True)
    y=draw(c,y,"The experiments follow three conversations at different layers: a resolver retrieves an address, a mail client delivers one message, and a host probes a route by increasing the IP time to live. Each part identifies the capture and the frame numbers used to relate application output to packet fields.")
    y=draw(c,y-4,"Experimental environment",15,True)
    y=draw(c,y,"DNS was recorded without a capture filter on Ubuntu 26.04.1 LTS under WSL 2, using BIND nslookup 9.20.24 on eth0. The SMTP analysis uses the instructor’s teaching trace. For traceroute, dumpcap 4.6.4 recorded both commands on the Ubuntu guest’s eth0 interface for 20.334268008 seconds. The capture includes 232 frames and records zero interface drops.")
    c.showPage()
    y=heading(c,"GROUP 3    /    PROJECT 2","Contents")
    for n,(label,pg) in enumerate(zip(titles,pages),1):
        if n in [1,6,10]: y=draw(c,y-4,{1:"Part 1 — DNS",6:"Part 2 — SMTP",10:"Part 3 — Traceroute"}[n],13,True)
        c.setFont("UI",10.5);c.setFillColor(colors.HexColor(INK));c.drawString(LEFT,y-11,f"Experiment {n}   {label}");c.drawRightString(W-LEFT,y-11,str(pg));y-=22
    for label,pg in [("Traceroute console records",t+6),("Overall discussion and references",discussion),("Appendix — Complete DNS console session",appendix)]:
        c.setFont("Bold",10.5);c.drawString(LEFT,y-13,label);c.drawRightString(W-LEFT,y-13,str(pg));y-=25
    draw(c,y-8,"Frame numbers restart in each capture. Figure and table references are local to the named part; page numbers run across the complete report.",9)
    c.showPage()
    y=heading(c,"GROUP 3    /    PROJECT 2","Overall discussion")
    for title,body in [
        ("DNS transport","The recursive A exchange completed in 60.624316 ms over UDP. Forced TCP took 93.458663 ms from the first SYN to the A answer. The root referral followed a different sequence: a truncated UDP reply preceded a new TCP exchange. The complete root DNS message contained eight authority records and sixteen glue records. These times describe one session to two different servers."),
        ("SMTP delivery","The server greeted the client in frame 4. In frames 14 and 15 the same recipient command occupied the same sequence range. Their distinct timestamps and the echoes in frames 16 and 17 explain how two arrivals produced one advance in the acknowledgment number. The server subsequently queued the message and initiated TCP closure."),
        ("Traceroute and service reachability","The first WSL gateway returned ICMP Time Exceeded in frame 17, quoting the UDP probe sent in frame 1. The UDP trace reached its 30-hop limit without a confirmed destination response. In the Echo trace, the first reply from 8.8.8.8 acknowledged sequence 40 at TTL 14. This demonstrates ICMP reachability. DNS service availability requires a DNS query and its reply.")]:
        y=draw(c,y,title,13,True);y=draw(c,y,body)
    y=draw(c,y-5,"References",15,True)
    for ref in ["Course specification: Project2_Wireshark_HK1_2627, HK1 2026–2027.","DNS: RFC 1035, RFC 7766, RFC 6891, RFC 7858 and RFC 8484.","SMTP: RFC 5321, RFC 3207, RFC 6409 and RFC 8314.","Traceroute: Ubuntu traceroute 2.1.6 manual, default UDP method and ICMP Echo method."]:
        y=draw(c,y,ref,10)
    c.save()
    intro=PdfReader(stream)
    writer=PdfWriter()
    sequence=[*intro.pages[:2],*dns.pages[:12],*smtp.pages,*trace.pages,intro.pages[2],*dns.pages[12:]]
    for idx,pg in enumerate(sequence,1):
        page=writer.add_page(pg)
        stamp=io.BytesIO()
        footer=Canvas(stamp,pagesize=A4)
        footer.setFillColor(colors.white);footer.rect(W-81,10,53,21,stroke=0,fill=1)
        footer.setFillColor(colors.HexColor(TEAL));footer.setFont("UI",9);footer.drawRightString(W-43,19,str(idx));footer.save()
        page.merge_page(PdfReader(stamp).pages[0])
    for n,pg in enumerate(pages,1):
        if n in [1,6,10]:
            parent=writer.add_outline_item({1:"Part 1 — DNS",6:"Part 2 — SMTP",10:"Part 3 — Traceroute"}[n],pg-1)
        writer.add_outline_item(f"Experiment {n} — "+titles[n-1],pg-1,parent=parent)
    writer.add_outline_item("Discussion and references",discussion-1)
    writer.add_outline_item("DNS console session",appendix-1)
    writer.add_metadata({"/Title":"Wireshark Project 2 — Group 3","/Author":"Group 3, HCMUS"})
    output.parent.mkdir(parents=True,exist_ok=True)
    writer.compress_identical_objects()
    writer.write(output)
    print(output,output.stat().st_size,len(sequence),"pages; experiments",pages,"discussion",discussion,"appendix",appendix)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Build the group report using the verified contributor revisions.")
    parser.add_argument("--roster", type=Path, help="Private UTF-8 JSON array of [name, student ID, responsibility] rows in submission order.")
    parser.add_argument("--output", type=Path, default=ROOT/"submission/Group3-integration-draft.pdf")
    args=parser.parse_args()
    roster=json.loads(args.roster.read_text(encoding="utf8")) if args.roster else [
        ["Thiên Trí (Treé)","[confirm ID]","DNS and final integration"],
        ["Đoàn Khánh Như","[confirm ID]","Traceroute"],
        ["Mari","[confirm ID]","SMTP"]]
    if args.roster and (len(roster)!=3 or any(len(row)!=3 or not re.fullmatch(r"[0-9]{8}",row[1]) for row in roster)
                        or len({row[1] for row in roster})!=3):
        parser.error("Expected three members with distinct eight-digit student IDs.")
    review(roster, args.output)
