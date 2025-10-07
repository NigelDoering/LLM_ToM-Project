"""
ui.py: Defines UI components for the game, such as the player's HUD.

This module contains functions for drawing user interface elements onto the
screen. This includes status bars for the player's needs (hunger, fatigue, etc.)
and other informational displays.
"""
import pygame
import time

def draw_player_state_hud(screen, state):
    """
    Draws the player's needs status as a set of bars on the screen.

    This function renders bars for Hunger, Fatigue, and Bathroom needs. The bars
    are semi-transparent and change color to red when a need is critically low.
    The text also blinks to alert the player.

    Args:
        screen (pygame.Surface): The main display surface to draw on.
        state (PlayerState): The player's state object, which contains the
                             current values for all needs.
    """
    bar_width = 200
    bar_height = 20
    padding = 5
    x = 20
    y = 20

    bar_info = [
        ("Hunger", state.hunger, (0, 200, 0)),     # green
        ("Fatigue", state.fatigue, (0, 100, 255)), # blue
        ("Bathroom", state.bathroom, (255, 200, 0))# yellow
    ]

    font = pygame.font.SysFont("Arial", 16)
    font_bold = pygame.font.SysFont("Arial", 16, bold=True)

    blink = int(time.time() * 2) % 2 == 0  # blink every ~0.5 seconds

    for name, value, base_color in bar_info:
        # Background: semi-transparent black
        bg_surf = pygame.Surface((bar_width, bar_height), pygame.SRCALPHA)
        bg_surf.fill((0, 0, 0, 128))
        screen.blit(bg_surf, (x, y))

        # Foreground fill
        filled_width = int((value / 100) * bar_width)
        color = base_color if value >= 15 else (200, 0, 0)  # red if too low
        fg_surf = pygame.Surface((filled_width, bar_height), pygame.SRCALPHA)
        fg_surf.fill((*color, 200))  # 80% opaque
        screen.blit(fg_surf, (x, y))

        # Text: normal or blinking red bold
        if value < 15 and blink:
            label = font_bold.render(f"{name}: {int(value)}", True, (255, 0, 0))
        else:
            label = font.render(f"{name}: {int(value)}", True, (255, 255, 255))
        screen.blit(label, (x + bar_width + 10, y + 2))

        y += bar_height + padding