# Install

Python 3.10 or newer. Behavior of the loop is in [specs/system](../specs/system/). This page is only how to get a process running.

## Laptop

```bash
./scripts/setup.sh
cp .env.example .env
./scripts/run.sh
```

`setup.sh` creates `./venv` and installs the package editable with dev extras (`pip install -e ".[dev]"`). That extra is pytest, black, and ruff. YOLO is the separate `vision` extra. On a Pi, setup still tries `import ultralytics` afterward and continues if the import fails.

Ollama is optional until you run. `./scripts/run.sh` checks `http://localhost:11434` and pulls `qwen2.5:0.5b` when the provider is `ollama`. Skip that check with `./scripts/run.sh --no-ollama`. Choose another installed model with `./scripts/run.sh --model mistral`.

Windows uses `.\scripts\setup.ps1` and `.\scripts\run.ps1` (`-NoOllama`, `-Model`, `-Vision`).

## Tests

```bash
./scripts/test.sh
```

`test.sh` expects the `./venv` directory created by `setup.sh`. Tests do not call a live model or open a serial port. See [specs/system/known-gaps.md](../specs/system/known-gaps.md) for behavior the tests do not claim to prove.
