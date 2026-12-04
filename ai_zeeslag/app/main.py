"""Entry point.

Run from the folder that contains ``app/``::

    python -m app.main
    python -m app.main --ai my_package.my_module:MyAI
    python -m app.main --no-debug --seed 42

``python app/main.py`` works as well.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

if __package__ in (None, ""):  # started as ``python app/main.py``
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ai.ai_logic import BattleshipAI, load_ai
from app.data.game_init_data import Available_AI, Difficulty, GameMode, GameSettings
from app.game_logic.ai_match import AIMatch
from app.game_logic.game import Game
from app.gui.ai_match_window import AIMatchWindow
from app.gui.ai_window import DebugChannel
from app.gui.menu_window import MenuWindow
from app.gui.player_window import PlayerWindow

DIFFICULTY_MODELS: dict[Difficulty, Available_AI] = {
    Difficulty.EASY: Available_AI.HIT_AWARE_IDDFS,
    Difficulty.NORMAL: Available_AI.DUMB_PROBABILITY,
    Difficulty.HARD: Available_AI.DEFAULT,
}

def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Battleship: you against an AI.")
    parser.add_argument(
        "--ai",
        metavar="MODULE:CLASS",
        help="external algorithm, e.g. my_package.my_module:MyAI (default: built-in probability AI)",
    )
    parser.add_argument("--no-debug", action="store_true", help="do not open the AI debug window")
    parser.add_argument("--seed", type=int, default=None, help="seed for reproducible games")
    parser.add_argument("--turn-delay", type=int, default=None, help="the delay for each ai's turn")
    return parser.parse_args(argv)

def create_ai(model: Available_AI, seed: int | None) -> BattleshipAI:
    # DEFAULT has an empty value: None makes load_ai use the built-in AI
    return load_ai(model.value or None, seed=seed)


def run_human_vs_ai(args: argparse.Namespace, settings: GameSettings) -> None:
    # --ai on the command line overrides the difficulty choice
    if args.ai:
        ai = load_ai(args.ai, seed=args.seed)
    else:
        ai = create_ai(DIFFICULTY_MODELS[settings.difficulty], args.seed)
    game = Game(ai, fleet=settings.ship_config, seed=args.seed)

    channel = None if args.no_debug else DebugChannel(ai.name)
    if channel is not None:
        channel.start()
    try:
        PlayerWindow(game, channel.send if channel else None).run()
    finally:
        if channel is not None:
            channel.close()


def run_ai_vs_ai(args: argparse.Namespace, settings: GameSettings) -> None:
    # Different seeds, so two copies of the same model don't play identically
    seeds = [None, None] if args.seed is None else [args.seed, args.seed + 1]
    ais = [create_ai(model, seed) for model, seed in zip(settings.ai_models, seeds)]
    match = AIMatch(ais, fleet=settings.ship_config, seed=args.seed)

    names = [f"AI {number}: {ai.name}" for number, ai in enumerate(ais, start=1)]
    channel = None if args.no_debug else DebugChannel(*names)
    if channel is not None:
        channel.start()
    try:
        AIMatchWindow(match, channel.send if channel else None, move_delay_ms=args.turn_delay).run()
    finally:
        if channel is not None:
            channel.close()

def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    menu = MenuWindow().start()
    settings = menu.state
    if menu.killed or settings is None:
        return 0

    if settings.gamemode == GameMode.AI_VS_AI:
        run_ai_vs_ai(args, settings)
    else:
        run_human_vs_ai(args, settings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
