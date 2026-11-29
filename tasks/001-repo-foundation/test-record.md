# 001 repo foundation — test record

- Spec: specs/features/001-repo-foundation/spec.md
- Date: 2026-11-29

## Ran

- `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"` — passed. Resolver chose `langchain==1.5.2`, `langchain-community==0.4.2`, `langchain-ollama==1.2.0`, `pydantic==2.14.4` from the `>=0.2` / `>=2.5` floors. Editable install of `langrover` 0.1.0 succeeded.
- `.venv/bin/python -c "import langrover.app"` — passed. `main` is callable. The decision loop was not started.
- `.venv/bin/python -m pytest -q` — passed. 15 tests, 0 failures. Coverage is the old `test_full_robot.py` checks: simulated world snapshots, mock vision, skill registry and built-ins, navigation tool names and clamps, human-prompt skill hints, CLI action text, config fields, and package import. No LLM call.
- `bash -n` on `scripts/setup.sh`, `scripts/run.sh`, `scripts/test.sh`, and `scripts/cleanup-global.sh` — passed.
- `.venv/bin/python -m compileall src tests` — passed.

## Not run

- `python -m langrover` against Ollama or OpenAI. That starts the decision loop and needs a live model.
- ESP32 serial, motors, ultrasonics, Pi Camera, and YOLO weights.
- `scripts/setup.sh` on a Raspberry Pi (apt packages and `--system-site-packages`).
- Windows `scripts/*.ps1`.
- Closing any item in `specs/system/known-gaps.md`. This task did not change robot behavior.
