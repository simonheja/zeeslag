from dataclasses import dataclass, field
from app.data.game_init_data import GameMode

import pygame

from app.gui.ui_helpers import (
    BUTTON_WIDTH,
    BUTTON_HEIGHT,
    Button_Event_Handler,
    Button,
)
from app.data.game_init_data import (
    Difficulty,
    Available_AI
)


def _centered_rect(center_x: int, y: int, width = BUTTON_WIDTH, height = BUTTON_HEIGHT) -> pygame.Rect:
    return pygame.Rect(center_x - width / 2, y, width, height)


@dataclass
class Menu_Tab:
    """
    Base class: a button overlay on top of the default menu screen.
    Every tab gets its own event handler, so hidden tabs never receive clicks.
    """

    window: pygame.Surface
    event_handler: Button_Event_Handler = field(default_factory=Button_Event_Handler)

    def __post_init__(self):
        self._buttons: dict = {}
        self.setup()

    def setup(self):
        pass

    def show(self):
        for button in self._buttons.values():
            button.visible = True
            button.enabled = True

    def hide(self):
        for button in self._buttons.values():
            button.visible = False
            button.enabled = False

    def update(self):
        pass

    def handle_events(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.event_handler.handle_button_events(event.pos)

    def draw(self):
        mouse = pygame.mouse.get_pos()
        for button in self._buttons.values():
            button.draw(self.window, mouse)


@dataclass
class AI_vs_Human_Selection_Tab(Menu_Tab):
    """Choose between 'Human Vs. AI' and 'AI Vs. AI'"""

    def setup(self):
        self.mode: GameMode | None = None
        self._buttons = {
            GameMode.HUMAN_VS_AI: Button(
                _centered_rect(400, 175), "Human Vs. AI", enabled=False, visible=False
            ),
            GameMode.AI_VS_AI: Button(
                _centered_rect(400, 225), "AI Vs. AI", enabled=False, visible=False
            ),
        }

        for game_mode, button in self._buttons.items():
            @self.event_handler.button_event(button)
            def select_mode(button: Button, selected: GameMode = game_mode):
                self.mode = selected

    @property
    def gamemode(self):
        return self.mode

@dataclass
class AI_Model_Selection_Tab(Menu_Tab):
    """Pick a model for each of the two AI players"""

    models: object = None  # iterable of models, e.g. the Available_AI enum

    def setup(self):
        self.selected: list = [None, None]
        self.back_requested = False
        self.next_requested = False
        self._font = pygame.font.Font(None, 28)

        for player, x in enumerate((250, 550)):
            for row, model in enumerate(self.models):
                button = Button(
                    _centered_rect(x, 110 + row * 50),
                    str(getattr(model, "name", model)),
                    enabled=False, visible=False
                )
                self._buttons[(player, model)] = button

                @self.event_handler.button_event(button)
                def select_model(button: Button, player: int = player, model=model):
                    self.selected[player] = model

        self._buttons["back"] = Button(_centered_rect(100, 390, width=190), "<< Mode", enabled=False, visible=False)
        self._buttons["next"] = Button(_centered_rect(720, 390, width=190), "Next >>", enabled=False, visible=False)

        @self.event_handler.button_event(self._buttons["back"])
        def go_back(button: Button):
            self.back_requested = True

        @self.event_handler.button_event(self._buttons["next"])
        def go_next(button: Button):
            self.next_requested = True

    @property
    def selected_models(self) -> tuple[Available_AI, ...]:
        return self.selected

    @property
    def complete(self) -> bool:
        return all(model is not None for model in self.selected)

    def show(self):
        self.back_requested = False
        self.next_requested = False
        super().show()
        self.update()

    def update(self):
        # Next stays disabled until both players have a model
        self._buttons["next"].enabled = self._buttons["next"].visible and self.complete

    def draw(self):
        super().draw()
        for player, x in enumerate((250, 550)):
            model = self.selected[player]
            name = "-" if model is None else getattr(model, "name", model)
            text = self._font.render(f"AI {player + 1}: {name}", True, (0, 0, 0))
            self.window.blit(text, text.get_rect(center=(x, 80)))

@dataclass
class Difficulty_selector_Tab(Menu_Tab):
    """Choose the AI difficulty"""

    def setup(self):
        self._difficulty = None
        self.back_requested = False
        self._buttons = {
            level: Button(_centered_rect(400, y), label, enabled=False, visible=False)
            for level, label, y in (
                (Difficulty.EASY, "Easy", 60),
                (Difficulty.NORMAL, "Normal", 110),
                (Difficulty.HARD, "Hard", 160),
            )
        }

        self._buttons["back"] = Button(_centered_rect(100, 390, width= 190), "<< Mode", enabled=False, visible=False)

        @self.event_handler.button_event(self._buttons["back"])
        def go_back(button: Button):
            self.back_requested = True

        for level, button in self._buttons.items():
            if level == "back":
                continue
    
            @self.event_handler.button_event(button)
            def set_difficulty(button: Button, difficulty: Difficulty = level):
                self._difficulty = difficulty

    @property
    def difficulty(self):
        return Difficulty.INVALID if self._difficulty is None else self._difficulty

    def show(self):
        self.back_requested = False
        for button in self._buttons.values():
            button.visible = True
            button.enabled = True

    def reset(self):
        self._difficulty = None


@dataclass
class Ship_Selector_Tab(Menu_Tab):
    """
    Configure the fleet. The ShipSelectBox must be created with this tab's
    event_handler.
    """

    ship_select_box: object = None
    default_fleet: object = None

    def setup(self):
        self.back_requested = False
        self.start_requested = False
        self._buttons = {
            "back": Button(_centered_rect(100, 390, width= 190), "<< Difficulty", enabled=False, visible=False),
            "start_game": Button(_centered_rect(720, 390, width= 190), "Start Game", enabled=False, visible=False),
            "default": Button(_centered_rect(400, 390, width= 190), "Load default", enabled=False, visible=False),
        }

        @self.event_handler.button_event(self._buttons["back"])
        def go_back(button: Button):
            self.back_requested = True

        @self.event_handler.button_event(self._buttons["start_game"])
        def start_game(button: Button):
            self.start_requested = True

        @self.event_handler.button_event(self._buttons["default"])
        def load_default_ships(button: Button):
            self.ship_select_box.set_ship_config(self.default_fleet)

    def show(self):
        self.back_requested = False
        self.start_requested = False
        super().show()
        # Start Game stays disabled until ships are configured
        self._buttons["start_game"].enabled = False
        self.ship_select_box.enable_buttons()
        self.ship_select_box.set_visible(True)

    def hide(self):
        super().hide()
        self.ship_select_box.disable_buttons()
        self.ship_select_box.set_visible(False)

    def set_start_enabled(self, value: bool):
        self._buttons["start_game"].enabled = value

    def handle_events(self, event) -> None:
        self.ship_select_box.handle_event(event)
        super().handle_events(event)

    def draw(self):
        super().draw()
        self.ship_select_box.draw(self.window, pygame.mouse.get_pos())
