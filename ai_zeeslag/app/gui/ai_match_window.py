"""The window in which you watch two AIs play each other.

Keys: SPACE pause/resume, N new match, ESC quit.
"""
from __future__ import annotations

from typing import Callable

import pygame

from app.game_logic.game import Phase
from app.game_logic.open_functions import coordinate_label
from app.gui.player_window import AI_MOVE_DELAY_MS, PlayerWindow
from app.gui.ui_helpers import (
    COLOR_ACCENT,
    COLOR_BACKGROUND,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    BoardLayout,
    body_font,
    draw_board_labels,
    draw_text,
    title_font,
)
from app.game_logic.ai_match import AIMatch

LAYOUTS = (
    BoardLayout(origin=(50, 160), cell_size=42, gap=2),
    BoardLayout(origin=(560, 160), cell_size=42, gap=2),
)


class AIMatchWindow(PlayerWindow):
    """Reuses the main loop and board drawing of :class:`PlayerWindow`."""

    def __init__(self, match: AIMatch, send_debug: Callable | None = None, move_delay_ms:int | None = None) -> None:
        super().__init__(game=None)
        self._match = match
        self._send_match_debug = send_debug or (lambda message, player=0: None)
        self._reset_view()
        self._move_delay_ms = move_delay_ms

    def _reset_view(self) -> None:
        self._messages = ["", ""]
        self._paused = False
        self._next_move_at = 0

    def setup(self) -> None:
        super().setup()
        pygame.display.set_caption("Battleship - AI vs AI")

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._running = False
            elif event.key == pygame.K_SPACE:
                self._paused = not self._paused
            elif event.key == pygame.K_n or (
                event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                and self._match.phase is Phase.GAME_OVER
            ):
                self._match.new_match()
                self._reset_view()
                self._send_match_debug("reset")

    def update(self) -> None:
        """Let the AIs take turns, one move per delay."""
        match = self._match
        now = pygame.time.get_ticks()
        if self._paused or match.phase is not Phase.PLAYING or now < self._next_move_at:
            return

        index = match.current_player
        outcome, snapshot = match.fire()
        self._messages[index] = f"Fired at {coordinate_label(outcome.coordinate)}: {outcome.result.value}"
        self._send_match_debug(snapshot, index)
        if self._move_delay_ms:
            self._next_move_at = now + self._move_delay_ms
        else:
            self._next_move_at = now + AI_MOVE_DELAY_MS

    def draw(self) -> None:
        screen = self._screen
        match = self._match
        if self._background is not None:
            screen.blit(self._background, (0, 0))
        else:
            screen.fill(COLOR_BACKGROUND)

        if match.phase is Phase.GAME_OVER:
            header = f"AI {match.winner + 1} ({match.ais[match.winner].name}) won!"
        elif self._paused:
            header = "Paused"
        else:
            header = f"AI {match.current_player + 1} is thinking..."
        draw_text(screen, header, title_font(34), COLOR_ACCENT, (screen.get_width() // 2, 40))

        for index, (layout, ai) in enumerate(zip(LAYOUTS, match.ais)):
            left = layout.origin[0]
            center = left + layout.pixel_size // 2
            # Each AI's own fleet; the shots on it come from the other AI
            draw_text(screen, f"AI {index + 1}: {ai.name}", title_font(22), COLOR_TEXT, (center, 110))
            draw_board_labels(screen, layout, body_font(16))
            self._draw_board(layout, match.boards[index], show_ships=True)

            bottom = layout.origin[1] + layout.pixel_size
            stats = f"Shots: {match.shots[index]}  (hits: {match.hits[index]})"
            draw_text(screen, stats, body_font(19), COLOR_TEXT, (left, bottom + 25), "midleft")
            draw_text(screen, self._messages[index], body_font(19), COLOR_TEXT_DIM, (left, bottom + 50), "midleft")

        hint = "SPACE: pause   N: new match   ESC: quit"
        draw_text(screen, hint, body_font(16), COLOR_TEXT_DIM, (screen.get_width() // 2, screen.get_height() - 20))
