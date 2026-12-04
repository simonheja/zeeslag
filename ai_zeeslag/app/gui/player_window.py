"""The window in which the human plays against the AI."""
from __future__ import annotations

import os
from typing import Callable

import pygame

from app.ai.ai_logic import DebugMessage
from app.game_logic.board import Board
from app.game_logic.game import Game, Phase, Side
from app.game_logic.open_functions import (
    CellState,
    Coordinate,
    Orientation,
    ShotOutcome,
    ShotResult,
    coordinate_label,
    in_bounds,
    ship_cells,
)
from app.gui.ui_helpers import (
    COLOR_ACCENT,
    COLOR_HIT,
    COLOR_INVALID,
    COLOR_MISS,
    COLOR_SHIP,
    COLOR_SUNK,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    COLOR_VALID,
    COLOR_WATER,
    COLOR_WATER_HOVER,
    COLOR_BACKGROUND,
    PLAYER_WINDOW_SIZE,
    WINDOW_MARGIN,
    BoardLayout,
    Button,
    body_font,
    draw_board_labels,
    draw_cross,
    draw_panel,
    draw_text,
    load_background,
    title_font,
    wrap_text,
)

FPS: int = 60
AI_MOVE_DELAY_MS: int = 700

BIG_LAYOUT = BoardLayout(origin=(50, 130), cell_size=48, gap=2)  # 500 px: main board
SMALL_LAYOUT = BoardLayout(origin=(620, 170), cell_size=28, gap=2)  # 300 px: own fleet
PANEL_RECT = pygame.Rect(580, 100, 420, 560)

DebugSender = Callable[[DebugMessage], None]


def describe_outcome(outcome: ShotOutcome, shooter: Side) -> str:
    """Short sentence about a shot, from the human's point of view."""
    if outcome.result is ShotResult.MISS:
        return "miss"
    if outcome.result is ShotResult.HIT:
        return "hit!"
    name = outcome.sunk_ship.name if outcome.sunk_ship else "ship"
    return f"you sunk the enemy {name}!" if shooter is Side.HUMAN else f"the AI sunk your {name}!"


