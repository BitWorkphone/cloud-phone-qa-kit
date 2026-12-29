# cloud-phone-qa-kit

Collect and compare screenshots of your own Android app from several cloud phones.

![Four plain smartphones in a glowing cloud, picture prints falling from their screens into a folder, and a toolbox](assets/cloud-phone-qa-kit-cover.jpg)

You move a button by 40 pixels for one screen size, and on another one it slides behind the keyboard. Nobody notices until a customer writes. The usual answer is a drawer of test phones. This kit is for the case where the phones are in the cloud, or where some are in the drawer and some aren't.

It has two small scripts:

1. `shoot.py` takes one screenshot of the screen you've opened, on every device in your list, and records size, density, Android version and font scale next to it.
2. `report.py` compares two runs and writes one HTML page that puts "before" and "after" side by side, with the differences first in your terminal.

It works with any device `adb` can reach: a phone on a cable, an emulator, or a cloud phone such as [BitCloudPhone](https://www.bitbrowser.net/cloudphone) with ADB switched on.

> I do content work with BitBrowser, the company behind BitCloudPhone. This is an independent project and not an official BitBrowser repository.

## Your app only

`shoot.py` asks for your package name and refuses to capture anything else. If a chat app or a login page is in front, that device gets an error line instead of a picture. Screenshots of other people's apps and private messages have no place in a QA folder.

The kit doesn't tap, type, install or sign in. A person opens the screen. The script takes the picture.

## Install

You need Python 3.10 or newer, Android platform tools (`adb`) and Pillow.

```bash
git clone <this repository>
cd cloud-phone-qa-kit
pip install -r requirements.txt
cp examples/devices.csv devices.csv
```

## Connect the phones

For a cloud phone, enable ADB in the provider's interface first. In BitCloudPhone, you select the phone, open the additional operations and choose the option to enable ADB. The address, the port and a verification code then appear next to the phone.

```bash
adb connect 203.0.113.10:21136
adb devices
```

Follow the provider's instructions for the verification code, since each service handles it a little differently. When `adb devices` lists the phone as `device`, you're ready. "Unauthorized" or "offline" means the code step is missing.

Write the devices into `devices.csv`:

```csv
name,serial
phone-small-en,203.0.113.10:21136
phone-large-de,203.0.113.11:21140
```

Name them by what matters for the test: size and language. The addresses are private, so `devices.csv` is in `.gitignore`.

## Take screenshots

Open the screen you want to check on every phone, then:

```bash
python shoot.py checkout --package com.example.shop
```

```text
phone-small-en       checkout__phone-small-en.png
phone-large-de       ERROR com.android.launcher3 is in front, not com.example.shop
saved to shots/2027-01-12_101502
```

The second phone still shows its home screen. Open the app there and run the command again.

Each run gets its own folder with a `manifest.json`:

```json
{
  "device": "phone-small-en",
  "screen": "checkout",
  "file": "checkout__phone-small-en.png",
  "size": "1080x2400",
  "density": "420",
  "android": "15",
  "font_scale": "1.0"
}
```

Font scale is in there for a reason. When two testers disagree about a cut-off label, it's the first number to compare.

## Compare two runs

```bash
python report.py shots/2027-01-12_101502 shots/2027-01-19_094410
```

The output looks like this:

```text
checkout/phone-large-de       ok           0.03% changed, area (412, 1986, 431, 2004)
checkout/phone-small-en       check        2.70% changed, area (60, 1480, 1020, 1660)
2 screens, 1 to look at, report: report.html
```

| Option | Default | Use it when |
|---|---|---|
| `--top` | 80 | The clock and battery cause false alarms |
| `--bottom` | 60 | The navigation bar changes between runs |
| `--limit` | 0.5 | You want to be stricter or calmer |
| `--out` | `report.html` | You keep reports per release |

![A monitor with a grid of twelve app screenshots in colored frames and a row of plain smartphones in front of it](assets/qa-kit-screenshot-grid.jpg)

"Check" doesn't mean "broken." A new banner is a change too. The report tells you where to look, and a person decides.

## Tests

```bash
pip install pytest
python -m pytest
```

The tests use a fake `adb` and generated images. They confirm that another app in front isn't captured, that a moved button is flagged, and that a different status bar isn't. They don't talk to a real phone, so try one device before you rely on the kit for a release.

## Next to other tools

The matching method, a checklist and a release calendar are in [docs/qa-routine.md](docs/qa-routine.md). For web pages, a separate [BitBrowser](https://www.bitbrowser.net/) profile without logins is easier than a phone. For an overview of browsers with profiles, there's a [comparison on GoToProxy](https://gotoproxy.com/best-anti-detect-browsers-in-2026/), my own site.

## License

MIT, see [LICENSE](LICENSE).
