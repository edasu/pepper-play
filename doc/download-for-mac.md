# Pepper simulator on a Mac with Python 3

How to set up everything on a Mac so a virtual Pepper in Choregraphe can wave, talk with a natural voice, and hold a conversation with you.

| Part | Tool | What it does |
|---|---|---|
| Simulator | Choregraphe 2.8.8 | Shows a virtual Pepper and runs its robot software (NAOqi) |
| Body | `qi` (Python 3) | Connects the Python scripts to Pepper |
| Voice | Kokoro (`kokoro-onnx`) | Turns Pepper's words into speech on the Mac |
| Ears | Whisper (`faster-whisper`) | Turns your voice into text |
| Brain | Ollama + `llama3.2` | Writes Pepper's replies, on your Mac |

No Python 2.7 and no NAOqi Python SDK are needed.

## Tested on

| macOS | Chip | Result |
|---|---|---|
| 27.0 | Apple Silicon (arm64) | Choregraphe 2.8.8 runs a virtual Pepper; `hello.py`, `say_hi.py` and `chat.py` work with Python 3.12 |

## 1. What to download

| What | Download | Note |
|---|---|---|
| **Choregraphe 2.8.8** | [Choregraphe-2.8.8-mac-standalone.zip](https://community-static.aldebaran.com/resources/2.8.8/Choregraphe-2.8.8-mac-standalone.zip) | From the [maker's Choregraphe page](https://maxtronics.com/en/choregraphe-software/). "Maker" means Maxtronics, Aldebaran's successor. |
| **Homebrew** | [brew.sh](https://brew.sh) | Installs uv and Ollama |
| **uv** | `brew install uv` | Installs Python 3.12 and all packages for the project |
| **Ollama** | `brew install ollama` | Runs the AI model locally |
| **Kokoro model files** | Step 5 below | About 340 MB in total |

## 2. Before you start

- On Apple Silicon you need **Rosetta**, because Choregraphe is a 64-bit Intel program. Rosetta works up to macOS 27.
- If macOS offers to install Rosetta, click Install. Or run this (needs internet):

```bash
softwareupdate --install-rosetta
```

- Intel Macs: not tested.

## 3. Install and open Choregraphe

1. Download [the Choregraphe 2.8.8 zip](https://community-static.aldebaran.com/resources/2.8.8/Choregraphe-2.8.8-mac-standalone.zip) (see [section 1](#1-what-to-download)) and double-click it. You get a folder `Choregraphe 2.8.8` with `Choregraphe.app` and `README.txt`.
2. Open Terminal, paste this, press Return:

```bash
"$HOME/Downloads/Choregraphe 2.8.8/Choregraphe.app/Contents/MacOS/choregraphe"
```

3. On "Choregraphe Not Opened", click **Done**, not Move to Bin.
4. System Settings → Privacy & Security → **Open Anyway**.
5. In Terminal press the Up arrow, then Return. Click **Open Anyway**.
6. The first start is slow.

Every time after, run the same command from step 2. Start it from Terminal, not from the app icon.

### Connect the virtual Pepper

1. Connection tab → **Connect to virtual robot**.
2. If Pepper does not show in the Robot view: Edit → Preferences → **Virtual robot** tab → Robot Model → choose Pepper.
3. On the same Virtual robot tab, note the **port** (for example `50711`). The scripts need it. It can change each time Choregraphe starts.

## 4. Set up the Python project

```bash
brew install uv
cd ~/code/pepper-play
uv sync
```

`uv sync` reads `pyproject.toml`, installs **Python 3.12** and every package into `.venv/`:

- `qi`: talks to Pepper
- `kokoro-onnx`: the voice
- `faster-whisper`: the ears
- `sounddevice`: microphone and speakers

The project needs Python 3.12 exactly: `qi` has no wheels for 3.13 or newer yet, and uv picks the right version by itself.

## 5. Set up the voice (Kokoro)

Kokoro needs two model files in a `models/` folder (not in git):

```bash
cd ~/code/pepper-play
mkdir -p models && cd models
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd ..
```

| File | Size | What it is |
|---|---|---|
| `kokoro-v1.0.onnx` | 310 MB | The voice AI model |
| `voices-v1.0.bin` | 27 MB | All the different voices |

## 6. Set up the brain (Ollama)

```bash
brew install ollama
brew services start ollama   # keeps Ollama running in the background
ollama pull llama3.2         # about 2 GB
ollama list                  # should show llama3.2
```

## 6. Run Pepper

Choregraphe must be open and connected to the virtual robot (section 3). Use your port in place of `50711`.

```bash
cd ~/code/pepper-play
uv run papper/hello.py 50711    # Pepper says hello
uv run papper/say_hi.py 50711   # Pepper waves while saying hi
uv run papper/chat.py 50711     # Talk with Pepper; say "bye" to stop
```

- The words show in Choregraphe's Robot view, and you hear them from the Mac's speakers. The virtual robot itself makes no sound.
- The first `chat.py` run downloads Whisper's model (about 150 MB).
- macOS asks for microphone access the first time: allow it for Terminal or Visual Studio Code.

All settings (port, voice, AI model, microphone or typing) are in `pepper_chat/settings.py`.

## 7. Quick checks

```bash
sw_vers -productVersion
uname -m
uv run python --version
uv run python -c "import qi, kokoro_onnx, faster_whisper; print('packages OK')"
ollama list
```

You should see your macOS version, `arm64` on Apple Silicon, `Python 3.12.x`, `packages OK`, and `llama3.2` in the list.

## 8. Cautions

- Choregraphe is **not signed**, so a Mac cannot confirm who made it or that it is unchanged. Download only from the links above.
- Do not turn off Mac security for all apps (including System Integrity Protection), and do not use `sudo` for this.
- On a work or university computer, check the IT rules about unsigned apps first.
- Kokoro, Whisper and Ollama run offline: your voice and text stay on the Mac.
- Pepper's voice is computer-generated when you demo it.

## Sources

- Maker, opening and virtual robot: https://maxtronics.com/en/choregraphe-2/
- Apple, Open Anyway: https://support.apple.com/en-ke/guide/mac-help/mh40617/26/mac/26
- Apple, Control-click change: https://developer.apple.com/news/?id=saqachfa
- Apple, Rosetta: https://support.apple.com/mr-in/102527
- `qi` Python 3 package: https://pypi.org/project/qi/
- Kokoro model files: https://github.com/thewh1teagle/kokoro-onnx
- uv: https://docs.astral.sh/uv/
- Ollama: https://ollama.com
