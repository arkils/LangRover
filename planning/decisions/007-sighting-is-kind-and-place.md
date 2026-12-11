# 007 A sighting is kind and place

- Date: 2026-12-12
- Status: decided
- Binds: tasks/004-sightings/

## Decision

A sighting stores the kind of thing and the place. The kind is the camera class, such as person, dog, or cat. The summary says "a dog at place 4."

The same kind at the same place updates that one row. The same kind at a new place is a new row. The rover greets from the kind it sees now. Greeting skills stay as they are.

## Rejected

- Names, including a name someone tells the rover.
- Claiming a later dog or person is the same one as an earlier sighting.
- A flag that says this kind was already greeted. The camera cannot tell individuals apart, and the rover is not keeping that social memory.

## Consequence

Task `004-sightings` writes kind and place only. It does not add face recognition or a name store.
