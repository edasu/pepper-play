# Software used in the Pepper and Reachy projects

What each piece of software is, what it does, and how much each project uses it.

- **Pepper**: this project (`~/code/pepper-play`), a virtual Pepper in Choregraphe
- **Reachy**: `~/Projects/reachy-sim`, a simulated Reachy Mini

Everything runs **on the Mac**. After setup, **NO** account, API key, internet connection or payment is needed.

## At a glance

| Software | Job | Pepper | Reachy | Shared on the Mac? |
|---|---|---|---|---|
| Choregraphe + NAOqi | Robot simulator and robot software | ✅ Body | — | — |
| `qi` | Python 3 connection to Pepper | ✅ Body | — | — |
| MuJoCo + `reachy-mini` | Robot simulator and robot library | — | ✅ Body | — |
| Ollama + `llama3.2` | Brain: writes the replies | ✅ | ✅ | ✅ One Ollama, one model |
| Whisper (`faster-whisper`) | Ears: speech to text | ✅ | ✅ | ✅ One model download |
| Kokoro (`kokoro-onnx`) | Voice: text to speech | ✅ | ✅ | ✅ Pepper links to Reachy's model files |
| `sounddevice` | Microphone and speakers | ✅ | ✅ | — |
| uv | Installs Python and packages | ✅ Python 3.12 | ✅ Python 3.13 | ✅ One uv for both |
| macOS `say` | Simple built-in Mac voice | — | ✅ Older demos | ✅ Built in |

"Shared" means one install or download used by both projects. Python packages are still installed separately in each project's `.venv/`.

---

## The robot bodies

### Choregraphe and NAOqi (Pepper only)

- **What it is:** Aldebaran's desktop app for Pepper and NAO robots. It includes **NAOqi**, the same robot software that runs inside a real Pepper, plus a 3D virtual robot.
- **How we use it:** only as the **simulator**. It shows the virtual Pepper, runs NAOqi on the Mac, and displays Pepper's words in the Robot view. We don't use its drag-and-drop programming boxes; the Python scripts do the work.
- **Extent:** it must be open and connected to the virtual robot for every Pepper script.
- **Limits:** the virtual robot makes **no sound** and has **no camera**. That's why the voice plays from the Mac's speakers.
- **Cost and licence:** free download, closed source. Version 2.8.8 is **unsigned** (see [download-for-mac.md](download-for-mac.md)) and needs Rosetta on Apple Silicon.

### `qi` (Pepper only)

- **What it is:** Aldebaran's official Python 3 package for talking to NAOqi, on PyPI. It replaces the old Python 2.7 `naoqi` SDK.
- **How we use it:** `pepper_chat/body.py` connects to the robot (`tcp://127.0.0.1:<port>`) and uses three NAOqi services:
  - `ALMotion` moves the joints for the wave, nod and head shake.
  - `ALTextToSpeech` shows the words in Choregraphe.
  - `ALRobotPosture` is available but not used yet.
- **Extent:** every Pepper script uses it.
- **Limits:** builds exist only up to **Python 3.12**, so the Pepper project is fixed to 3.12.
- **Cost and licence:** free and open source.

### MuJoCo and `reachy-mini` (Reachy only)

- **What it is:**
  - `reachy-mini` is Pollen Robotics' Python library for the Reachy Mini robot. It includes a "daemon", a background program that controls the robot.
  - **MuJoCo** is a free physics simulator that shows the 3D robot.
- **How we use it:** `sim.py` starts the daemon in simulator mode with the virtual camera switched off, to save processor time. `reachy_chat/body.py` moves the head, antennas and body through `ReachyMini`.
- **Extent:** every Reachy script uses it.
- **Cost and licence:** free and open source.

---

## The shared AI parts

### Ollama and `llama3.2` (brain, both projects)

- **What it is:**
  - **Ollama** is an app that runs AI language models on your own computer.
  - **`llama3.2`** is Meta's 3-billion-parameter model, about 2 GB.
