"""
interact_zones.py: Defines the InteractZone class for creating triggerable areas.

This module provides a class for defining rectangular zones in the game world
that the player can interact with. These zones are typically loaded from the TMX
map and are used to trigger state changes in the player, such as being near a
food source or in a bathroom.
"""
import pygame

class InteractZone:
    """Represents a rectangular area in the game world that can affect the player."""
    def __init__(self, rect, uses):
        """
        Initializes an interaction zone.

        Args:
            rect (pygame.Rect): The rectangular area of the zone in world coordinates.
            uses (list): A list of strings describing the zone's purpose,
                         e.g., ["food"], ["bathroom"], ["rest"].
        """
        self.rect = rect
        self.uses = [u.strip().lower() for u in uses]

    def check_overlap(self, player_hitbox):
        """
        Checks if the player's hitbox is inside this zone.

        Args:
            player_hitbox (pygame.Rect): The player's hitbox in world coordinates.

        Returns:
            bool: True if the player is overlapping with the zone, False otherwise.
        """
        return self.rect.colliderect(player_hitbox)

    def apply_effect(self, player_state, dt):
        """
        Applies the zone's effect to the player's state.

        This method sets boolean flags on the player's state object (e.g.,
        `player_state.in_bathroom = True`) rather than directly modifying
        player stats. The actual state changes (like refilling a need bar)
        are handled by the PlayerState's update method.

        Args:
            player_state (PlayerState): The current state of the player.
            dt (float): The time delta since the last frame (currently unused).
        """
        # Reset flags before you loop through zones in main each frame
        # (main should set `player_state.in_bathroom = False` etc. before checking)
        if "bathroom" in self.uses:
            player_state.in_bathroom = True

        if "food" in self.uses:
            player_state.near_food = True

        if "rest" in self.uses:
            player_state.near_rest = True

        if "caffeine" in self.uses:
            player_state.near_caffeine = True  # Optional: gradual recovery