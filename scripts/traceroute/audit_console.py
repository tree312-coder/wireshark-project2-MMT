"""Photograph the saved stdout in a real console; no trace is executed."""
import subprocess,time
from pathlib import Path
from pywinauto import Desktop
from PIL import ImageGrab
root=Path(__file__).resolve().parents[2]
target=root/"screenshots/traceroute/audit/console-hop6-raw.png"
if target.exists():
    raise SystemExit("Already captured")
si=subprocess.STARTUPINFO()
si.dwFlags |=subprocess.STARTF_USESHOWWINDOW
si.wShowWindow=4
title="Part 3 audit - saved UDP traceroute stdout"
cmd="$Host.UI.RawUI.WindowTitle='"+title+"'; Get-Content -LiteralPath 'docs/traceroute-data/udp-traceroute.txt' -TotalCount 13; Start-Sleep -Seconds 14"
proc=subprocess.Popen(["conhost.exe","powershell.exe","-NoProfile","-NonInteractive","-Command",cmd],cwd=root,startupinfo=si)
for _ in range(32):
    wins=[w for w in Desktop(backend="win32").windows() if title in w.window_text()]
    if wins:
        time.sleep(1.1)
        ImageGrab.grab(window=wins[0].handle).save(target)
        print(target)
        break
    time.sleep(.25)
else:
    raise RuntimeError("No window belonging to this console")

