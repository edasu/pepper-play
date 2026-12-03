# Pepper simulator on a Mac (Choregraphe 2.8.8)

## Tested on

| macOS | Chip | Result |
|---|---|---|
| 27.0 | Apple Silicon (arm64) | Choregraphe 2.8.8 opens and shows a virtual Pepper |

## 1. Download links for Mac

"Maker" here means Maxtronics, Aldebaran's successor.

| What | Download | Note |
|---|---|---|
| **Choregraphe 2.8.8 (use this)** | [Choregraphe-2.8.8-mac-standalone.zip](https://community-static.aldebaran.com/resources/2.8.8/Choregraphe-2.8.8-mac-standalone.zip) | From the [maker's Choregraphe page](https://maxtronics.com/en/choregraphe-software/) |
| Python SDK 2.8.7.4 (optional) | [pynaoqi mac64 .tar.gz](https://community-static.aldebaran.com/resources%2F2.8.7%2FPython%20SDK%2Fpynaoqi-python2.7-2.8.7.4-mac64-20210818_140159.tar.gz) | From the [maker's SDK page](https://maxtronics.com/en/software-development-kit/). Needs Python 2.7. Not tested. |
| Python 2.7.18 (only for the SDK) | [python.org release page](https://python.org/downloads/release/python-2718), "macOS 64-bit installer" | Old Python with no security updates |
| Choregraphe 2.5.10.7 (old Macs only) | [RobotLAB downloads page](https://www.robotlab.com/choregraphe-downloads/) | Third-party reseller. The installer is 32-bit, so it needs macOS 10.14 or older. |

You only need the first row to play.

**SDK warning:** the [maker's SDK install guide](https://support.aldebaran.com/support/solutions/articles/80001017327-python-sdk-installation-guide) says to disable System Integrity Protection on a Mac. Do **not** do this. If the SDK will not load with it on, write Python inside Choregraphe instead.

## 2. Before you start

- On Apple Silicon you need **Rosetta**, because the program is 64-bit Intel.
- Rosetta works up to macOS 27.
- If macOS offers to install Rosetta, click Install. Or run this (needs internet):

```bash
softwareupdate --install-rosetta
```

- Intel Macs: not tested.

## 3. First run

1. Download the zip and double-click it. You get a folder `Choregraphe 2.8.8` with `Choregraphe.app` and `README.txt`.
2. Open Terminal, paste this, press Return:

```bash
"$HOME/Downloads/Choregraphe 2.8.8/Choregraphe.app/Contents/MacOS/choregraphe"
```

3. On "Choregraphe Not Opened", click **Done**, not Move to Bin.
4. System Settings → Privacy & Security → **Open Anyway**.
5. In Terminal press the Up arrow, then Return. Click **Open Anyway**.
6. The first start is slow.

## 4. Every time after

Run the same command from step 2.

- Start it from Terminal, not from the app icon.

## 5. Use Pepper (talking not yet tried)

If Pepper does not show in the Robot view:

1. Connection tab → **Connect to virtual robot**.
2. Edit → Preferences → **Virtual robot** tab → Robot Model → choose Pepper.

To make Pepper talk:

1. Drag a **Say** box onto the middle panel, connect it to the start input, press **Play**. Menus may differ.
2. The words appear in the Robot view.

## 6. If something goes wrong

| What you see | What to do |
|---|---|
| No "Open Anyway" button | It shows for about an hour after a blocked attempt. Run the command again. |
| Control-click → Open does not help | Apple removed that bypass from macOS Sequoia. Use section 3. |
| 3D view crashed | Choose "Try once without the 3D". |
| `no such file or directory` | The folder is somewhere else. Drag the Choregraphe icon into Terminal, delete the space at the end, add `/Contents/MacOS/choregraphe`. |
| `Operation not permitted` on Downloads | Terminal cannot search that folder. Drag the item into Terminal instead. |
| `bad CPU type` | You have the old 32-bit installer. Use 2.8.8. |

## 7. Quick checks

```bash
sw_vers -productVersion
uname -m
file "$HOME/Downloads/Choregraphe 2.8.8/Choregraphe.app/Contents/Resources/choregraphe-2.8.8-mac/bin/choregraphe-bin"
```

You should see your macOS version, `arm64` on Apple Silicon, and a line ending `x86_64`.

## 8. Cautions

- The app is **not signed**, so a Mac cannot confirm who made it or that it is unchanged.
- Download only from the links above.
- Do not turn off Mac security for all apps, and do not use `sudo` for this.
- On a work or university computer, check the IT rules about unsigned apps first.

## Sources

- Maker, opening and virtual robot: https://maxtronics.com/en/choregraphe-2/
- Apple, Open Anyway: https://support.apple.com/en-ke/guide/mac-help/mh40617/26/mac/26
- Apple, Control-click change: https://developer.apple.com/news/?id=saqachfa
- Apple, Rosetta: https://support.apple.com/mr-in/102527
- Older Aldebaran docs (mirror), Say box: https://fileadmin.cs.lth.se/robot/nao/doc/getting_started/helloworld_choregraphe.html
