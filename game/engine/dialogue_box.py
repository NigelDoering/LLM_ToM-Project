"""
dialogue_box.py: Defines the DialogueBox class for displaying text in the game.

This module provides a UI component for showing messages to the player, complete
with a "typewriter" effect for revealing text character by character.
"""
import pygame # type: ignore

class DialogueBox:
    """A UI element for displaying messages at the bottom of the screen."""
    def __init__(self, screen, font, width, height):
        """
        Initialize the dialogue box.

        Args:
            screen (pygame.Surface): The main display surface.
            font (pygame.font.Font): The font to use for rendering text.
            width (int): The width of the dialogue box.
            height (int): The height of the dialogue box.
        """
        self.screen = screen
        self.font = font
        self.width = width
        self.height = height
        self.message = ""
        self.active = False
        self.padding = 20
        self.text_speed = 40  # characters per second
        self.char_index = 0
        self.time_since_last_char = 0.0

        # Colors
        self.bg_color = (255, 255, 255)
        self.border_color = (0, 0, 0)
        self.text_color = (128, 0, 0)

        # Box position (bottom of screen)
        self.rect = pygame.Rect(
            20,
            screen.get_height() - height - 20,
            width,
            height
        )

    def show_message(self, message):
        """
        Display a new message in the dialogue box.

        Args:
            message (str): The text to display.
        """
        self.message = message
        self.active = True
        self.char_index = 0
        self.time_since_last_char = 0.0

    def hide(self):
        """Hide the dialogue box."""
        self.active = False

    def update(self, dt):
        """
        Update the typewriter effect for the text.

        Args:
            dt (float): The time delta since the last frame, in seconds.
        """
        if self.active and self.char_index < len(self.message):
            self.time_since_last_char += dt
            chars_to_show = int(self.time_since_last_char * self.text_speed)
            self.char_index = min(self.char_index + chars_to_show, len(self.message))
            self.time_since_last_char = 0.0

    def draw(self, surface):
        """
        Draw the dialogue box and its text onto a surface.

        Args:
            surface (pygame.Surface): The surface to draw on.
        """
        print("Current Box Status: {}".format(self.active))
        if not self.active:
            return

        # Draw box background
        pygame.draw.rect(surface, self.bg_color, self.rect)
        pygame.draw.rect(surface, self.border_color, self.rect, 2)

        # Render and draw text
        lines = self._wrap_text(self.message, self.font, self.rect.width - 20)
        for i, line in enumerate(lines):
            text_surface = self.font.render(line, True, self.text_color)
            surface.blit(text_surface, (self.rect.x + 10, self.rect.y + 10 + i * 20))

    def _wrap_text(self, text, font, max_width):
        """
        Wrap a string of text to fit within a maximum width.

        Args:
            text (str): The text to wrap.
            font (pygame.font.Font): The font used for measuring text width.
            max_width (int): The maximum width in pixels for a line of text.

        Returns:
            list: A list of strings, where each string is a wrapped line.
        """
        words = text.split(' ')
        lines = []
        current_line = ""

        for word in words:
            test_line = current_line + " " + word if current_line else word
            test_width, _ = font.size(test_line)
            if test_width <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        return lines