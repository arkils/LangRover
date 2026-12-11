# 003 One JSON file

- Date: 2026-12-12
- Status: decided
- Binds: tasks/003-room-sketch/, tasks/004-sightings/, tasks/005-command-trace/

## Decision

The sketch, the sightings, and the command trace live in one JSON file. A restart of the real rover does not wipe the room. Later tasks add their sections to that same file.

## Rejected

- A database.
- A separate file per store.

## Consequence

`003-room-sketch` creates the file and the sketch section. `004-sightings` and `005-command-trace` add their sections. They do not invent a second store.
