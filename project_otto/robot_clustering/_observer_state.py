from dataclasses import dataclass
from typing import Generic, TypeVar

from project_otto.frames import Frame
from project_otto.spatial import Position

ObserverFrame = TypeVar("ObserverFrame", bound="Frame")


@dataclass
class ObserverState(Generic[ObserverFrame]):
    """Represents the state of an observer."""

    position: Position[ObserverFrame]
