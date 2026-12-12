# 004 sightings

- Status: implemented
- Task: tasks/004-sightings/
- Decision: planning/decisions/007-sighting-is-kind-and-place.md
- Depends on: specs/features/003-room-sketch/spec.md

## Problem

The sketch remembers stops and commands. It does not remember what the camera saw at a stop. The rover greets people and pets, so the useful memory is the kind of thing and the place.

## Behavior

A sighting is one row: kind, place id, confidence, and when it was last seen. The kind is the detector class name, such as `person`, `dog`, or `cat`. Other classes the detector already emits may be stored the same way.

- The same kind at the current place updates that row's confidence and time.
- The same kind at a new place is a new row.
- The words used for a row are "a dog at place 4", never a name, and never "the same dog."

Sightings are a section of the one room JSON file. The same real-sensor rule as the sketch applies: simulation does not read or write the file.

Greeting skills do not change. The rover still greets because the model calls `greet_person`, `greet_cat`, or `greet_dog` for the kind it sees now. This task does not add a "already greeted" flag.

The prompt summary is task 006.

When this is implemented, record sightings in the sketch system spec and in the sketch description in `README.md`. Say kind and place. Do not say the rover recognizes a person or a pet.

## Out of scope

- Names, face recognition, and identity across places.
- Changing `greet_person`, `greet_cat`, or `greet_dog`.
- Retrieval of notes.

## Acceptance

- [x] Seeing a dog at the current place stores one row: kind `dog`, that place id.
- [x] Seeing a dog there again updates that row and does not add a second one.
- [x] A dog at a later place is a different row.
- [x] No row stores a name.
- [x] Simulation does not write the room file.
- [x] The sketch system spec and `README.md` describe a sighting as kind and place.
