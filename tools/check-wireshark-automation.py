"""Inspect Wireshark or exercise input after inspecting the screenshot.

Run from the repository root. Never saves or changes a capture.
"""
import argparse
import hashlib
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pyautogui
from pywinauto import Desktop

parser = argparse.ArgumentParser()
parser.add_argument("--exercise", action="store_true")
parser.add_argument("--pid", type=int)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
capture = root / "captures/traceroute.pcapng"
before = hashlib.file_digest(capture.open("rb"), "sha256").hexdigest()
windows = [w for w in Desktop(backend="win32").windows()
           if w.window_text() == "traceroute.pcapng"
           and (args.pid is None or w.process_id() == args.pid)]
if len(windows) != 1:
    raise RuntimeError(f"Expected one traceroute.pcapng window; found {len(windows)}")
window = windows[0]
window.set_focus()
window.maximize()
pyautogui.sleep(1)
rect = window.rectangle()
output = root / "screenshots/traceroute"
output.mkdir(parents=True, exist_ok=True)

if args.exercise:
    # Focus only the observed capture window; find a real packet without editing it.
    pyautogui.hotkey("ctrl", "g")
    pyautogui.sleep(0.5)
    pyautogui.hotkey("ctrl", "a")
    pyautogui.write("38642", interval=0.1)
    pyautogui.press("enter")
    pyautogui.sleep(1)
    # Click the window title bar, a safe target independent of packet contents.
    pyautogui.click(rect.left + rect.width() // 2, rect.top + 40)

image = pyautogui.screenshot(region=(rect.left, rect.top, rect.width(), rect.height()))
image_path = output / ("automation-wireshark-test.png" if args.exercise else "automation-wireshark-inspect.png")
image.save(image_path)
packages = {}
for name in ("pyautogui", "pywinauto", "pillow", "python-docx"):
    try:
        packages[name] = version(name)
    except PackageNotFoundError:
        packages[name] = None
after = hashlib.file_digest(capture.open("rb"), "sha256").hexdigest()
result = {"python": sys.executable, "packages": packages,
          "window_title": window.window_text(), "window_handle": window.handle,
          "rectangle": [rect.left, rect.top, rect.right, rect.bottom],
          "screenshot": str(image_path), "screenshot_size": image.size,
          "mouse_position": tuple(pyautogui.position()), "failsafe": pyautogui.FAILSAFE,
          "input_exercised": args.exercise, "capture_sha256": after,
          "capture_unchanged": before == after}
print(json.dumps(result, ensure_ascii=False, indent=2))
(output / "automation-check.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
if before != after:
    raise RuntimeError("Capture checksum changed")
