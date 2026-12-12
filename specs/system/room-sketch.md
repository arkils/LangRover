# Room sketch

The rover keeps one room sketch in `src/langrover/memory/`. It is a chain of places, the commanded links between them, sightings, and a short trace of commands that ran. The code owns the sketch. The model reads a summary and does not write coordinates.

## Places and links

Place 0 exists before any move, at heading 0. A sense with no pending move copies the four distances onto the current place. After a successful `move_forward`, `turn_left`, or `turn_right`, the next sense opens one new place per pending step and a link from the previous place. The link stores the command, its arguments, and the label `commanded`.

`stop` and a greeting do not open a place. A failed move stays on the trace and does not open a place. Two places stay separate even when the guessed positions are close. Places are never merged.

Heading and position are guesses from the commands, not measurements. Heading 0 faces +x. `turn_left` adds degrees, `turn_right` subtracts them, and the result wraps with `% 360`. `move_forward` steps `x` and `y` along that heading. Each place stores front, left, right, and rear. A place that has not been sensed yet stores those distances as unread.

A pending move is part of the saved document, so a restart with real sensors still opens the place on the next sense.

## Sightings

A sighting is a kind and a place, such as "a dog at place 4". The same kind at the same place updates confidence and `last_seen`. A different place is a different row. There is no name and no identity across time. `people_count` by itself does not add a person row. Only objects in the vision list do.

## Trace

The trace keeps the last five commands. Each entry stores the command name, the arguments, and whether the action call returned. A greeting is one entry. The turns inside that greeting are not separate trace entries and do not open places. The success flag is the call returning. The ESP32 ack is not copied onto the trace.

## File

`data/room.json` is read at startup and written at the end of a cycle only when real sensors are on. The document has `places`, `links`, `sightings`, `trace`, `pending`, `heading_deg`, `x_cm`, and `y_cm`. Simulation keeps the sketch in memory for that process and does not read or write the file, even if one is already there.

## Cycle

`run_cycle` senses first, then greets or asks the model, then records what ran, then saves when real sensors are on. The human message for a model cycle includes the summary: place id, guessed heading, the four distances, sightings as kind and place, the recent trace, and a line that the pose is a guess. A greet cycle updates the sketch and records the skill without a model call. The distance check from `007` still runs inside the skill or the navigation tool. The trace records the motion that ran, so a replaced forward is stored as the turn or the stop that replaced it.

Details of the loop are in [decision-cycle.md](decision-cycle.md).
