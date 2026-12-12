# 007 motion safety — test record

- Spec: specs/features/007-motion-safety/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest -q` — 32 passed. No live model, camera, or serial port.
- `tests/test_agent.py::test_blocked_forward_turns_toward_the_more_open_side` — front 10 cm, left 40, right 80. `move_forward` turns right 45 degrees and does not drive forward.
- `tests/test_agent.py::test_equal_open_sides_turn_left_and_both_blocked_stops` — equal open sides turn left 45. Both sides under 25 cm stop.
- `tests/test_agent.py::test_blocked_turn_uses_the_same_replacement` — a left turn with left at 10 cm and right at 80 cm turns right 45 instead.
- `tests/test_agent.py::test_clear_turn_is_not_overridden_when_the_other_side_is_more_open` — left 50 cm, right 200 cm. A requested left turn of 30 degrees stays left 30.
- `tests/test_agent.py::test_stored_200_cm_looks_open` — front, left, and right at 200 cm. Forward 30 cm runs.
- `tests/test_agent.py::test_unparsed_text_moves_forward_only_when_the_front_is_clear` — unparsed text moves forward 30 cm when the front is 100 cm, and turns right 45 when the front is 10 cm with more room on the right.
- `tests/test_agent.py::test_prompt_quotes_the_same_distances_the_check_uses` — the default prompt says 30 cm and 25 cm. A `Config` of 40 and 12 appears in the prompt, and a front reading of 35 cm is then blocked by that same config.
- `tests/test_agent.py::test_decide_and_act_makes_one_model_call` — a stand-in model is invoked once. The system message contains the 30 cm and 25 cm lines. The returned `stop` tool runs.
- `tests/test_skills.py::test_clear_greetings_keep_their_steps` — a clear dog bow is forward 10 cm then stop. A clear cat wiggle is left 20, right 40, left 20.
- `tests/test_skills.py::test_blocked_dog_bow_prints_hello_and_stops` — front 10 cm prints the dog hello, does not move forward, and stops.
- `tests/test_skills.py::test_wiggle_stops_at_the_first_blocked_step` — left 80 cm, right 10 cm. The cat wiggle turns left 20, then stops, and does not turn right or turn left again.

## Not run

- A live LLM, camera, or ESP32. The model call is a stand-in object. Motions are recorded on a fake action object.
- A greeting whose first step is blocked and whose later steps would have been clear, beyond the dog bow and the cat wiggle above. Person greeting uses the same step runner.
