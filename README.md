# task-slicer

Break big tasks into tiny, ADHD-friendly steps — using a local AI you already
have running (Ollama by default), with everything tracked on your own machine.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, practical
local-first tools, and open-source apps for authors, small businesses, and
anyone who wants AI explained "like a friend would."

## Why this exists

Big tasks feel overwhelming. Staring at "Write a chapter" or "Plan my week"
can freeze you before you start.

`task-slicer` asks your local LLM to chop a big task into small, concrete,
ordered steps — each one small enough to start in under ten minutes. Your
tasks and steps are saved to a plain JSON file on your computer. Nothing is
uploaded, nothing is sold, and no API key is needed.

## What it does

- **Slices** a big task into tiny, doable steps
- **Tracks** your progress locally in `~/.task-slicer/tasks.json`
- **Lets you** mark steps done as you go
- **Exports** your list to Markdown, JSON, or CSV

## Install

You need Python 3.9 or newer. No extra packages required — just the standard
library.

```bash
# From this folder
pip install -e .
```

Or run without installing:

```bash
python3 -m task_slicer slice "Write a chapter"
```

## Usage

```bash
# Slice a big task into tiny steps (saved locally)
task-slicer slice "Write a book chapter"

# See your tracked tasks
task-slicer list

# View one task and its steps
task-slicer show <task-id>

# Mark step 1 of a task as done
task-slicer done <task-id> 1

# Export your list
task-slicer export md tasks.md
task-slicer export json tasks.json
task-slicer export csv tasks.csv

# See your resolved configuration
task-slicer config
```

## Configure your endpoint

`task-slicer` talks to any OpenAI-compatible chat endpoint. Ollama runs by
default on `http://localhost:11434/v1`. Set environment variables to change
anything:

| Variable | Default | Meaning |
|----------|---------|---------|
| `TASK_SLICER_ENDPOINT` | `http://localhost:11434/v1` | Your OpenAI-compatible base URL |
| `TASK_SLICER_MODEL` | `llama3.2` | The model to ask |
| `TASK_SLICER_API_KEY` | _(none)_ | Bearer token, only if your endpoint needs one |
| `TASK_SLICER_DATA_DIR` | `~/.task-slicer` | Where your local JSON store lives |
| `TASK_SLICER_TIMEOUT` | `60` | Request timeout in seconds |

Example:

```bash
TASK_SLICER_MODEL=llama3.2 task-slicer slice "Plan my week"
```

Your data stays in `<data-dir>/tasks.json` — a plain JSON file you own. Nothing
is sent anywhere except your configured LLM endpoint.

## Testing

Tests use a mock endpoint — no network, no API keys:

```bash
python3 -m unittest discover -s tests
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).

## Credit

Built and maintained by **Asdale Dynamics, LLC** (Indiana, formed Oct 2026),
founded by Dylan Asdale — registered nurse turned AI author. His book *The
Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a
friend would": plain English, step by step, never condescending.

Asdale Dynamics focuses on beginner-friendly AI education, books and guides,
and practical open-source tools the LLC can publish or sell.