class PlayerWindow:
    """Placement screen, battle screen and result screen in one pygame window.

    Args:
        game: The game to play.
        send_debug: Optional callback that receives every AI move (for the
            separate AI debug window).
    """

    REF_SIZE = PLAYER_WINDOW_SIZE

    def __init__(self, game: Game, send_debug: DebugSender | None = None) -> None:
        self._game = game

        # 'lambda message: None' creates an anonymous micro function that always retruns None when it is called
        # allows the user to submit their own function, otherwise prevent the code from crashing
        self._send_debug = send_debug or (lambda message: None)
        self._screen: pygame.Surface
        self._raw_background: pygame.Surface | None = None
        self._scaled_bg_cache: dict[tuple[int, int], pygame.Surface] = {}
        self._running = False

        self._orientation = Orientation.HORIZONTAL
        self._dragging = False
        self._ai_move_at = 0
        self._human_message = ""
        self._ai_message = ""

        self._buttons: dict[str, Button] = {
            "rotate": Button(pygame.Rect(600, 470, 190, 44), "Rotate (R)", enabled=True, visible=True),
            "random": Button(pygame.Rect(810, 470, 190, 44), "Random", enabled=True, visible=True),
            "reset": Button(pygame.Rect(600, 522, 190, 44), "Reset", enabled=True, visible=True),
            "start": Button(pygame.Rect(600, 584, 400, 56), "Start battle", enabled=True, visible=True),
            "new_game": Button(pygame.Rect(600, 600, 190, 44), "New game", enabled=True, visible=True),
        }

    # ------------------------------------------------------------------ #
    # Main loop
    # ------------------------------------------------------------------ #
    def run(self) -> None:
        self.setup()
        clock = pygame.time.Clock()
        self._running = True
        while self._running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.draw()
            pygame.display.flip()
            clock.tick(FPS)
        pygame.quit()

    def setup(self) -> None:
        """Create the pygame window."""
        os.environ.setdefault("SDL_VIDEO_WINDOW_POS", f"{WINDOW_MARGIN},40")
        pygame.init()
        title_font.cache_clear()   # fonts cached before the menu's pygame.quit() are invalid
        body_font.cache_clear()
        self._screen = pygame.display.set_mode(PLAYER_WINDOW_SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("Battleship - you vs the AI")
        self._raw_background = load_background(PLAYER_WINDOW_SIZE)
        self._scaled_bg_cache.clear()

    @staticmethod
    def _scale_factor(width: int, height: int, ref: tuple[int, int]) -> float:
        raw = min(width / ref[0], height / ref[1])
        return max(0.65, min(2.0, raw))

    @staticmethod
    def _font(factory, base_size: int, scale: float) -> pygame.font.Font:
        return factory(max(10, round(base_size * scale)))

    def _get_background(self, size: tuple[int, int]) -> pygame.Surface | None:
        if self._raw_background is None:
            return None
        if self._raw_background.get_size() == size:
            return self._raw_background
        cached = self._scaled_bg_cache.get(size)
        if cached is None:
            cached = pygame.transform.smoothscale(self._raw_background, size)
            self._scaled_bg_cache[size] = cached
        return cached

    def _compute_layout(self, width: int, height: int) -> tuple[float, BoardLayout, pygame.Rect, BoardLayout]:
        s = self._scale_factor(width, height, self.REF_SIZE)
        margin_x = round(50 * s)
        top_offset = round(130 * s)
        panel_gap = round(30 * s)
        bottom_reserve = round(75 * s)

        panel_width = max(round(240 * s), round(width * 0.42))
        avail_w = max(round(180 * s), width - panel_width - margin_x - panel_gap - round(20 * s))
        avail_h = max(round(180 * s), height - top_offset - bottom_reserve)

        grid_size = 10
        gap = max(1, round(2 * s))
        board_px = min(avail_w, avail_h)
        cell_size = max(14, (board_px - gap * (grid_size - 1)) // grid_size)

        main_layout = BoardLayout(origin=(margin_x, top_offset), cell_size=cell_size, gap=gap)
        panel_x = main_layout.origin[0] + main_layout.pixel_size + panel_gap
        panel_top = round(100 * s)
        panel_height = max(round(320 * s), height - panel_top - round(20 * s))
        panel_rect = pygame.Rect(panel_x, panel_top, max(round(220 * s), width - panel_x - round(20 * s)), panel_height)

        mini_cell = max(10, round(28 * s))
        mini_gap = max(1, round(2 * s))
        mini_px = mini_cell * grid_size + mini_gap * (grid_size - 1)
        mini_layout = BoardLayout(
            origin=(panel_rect.centerx - mini_px // 2, panel_rect.top + round(70 * s)),
            cell_size=mini_cell,
            gap=mini_gap,
        )

        self._position_buttons(panel_rect, s)
        return s, main_layout, panel_rect, mini_layout

    def _position_buttons(self, panel_rect: pygame.Rect, s: float) -> None:
        pad_x = round(20 * s)
        inner_x = panel_rect.left + pad_x
        inner_w = max(round(140 * s), panel_rect.width - pad_x * 2)
        gap_x = round(20 * s)
        half_w = (inner_w - gap_x) // 2

        btn_h = round(44 * s)
        start_h = round(56 * s)
        start_y = panel_rect.bottom - start_h - round(16 * s)
        row2_y = start_y - btn_h - round(18 * s)
        row1_y = row2_y - btn_h - round(8 * s)

        self._buttons["rotate"].rect = pygame.Rect(inner_x, row1_y, half_w, btn_h)
        self._buttons["random"].rect = pygame.Rect(inner_x + half_w + gap_x, row1_y, half_w, btn_h)
        self._buttons["reset"].rect = pygame.Rect(inner_x, row2_y, half_w, btn_h)
        self._buttons["start"].rect = pygame.Rect(inner_x, start_y, inner_w, start_h)
        self._buttons["new_game"].rect = pygame.Rect(
            inner_x,
            panel_rect.bottom - btn_h - round(16 * s),
            inner_w,
            btn_h,
        )

    # ------------------------------------------------------------------ #
    # Events
    # ------------------------------------------------------------------ #
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._running = False
        elif event.type == pygame.VIDEORESIZE:
            width = max(560, event.w)
            height = max(440, event.h)
            self._screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._running = False
        else:
            width, height = self._screen.get_size()
            _, main_layout, _, _ = self._compute_layout(width, height)
            if self._game.phase is Phase.PLACEMENT:
                self._handle_placement_event(event, main_layout)
            else:
                self._handle_battle_event(event, main_layout)

    def _handle_placement_event(self, event: pygame.event.Event, main_layout: BoardLayout) -> None:
        game = self._game
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self._orientation = self._orientation.toggled()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._orientation = self._orientation.toggled()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._refresh_buttons()
            if self._buttons["rotate"].contains(event.pos):
                self._orientation = self._orientation.toggled()
            elif self._buttons["random"].contains(event.pos):
                game.randomize_human_fleet()
            elif self._buttons["reset"].contains(event.pos):
                game.clear_human_fleet()
            elif self._buttons["start"].contains(event.pos):
                self._begin_battle()
            elif game.next_ship_to_place is not None:
                self._dragging = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._dragging:
            self._dragging = False
            target = main_layout.coordinate_at(event.pos)
            if target is not None:
                game.place_human_ship(target, self._orientation)

    def _handle_battle_event(self, event: pygame.event.Event, main_layout: BoardLayout) -> None:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self._buttons["new_game"].contains(event.pos):
            self._start_new_game()
            return
        game = self._game
        if game.phase is Phase.PLAYING and game.current_turn is Side.HUMAN:
            target = main_layout.coordinate_at(event.pos)
            if target is not None and game.ai_board.is_valid_target(target):
                self._fire_at(target)

    # ------------------------------------------------------------------ #
    # Game actions
    # ------------------------------------------------------------------ #
    def _begin_battle(self) -> None:
        self._game.start_battle()
        self._human_message = "Battle started - fire at the enemy waters!"
        self._ai_message = ""
        self._send_debug("reset")

    def _start_new_game(self) -> None:
        self._game.new_game()
        self._dragging = False
        self._human_message = self._ai_message = ""
        self._send_debug("reset")

    def _fire_at(self, target: Coordinate) -> None:
        outcome = self._game.human_fire(target)
        self._human_message = f"You fired at {coordinate_label(target)}: {describe_outcome(outcome, Side.HUMAN)}"
        self._ai_message = ""
        if self._game.phase is Phase.PLAYING:
            self._ai_move_at = pygame.time.get_ticks() + AI_MOVE_DELAY_MS

    def update(self) -> None:
        """Let the AI move once its (cosmetic) thinking delay has passed."""
        game = self._game
        if game.phase is Phase.PLAYING and game.current_turn is Side.AI:
            if pygame.time.get_ticks() >= self._ai_move_at:
                outcome, snapshot = game.ai_fire()
                label = coordinate_label(outcome.coordinate)
                self._ai_message = f"AI fired at {label}: {describe_outcome(outcome, Side.AI)}"
                self._send_debug(snapshot)

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #
    def draw(self) -> None:
        width, height = self._screen.get_size()
        bg = self._get_background((width, height))
        if bg is not None:
            self._screen.blit(bg, (0, 0))
        else:
            self._screen.fill(COLOR_BACKGROUND)

        s, main_layout, panel_rect, mini_layout = self._compute_layout(width, height)
        self._refresh_buttons()
        mouse = pygame.mouse.get_pos()

        if self._game.phase is Phase.PLACEMENT:
            self._draw_placement(mouse, main_layout, panel_rect, s)
        else:
            self._draw_battle(mouse, main_layout, panel_rect, mini_layout, s)

    def _refresh_buttons(self) -> None:
        game = self._game
        placing = game.phase is Phase.PLACEMENT
        self._buttons["reset"].enabled = bool(game.human_board.ships)
        self._buttons["start"].enabled = placing and game.next_ship_to_place is None
        self._buttons["new_game"].label = "Play again" if game.phase is Phase.GAME_OVER else "New game"

    # ---- placement ---------------------------------------------------- #
    def _draw_placement(
        self,
        mouse: tuple[int, int],
        main_layout: BoardLayout,
        panel_rect: pygame.Rect,
        s: float,
    ) -> None:
        screen = self._screen
        game = self._game
        board_center_x = main_layout.origin[0] + main_layout.pixel_size // 2

        draw_text(screen, "Place your fleet", self._font(title_font, 40, s), COLOR_ACCENT, (board_center_x, round(50 * s)))
        draw_text(screen, "Your waters", self._font(title_font, 24, s), COLOR_TEXT, (board_center_x, round(100 * s)))

        draw_board_labels(screen, main_layout, self._font(body_font, 16, s))
        self._draw_board(main_layout, game.human_board, show_ships=True, s=s)
        if self._dragging:
            self._draw_drag_preview(mouse, main_layout, s)

        draw_panel(screen, panel_rect)
        pad_x = round(20 * s)
        inner_x = panel_rect.left + pad_x
        draw_text(
            screen,
            "Your fleet",
            self._font(title_font, 26, s),
            COLOR_TEXT,
            (panel_rect.centerx, panel_rect.top + round(25 * s)),
        )

        placed = len(game.human_board.ships)
        step_px = round(24 * s)
        sq_size = round(20 * s)
        row_step = round(36 * s)
        fleet_start_y = panel_rect.top + round(75 * s)
        for index, spec in enumerate(game.fleet):
            y = fleet_start_y + index * row_step
            for step in range(spec.size):
                square = pygame.Rect(inner_x + step * step_px, y - sq_size // 2, sq_size, sq_size)
                color = COLOR_SHIP if index < placed else COLOR_WATER_HOVER
                pygame.draw.rect(screen, color, square, border_radius=max(2, round(3 * s)))
            label_color = COLOR_TEXT_DIM if index < placed else COLOR_TEXT
            suffix = "  placed" if index < placed else ("  <- next" if index == placed else "")
            draw_text(
                screen,
                spec.name + suffix,
                self._font(body_font, 20, s),
                label_color,
                (inner_x + 6 * step_px + round(15 * s), y),
                "midleft",
            )

        info_y = fleet_start_y + len(game.fleet) * row_step + round(14 * s)
        instr_font = self._font(body_font, 17, s)
        wrap_w = max(round(120 * s), panel_rect.width - pad_x * 2)
        instructions = [
            "Press on the board and drag to position the next ship,",
            "release to drop it. Right-click or press R to rotate.",
            "Ships may not touch each other (not even diagonally).",
        ]
        for line in instructions:
            for wline in wrap_text(line, instr_font, wrap_w):
                draw_text(screen, wline, instr_font, COLOR_TEXT_DIM, (inner_x, info_y), "midleft")
                info_y += round(22 * s)

        orient_y = max(info_y + round(10 * s), self._buttons["rotate"].rect.top - round(24 * s))
        draw_text(
            screen,
            f"Orientation: {self._orientation.value}",
            self._font(body_font, 18, s),
            COLOR_ACCENT,
            (inner_x, orient_y),
            "midleft",
        )

        for name in ("rotate", "random", "reset", "start"):
            self._buttons[name].draw(screen, mouse)

    def _draw_drag_preview(self, mouse: tuple[int, int], main_layout: BoardLayout, s: float) -> None:
        spec = self._game.next_ship_to_place
        if spec is None:
            return
        radius = max(2, round(4 * s))
        target = main_layout.coordinate_at(mouse)
        if target is not None:
            valid = self._game.can_place_human_ship(target, self._orientation)
            color = COLOR_VALID if valid else COLOR_INVALID
            for cell in ship_cells(target, spec.size, self._orientation):
                if in_bounds(cell):
                    pygame.draw.rect(self._screen, color, main_layout.cell_rect(cell), border_radius=radius)
        else:
            offset = round(20 * s)
            rect = pygame.Rect(0, 0, main_layout.cell_size, main_layout.cell_size)
            for step in range(spec.size):
                if self._orientation is Orientation.HORIZONTAL:
                    rect.topleft = (mouse[0] - offset + step * main_layout.pitch, mouse[1] - offset)
                else:
                    rect.topleft = (mouse[0] - offset, mouse[1] - offset + step * main_layout.pitch)
                pygame.draw.rect(self._screen, COLOR_SHIP, rect, border_radius=radius)

    # ---- battle ------------------------------------------------------- #
    def _draw_battle(
        self,
        mouse: tuple[int, int],
        main_layout: BoardLayout,
        panel_rect: pygame.Rect,
        mini_layout: BoardLayout,
        s: float,
    ) -> None:
        screen = self._screen
        game = self._game
        playing = game.phase is Phase.PLAYING

        if game.phase is Phase.GAME_OVER:
            won = game.winner is Side.HUMAN
            header = "You won!" if won else "The AI won"
            header_color = COLOR_ACCENT if won else COLOR_HIT
        elif game.current_turn is Side.HUMAN:
            header, header_color = "Your turn - fire at the enemy waters", COLOR_TEXT
        else:
            header, header_color = "The AI is thinking...", COLOR_TEXT_DIM

        board_center_x = main_layout.origin[0] + main_layout.pixel_size // 2
        draw_text(screen, header, self._font(title_font, 34, s), header_color, (board_center_x, round(40 * s)))
        draw_text(screen, "Enemy waters", self._font(title_font, 22, s), COLOR_TEXT, (board_center_x, round(90 * s)))

        hover: Coordinate | None = None
        if playing and game.current_turn is Side.HUMAN:
            candidate = main_layout.coordinate_at(mouse)
            if candidate is not None and game.ai_board.is_valid_target(candidate):
                hover = candidate
        draw_board_labels(screen, main_layout, self._font(body_font, 16, s))
        self._draw_board(main_layout, game.ai_board, show_ships=not playing, hover=hover, s=s)

        msg_y = main_layout.origin[1] + main_layout.pixel_size + round(25 * s)
        msg_font = self._font(body_font, 20, s)
        draw_text(screen, self._human_message, msg_font, COLOR_TEXT, (main_layout.origin[0], msg_y), "midleft")
        draw_text(screen, self._ai_message, msg_font, COLOR_TEXT_DIM, (main_layout.origin[0], msg_y + round(27 * s)), "midleft")

        draw_panel(screen, panel_rect)
        draw_text(
            screen,
            "Your fleet",
            self._font(title_font, 22, s),
            COLOR_TEXT,
            (panel_rect.centerx, panel_rect.top + round(30 * s)),
        )
        draw_board_labels(screen, mini_layout, self._font(body_font, 12, s))
        self._draw_board(mini_layout, game.human_board, show_ships=True, s=s)

        enemy_left = [spec.size for spec in game.ai_board.remaining_ships()]
        own_left = [spec.size for spec in game.human_board.remaining_ships()]
        stats = [
            f"Your shots: {game.shots_fired(Side.HUMAN)}  (hits: {game.hits_landed(Side.HUMAN)})",
            f"AI shots: {game.shots_fired(Side.AI)}  (hits: {game.hits_landed(Side.AI)})",
            f"Enemy ships afloat: {len(enemy_left)}  {enemy_left}",
            f"Your ships afloat: {len(own_left)}  {own_left}",
        ]
        stats_font = self._font(body_font, 19, s)
        stats_y = mini_layout.origin[1] + mini_layout.pixel_size + round(25 * s)
        inner_x = panel_rect.left + round(20 * s)
        for index, line in enumerate(stats):
            draw_text(screen, line, stats_font, COLOR_TEXT, (inner_x, stats_y + index * round(24 * s)), "midleft")
        self._buttons["new_game"].draw(screen, mouse)

    # ---- board -------------------------------------------------------- #
    def _draw_board(
        self,
        layout: BoardLayout,
        board: Board,
        show_ships: bool,
        s: float,
        hover: Coordinate | None = None,
    ) -> None:
        radius = max(2, round(4 * s))
        miss_r = max(2, round(layout.cell_size * 0.125))
        cross_w = max(1, round(3 * s)) if layout.cell_size > round(30 * s) else max(1, round(2 * s))

        for row in range(layout.size):
            for column in range(layout.size):
                coordinate = (row, column)
                rect = layout.cell_rect(coordinate)
                state = board.shot_state(coordinate)

                color = COLOR_WATER
                if show_ships and board.ship_at(coordinate) is not None:
                    color = COLOR_SHIP
                if hover == coordinate:
                    color = COLOR_WATER_HOVER
                if state is CellState.HIT:
                    color = COLOR_HIT
                elif state is CellState.SUNK:
                    color = COLOR_SUNK
                pygame.draw.rect(self._screen, color, rect, border_radius=radius)

                if state is CellState.MISS:
                    pygame.draw.circle(self._screen, COLOR_MISS, rect.center, miss_r)
                elif state in (CellState.HIT, CellState.SUNK):
                    draw_cross(self._screen, rect, COLOR_TEXT, cross_w)
