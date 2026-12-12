# 010 architecture diagrams — test record

- Spec: specs/features/010-architecture-diagrams/spec.md
- Date: 2026-12-12

## Ran

- Read `src/langrover/app.py` `run_cycle`, `src/langrover/brain/agent.py` `decide_and_act` and `_execute_text_fallback`, `src/langrover/memory/sketch.py`, `specs/system/decision-cycle.md`, `specs/system/room-sketch.md`, and `docs/hardware.md`. The cycle picture follows that order: sense, update the sketch, greet or one model call, distance check inside the skill or the tool, then record. The GPIO ack is drawn after the JSON send.
- Compared every GPIO number in `docs/architecture.md` with `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`. Front left 25/26/27, front right 14/12/13, rear left 33/32/15, rear right 5/4/2, STBY 21 and 22, ultrasonics 23/34, 18/35, 17/36, 16/39. The two sources agree. No disagreement to record.
- Confirmed `docs/architecture.md` has the rover, the cycle, the power and signal wiring, the pin groups, and the agent flow. `README.md` shows those same five pictures on the repository home page, and its cycle diagram records the trace after the action.
- Confirmed `planning/2026-12-12-architecture-diagrams.md` is still in the repo and `docs/architecture.md` calls it the pre-build snapshot. That planning file was not edited.
- Searched `docs/architecture.md` for `diff2`, arc, and filter. None of those drawings are in the file.

## Not run

- No pytest. These are pictures.
- The wiring was not checked on the rover. The buck part number and the capacitor values are not in the repo, and none were added.
