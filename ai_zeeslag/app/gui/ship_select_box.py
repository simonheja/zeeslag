"""Ship select box: a pygame widget where the player lists ships (name + length)."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Callable

import pygame

from app.gui.ui_helpers import (
    Button_Event_Handler,
    Button,
)
from app.game_logic.open_functions import (
    ShipSpec
)

Point = tuple[int, int]
Color = tuple[int, int, int]

COLOR_BG = (20, 20, 20)
COLOR_LINE = (230, 230, 230)
COLOR_FOCUS = (120, 170, 255)
COLOR_TEXT = (0, 0, 0)
COLOR_ICONS = (240, 240, 240)
COLOR_HINT = (120, 120, 120)

DIGITS = "0123456789"


@dataclass
class _TextField:
    rect: pygame.Rect
    placeholder: str
    numeric: bool = False
    max_len: int = 12
    text: str = ""
    focused: bool = False
    text_color: Color = COLOR_TEXT

    def type(self, chars: str) -> None:
        for ch in chars:
            if len(self.text) >= self.max_len:
                return
            if self.numeric:
                if ch not in DIGITS:
                    continue
            elif not ch.isprintable():
                continue
            self.text += ch

    def backspace(self) -> None:
        self.text = self.text[:-1]

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(surface, COLOR_FOCUS if self.focused else COLOR_LINE, self.rect, 1)
        if self.text:
            img = font.render(self.text, True, self.text_color)
        else:
            img = font.render(f'"{self.placeholder}"', True, COLOR_HINT)
        # clip so long text never spills out of its cell
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect.inflate(-6, -2))
        surface.blit(img, img.get_rect(midleft=(self.rect.x + 4, self.rect.centery)))
        if self.focused and (pygame.time.get_ticks() // 500) % 2 == 0:
            x = self.rect.x + 4 + (font.size(self.text)[0] if self.text else 0)
            pygame.draw.line(surface, self.text_color, (x, self.rect.y + 4), (x, self.rect.bottom - 5))
        surface.set_clip(prev_clip)


@dataclass
class _WidgetButton(Button):
    """
    Button that is only live while the widget says so (the row it belongs to
    exists). This sits on top of `visible`/`enabled`, which stay under the
    control of the parent (e.g. a set_tab_buttons_visibility helper), so the
    parent can flip them freely without resurrecting trash buttons of rows
    that don't exist.
    """

    active: Callable[[], bool] = lambda: True

    def contains(self, position: Point) -> bool:
        return self.active() and super().contains(position)

    def draw(self, surface: pygame.Surface, mouse_position: Point) -> None:
        if self.active():
            super().draw(surface, mouse_position)


@dataclass
class _Row:
    name: _TextField
    length: _TextField


@dataclass
class ShipSelectBox:
    """
    Editable list of ships. Usage:

        box = ShipSelectBox((20, 20), handler)   # registers its buttons ONCE
        ...
        box.handle_event(event)                  # for text typing / focus (every event)
        box.draw(screen)
        ships = box.get_ship_config()            # tuple[ShipSpec, ...]

    Buttons are never unregistered: the widget owns a fixed pool (add button +
    one trash button per possible row) and only toggles their `visible` flag,
    so the handler (and screens that swap in and out) never need re-initialising.
    """

    pos: Point
    handler: Button_Event_Handler | None = None
    max_ships: int = 5
    max_name_len: int = 12
    max_size: int = 10
    visible: bool = True

    NAME_W = 100
    LEN_W = 36
    ROW_H = 24
    ICON_W = 24
    PAD = 2

    _rows: list[_Row] = field(default_factory=list, init=False, repr=False)
    _add: _WidgetButton = field(init=False, repr=False)
    _trash: list[_WidgetButton] = field(default_factory=list, init=False, repr=False)
    _font: pygame.font.Font | None = field(default=None, init=False, repr=False)
    # structural changes are queued and applied on the next draw/event, so rows
    # never reflow under the cursor in the middle of a click being dispatched
    _pending_add: bool = field(default=False, init=False, repr=False)
    _pending_del: list[int] = field(default_factory=list, init=False, repr=False)

    def __post_init__(self) -> None:
        # enabled/visible must be True: the shared Button defaults to False for both
        self._add = _WidgetButton(pygame.Rect(0, 0, 48, 24), "add", radius=6,
                                  enabled=True, visible=True,
                                  active=lambda: self.visible)
        for i in range(self.max_ships):
            self._trash.append(_WidgetButton(
                pygame.Rect(0, 0, self.ICON_W, self.ROW_H), "", radius=4,
                enabled=True, visible=True,
                active=lambda i=i: self.visible and i < len(self._rows)))
        self._append_row()
        self._layout()
        if self.handler is not None:
            self.register(self.handler)

    def register(self, handler: Button_Event_Handler | None = None) -> None:
        """Register all buttons on a handler (done by __init__ if a handler was passed)."""
        if handler is not None:
            self.handler = handler
        if self.handler is None:  # no handler: callbacks are set directly on the buttons
            self._add.callback = self._queue_add
            for i, btn in enumerate(self._trash):
                btn.callback = lambda _button=None, i=i: self._queue_delete(i)
            return

        @self.handler.button_event(self._add)
        def add_row(_button: Button | None = None) -> None:
            self._queue_add()

        for i, btn in enumerate(self._trash):
            @self.handler.button_event(btn)
            def delete_row(_button: Button | None = None, i: int = i) -> None:
                self._queue_delete(i)

    # ---------------------------------------------------------------- public
    @property
    def buttons(self) -> dict[str, Button]:
        """
        All buttons by name ("add", "delete-0", ...), e.g. to merge into your own
        tab dict: `self._buttons["ships"].update(box.buttons)`.
        """
        return {"add": self._add, **{f"delete-{i}": b for i, b in enumerate(self._trash)}}

    @property
    def rect(self) -> pygame.Rect:
        width = self.NAME_W + self.LEN_W + self.ICON_W + 2 * self.PAD
        height = len(self._rows) * self.ROW_H + self._add.rect.height + 3 * self.PAD
        return pygame.Rect(self.pos, (width, height))

    def set_visible(self, visible: bool) -> None:
        """Optional: show/hide the whole widget (independent of the buttons' own flags)."""
        self.visible = visible
        if not visible:
            self._focus(None)

    def enable_buttons(self):
        for button in self.buttons.values():
            button.enabled = True

    def disable_buttons(self):
        for button in self.buttons.values():
            button.enabled = False

    def set_ship_config(self, default_config: tuple[ShipSpec, ...]) -> None:
        """
        Replace all rows with the given ships (e.g. a default fleet).
        Extra ships beyond `max_ships` are ignored; an empty config leaves one blank row.
        """
        self._apply_pending()
        self._focus(None)
        self._rows.clear()
        for ship in default_config[: self.max_ships]:
            self._append_row()
            row = self._rows[-1]
            row.name.type(ship.name)          # `type` applies the field's length/digit limits
            row.length.type(str(ship.size))
        if not self._rows:
            self._append_row()
        self._layout()

    def get_ship_config(self) -> tuple[ShipSpec, ...]:
        """Complete rows only: non-empty name and a length between 1 and max_size."""
        self._apply_pending()
        ships = []
        for row in self._rows:
            name = row.name.text.strip()
            if name and row.length.text:
                size = int(row.length.text)
                if 1 <= size <= self.max_size:
                    ships.append(ShipSpec(name, size))
        return tuple(ships)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Feed every pygame event here; handles field focus and typing."""
        if not self.visible:
            return
        self._apply_pending()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hit = next((f for f in self._fields() if f.rect.collidepoint(event.pos)), None)
            self._focus(hit)
        elif event.type == pygame.TEXTINPUT:
            if (f := self._focused()) is not None:
                f.type(event.text)
        elif event.type == pygame.KEYDOWN:
            f = self._focused()
            if f is None:
                return
            if event.key == pygame.K_BACKSPACE:
                f.backspace()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
                self._focus(None)
            elif event.key == pygame.K_TAB:
                fields = self._fields()
                step = -1 if event.mod & pygame.KMOD_SHIFT else 1
                self._focus(fields[(fields.index(f) + step) % len(fields)])

    def draw(self, surface: pygame.Surface, mouse_position: Point | None = None) -> None:
        if not self.visible:
            return
        mouse_position = mouse_position or pygame.mouse.get_pos()
        if self._font is None:
            self._font = pygame.font.Font(None, 22)
        self._apply_pending()
        for row, trash in zip(self._rows, self._trash):
            row.name.draw(surface, self._font)
            row.length.draw(surface, self._font)
            trash.draw(surface, mouse_position)
            self._draw_trash(surface, trash.rect)
        add = self._add if len(self._rows) < self.max_ships else replace(self._add, enabled=False)
        add.draw(surface, mouse_position)

    # --------------------------------------------------------------- internals
    def _queue_add(self, _button: Button | None = None) -> None:
        self._pending_add = True

    def _queue_delete(self, index: int) -> None:
        if index < len(self._rows) and index not in self._pending_del:
            self._pending_del.append(index)

    def _append_row(self) -> None:
        self._rows.append(_Row(
            _TextField(pygame.Rect(0, 0, 0, 0), "SHIP_Name", max_len=self.max_name_len),
            _TextField(pygame.Rect(0, 0, 0, 0), "len", numeric=True, max_len=len(str(self.max_size))),
        ))

    def _apply_pending(self) -> None:
        if not (self._pending_add or self._pending_del):
            return
        focused = self._focused()
        for i in sorted(self._pending_del, reverse=True):
            self._rows.pop(i)
        self._pending_del.clear()
        if self._pending_add and len(self._rows) < self.max_ships:
            self._append_row()
        self._pending_add = False
        if focused is not None and focused not in self._fields():
            self._focus(None)
        self._layout()

    def _fields(self) -> list[_TextField]:
        return [f for r in self._rows for f in (r.name, r.length)]

    def _focused(self) -> _TextField | None:
        return next((f for f in self._fields() if f.focused), None)

    def _focus(self, target: _TextField | None) -> None:
        for f in self._fields():
            f.focused = f is target
        (pygame.key.start_text_input if target else pygame.key.stop_text_input)()

    def _layout(self) -> None:
        x0, y0 = self.pos[0] + self.PAD, self.pos[1] + self.PAD
        for i, row in enumerate(self._rows):
            y = y0 + i * self.ROW_H
            row.name.rect = pygame.Rect(x0, y, self.NAME_W, self.ROW_H)
            row.length.rect = pygame.Rect(x0 + self.NAME_W, y, self.LEN_W, self.ROW_H)
            self._trash[i].rect.topleft = (x0 + self.NAME_W + self.LEN_W, y)
        total_w = self.NAME_W + self.LEN_W + self.ICON_W
        self._add.rect.midtop = (x0 + total_w // 2, y0 + len(self._rows) * self.ROW_H + self.PAD)

    @staticmethod
    def _draw_trash(surface: pygame.Surface, rect: pygame.Rect) -> None:
        """
        Draws a trashcan icon onto an existing button
        """
        c, (cx, cy) = COLOR_ICONS, rect.center
        pygame.draw.line(surface, c, (cx - 6, cy - 5), (cx + 6, cy - 5), 2)      # lid
        pygame.draw.line(surface, c, (cx - 2, cy - 7), (cx + 2, cy - 7), 2)      # handle
        pygame.draw.rect(surface, c, (cx - 5, cy - 3, 10, 11), 1)                # bin
        pygame.draw.line(surface, c, (cx - 2, cy - 1), (cx - 2, cy + 5))
        pygame.draw.line(surface, c, (cx + 2, cy - 1), (cx + 2, cy + 5))