"""Open a separate real Wireshark window without sending desktop input."""
import ctypes
import subprocess
import time
from datetime import datetime,timezone
from pathlib import Path
from PIL import ImageGrab
from pywinauto import Desktop
from audit_views import ROOT, base, views, format_columns
from screens import WS,CAP
import sys
import tempfile

def snapshot(name,filt,frame,cols):
    target=base/(name+"-raw.png")
    if target.exists():
        return
    si=subprocess.STARTUPINFO()
    si.dwFlags |=subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow=4  # SW_SHOWNOACTIVATE
    args=[str(WS),"-n","-r",str(CAP),"-Y",filt]
    if frame: args+=["-g",str(frame)]
    if cols:
        from audit_views import common
        profile=Path(tempfile.mkdtemp(prefix="part3-ws-"))
        widths=[]
        for label,field in common+cols:
            key=field if field.startswith("%") else "%Cus:"+field
            width={"%m":78,"%t":145,"%s":150,"%d":150,"ip.id":165,"%i":450}.get(field,85)
            widths.append(f'        "{key}", {width}')
        (profile/"recent").write_text("column.width:\n"+",\n".join(widths)+"\n",encoding="utf-8")
        args+=["-P","persconf:"+str(profile),"-o","gui.column.format:"+format_columns(cols)]
    proc=subprocess.Popen(args,startupinfo=si)
    win=None
    try:
        for _ in range(160):
            win=next((w for w in Desktop(backend="win32").windows(process=proc.pid) if w.window_text()==CAP.name),None)
            if win: break
            time.sleep(.3)
        if not win: raise RuntimeError(f"Missing capture window: {name}")
        # Position only the new window, without activation or a Z-order change.
        width=ctypes.windll.user32.GetSystemMetrics(0)
        height=ctypes.windll.user32.GetSystemMetrics(1)-80
        ctypes.windll.user32.SetWindowPos(win.handle,0,0,0,width,height,0x14)
        time.sleep(1)
        if cols and name.endswith("-detail"):
            from pywinauto.controls.uiawrapper import UIAWrapper
            uia=Desktop(backend="uia").window(handle=win.handle)
            items=uia.descendants(control_type="TreeItem")
            wanted="Internet Control Message Protocol" if "payload" not in name else "User Datagram Protocol"
            for item in items:
                if item.window_text().startswith(wanted):
                    try: item.expand()
                    except Exception: pass
                    break
            time.sleep(.4)
        ImageGrab.grab(window=win.handle).save(target)
        print(name,datetime.now(timezone.utc).isoformat(),flush=True)
    finally:
        if win: win.close()
if __name__=="__main__":
    for n,f,k,c,_ in views:
        if n+"-detail" in sys.argv[1:]: snapshot(n+"-detail",f,k,c)
        elif not sys.argv[1:] or n in sys.argv[1:]: snapshot(n,f,k,c)

