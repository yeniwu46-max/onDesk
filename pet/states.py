"""Pet behavior state machine."""

from __future__ import annotations

from enum import Enum, auto


class PetMode(Enum):
    IDLE = auto()
    WALK = auto()
    DRAG = auto()
    FALL = auto()
    SIT = auto()


class PetStateMachine:
    """Maps high-level modes to sprite state names."""

    WALK_STATES = {
        1: "walk_right",
        -1: "walk_left",
    }

    def __init__(self) -> None:
        self.mode = PetMode.IDLE
        self.walk_direction = 1
        self.walking_enabled = True
        self._sprite_state = "idle"

    @property
    def sprite_state(self) -> str:
        return self._sprite_state

    def to_idle(self) -> str:
        self.mode = PetMode.IDLE
        self._sprite_state = "idle"
        return self._sprite_state

    def to_walk(self, direction: int) -> str:
        self.mode = PetMode.WALK
        self.walk_direction = 1 if direction >= 0 else -1
        self._sprite_state = self.WALK_STATES[self.walk_direction]
        return self._sprite_state

    def to_drag(self) -> str:
        self.mode = PetMode.DRAG
        self._sprite_state = "drag"
        return self._sprite_state

    def to_fall(self) -> str:
        self.mode = PetMode.FALL
        self._sprite_state = "fall"
        return self._sprite_state

    def to_sit(self) -> str:
        self.mode = PetMode.SIT
        self._sprite_state = "sit"
        return self._sprite_state

    def on_walk_finished(self) -> str:
        return self.to_idle()

    def on_fall_finished(self) -> str:
        return self.to_idle()
