# STATUS

## What was built

`task-slicer` — a local-first Python CLI that breaks big tasks into tiny,
ADHD-friendly steps using a configurable OpenAI-compatible endpoint (default
Ollama at `http://localhost:11434/v1`). Tasks and steps are tracked in a local
JSON file (`~/.task-slicer/tasks.json` by default) and can be exported to
Markdown, JSON, or CSV. No API key required; no external Python dependencies
(stdlib only).

## Contents

- `task_slicer/cli.py` — argparse CLI (`slice`, `list`, `show`, `done`,
  `export`, `config`)
- `task_slicer/config.py` — env-var configuration
- `task_slicer/client.py` — stdlib HTTP client for OpenAI-compatible
  `/chat/completions`
- `task_slicer/slicer.py` — task slicing prompt + JSON/fallback parsing
- `task_slicer/store.py` — local JSON task store
- `task_slicer/export.py` — JSON/Markdown/CSV export
- `tests/` — 18 tests, all mocked (no network, no keys)
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — credits Asdale Dynamics, LLC
- `pyproject.toml` — package with `task-slicer` console script

## How to run

```bash
cd /workspace/kilo-lab/task-slicer-cli
pip install -e .          # or run with python3 -m task_slicer.cli
task-slicer config
task-slicer slice "Write a chapter"
task-slicer list
task-slicer show <id>
task-slicer done <id> 1
task-slicer export md tasks.md
```

Configure the endpoint with env vars (`TASK_SLICER_ENDPOINT`,
`TASK_SLICER_MODEL`, `TASK_SLICER_API_KEY`, `TASK_SLICER_DATA_DIR`,
`TASK_SLICER_TIMEOUT`).

## Verification results

- `python3 -m unittest discover -s tests` — **18 tests, all OK**
  - `test_client` (4): mock endpoint responses, auth header, HTTP error,
    connection error (no network)
  - `test_slicer` (7): JSON parsing, markdown fences, numbered/bullet
    fallbacks, garbage replies, empty replies
  - `test_store` (5): add/list/get/mark-done/persistence
  - `test_export` (3): JSON/MD/CSV output
- CLI smoke-tested: `task-slicer config` prints resolved config; `slice`
  prints tiny steps and saves to the local store when an endpoint is reachable
- Full save/list/done/export flow verified end-to-end with a mocked client

## Known gaps

- Requires a running OpenAI-compatible endpoint (Ollama) to actually slice;
  graceful error message if unreachable.
- Default model is `llama3.2`; change via `TASK_SLICER_MODEL`.
- No async/streaming support.
- No .github/workflows (intentionally omitted per requirements).

## Git

Initialized and committed as `fb42baa` ("Initial release of task-slicer CLI")
under the existing git identity (Dylan Asdale). Not pushed; no remote created.
