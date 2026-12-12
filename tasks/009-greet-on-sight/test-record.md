# 009 greet on sight — test record

- Spec: specs/features/009-greet-on-sight/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest -q` — 39 passed. No live model, camera, or serial port.
- `tests/test_sight.py::test_cat_outranks_dog_and_person_and_skips_the_model` — cat, dog, and person in one frame. The cycle runs the cat wiggle and the stand-in model is not called. Latch is `cat`.
- `tests/test_sight.py::test_dog_outranks_person` — dog, person, and `people_count` 2. The cycle bows for the dog and does not greet the person.
- `tests/test_sight.py::test_person_object_or_people_count_greets` — a `person` object greets. A frame with no objects and `people_count` 1 also greets. Both start with the person skill's stop.
- `tests/test_sight.py::test_same_winner_asks_the_model_and_does_not_greet_again` — the second cycle still shows the cat. The model is called once and returns stop. The wiggle does not run again.
- `tests/test_sight.py::test_one_absent_cycle_clears_the_latch` — one empty cycle clears the latch and asks the model. The next dog frame greets again.
- `tests/test_sight.py::test_cat_arriving_while_a_person_is_latched_is_greeted` — after a person greet, a frame that still has the person plus a cat runs the cat wiggle and does not call the model.
- `tests/test_sight.py::test_sight_greet_uses_the_distance_check` — a dog at front 10 cm prints the hello through the skill, does not move forward, and stops.

## Not run

- A live LLM, camera, or ESP32. The model is a stand-in that returns `stop`. Motions are recorded on a fake action object.
- A memory wrap around the cycle. Task `006` is not in the loop yet. `run_cycle` is the function that wrap will need to call.
