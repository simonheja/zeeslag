"""Separate debug window that visualises what the AI is thinking.

The window runs in its own process (pygame can only drive one window per
process reliably). The game sends it :class:`DebugSnapshot` objects through a
multiprocessing queue, so the player window never blocks on debugging.

Keys: LEFT/RIGHT browse earlier AI moves, END jumps back to the latest move,
N toggles the numbers in the heat map.
"""
from __future__ import annotations

import multiprocessing
import os
import queue as std_queue
from multiprocessing.queues import Queue as MPQueue

import pygame

from app.ai.ai_logic import DebugMessage, DebugSnapshot
from app.game_logic.open_functions import CellState, Coordinate, ShotResult, coordinate_label
from app.gui.ui_helpers import (
    COLOR_ACCENT,
    COLOR_HIT,
    COLOR_MISS,
    COLOR_SUNK,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    DEBUG_WINDOW_SIZE,
    PLAYER_WINDOW_SIZE,
    WINDOW_MARGIN,
    BoardLayout,
    Color,
    body_font,
    draw_board_labels,
    draw_cross,
    draw_panel,
    draw_text,
    mono_font,
    title_font,
    wrap_text,
)

FPS: int = 30
BOARD_SIZE: int = BoardLayout(origin=(0, 0), cell_size=1, gap=0).size
MIN_FONT_SIZE: int = 9

# Colour stops of the heat map: (value, colour).
HEAT_STOPS: list[tuple[float, Color]] = [
    (0.0, (22, 32, 66)),
    (0.35, (36, 104, 150)),
    (0.7, (236, 196, 64)),
    (1.0, (250, 84, 44)),
]


def heat_color(value: float) -> Color:
    """Map a 0..1 confidence to a colour."""
    value = max(0.0, min(1.0, value))
    for (low, low_color), (high, high_color) in zip(HEAT_STOPS, HEAT_STOPS[1:]):
        if value <= high:
            t = (value - low) / (high - low)
            return (
                int(low_color[0] + (high_color[0] - low_color[0]) * t),
                int(low_color[1] + (high_color[1] - low_color[1]) * t),
                int(low_color[2] + (high_color[2] - low_color[2]) * t),
            )
    return HEAT_STOPS[-1][1]