- **How we use it:** each project sends the conversation to Ollama at `localhost:11434`. The reply streams back one sentence at a time, so the robot starts talking early.
- **Extent:** used only for free conversation, in Pepper's `chat.py` and Reachy's `chat.py`. The simple demos don't use it.
- **What differs between the projects:** each one gives the model its own personality (`SYSTEM_PROMPT` in `settings.py`). Pepper is a 1.2 m humanoid with arms. Reachy is a small desk robot that starts each reply with a mood tag like `[happy]`.
- **Shared:** one Ollama app and one copy of `llama3.2` serve both projects.
- **Cost and licence:** Ollama is free and open source. `llama3.2` is free to use under **Meta's Llama 3.2 Community License**. That licence isn't fully open source: it has a usage policy and conditions for very large companies, so read it before any commercial use.

### Whisper / `faster-whisper` (ears, both projects)

- **What it is:**
  - **Whisper** is OpenAI's speech-recognition model.
  - **`faster-whisper`** is a faster way to run it on a normal processor.
- **How we use it:** `ears.py` records from the Mac's microphone until you stop talking, then Whisper turns the recording into text. We use the `base.en` model, which is English only and about 150 MB.
- **Extent:** only in `chat.py` with `INPUT_MODE = "voice"` (both projects). With `"text"` you type instead, and Whisper isn't loaded.
- **Pepper:** the virtual Pepper has no microphone, so Pepper's ears use the Mac's microphone.
- **Shared:** the model is downloaded once to the user cache, and both projects use it.
- **Cost and licence:** free, open source. It runs fully on the Mac. OpenAI's paid Whisper service is a different product and isn't used.

### Kokoro / `kokoro-onnx` (voice, both projects)

- **What it is:**
  - **Kokoro** is a small (82 million parameters) open text-to-speech model with natural-sounding voices.
  - **`kokoro-onnx`** is the Python package that runs it.
- **How we use it:** `voice.py` loads Kokoro **once**, warms it up, then turns each sentence into audio and plays it. Fixed phrases are saved in `.voice_cache/` so they play instantly.
- **Extent:** every script that speaks, in both projects. In Pepper that's `hello.py`, `say_hi.py` and `chat.py`.
- **What differs between the projects:**
  - Reachy uses `af_heart` with pitch 1.2, a smaller, cuter voice.
  - Pepper uses `af_sky` with pitch 1.0.
- **Shared:** the model files (about 340 MB) are stored once, in Reachy's `models/`. Pepper's `models/` folder only links to them, so **don't delete Reachy's `models/` folder**.
- **Limits:** no Turkish. It works best in English.
- **Cost and licence:** the Kokoro model is free under Apache 2.0. `kokoro-onnx` uses **eSpeak NG** for pronunciation, which has a GPL licence; check its terms before distributing an app.

---

## Supporting tools

### `sounddevice` (both projects)

- Python package that plays audio through the speakers and records from the microphone.
- Used by `voice.py` (playing) and `ears.py` (recording), in both projects.
- Free and open source.

### uv (both projects)

- **What it is:** a tool that installs the right Python version and every package a project needs, from `pyproject.toml` and `uv.lock`.
- **How we use it:** `uv sync` sets up the project once; `uv run <script>` runs a script with the right Python.
- **What differs:** Pepper uses **Python 3.12**, because of `qi`. Reachy uses **Python 3.13**.
- **Shared:** one uv installed for the whole Mac. Each project gets its own `.venv/`.
- Free and open source.

### macOS `say` (Reachy only, older demos)

- The Mac's built-in text-to-speech command. It's instant, but sounds robotic.
- Used only in Reachy's older `hello.py` and `talk.py`. Kokoro replaced it everywhere else.

---

## Tried, not used

| Software | Why not |
|---|---|
| NAOqi Python SDK (`pynaoqi`) + Python 2.7 | Replaced by `qi` on Python 3. The old SDK needs an old Python with no security updates. |
| Piper (text to speech) | Fast, offline, has Turkish voices, but sounds more robotic than Kokoro. A good choice if Turkish is needed later. |
| Qwen VL 8B | A vision-language model: it understands images, not audio, so it can't replace Whisper. It could become a "brain with eyes" later, using a webcam. |
