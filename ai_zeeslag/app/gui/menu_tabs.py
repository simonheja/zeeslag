from dataclasses import dataclass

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

import pygame

@dataclass
class AI_vs_Human_Selection_Tab:
    """
    Draw the button overlay on top of the default menu screen
    """

    window: pygame.Surface
    event_handler: Button_Event_Handler = Button_Event_Handler()

    def __post_init__(self):
        human_vs_ai_btn_x = 350
        human_vs_ai_btn_y = 200
        
        self.human_vs_ai_btn: Button = Button(
            pygame.Rect(human_vs_ai_btn_x-BUTTON_WIDTH/2, human_vs_ai_btn_y, BUTTON_WIDTH, BUTTON_HEIGHT),
            "Human Vs AI",
            enabled= False,
            visible= False
        )

        ai_vs_ai_btn_x = 350
        ai_vs_ai_btn_y = human_vs_ai_btn_y

        self.ai_vs_ai_btn: Button = Button(
            pygame.Rect(ai_vs_ai_btn_x-BUTTON_WIDTH/2, ai_vs_ai_btn_y, BUTTON_WIDTH, BUTTON_HEIGHT),
            "AI Vs AI",
            enabled= False,
            visible= False
        )
        
        @self.event_handler.button_event(self.human_vs_ai_btn)
        def select_human_vs_ai(button: Button):
            pass

        @self.event_handler.button_event(self.ai_vs_ai_btn)
        def select_ai_vs_ai(button: Button):
            pass

    def setup(self):
        pass

    def update(self):
        pass

    def draw(self):
        pass

@dataclass
class Difficulty_selector_Tab:
    """
    Draw the button overlay on top of the default menu screen
    """

    window: pygame.Surface
    event_handler: Button_Event_Handler = Button_Event_Handler()

    def __post_init__(self):
        pass

    def setup(self):
        pass

    def update(self):
        pass

    def draw(self):
        pass

@dataclass
class Ship_Selector_Tab:
    """
    Draw the button overlay on top of the default menu screen
    """

    window: pygame.Surface
    event_handler: Button_Event_Handler = Button_Event_Handler()

    def __post_init__(self):
        pass

    def setup(self):
        pass

    def update(self):
        pass

    def draw(self):
        pass