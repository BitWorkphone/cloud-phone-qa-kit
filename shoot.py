#!/usr/bin/env python3
"""Take one screenshot of your own app on every connected device in devices.csv."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

PNG = b"\x89PNG\r\n\x1a\n"
SAFE = re.compile(r"^[A-Za-z0-9._-]+$")


def adb(serial: str, *args: str, timeout: int = 30) -> bytes:
    done = subprocess.run(["adb", "-s", serial, *args], capture_output=True, timeout=timeout)
    if done.returncode:
        raise RuntimeError(done.stderr.decode(errors="replace").strip() or f"adb exited with {done.returncode}")
    return done.stdout


def device_facts(serial: str) -> dict:
    def last(value: bytes) -> str:
        return value.decode(errors="replace").strip().splitlines()[-1].split(":")[-1].strip()
    return {
        "size": last(adb(serial, "shell", "wm", "size")),
        "density": last(adb(serial, "shell", "wm", "density")),
        "android": last(adb(serial, "shell", "getprop", "ro.build.version.release")),
        "font_scale": last(adb(serial, "shell", "settings", "get", "system", "font_scale")),
    }


def foreground_package(serial: str) -> str:
    text = adb(serial, "shell", "dumpsys", "window").decode(errors="replace")
    hit = re.search(r"mCurrentFocus=.*?\s([\w.]+)/", text)
    return hit.group(1) if hit else ""


def read_devices(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if not SAFE.match(row["name"]):
            raise SystemExit(f"Device name {row['name']!r}: use letters, digits, dot, dash and underscore only.")
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("screen", help="short name of the screen you opened, e.g. checkout")
    ap.add_argument("--package", required=True, help="your app's package name; other apps are not captured")
    ap.add_argument("--devices", default="devices.csv")
    ap.add_argument("--out", default="shots")
    args = ap.parse_args(argv)
    if not SAFE.match(args.screen):
        raise SystemExit("Screen name: use letters, digits, dot, dash and underscore only.")

    run = Path(args.out) / dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run.mkdir(parents=True)
    results, failed = [], 0
    for d in read_devices(args.devices):
        entry = {"device": d["name"], "screen": args.screen}
        try:
            front = foreground_package(d["serial"])
            if front != args.package:
                raise RuntimeError(f"{front or 'nothing'} is in front, not {args.package}")
            image = adb(d["serial"], "exec-out", "screencap", "-p")
            if not image.startswith(PNG):
                raise RuntimeError("the device did not return a PNG")
            name = f"{args.screen}__{d['name']}.png"
            (run / name).write_bytes(image)
            entry.update(file=name, **device_facts(d["serial"]))
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            entry["error"], failed = str(e), failed + 1
        results.append(entry)
        print(f"{d['name']:<20} {entry.get('file') or 'ERROR ' + entry['error']}")
    (run / "manifest.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"saved to {run}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
