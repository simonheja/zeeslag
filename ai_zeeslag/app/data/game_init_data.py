from dataclasses import dataclass
from enum import StrEnum, Enum, auto
from app.game_logic.open_functions import (
    ShipSpec
)

class GameMode(Enum):
    HUMAN_VS_AI = auto()
    AI_VS_AI = auto()

class Available_AI(StrEnum):
    DEFAULT = "probability density"
    DUMB_PROBABILITY = "Dumber version of default probability density"
    HIT_AWARE_IDDFS = "Hit aware iterative deepening DFS"

class Difficulty(StrEnum):
    INVALID = "invalid"
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"

<<<<<<< HEAD
class USER: pass

class Available_AI(USER, StrEnum):
    DEFAULT = "probability density"
    DFBF = "MiniMax algorithm"

class Human(USER, StrEnum):
    DEFAULT = "human"

@dataclass
class Player:
    name:str
    type: USER

@dataclass
class MenuState:
    gamemode: GameMode|None = None
    ai_models: tuple[Available_AI, ...]|None = None
    selected_dificutly: Difficulty|None = None
=======
    @property
    def ai_model(self) -> Available_AI:
        return {
            Difficulty.EASY: Available_AI.HIT_AWARE_IDDFS,
            Difficulty.NORMAL: Available_AI.DUMB_PROBABILITY,
            Difficulty.HARD: Available_AI.DEFAULT,
        }.get(self, Available_AI.DEFAULT)

AI_SPECS: dict[Available_AI, str | None] = {
    Available_AI.DEFAULT: None,
    Available_AI.DUMB_PROBABILITY: "app.ai.ai_logic:DumbProbabilityAI",
    Available_AI.HIT_AWARE_IDDFS: "app.ai.uninformed_ai:HitAwareIDDFS",
}

@dataclass
class MenuState:
    selected_difficulty: Difficulty|None = None
>>>>>>> 8a7ad10c1ec781f4bdf60193f215ee654e10e417
    _ship_config: list[ShipSpec]|None = None
    ship_count:int = 0

    @property
    def ship_config(self) -> tuple[ShipSpec, ...] | None:
        if self._ship_config is None:
            return 
        else:
            return tuple(self._ship_config)

    def add_ship(self, ship:ShipSpec) -> None:
        if self._ship_config is None or self.ship_count <= 0:
            self._ship_config = []
            self.ship_count = 0

        if self.ship_count < 10:
            self._ship_config.append(ship)
            self.ship_count += 1

    def add_ships(self, ships:tuple[ShipSpec, ...]) -> None:
        for ship in ships:
            if self._ship_config is None or self.ship_count <= 0:
                self._ship_config = []
                self.ship_count = 0
    
            if self.ship_count < 10:
                self._ship_config.append(ship)
                self.ship_count += 1

    def set_ships(self, ships:tuple[ShipSpec, ...]) -> None:
        self._ship_config = list(ships)
        self.ship_count = len(ships)

    def remove_ship(self, ship_index:int = -1) -> None:
        if not (self._ship_config is None):
            if self.ship_count > 0:
                self._ship_config.pop(ship_index)
                self.ship_count -= 1
        else:
            pass # Add error handeling here

    def complete(self):
<<<<<<< HEAD
        return not (self.gamemode is None) and not (self.ship_config is None) and self.ship_count > 0
=======
        return not (self.selected_difficulty is None) and not (self.ship_config is None) and self.ship_count > 0
>>>>>>> 8a7ad10c1ec781f4bdf60193f215ee654e10e417

@dataclass
class GameSettings:
    gamemode: GameMode
    dificulty: Difficulty
<<<<<<< HEAD
    ship_config: tuple[ShipSpec, ...]
    ai_models: tuple[Available_AI, ...]|None = None
=======
    ai_model: Available_AI
    ship_config: tuple[ShipSpec, ...] | None = None
>>>>>>> 8a7ad10c1ec781f4bdf60193f215ee654e10e417
