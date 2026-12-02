"""Add outlines to copies of the visually reviewed 3072 x 1779 Wireshark captures."""
from pathlib import Path
from PIL import Image, ImageDraw
base=Path(__file__).resolve().parents[2]/"screenshots/traceroute/part3-evidence"
# Coordinates on a 691 x 400 thumbnail of the same complete window.
count=(457,390,558,399)
boxes={
    "pilot-38641":[(6,37,214,97),(251,37,356,89),(5,235,190,254)],
    "bootp":[(211,37,468,54),(8,237,185,275),(8,309,200,336)],
    "first-reply":[(8,143,109,158),(258,143,485,158)],
    "dns":[(7,22,252,33),count],
    "hop3-rtt":[(7,37,214,61),(289,42,482,61)],
    "hop9-probes":[(7,37,115,70),(258,37,355,70)],
    "hop9-unreachable":[(6,21,480,33),count],
    "hop9-expired":[(6,21,480,33),count],
    "multipath":[(7,40,190,95),(12,244,180,263),(12,309,239,327)],
    "echo-pair":[(6,39,211,94),(275,39,548,94)],
    "udp-count":[(6,21,370,33),count],
    "echo-count":[(6,21,235,33),(253,42,542,76),count],
}
for name,regions in boxes.items():
    im=Image.open(base/(name+"-raw.png")).convert("RGB")
    if im.size!=(3072,1779):
        raise RuntimeError(f"Review field positions for {name}: {im.size}")
    draw=ImageDraw.Draw(im)
    for x,y,r,b in regions:
        rect=(round(x*im.width/691),round(y*im.height/400),round(r*im.width/691),round(b*im.height/400))
        draw.rectangle(rect,outline="white",width=6)
        draw.rectangle(rect,outline="#ff1717",width=4)
    im.save(base/(name+"-marked.png"))