class AIHistory:
    """Name and received snapshots of a single AI."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.snapshots: list[DebugSnapshot] = []


class DebugWindow:
    """Shows the confidence matrix and reasoning of each AI for each of its moves."""

    def __init__(self, messages: "MPQueue", ai_names: Sequence[str]) -> None:
        self._messages = messages
        self._players = [AIHistory(name) for name in ai_names]
        self._selected: int | None = None  # move index, None = follow the latest
        self._show_numbers = True
        self._running = False
        self._screen: pygame.Surface
        self._cursor_y = 0
        self._panel = pygame.Rect(0, 0, 0, 0)
        self._scale = 1.0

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
            self.poll_messages()
            self.draw()
            pygame.display.flip()
            clock.tick(FPS)
        pygame.quit()

    def setup(self) -> None:
        pygame.display.init()
        size = self._initial_size()
        pygame.init()
        self._screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        title = " vs ".join(player.name for player in self._players)
        pygame.display.set_caption(f"AI debug - {title}")

    def _initial_size(self) -> tuple[int, int]:
        """Preferred size, limited to the screen. Places the window if it fits."""
        width, height = DEBUG_WINDOW_SIZE
        width *= len(self._players)
        try:
            desktop_width, desktop_height = pygame.display.get_desktop_sizes()[0]
        except (pygame.error, IndexError, AttributeError):
            return width, height
        width = min(width, int(desktop_width * 0.95))
        height = min(height, int(desktop_height * 0.9))
        x = WINDOW_MARGIN + PLAYER_WINDOW_SIZE[0] + WINDOW_MARGIN
        if desktop_width >= x + width + WINDOW_MARGIN:
            os.environ["SDL_VIDEO_WINDOW_POS"] = f"{x},40"
        return width, height

    # ------------------------------------------------------------------ #
    # Input
    # ------------------------------------------------------------------ #
    def poll_messages(self) -> None:
        while True:
            try:
                item = self._messages.get_nowait()
            except std_queue.Empty:
                return
            except (EOFError, OSError):
                self._running = False
                return
            if item == "quit":
                self._running = False
                continue
            player, message = item
            if isinstance(message, DebugSnapshot):
                self._players[player].snapshots.append(message)
            elif message == "reset":
                for history in self._players:
                    history.snapshots.clear()
                self._selected = None
            elif message == "quit":
                self._running = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._running = False
        elif event.type == pygame.KEYDOWN:
            last = max(len(player.snapshots) for player in self._players) - 1
            current = last if self._selected is None else self._selected
            if event.key == pygame.K_LEFT and last >= 0:
                self._selected = max(0, current - 1)
            elif event.key == pygame.K_RIGHT and last >= 0:
                self._selected = None if current + 1 >= last else current + 1
            elif event.key == pygame.K_END:
                self._selected = None
            elif event.key == pygame.K_n:
                self._show_numbers = not self._show_numbers
            elif event.key == pygame.K_ESCAPE:
                self._running = False

    def _position(self, history: AIHistory) -> int | None:
        """Index of the snapshot to show for this AI."""
        if not history.snapshots:
            return None
        last = len(history.snapshots) - 1
        return last if self._selected is None else min(self._selected, last)

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #
    def _font_size(self, base: float) -> int:
        return max(MIN_FONT_SIZE, round(base * self._scale))

    def draw(self) -> None:
        # Fetch the surface every frame: it changes when the window is resized
        screen = self._screen = pygame.display.get_surface()
        screen.fill((14, 20, 32))
        width, height = screen.get_size()
        footer = max(18, int(height * 0.035))
        column_width = width / len(self._players)

        for index, history in enumerate(self._players):
            area = pygame.Rect(int(index * column_width), 0, int(column_width), height - footer)
            screen.set_clip(area)
            self._draw_player(area, history)
            screen.set_clip(None)
            if index:
                pygame.draw.line(screen, COLOR_TEXT_DIM, area.topleft, area.bottomleft)

        hint = "LEFT/RIGHT: browse moves   END: latest   N: numbers on/off"
        size = max(MIN_FONT_SIZE, min(int(footer * 0.7), int(width / 40)))
        draw_text(screen, hint, body_font(size), COLOR_TEXT_DIM, (width // 2, height - footer // 2))

    def _draw_player(self, area: pygame.Rect, history: AIHistory) -> None:
        position = self._position(history)
        snapshot = None if position is None else history.snapshots[position]

        # Wide column: panel right of the board. Narrow column: panel below it.
        if area.width >= area.height:
            board = pygame.Rect(area.left, area.top, int(area.width * 0.62), area.height)
            panel = pygame.Rect(board.right, int(area.height * 0.03), int(area.width * 0.36), int(area.height * 0.94))
        else:
            board = pygame.Rect(area.left, area.top, area.width, int(area.height * 0.66))
            panel = pygame.Rect(area.left + int(area.width * 0.03), board.bottom, int(area.width * 0.94), int(area.height * 0.33))

        # 530 x 730 is the reference size of the board section
        self._scale = min(board.width / 530, board.height / 730)

        # Largest grid that fits, leaving room for title, labels and legend
        gap = max(1, round(2 * self._scale))
        available = min(board.width * 0.84, board.height * 0.68)
        cell = max(4, int((available - gap * (BOARD_SIZE - 1)) / BOARD_SIZE))
        grid = cell * BOARD_SIZE + gap * (BOARD_SIZE - 1)
        layout = BoardLayout(
            origin=(board.left + (board.width - grid) // 2, board.top + int(board.height * 0.17)),
            cell_size=cell,
            gap=gap,
        )

        screen = self._screen
        left = layout.origin[0]
        for text, font, color, y in (
            ("AI debug", title_font(self._font_size(36)), COLOR_ACCENT, 0.04),
            (history.name, body_font(self._font_size(20)), COLOR_TEXT_DIM, 0.085),
            ("Confidence matrix", title_font(self._font_size(20)), COLOR_TEXT, 0.118),
        ):
            draw_text(screen, text, font, color, (left, board.top + int(board.height * y)), "midleft")

        draw_board_labels(screen, layout, body_font(self._font_size(15)))
        self._draw_heatmap(layout, snapshot)
        self._draw_legend(layout, board)
        self._draw_side_panel(panel, history, position)

    def _draw_heatmap(self, layout: BoardLayout, snapshot: DebugSnapshot | None) -> None:
        screen = self._screen
        confidence = snapshot.info.confidence if snapshot and snapshot.info else None
        peak = max((max(row) for row in confidence), default=0.0) if confidence else 0.0
        number_font = mono_font(max(7, int(layout.cell_size * 0.32)))
        radius = max(1, layout.cell_size // 10)
        line = max(1, layout.cell_size // 20)

        for row in range(layout.size):
            for column in range(layout.size):
                rect = layout.cell_rect((row, column))
                state = snapshot.shots[row][column] if snapshot else CellState.UNKNOWN
                if state is CellState.UNKNOWN:
                    value = confidence[row][column] / peak if confidence and peak > 0 else 0.0
                    pygame.draw.rect(screen, heat_color(value), rect, border_radius=radius)
                    if self._show_numbers and confidence and value > 0 and layout.cell_size >= 22:
                        text_color = (10, 14, 24) if value > 0.55 else COLOR_TEXT
                        draw_text(screen, str(round(value * 100)), number_font, text_color, rect.center)
                elif state is CellState.MISS:
                    pygame.draw.rect(screen, (46, 54, 70), rect, border_radius=radius)
                    pygame.draw.circle(screen, COLOR_MISS, rect.center, max(2, layout.cell_size // 10))
                else:
                    pygame.draw.rect(screen, COLOR_SUNK if state is CellState.SUNK else COLOR_HIT, rect, border_radius=radius)
                    draw_cross(screen, rect, COLOR_TEXT, line)

        if snapshot is not None:  # outline the cell the AI fired at
            outline = layout.cell_rect(snapshot.outcome.coordinate).inflate(line * 2, line * 2)
            pygame.draw.rect(screen, (255, 255, 255), outline, line + 1, border_radius=radius)

    def _draw_legend(self, layout: BoardLayout, board: pygame.Rect) -> None:
        screen = self._screen
        font = body_font(self._font_size(14))
        bar = pygame.Rect(
            layout.origin[0],
            layout.origin[1] + layout.pixel_size + int(board.height * 0.025),
            layout.pixel_size,
            max(4, int(board.height * 0.018)),
        )
        for x in range(bar.width):
            color = heat_color(x / max(1, bar.width - 1))
            pygame.draw.line(screen, color, (bar.left + x, bar.top), (bar.left + x, bar.bottom))

        text_y = bar.bottom + int(board.height * 0.022)
        draw_text(screen, "0", font, COLOR_TEXT_DIM, (bar.left, text_y), "midleft")
        draw_text(screen, "relative confidence (100 = best cell)", font, COLOR_TEXT_DIM, (bar.centerx, text_y))
        draw_text(screen, "100", font, COLOR_TEXT_DIM, (bar.right, text_y), "midright")

        box = max(5, int(board.height * 0.018))
        key_y = text_y + int(board.height * 0.025)
        keys = [("hit", COLOR_HIT, 0), ("sunk", COLOR_SUNK, 0), ("miss", (46, 54, 70), 0), ("last shot", (255, 255, 255), 2)]
        for index, (label, color, border) in enumerate(keys):
            x = bar.left + int(bar.width * index * 0.22)
            pygame.draw.rect(screen, color, pygame.Rect(x, key_y, box, box), border, border_radius=3)
            draw_text(screen, label, font, COLOR_TEXT_DIM, (x + int(box * 1.4), key_y + box // 2), "midleft")

    # ---- side panel --------------------------------------------------- #
    def _write(self, text: str, color: Color = COLOR_TEXT, size: int = 17) -> None:
        """Write one line (wrapped) in the side panel and advance the cursor."""
        font_size = self._font_size(size)
        font = body_font(font_size)
        margin = int(self._panel.width * 0.05)
        for line in wrap_text(text, font, self._panel.width - 2 * margin):
            if self._cursor_y > self._panel.bottom - font_size:
                return
            draw_text(self._screen, line, font, color, (self._panel.left + margin, self._cursor_y), "midleft")
            self._cursor_y += int(font_size * 1.3)

    def _heading(self, text: str) -> None:
        self._cursor_y += self._font_size(8)
        self._write(text, COLOR_ACCENT, 18)

    def _draw_side_panel(self, panel: pygame.Rect, history: AIHistory, position: int | None) -> None:
        self._panel = panel
        draw_panel(self._screen, panel, 230)
        self._cursor_y = panel.top + self._font_size(20)

        if position is None:
            self._write("Waiting for the AI's first move...", COLOR_TEXT_DIM)
            return

        snapshot = history.snapshots[position]
        browsing = "" if self._selected is None else "  (browsing)"
        self._write(f"Move {snapshot.turn_number}  -  {position + 1}/{len(history.snapshots)}{browsing}", COLOR_TEXT, 18)

        outcome = snapshot.outcome
        result_color = COLOR_MISS if outcome.result is ShotResult.MISS else COLOR_HIT
        self._write(f"Shot: {coordinate_label(outcome.coordinate)} -> {outcome.result.value.upper()}", result_color, 18)
        if outcome.sunk_ship is not None:
            self._write(f"Sunk the {outcome.sunk_ship.name} ({outcome.sunk_ship.size})", COLOR_HIT)
        if snapshot.illegal_move:
            self._write("AI returned an ILLEGAL cell; a random cell was used.", COLOR_HIT)
        self._write(f"Think time: {snapshot.think_time_ms:.2f} ms", COLOR_TEXT_DIM)
        self._write(f"Ships left to find: {list(snapshot.remaining_ship_sizes)}", COLOR_TEXT_DIM)

        info = snapshot.info
        if info is None:
            self._heading("No debug info")
            self._write("This AI does not implement get_debug_info().", COLOR_TEXT_DIM)
            return

        self._heading("Mode")
        self._write(info.mode or "-", COLOR_TEXT)
        if info.stats:
            self._heading("Stats")
            for key, value in info.stats.items():
                self._write(f"{key}: {value}", COLOR_TEXT_DIM)
        if info.notes:
            self._heading("Notes")
            for note in info.notes:
                self._write(note, COLOR_TEXT_DIM)

        self._heading("Top candidates (before the shot)")
        for rank, (coordinate, share) in enumerate(self._top_candidates(snapshot), start=1):
            self._write(f"{rank}. {coordinate_label(coordinate)}   {share:.0%}", COLOR_TEXT_DIM)

        self._heading("Recent moves")
        for past in reversed(history.snapshots[max(0, position - 5):position + 1]):
            self._write(
                f"#{past.turn_number}  {coordinate_label(past.outcome.coordinate)}  {past.outcome.result.value}",
                COLOR_TEXT_DIM,
            )

    @staticmethod
    def _top_candidates(snapshot: DebugSnapshot, count: int = 4) -> list[tuple[Coordinate, float]]:
        """Best cells according to the confidence matrix, as a share of its maximum."""
        info = snapshot.info
        if info is None:
            return []
        peak = max((max(row) for row in info.confidence), default=0.0)
        if peak <= 0:
            return []
        cells = [
            ((row, column), value / peak)
            for row, values in enumerate(info.confidence)
            for column, value in enumerate(values)
            if value > 0
        ]
        cells.sort(key=lambda item: item[1], reverse=True)
        return cells[:count]


def run_ai_window(messages: "MPQueue", ai_names: Sequence[str] = ("AI",)) -> None:
    """Entry point of the debug process."""
    DebugWindow(messages, ai_names).run()


class DebugChannel:
    """Starts the debug window in a separate process and feeds it messages."""

    def __init__(self, *ai_names: str) -> None:
        """Pass one name per AI: one for Human vs AI, two for AI vs AI."""
        context = multiprocessing.get_context("spawn")
        self._queue: MPQueue = context.Queue()
        self._process = context.Process(target=run_ai_window, args=(self._queue, ai_names), daemon=True)

    def start(self) -> None:
        self._process.start()

    def send(self, message: DebugMessage, player: int = 0) -> None:
        """Forward a message of AI `player`; ignored once the window has been closed."""
        if self._process.is_alive():
            self._queue.put((player, message))

    def close(self) -> None:
        """Ask the window to quit and make sure the process is gone."""
        if self._process.is_alive():
            self._queue.put("quit")
            self._process.join(timeout=1.5)
            if self._process.is_alive():
                self._process.terminate()
        self._queue.close()
        self._queue.cancel_join_thread()
