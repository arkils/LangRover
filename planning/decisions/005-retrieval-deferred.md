# 005 Retrieval deferred

- Date: 2026-12-12
- Status: decided
- Binds: none. No task is queued.

## Decision

Retrieval waits until there is prose the sketch cannot hold, such as a spoken label or a note. Those chunks could later be pasted into the same summary. The sketch remains the map.

This repository has no Chroma database and no retrieval step. There is nothing to remove.

## Rejected

- Adding Chroma now, with no real notes to search.
- Storing the room drawing in a vector store.

## Consequence

No feature spec and no task for retrieval. A later discussion can add one when real prose exists.
