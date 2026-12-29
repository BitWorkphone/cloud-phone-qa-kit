import json
import os
import stat
import sys

import pytest
from PIL import Image, ImageDraw

import report
import shoot

FAKE_ADB = """#!{py}
import sys
from PIL import Image
import io
args = sys.argv[3:]
if args[:1] == ["exec-out"]:
    b = io.BytesIO(); Image.new("RGB", (300, 600), "white").save(b, "PNG"); sys.stdout.buffer.write(b.getvalue())
elif args == ["shell", "wm", "size"]: print("Physical size: 1080x2400")
elif args == ["shell", "wm", "density"]: print("Physical density: 420")
elif "getprop" in args: print("15")
elif "font_scale" in args: print("1.0")
elif "dumpsys" in args:
    front = "com.other.app" if sys.argv[2].endswith(":2") else "com.example.shop"
    print("  mCurrentFocus=Window{{1a2b u0 " + front + "/.MainActivity}}")
"""


@pytest.fixture
def fake_adb(tmp_path, monkeypatch):
    exe = tmp_path / "bin" / "adb"
    exe.parent.mkdir()
    exe.write_text(FAKE_ADB.format(py=sys.executable))
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{exe.parent}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "devices.csv").write_text("name,serial\nsmall,10.0.0.1:1\nother,10.0.0.1:2\n")
    return tmp_path


def test_only_your_app_is_captured(fake_adb):
    assert shoot.main(["home", "--package", "com.example.shop"]) == 1
    run = next((fake_adb / "shots").iterdir())
    rows = {r["device"]: r for r in json.loads((run / "manifest.json").read_text())}
    assert rows["small"]["size"] == "1080x2400" and rows["small"]["android"] == "15"
    assert "com.other.app is in front" in rows["other"]["error"]
    assert [p.name for p in run.glob("*.png")] == ["home__small.png"]


def make_run(folder, moved):
    folder.mkdir()
    im = Image.new("RGB", (300, 600), "white")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 300, 40), fill="red" if moved else "blue")
    d.rectangle((50, 300 + moved, 250, 360 + moved), fill="black")
    im.save(folder / "home__small.png")
    (folder / "manifest.json").write_text(json.dumps([{"device": "small", "screen": "home", "file": "home__small.png"}]))


def test_report_flags_a_moved_button_but_not_the_status_bar(tmp_path):
    make_run(tmp_path / "a", 0)
    make_run(tmp_path / "b", 40)
    make_run(tmp_path / "c", 0)
    out = tmp_path / "r.html"
    assert report.main([str(tmp_path / "a"), str(tmp_path / "b"), "--out", str(out)]) == 1
    assert "home / small: check" in out.read_text()
    assert report.main([str(tmp_path / "a"), str(tmp_path / "c"), "--out", str(out)]) == 0
