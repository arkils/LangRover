"""In-memory room sketch. One JSON file, and only when real sensors are on.

Places and links are guesses from commands. They are not measurements.
Sightings are kind and place. The trace is the last few commands that ran.
"""

import json
import math
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Optional

from langrover.world.state import WorldState

DEFAULT_ROOM_PATH = Path("data/room.json")
TRACE_CAP = 5
_MOVE_COMMANDS = {"move_forward", "turn_left", "turn_right"}


@dataclass
class Place:
    id: int
    heading_deg: float
    x_cm: float
    y_cm: float
    front_distance_cm: Optional[float] = None
    left_distance_cm: Optional[float] = None
    right_distance_cm: Optional[float] = None
    rear_distance_cm: Optional[float] = None
    pose: str = "guessed"


@dataclass
class Link:
    from_place: int
    to_place: int
    command: str
    arguments: dict[str, Any]
    label: str = "commanded"


@dataclass
class Sighting:
    kind: str
    place_id: int
    confidence: float
    last_seen: float


@dataclass
class TraceEntry:
    command: str
    arguments: dict[str, Any]
    success: bool


@dataclass
class RoomMemory:
    """Places, commanded links, sightings, and a short command trace."""

    places: list[Place] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    sightings: list[Sighting] = field(default_factory=list)
    trace: list[TraceEntry] = field(default_factory=list)
    pending: list[dict[str, Any]] = field(default_factory=list)
    heading_deg: float = 0.0
    x_cm: float = 0.0
    y_cm: float = 0.0

    def __post_init__(self) -> None:
        if not self.places:
            self.places.append(Place(id=0, heading_deg=0.0, x_cm=0.0, y_cm=0.0))
            self.heading_deg = 0.0
            self.x_cm = 0.0
            self.y_cm = 0.0

    @property
    def current_place(self) -> Place:
        return self.places[-1]

    def sense(self, world_state: WorldState, now: Optional[float] = None) -> None:
        """Update the current place, or open a new one for each armed move.

        Sightings are upserted at the place this sense lands on.
        """
        seen_at = time.time() if now is None else now
        if self.pending:
            for step in self.pending:
                self._open_place(step, world_state)
            self.pending.clear()
        else:
            _copy_distances(self.current_place, world_state)
        self._upsert_sightings(world_state, seen_at)

    def record_command(
        self,
        name: str,
        arguments: Optional[dict[str, Any]] = None,
        success: bool = True,
    ) -> None:
        """Remember a command. A successful move arms the next sense to open a place."""
        args = dict(arguments or {})
        self.trace.append(TraceEntry(command=name, arguments=args, success=success))
        if len(self.trace) > TRACE_CAP:
            self.trace = self.trace[-TRACE_CAP:]
        if success and name in _MOVE_COMMANDS:
            self._apply_guess(name, args)
            self.pending.append(
                {
                    "command": name,
                    "arguments": args,
                    "heading_deg": self.heading_deg,
                    "x_cm": self.x_cm,
                    "y_cm": self.y_cm,
                    "label": "commanded",
                }
            )

    def summary(self) -> str:
        """Short text for the human message. Poses are labeled as guesses."""
        place = self.current_place
        distances = _distance_text(place)
        if self.sightings:
            seen = "; ".join(_sighting_phrase(row) for row in self.sightings)
        else:
            seen = "none"
        if self.trace:
            recent = "; ".join(_trace_phrase(entry) for entry in self.trace)
        else:
            recent = "none"
        return (
            f"Place {place.id}, guessed heading {place.heading_deg} degrees.\n"
            f"Distances (cm): {distances}.\n"
            f"Sightings: {seen}.\n"
            f"Recent commands: {recent}.\n"
            "Heading and position are guesses from commands, not measurements. "
            "Do not write coordinates."
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "places": [asdict(place) for place in self.places],
            "links": [asdict(link) for link in self.links],
            "sightings": [asdict(row) for row in self.sightings],
            "trace": [asdict(entry) for entry in self.trace],
            "pending": self.pending,
            "heading_deg": self.heading_deg,
            "x_cm": self.x_cm,
            "y_cm": self.y_cm,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RoomMemory":
        memory = cls(
            places=[Place(**place) for place in data.get("places", [])],
            links=[Link(**link) for link in data.get("links", [])],
            sightings=[Sighting(**row) for row in data.get("sightings", [])],
            trace=[TraceEntry(**entry) for entry in data.get("trace", [])],
            pending=list(data.get("pending", [])),
            heading_deg=float(data.get("heading_deg", 0.0)),
            x_cm=float(data.get("x_cm", 0.0)),
            y_cm=float(data.get("y_cm", 0.0)),
        )
        if memory.pending:
            last = memory.pending[-1]
            memory.heading_deg = float(last["heading_deg"])
            memory.x_cm = float(last["x_cm"])
            memory.y_cm = float(last["y_cm"])
        elif memory.places:
            last_place = memory.places[-1]
            memory.heading_deg = last_place.heading_deg
            memory.x_cm = last_place.x_cm
            memory.y_cm = last_place.y_cm
        return memory

    def _apply_guess(self, name: str, arguments: dict[str, Any]) -> None:
        if name == "move_forward":
            distance = float(arguments.get("distance_cm", 0))
            radians = math.radians(self.heading_deg)
            self.x_cm = round(self.x_cm + distance * math.cos(radians), 2)
            self.y_cm = round(self.y_cm + distance * math.sin(radians), 2)
        elif name == "turn_left":
            self.heading_deg = round((self.heading_deg + float(arguments.get("degrees", 0))) % 360, 2)
        elif name == "turn_right":
            self.heading_deg = round((self.heading_deg - float(arguments.get("degrees", 0))) % 360, 2)

    def _open_place(self, step: dict[str, Any], world_state: WorldState) -> None:
        previous = self.current_place.id
        place = Place(
            id=previous + 1,
            heading_deg=float(step["heading_deg"]),
            x_cm=float(step["x_cm"]),
            y_cm=float(step["y_cm"]),
        )
        _copy_distances(place, world_state)
        self.places.append(place)
        self.links.append(
            Link(
                from_place=previous,
                to_place=place.id,
                command=step["command"],
                arguments=dict(step["arguments"]),
                label=step.get("label", "commanded"),
            )
        )
        self.heading_deg = place.heading_deg
        self.x_cm = place.x_cm
        self.y_cm = place.y_cm

    def _upsert_sightings(self, world_state: WorldState, seen_at: float) -> None:
        place_id = self.current_place.id
        best: dict[str, float] = {}
        for obj in world_state.vision.objects:
            kind = obj.name.lower()
            best[kind] = max(best.get(kind, 0.0), float(obj.confidence))
        for kind, confidence in best.items():
            row = next(
                (item for item in self.sightings if item.kind == kind and item.place_id == place_id),
                None,
            )
            if row is None:
                self.sightings.append(
                    Sighting(kind=kind, place_id=place_id, confidence=confidence, last_seen=seen_at)
                )
            else:
                row.confidence = confidence
                row.last_seen = seen_at


def load_memory(path: Path = DEFAULT_ROOM_PATH, real_sensors: bool = False) -> RoomMemory:
    """Load the room file only when real sensors are on. Otherwise start fresh."""
    if not real_sensors or not path.exists():
        return RoomMemory()
    return RoomMemory.from_dict(json.loads(path.read_text(encoding="utf-8")))


def save_memory(
    memory: RoomMemory,
    path: Path = DEFAULT_ROOM_PATH,
    real_sensors: bool = False,
) -> None:
    """Write the room file only when real sensors are on."""
    if not real_sensors:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(memory.to_dict(), indent=2) + "\n", encoding="utf-8")


def _copy_distances(place: Place, world_state: WorldState) -> None:
    place.front_distance_cm = world_state.front_distance_cm
    place.left_distance_cm = world_state.left_distance_cm
    place.right_distance_cm = world_state.right_distance_cm
    place.rear_distance_cm = world_state.rear_distance_cm


def _distance_text(place: Place) -> str:
    def _one(value: Optional[float]) -> str:
        return "unread" if value is None else str(value)

    return (
        f"front {_one(place.front_distance_cm)}, "
        f"left {_one(place.left_distance_cm)}, "
        f"right {_one(place.right_distance_cm)}, "
        f"rear {_one(place.rear_distance_cm)}"
    )


def _sighting_phrase(row: Sighting) -> str:
    return f"a {row.kind} at place {row.place_id}"


def _trace_phrase(entry: TraceEntry) -> str:
    status = "ok" if entry.success else "failed"
    if entry.arguments:
        detail = " ".join(f"{key}={value}" for key, value in entry.arguments.items())
        return f"{entry.command} {detail} ({status})"
    return f"{entry.command} ({status})"
