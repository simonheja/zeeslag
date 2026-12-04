# Keep your existing imports and add:
# from <your tabs module> import (
#     GameMode, Menu_Tab, AI_vs_Human_Selection_Tab,
#     Difficulty_selector_Tab, Ship_Selector_Tab,
# )
import pygame
import os
import time

from app.gui.ui_helpers import (
    COLOR_ACCENT,
    COLOR_HIT,
    COLOR_INVALID,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    COLOR_TEXT_BLACK,
    COLOR_TEXT_ORANGE,
    COLOR_VALID,
    COLOR_WATER,
    COLOR_WATER_HOVER,
    COLOR_BACKGROUND,
    MENU_WINDOW_SIZE,
    WINDOW_MARGIN,
    BUTTON_WIDTH,
    BUTTON_HEIGHT,
    BoardLayout,
    Button_Event_Handler,
    Button,
    body_font,
    draw_board_labels,
    draw_cross,
    draw_panel,
    draw_text,
    load_background,
    title_font,
)
from app.data.game_init_data import (
    Difficulty,
    Available_AI,
    MenuState,
    GameSettings,
    GameMode
)
from app.exceptions.MenuExceptions import (
    InvalidDifficulty
)
from app.gui.ship_select_box import (
    ShipSelectBox
)

from app.game_logic.open_functions import (
    FLEET
)

from app.gui.menu_tabs import (
    AI_vs_Human_Selection_Tab,
    AI_Model_Selection_Tab,
    Difficulty_selector_Tab,
    Ship_Selector_Tab,
    Menu_Tab
)

FPS = 60

class MenuWindow:
    """Initial screen for selecting the desired game state"""

    def __init__(self) -> None:
        self._screen: pygame.Surface
        self._background: pygame.Surface | None = None
        self._running = False
        self._state = MenuState()

        self.killed = False

        self._mode_tab: AI_vs_Human_Selection_Tab
        self._difficulty_tab: Difficulty_selector_Tab
        self._ai_tab: AI_Model_Selection_Tab
        self._ship_tab: Ship_Selector_Tab
        self.ship_select_box: ShipSelectBox
        self._active_tab: Menu_Tab

    def initialize_tabs(self):
        """
        Create the tabs, requires the screen to exist
        """
        self._mode_tab = AI_vs_Human_Selection_Tab(self._screen)
        self._difficulty_tab = Difficulty_selector_Tab(self._screen)
        self._ai_tab = AI_Model_Selection_Tab(self._screen, models= Available_AI)

        ship_event_handler = Button_Event_Handler()
        self.ship_select_box = ShipSelectBox((300, 150), ship_event_handler, max_ships= 8, visible=False)
        self._ship_tab = Ship_Selector_Tab(
            self._screen,
            ship_event_handler,
            ship_select_box= self.ship_select_box,
            default_fleet= FLEET
        )

        self._active_tab = self._mode_tab
        self._active_tab.show()

    def _switch_tab(self, tab: Menu_Tab):
        self._active_tab.hide()
        self._active_tab = tab
        self._active_tab.show()

    @property
    def mode(self) -> GameMode|None:
        mode_tab = getattr(self, "_mode_tab", None)
        return mode_tab.mode if mode_tab else None

    @property
    def state(self) -> GameSettings|None:
        if self._state.complete():
            return GameSettings(
                gamemode= self._state.gamemode,
                difficulty= self._state.selected_difficulty,
                ship_config= self._state.ship_config,
                ai_models= self._state.ai_models
            )

    def start(self):
        self.setup()
        clock = pygame.time.Clock()
        self._running = True
        while self._running:
            start = time.perf_counter()
            for event in pygame.event.get():
                self.handle_event(event)

            # Call update event
            self.update()

            # Update changes in the buffer
            self.draw()

            # Display all applied changes to the screen
            pygame.display.flip()

            # Limit FPS to set FPS cap
            clock.tick(FPS)

            # Do a calculation on the amount of time it took to render the current frame
            # AKA. 'DeltaTime'
            stop = time.perf_counter()
            self._delta_time = stop-start

        # UnInitialize pygame for clean shutdown
        pygame.quit()
        return self

    def setup(self) -> None:
        os.environ.setdefault("SDL_VIDEO_WINDOW_POS", f"{WINDOW_MARGIN},40")
        pygame.init()
        self._screen = pygame.display.set_mode(MENU_WINDOW_SIZE)
        pygame.display.set_caption("Battleship - Menu")
        self._background = load_background(MENU_WINDOW_SIZE)
        self.initialize_tabs()

    def handle_event(self, event) -> None:
        if event.type == pygame.QUIT:
            self._running = False
            self.killed = True
            return

        # Only the active tab receives events
        self._active_tab.handle_events(event)
        self._handle_navigation()

    def _handle_navigation(self) -> None:
        """
        Switch tabs based on the selection made in the active tab
        """
        if self._active_tab is self._mode_tab:
            self._state.gamemode = self._mode_tab.gamemode
            if self._mode_tab.mode == GameMode.HUMAN_VS_AI:
                self._switch_tab(self._difficulty_tab)
            elif self._mode_tab.mode == GameMode.AI_VS_AI:
                self._switch_tab(self._ai_tab)

        elif self._active_tab is self._ai_tab:
            if self._ai_tab.back_requested:
                self._mode_tab.mode = None
                self._switch_tab(self._mode_tab)
            elif self._ai_tab.next_requested:
                self._state.ai_models = self._ai_tab.selected_models
                self._switch_tab(self._ship_tab)

        elif self._active_tab is self._difficulty_tab:
            if self._difficulty_tab.back_requested:
                self._mode_tab.mode = None
                self._switch_tab(self._mode_tab)
            elif self._difficulty_tab.difficulty != Difficulty.INVALID:
                self._state.selected_difficulty = self._difficulty_tab.difficulty
                self._switch_tab(self._ship_tab)

        elif self._ship_tab.back_requested:
            if self.mode == GameMode.AI_VS_AI:
                self._switch_tab(self._ai_tab)
            else:
                self._difficulty_tab.reset()
                self._state.selected_dificutly = None
                self._switch_tab(self._difficulty_tab)

        elif self._ship_tab.start_requested:
            self._running = False
            self._ship_tab.hide()

    def update(self) -> None:
        self._state.set_ships(self.ship_select_box.get_ship_config())

        # Disable start button until ships are configured
        if self._active_tab is self._ship_tab:
            self._ship_tab.set_start_enabled(self._state.ship_count > 0)

        self._active_tab.update()

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #

    def draw_fps(self) -> None:
        if getattr(self, "_delta_time", None):
            draw_text(self._screen, f"FPS: {1/self._delta_time:.0f}", title_font(10), COLOR_VALID, (20, 5))

    def draw(self) -> None:
        """
        Draw updates
        """
        # Draw background from image or color
        if self._background is not None:
            self._screen.blit(self._background, (0, 0))
        else:
            self._screen.fill(COLOR_BACKGROUND)

        # Get mouse position
        mouse = pygame.mouse.get_pos()

        # Draw the buttons of the active tab
        self._active_tab.draw()

        self.draw_fps()

        draw_text(self._screen, f"x: {mouse[0]} y: {mouse[1]}", title_font(12), COLOR_TEXT_BLACK, (775, 450))

if __name__ == "__main__":
    menu = MenuWindow().start()

    # if the menu was exited using the close button, imidatly kill the programm
    if not menu.killed:
        print(menu.state)