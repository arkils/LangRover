# LangRover

LangRover is a Python robot loop. Each cycle reads distances and a camera snapshot, asks a chat model for one tool call, and runs every tool call the model returns. Motion is printed in simulation, or sent to an ESP32 when GPIO actions are on.

Laptop simulation is the default. A Raspberry Pi 5 plus an ESP32, two TB6612FNG drivers, four DC motors, and four HC-SR04 sensors is the hardware path. The decision code is the same either way.

Behavior is specified in [specs/system](specs/system/). This page is only a map.

## Run

```bash
./scripts/setup.sh
./scripts/run.sh
```

Windows: `.\scripts\setup.ps1` then `.\scripts\run.ps1`.

After setup, from the repository root with the virtualenv active:

```bash
python -m langrover
pytest
```

Default model is Ollama `qwen2.5:0.5b`. Copy [.env.example](.env.example) to `.env` to change it. Providers that actually run are `ollama` and `openai`.

## Where things live

| Path | What it is |
|------|------------|
| [specs/README.md](specs/README.md) | How a change is specified |
| [tasks/README.md](tasks/README.md) | Plan and test record for each change |
| [specs/system/](specs/system/) | Current behavior, including known gaps |
| [docs/](docs/) | Install, wiring, firmware, vision, Pi |
| `src/langrover/` | The package |
| `firmware/esp32/` | ESP32 sketch |
| `tests/` | Pytest, simulation only |

One cycle is `read_world_state` then one `bind_tools` / `invoke`. It is not a ReAct loop. Details: [specs/system/decision-cycle.md](specs/system/decision-cycle.md).

## New work

1. Write `specs/features/NNN-slug/spec.md` and accept it.
2. Write `tasks/NNN-slug/plan.md` before code.
3. Update the matching file in `specs/system/` in the same change.
4. Fill `tasks/NNN-slug/test-record.md` before calling it done.

Cursor rules in `.cursor/rules/` require that sequence.
