# 003 room sketch

- Status: implemented
- Task: tasks/003-room-sketch/
- Decisions: planning/decisions/001-sketch-not-rag.md, planning/decisions/003-json-memory-file.md, planning/decisions/006-no-place-merge.md, planning/decisions/008-room-file-on-real-sensors.md
- Depends on: specs/features/002-rear-distance/spec.md

## Problem

Each decision cycle forgets the last one. The rover cannot remember the stops it has made or the commands that joined them. The room it can honestly keep is a sketch, not a measured floor plan.

## Behavior

An in-memory sketch holds places and commanded links.

- The rover starts at place 0, heading 0. Heading and position are guesses from commands. They are not measurements.
- A place stores the four distances from `WorldState`, including rear, and the guessed heading.
- Sensing again without a move updates the current place.
- After `move_forward`, `turn_left`, or `turn_right`, the next sense creates a new place. The link stores that command and the two place ids. The command is labeled as commanded, not measured.
- `stop` and a greet do not create a place.
- Two places are never merged because their guessed positions are close. Returning to a corner creates a new place.

One JSON file holds the sketch. Later tasks add sightings and the command trace to this same file.

- Real sensors: load the file at start, if it exists, and save after the sketch changes.
- Simulation: the sketch may exist in memory for the process. Do not read or write the file.

The file is gitignored. This task does not put the sketch into the model prompt. That is task 006.

When this is implemented, add a system spec for the sketch. In the same change, add the memory package to the project-layout table in `README.md` and a short sketch description beside the "How a cycle works" diagram. Do not redraw that diagram's arrows until task 006 wires memory into the loop. Point `specs/system/decision-cycle.md` at the sketch only if the cycle itself changes.

## Out of scope

- Sighting rows and the command trace.
- Inserting a summary into the human message.
- Merging places by distance.
- A vector store, an occupancy grid, or SLAM.
- Choosing the path in code. The model still chooses the tool.

## Acceptance

- [x] Place 0 exists before any move, with heading 0.
- [x] A second sense with no move updates that place and does not add a place.
- [x] A sense after a move adds a place and a link that records the command.
- [x] Two nearby guesses stay two places.
- [x] Each place stores front, left, right, and rear.
- [x] Real sensors load and save one JSON file.
- [x] A simulated run creates no room file.
- [x] `README.md` lists the memory package and describes the sketch. The cycle diagram's arrows stay as they are until task 006.
