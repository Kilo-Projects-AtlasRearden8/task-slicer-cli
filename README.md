# task-slicer

Break big tasks into tiny, ADHD-friendly steps using a local, OpenAI-compatible
LLM endpoint (default Ollama). Everything runs locally: your tasks and steps
are tracked in a JSON file on your machine, and nothing is uploaded anywhere.
No API key required.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, practical
local-first tools, and open-source apps for authors, small businesses, and
anyone who wants AI explained "like a friend would."

## Why this exists

Big tasks feel overwhelming. `task-slicer` asks a local LLM to chop a big
task into small, concrete, ordered steps you can actually start — each one
designed to take under ten minutes. Progress is tracked locally, and you can
export your list to Markdown, JSON, or CSV.

## Requirements

- Python 3.9+
- An OpenAI-compatible chat endpoint (Ollama runs by default on
  `http://localhost:11434/v1`)

No external Python packages are required — only the standard library.

## Install

```bash
git clone <this-repo>
cd task-slicer-cli
pip install -e .
```

Or run directly:

```bash
python3 -m task_slicer.cli slice "Write a chapter"
```

## Usage

```bash
# Slice a big task into tiny steps (saved locally)
task-slicer slice "Write a book chapter"

# List tracked tasks
task-slicer list

# Show a task and its steps
task-slicer show <task-id>

# Mark step 1 of a task as done
task-slicer done <task-id> 1

# Export all tasks
task-slicer export json tasks.json
task-slicer export md tasks.md
task-slicer export csv tasks.csv

# Show resolved configuration
task-slicer config
```

## Configuration

Set environment variables to point the tool at your endpoint:

| Variable | Default | Meaning |
|----------|---------|---------|
| `TASK_SLICER_ENDPOINT` | `http://localhost:11434/v1` | OpenAI-compatible base URL |
| `TASK_SLICER_MODEL` | `llama3.2` | Model to ask |
| `TASK_SLICER_API_KEY` | _(none)_ | Bearer token, only if your endpoint requires one |
| `TASK_SLICER_DATA_DIR` | `~/.task-slicer` | Where the local JSON store lives |
| `TASK_SLICER_TIMEOUT` | `60` | Request timeout in seconds |

Example with Ollama:

```bash
TASK_SLICER_MODEL=llama3.2 task-slicer slice "Plan my week"
```

Data is stored in `<data-dir>/tasks.json` — a plain JSON file you own. Nothing
is sent anywhere except your configured LLM endpoint.

## Testing

Tests use a mock endpoint — no network, no keys:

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
