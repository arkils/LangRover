# 001 Sketch, not RAG

- Date: 2026-12-12
- Status: decided
- Binds: tasks/003-room-sketch/

## Decision

The room is a sketch of places and commanded links. The rover starts at place 0, heading 0. That pose is a guess from the commands it was given. There are no wheel encoders. A vector store does not hold the map.

## Rejected

- Chroma, or any other vector database, as the room.
- A metric occupancy grid or SLAM. Motor timing is an uncalibrated guess, about 10 cm/s and 90 degrees/s. A grid drawn from those numbers would look precise and be wrong.

## Consequence

Task `003-room-sketch` stores places and commanded links. It does not add an embedding library.
