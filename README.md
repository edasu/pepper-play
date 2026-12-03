# Pepper play

Talk with the virtual Pepper robot in Choregraphe, all in Python 3:
You talk (or type), Whisper hears you, Ollama (local AI) writes the replies, Kokoro speaks them, and Pepper moves along.

- `pepper/` = scripts: `hello.py`, `say_hi.py` (waves), `chat.py` (conversation)
- `pepper_chat/` = Pepper's parts: `body.py`, `voice.py`, `ears.py`, `brain.py`; all settings in `settings.py`
- `doc/` = docs: [doc/download-for-mac.md](doc/download-for-mac.md) (setup on a Mac, from the beginning) and
  [doc/software.md](doc/software.md) (what each piece of software does, here and in Reachy)

## Setup (once)

- [uv](https://docs.astral.sh/uv/) installed. It installs Python 3.12 and every package with `uv sync`.
- [Ollama](https://ollama.com) with the model: `ollama pull llama3.2`
- Kokoro model files in `models/`: `kokoro-v1.0.onnx` and `voices-v1.0.bin` (now links to the Reachy project's copies)

Python 3.12 only: `qi`, the package that talks to Pepper, has no wheels for newer Python yet.
No Python 2.7 or NAOqi SDK needed.

## Run

Open Choregraphe and connect to the virtual robot first. The scripts find its port by themselves
(it changes each start). To use a specific port, add it: `uv run pepper/hello.py 54361`.

```bash
uv run pepper/hello.py
uv run pepper/say_hi.py
uv run pepper/chat.py
```

`chat.py` listens through the Mac's microphone. The first time, Whisper downloads its model and
macOS asks for microphone access: allow it for Terminal or Visual Studio Code.
To type instead, set `INPUT_MODE = "text"` in `pepper_chat/settings.py`.

On a real Pepper: set `HOST` to its IP address, `PORT = 9559`, and `SHOW_TEXT_ON_ROBOT = False` in `pepper_chat/settings.py`.
