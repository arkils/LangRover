# 008 Room file only on real sensors

- Date: 2026-12-12
- Status: decided
- Binds: tasks/003-room-sketch/

## Decision

The room file is read and written only when real sensors are on. A laptop run may build the sketch in memory for that process. It forgets the sketch on exit. It does not read or write the rover's file, so random distances cannot replace a real room.

## Rejected

- One shared file for the laptop and the rover.
- A second practice file for simulation.

## Consequence

Task `003-room-sketch` gates load and save on real sensors. Tests can use the in-memory sketch. They must not require a room file on disk.
