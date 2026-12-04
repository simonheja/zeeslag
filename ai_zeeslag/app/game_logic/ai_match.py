"""Rules of an AI vs AI match. No pygame, so it can be unit tested."""
from __future__ import annotations

import random
import time
from typing import Sequence

from app.ai.ai_logic import AIView, BattleshipAI, DebugSnapshot
from app.game_logic.board import Board
from app.game_logic.game import Game, Phase
from app.game_logic.open_functions import BOARD_SIZE, FLEET, ShipSpec, ShotOutcome, ShotResult


class AIMatch:
    """Two AIs shooting at each other's randomly placed fleet.

    ``boards[i]`` holds the fleet of AI ``i``; AI ``i`` fires at ``boards[1 - i]``.
    """

    def __init__(
        self,
        ais: Sequence[BattleshipAI],
        board_size: int = BOARD_SIZE,
        fleet: Sequence[ShipSpec] = FLEET,
        allow_touching: bool = False,
        seed: int | None = None,
    ) -> None:
        if len(ais) != 2 or ais[0] is ais[1]:
            raise ValueError("Two separate AI instances are required")
        self.ais = tuple(ais)
        self._board_size = board_size
        self._fleet = tuple(fleet)
        self._allow_touching = allow_touching
        self._rng = random.Random(seed)
        self.new_match()

    def new_match(self) -> None:
        self.boards = tuple(Board(self._board_size, self._allow_touching) for _ in range(2))
        for board, ai in zip(self.boards, self.ais):
            board.place_fleet_randomly(self._fleet, self._rng)
            ai.reset(self._board_size, self._fleet)
        self.phase = Phase.PLAYING
        self.current_player = 0
        self.winner: int | None = None
        self.shots = [0, 0]
        self.hits = [0, 0]

    def fire(self) -> tuple[ShotOutcome, DebugSnapshot]:
        """Let the current AI take one shot, then pass the turn."""
        if self.phase is not Phase.PLAYING:
            raise RuntimeError("The match is over")
        index = self.current_player
        ai, target = self.ais[index], self.boards[1 - index]

        view = AIView(
            board_size=self._board_size,
            shots=target.shot_grid(),
            remaining_ship_sizes=tuple(s.size for s in target.remaining_ships()),
        )
        started = time.perf_counter()
        raw_choice = ai.choose_shot(view)
        think_time_ms = (time.perf_counter() - started) * 1000.0
        info = ai.get_debug_info()

        coordinate = Game._sanitise(raw_choice)
        illegal = coordinate is None or not target.is_valid_target(coordinate)
        if illegal:  # a faulty external AI must not crash the match
            coordinate = self._rng.choice(Game._unshot_cells(target))

        outcome = target.receive_shot(coordinate)
        ai.on_shot_result(outcome)
        self.shots[index] += 1
        self.hits[index] += outcome.result is not ShotResult.MISS

        snapshot = DebugSnapshot(
            turn_number=self.shots[index],
            ai_name=ai.name,
            outcome=outcome,
            shots=target.shot_grid(),
            remaining_ship_sizes=tuple(s.size for s in target.remaining_ships()),
            think_time_ms=think_time_ms,
            info=info,
            illegal_move=illegal,
        )

        if target.all_sunk:
            self.phase = Phase.GAME_OVER
            self.winner = index
        else:
            self.current_player = 1 - index
        return outcome, snapshot
