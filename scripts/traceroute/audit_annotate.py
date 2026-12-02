"""Add field-specific outlines to verified screenshots; preserve all original pixels in the raw files."""
from pathlib import Path
from PIL import Image,ImageDraw
base=Path(__file__).resolve().parents[2]/"screenshots/traceroute"
out=base/"audit"
# Rectangles in a 699 x 405 reference view. The last tuple optionally crops
# surrounding whitespace in the publication copy. Each raw is retained intact.
marks={
"six-ports":("six-ports",[(2,34,77,95),(156,34,290,95),(12,220,104,233),(12,254,85,275)],(0,19,475,333)),
"udp-payload":("udp-payload-tree",[(15,207,100,233),(15,272,99,282),(473,188,532,196),(372,196,532,203),(372,203,474,211)],(0,170,605,297)),
"first-quote":("first-quote-tree",[(3,34,170,63),(171,34,328,63),(10,215,168,237),(8,254,228,276)],(0,20,512,285)),
"before-first":("before-first",[(7,139,82,154),(192,139,283,155),(464,394,564,404)],None),
"dns-only":("dns-only",[(4,21,25,32),(4,103,404,114),(7,198,225,217)],(0,18,440,222)),
"port53":("port53",[(4,21,144,32),(465,393,562,404)],None),
"gateway":("gateway",[(4,21,69,32),(465,393,562,404)],None),
"hop3-quote":("hop3-quote-tree",[(2,34,170,62),(170,34,331,62),(8,216,170,235),(8,254,230,276)],(0,19,525,284)),
"routers":("routers-detail",[(3,34,171,95),(235,34,310,96),(425,34,506,95)],(0,18,525,103)),
"requests":("requests-tree",[(4,34,157,80),(160,34,260,80),(16,207,121,224),(16,240,129,249),(16,257,129,265)],(0,18,500,279)),
"echo-ip":("echo-ip",[(4,43,260,56),(12,254,94,273),(12,288,132,306)],(0,18,349,317)),
"final":("final-tree",[(3,34,158,94),(172,34,271,95),(12,215,124,232),(14,248,129,274),(14,279,111,299)],(0,18,525,309)),
"manual":("../exp10-04-man-traceroute",[(43,29,685,69)],(35,17,697,90)),
"console-hop6":("console-hop6",[(4,81,652,95)],(0,66,670,110)),
"hop9-probes":("../part3-evidence/hop9-probes",[(3,35,110,70),(255,35,360,70),(463,392,562,404)],None),
}
def raw(name,src):
    if name=="manual": return base/"exp10-04-man-traceroute.png"
    return out/(src+"-raw.png")
for name,(src,boxes,crop) in marks.items():
    photo=Image.open(raw(name,src)).convert("RGB")
    def scaled(b):
        return tuple(round(v*m) for v,m in zip(b,(photo.width/699,photo.height/405)*2))
    pen=ImageDraw.Draw(photo)
    for box in boxes:
        rect=scaled(box)
        pen.rectangle(rect,outline="#ffffff",width=4)
        pen.rectangle(rect,outline="#ed1515",width=3)
    if crop: photo=photo.crop(scaled(crop))
    photo.save(out/(name+"-marked.png"))

