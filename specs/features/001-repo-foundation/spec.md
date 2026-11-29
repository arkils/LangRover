# 001 repo foundation

- Status: implemented
- Task: tasks/001-repo-foundation/

## Problem

The robot loop is a small set of packages, but the repository around it is not. Root markdown files disagree with the code, imports assume a loose script root, tests are one script instead of pytest, and nothing requires a spec and a task record before a behavior change.

## Behavior

The repository layout is:

- `src/langrover/` holds the existing Python packages. `python -m langrover` runs the same loop as the old `main.py`.
- `firmware/esp32/` holds the Arduino sketch, PlatformIO config, and `secrets.h.example`.
- `scripts/` holds setup, run, cleanup, and test scripts. They run from the repository root by changing to the parent of `scripts/`.
- `tests/` holds pytest modules. They cover the checks in the old `test_full_robot.py` and do not call a live LLM or open real hardware.
- `specs/` is the behavior source of truth. `docs/` holds install, hardware, firmware, vision, and Raspberry Pi procedures and links to specs.
- `.cursor/rules/` tells Cursor to refuse behavior changes that skip an accepted feature spec and a task plan, and to fill a test record before calling the work done.

Robot behavior does not change. System specs record the current decision cycle, world state, skills, actions, ESP32 protocol, configuration, and known gaps.

Packaging: `pyproject.toml` and `requirements.txt` list the same runtime dependencies the code imports (`langchain` 0.2 line, `langchain-openai`, `langchain-community`, `langchain-ollama`, `pydantic`, `python-dotenv`, `pyserial`). The package installs editable. Pytest looks at `tests/`. `.env.example` lists every key `Config` reads.

Root delivery reports and the old Copilot behavior guide are removed or replaced with a pointer to `specs/README.md`. Git history keeps the old files.

## Out of scope

- Closing any item in `specs/system/known-gaps.md`.
- Changing prompts, skills, pin maps, the serial protocol, or the decision cycle.
- Adding a CI gate. Rules instruct the agent. The test record is the written proof.
- Running on a Raspberry Pi, an ESP32, YOLO weights, or Ollama.

## Acceptance

- [x] `pip install -e ".[dev]"` succeeds.
- [x] `python -c "import langrover.app"` succeeds.
- [x] `pytest` passes without a live LLM, camera, or ESP32.
- [x] `specs/system/` describes the code, including the known gaps.
- [x] No root-level delivery or status markdown remains.
- [x] `tasks/001-repo-foundation/test-record.md` lists commands and what was not run.
