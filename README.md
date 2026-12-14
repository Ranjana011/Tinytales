# TinyTales

A Multilingual NLP-Based System for Interactive Stories, Poems, Songs and Educational Content.

This version runs **entirely on your own machine** — no external API, no API key, no
per-request cost. All 14 modules from the project design are implemented, each backed
by either a local pretrained open-source model or, for one module, a model **trained
from scratch** for this project.

## Architecture

```
tinytales/
├── main.py                        # CLI demo entrypoint
├── train_name_generator.py        # trains the custom name-generator model
├── requirements.txt
├── data/names.txt                 # training data for the custom name model
├── models/                        # the trained name-generator checkpoint (included)
├── backend/main.py                # FastAPI backend
├── frontend/                      # React (Vite) web app
└── src/
    ├── local_llm.py               # local instruct-LLM wrapper (replaces any API)
    ├── name_model/model.py        # our custom char-level LSTM architecture
    ├── pipeline.py                # orchestrates all 14 modules
    └── modules/                   # one file per module (1–14)
```

## How each module is implemented

| # | Module | Model used |
|---|--------|------------|
| 1 | Story Writer | Local instruct LLM (Qwen2.5-1.5B-Instruct, via `transformers`) |
| 2 | Storyteller (TTS) | Local neural TTS — Meta's **MMS-TTS**, one checkpoint per language |
| 3 | Interactive Story | Local instruct LLM, with local session state |
| 4 | Poem Writer | Local instruct LLM |
| 5 | Song/Lullaby Writer | Local instruct LLM |
| 6 | Character Creator | **Our own trained model** (see below) for the name + local LLM for personality/description |
| 7 | Moral Generator | Local instruct LLM (summarization) |
| 8 | Multilingual Writer | Local dedicated translation model — Meta's **NLLB-200** (distilled 600M) |
| 9 | Voice Input | Local speech-to-text — OpenAI's **Whisper** (tiny), run via `transformers`, not the OpenAI API |
| 10 | Story Quiz | Local instruct LLM, structured JSON output |
| 11 | Emotion/Tone | No model — a prompt-engineering lookup table |
| 12 | Personalized Stories | No model — a data class that builds a prompt fragment |
| 13 | Educational Stories | Local instruct LLM |
| 14 | Folktale Generator | Local instruct LLM |

Everything downloads once from Hugging Face and is cached under
`~/.cache/huggingface` afterward — no network calls after that first download.

## The custom-trained model

Module 6's character **name** comes from a character-level LSTM we trained from
scratch (`src/name_model/model.py`), not a pretrained model. It was trained on
~5,000 names (`data/names.txt`) for 15 epochs, and generates genuinely novel names
letter-by-letter (e.g. it invents names like "Vonnie" or "Oileve" that don't appear
in the training data). The trained checkpoint is included in `models/`, so you don't
need to retrain it — but you can, with:

```bash
python train_name_generator.py
```

This is worth calling out explicitly in your report: everything else in TinyTales
uses a pretrained model off the shelf, but this one module demonstrates training a
model yourself.

## Setup

```bash
cd tinytales
pip install -r requirements.txt
```

No `.env` file or API key is needed for any of this to work.

**First run will be slow** — the local instruct LLM (~3GB), NLLB translation model
(~600MB), Whisper (~150MB), and MMS-TTS checkpoints (~100–150MB each, downloaded
per language as needed) all download the first time the pipeline is used. This can
take several minutes depending on your connection. After that, everything loads
from your local cache and starts in seconds.

**Hardware note:** the default models are picked to run on a CPU-only laptop, but
generation will be noticeably slower than the earlier API-based versions of this
project. If you have an NVIDIA GPU, it will be used automatically (via `torch`); to
force CPU or GPU explicitly, set `HF_DEVICE=cpu` or `HF_DEVICE=cuda` as an
environment variable before running.

## Run as a web app (React + FastAPI)

**Terminal 1 — start the backend** (from the `tinytales/` project root):

```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — start the frontend:**

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://localhost:5173`).

## Run from the command line (optional, no browser)

```bash
python main.py
python main.py --topic "a curious little robot" --tone bedtime --language Tamil
python main.py --mode interactive --topic "a brave elephant"
python main.py --mode poem --topic "the rainbow after the rain"
python main.py --mode song --topic "counting stars" --style lullaby
python main.py --mode folktale --topic "a clever tortoise in an African village"
python main.py --topic "a curious robot" --no-audio   # skip TTS for faster testing
```

## Configuration (all optional — sensible defaults are built in)

Set these as environment variables if you want to override the defaults:

| Variable | Default | Purpose |
|---|---|---|
| `HF_MODEL` | `Qwen/Qwen2.5-1.5B-Instruct` | The local instruct LLM used for all creative writing |
| `HF_DEVICE` | auto-detected | Force `cpu` or `cuda` |
| `NLLB_MODEL` | `facebook/nllb-200-distilled-600M` | Translation model |
| `WHISPER_MODEL` | `openai/whisper-tiny` | Speech-to-text model |

If generation feels slow on your machine, try a smaller model, e.g.:
```bash
export HF_MODEL="Qwen/Qwen2.5-0.5B-Instruct"
```

## What's next (natural extensions for your report)

- **Quality vs. size trade-off**: a 1.5B local model is noticeably weaker at
  following complex instructions (like strict JSON formatting) than a large
  hosted model — `src/local_llm.py` includes JSON-repair logic specifically to
  work around this, which is itself worth discussing in an NLP report.
- **NER**: could auto-detect character names/places mentioned in a spoken
  request to seed Module 6 more precisely.
- **Persistence**: currently stateless per run — add a small DB to save a
  child's profile and story history across sessions.
- **Safety layer**: add a content-moderation pass on generated output before
  it reaches the child.

## Notes

- Market Basket Analysis is intentionally excluded — it doesn't fit this
  NLP-focused, generative children's content domain.
- This project went through several architectural iterations (hosted API →
  free-tier API → fully local) — worth mentioning in a report as a real
  engineering trade-off between cost, quality, and control.
