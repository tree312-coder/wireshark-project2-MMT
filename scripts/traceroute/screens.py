"""Capture genuine Wireshark windows. Run with project Windows Python, 'pilot' or 'batch'."""
import sys
import time
import subprocess
from pathlib import Path
import pyautogui as gui
import win32gui
from pywinauto import Desktop
from PIL import ImageGrab

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / "captures/traceroute.pcapng"
OUT = ROOT / "screenshots/traceroute/part3-evidence"
WS = Path("C:/Program Files/Wireshark/Wireshark.exe")
UDP = "ip.dst == 8.8.8.8 && !icmp && udp.length == 40 && udp.payload[0:4] == 40:41:42:43"
RUN = "frame.number >= 47521 && frame.number <= 49543"
PORTS = "(udp.srcport == 65359 && udp.dstport == 77 || udp.srcport == 65376 && udp.dstport == 78 || udp.srcport == 65333 && udp.dstport == 79)"
def frames(*numbers):
    return "frame.number in {" + ", ".join(map(str,numbers)) + "}"

views = [
    ("pilot-38641",frames(*range(38641,38647)),38641),
    ("bootp",frames(38646),38646),
    ("first-reply",frames(*range(38641,38655)),38654),
    ("dns",UDP+" && dns",0),
    ("hop3-rtt",frames(47521,47542),47542),
    ("hop9-probes",RUN+" && "+UDP+" && ip.ttl == 8",47567),
    ("hop9-unreachable","icmp.type == 3 && ip.dst == 8.8.8.8 && "+PORTS,0),
    ("hop9-expired","icmp.type == 11 && ip.dst == 8.8.8.8 && "+PORTS,0),
    ("multipath",frames(47530,47540,47541,47559,47560,47563),47560),
    ("echo-pair",frames(117800,117801,117802,117814,117815,117816),117814),
    ("udp-count",RUN+" && "+UDP,47521),
    ("echo-count","ip.dst == 8.8.8.8 && icmp.type == 8 && !icmp.type == 11 && icmp.ident == 1000",117710),
]
def capture(name, filt, frame, *, output=OUT, columns=None, expand=False):
    path = output / (name + "-raw.png")
    if path.exists():
        raise FileExistsError(path)
    args = [str(WS), "-n", "-r", str(CAP), "-Y", filt]
    if columns:
        args.extend(["-o", "gui.column.format:" + columns])
    if frame:
        args.extend(["-g", str(frame)])
    proc = subprocess.Popen(args)
    try:
        for _ in range(180):
            windows = [w for w in Desktop(backend="win32").windows(process=proc.pid) if w.window_text() == CAP.name]
            if windows:
                break
            time.sleep(.5)
        else:
            raise RuntimeError("Wireshark did not display the capture")
        w = windows[0]
        w.maximize()
        w.set_focus()
        time.sleep(1.2)
        if win32gui.GetForegroundWindow() != w.handle:
            raise RuntimeError("Wireshark lost focus")
        # Title bar click and Go to Packet use the active Wireshark window.
        rect = w.rectangle()
        gui.click(rect.mid_point().x, max(12,rect.top + 40))
        if frame:
            gui.hotkey("ctrl","g")
            time.sleep(.35)
            if win32gui.GetForegroundWindow() != w.handle:
                raise RuntimeError("Focus changed")
            gui.hotkey("ctrl","a")
            gui.write(str(frame))
            gui.press("enter")
        time.sleep(.6)
        if win32gui.GetForegroundWindow() != w.handle:
            raise RuntimeError("Focus changed before screenshot")
        if name in {"hop3-rtt","echo-pair","bootp","multipath"}:
            # In the verified layout the fourth protocol row is ICMP or UDP.
            test = ImageGrab.grab(window=w.handle)
            if test.size == (3072,1779):
                x,y = win32gui.ClientToScreen(w.handle,(220,1075))
                gui.click(x,y)
                gui.press("right")
                time.sleep(.3)
        picture = ImageGrab.grab(window=w.handle)
        if columns:
            gui.hotkey("ctrl","shift","r")
            time.sleep(.5)
        if expand and picture.size == (3072,1779):
            gui.click(*win32gui.ClientToScreen(w.handle,(160,1460)))
            gui.hotkey("ctrl","left")
            gui.press("home")
            gui.press("down", presses=int(expand))
            gui.press("right")
            time.sleep(.3)
        if columns or expand:
            picture = ImageGrab.grab(window=w.handle)
        picture.save(path)
        print(name, picture.size, flush=True)
    finally:
        # Only close our own offline capture viewer.
        for window in Desktop(backend="win32").windows(process=proc.pid):
            if window.window_text() == CAP.name:
                window.close()
                break

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv)>1 else "all"
    for view in (views[:1] if mode=="pilot" else views[1:] if mode=="batch" else views):
        if not (OUT/(view[0]+"-raw.png")).exists():
            capture(*view)

