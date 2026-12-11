# Room memory

- Date: 2026-12-12
- Status: decided
- Queue: tasks 002 through 006, specs still `draft`

## What this rover is

LangRover is a simple rover. It drives around and greets people and pets. Memory is so it can remember the room, and remember that a person, a dog, or a cat was at a stop. It does not recognize individuals.

## What we decided

The room is a sketch kept by code. Each stop is a place. A place stores the four distances and a guessed heading. A link stores the command that was sent, such as forward 30 cm or turn left 45 degrees. That command is labeled as commanded, not measured. The rover starts at place 0, heading 0. There are no wheel encoders, so the pose is a guess.

Sensing again without a move updates the current place. After a move, the next sense is a new place. Stops are not merged by distance. Coming back to a corner still creates a new place until a real drive shows that merging is worth doing.

A sighting is the kind of thing and the place. "A dog at place 4." The same kind at the same place updates that row. The same kind at a new place is a new row. No names.

Sketch, sightings, and a short trace of recent commands live in one JSON file. The file is written only when real sensors are on. A laptop run may hold the sketch in memory and forgets it on exit. It does not read or write the rover's room file.

The model reads a short summary in the human message. Code writes the sketch. The decision stays one tool call. There is no ReAct loop and no planner.

The rear ultrasonic is part of each place. The ESP32 already reads it. `WorldState` drops it today. The other sensor gaps stay open.

## Cycle

1. Sense, and build a `WorldState`.
2. Update the sketch and the sightings.
3. Write a short summary.
4. One tool-calling model call.
5. Print the action, or send it to the ESP32.
6. Record the command on the sketch.

## Retrieval

This repository has no Chroma database and no retrieval step. Nothing was removed.

A vector store retrieves similar text. It does not build a room from range readings. Retrieval waits until there is prose the sketch cannot hold, such as a spoken note. No retrieval task is queued.

## Rejected

- Chroma, or any vector store, as the memory of the room.
- A measured floor plan or SLAM on the current sensors.
- Merging two stops because their guessed positions are close.
- Letting the model write coordinates.
- A second model call, or a planner that replaces `decide_and_act`.
- Storing names, or claiming that a later dog is the same dog.
- A laptop run writing the room file. Random distances would replace the real room.

## Review answers

- Every stop is a new place. No distance merge until a real trace exists.
- A sighting is the kind and the place. The rover greets from the kind it sees. It does not store names.
- The room file is written only when real sensors are on.

## Still open

Nothing in this design. A new idea is a new discussion.

## Docs when a task is implemented

Each task updates the docs that describe the behavior it changes, in the same change. System specs are the behavior source. `README.md` holds the cycle diagram and the known-gaps list. A `docs/` page that repeats the cycle is updated when the cycle changes. The diagram's arrows change in task 006, when the loop uses memory. Earlier tasks add the sketch, sightings, and trace in prose beside it.

## Records

Decisions: [planning/decisions/](decisions/).

Later tasks, in order: `002-rear-distance`, `003-room-sketch`, `004-sightings`, `005-command-trace`, `006-memory-in-the-cycle`. Specs are `draft`. They are not permission to code.
