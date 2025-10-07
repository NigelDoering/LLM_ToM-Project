"""
player_state.py: Defines the PlayerState class for managing player needs and tasks.

This module contains the logic for the player's internal state, including needs
like hunger, fatigue, and bathroom, as well as their decay and replenishment. It
also manages the player's current task and failure state.
"""
# game/player_state.py

class PlayerState:
    """Manages the player's needs (hunger, fatigue, etc.) and their state."""
    def __init__(self):
        """Initializes the player's state with default values for all needs."""
        self.hunger = 100.0
        self.fatigue = 100.0
        self.bathroom = 100.0

        # Decay rates per second
        self.hunger_decay = 7.4    # faster than others
        self.fatigue_decay = 0.5
        self.bathroom_decay = 0.3

        self.in_bathroom = False
        self.bathroom_timer = 0.0

        self.near_food = False
        self.food_timer = 0.0

        self.near_rest = False
        self.rest_timer = 0.0

        self.near_caffeine = False
        self.caffeine_timer = 0.0

        self.failure_reason = None  # "hunger", "fatigue", "bathroom", or None
        self.current_task = None    # Holds active task (dict), failure or not
        self.task_timer = 0.0       # Tracks time at required zone

    def update(self, dt):
        """
        Updates all player needs based on decay rates and current zone effects.

        This method should be called once per frame. It handles both the gradual
        decay of needs over time and their replenishment when the player is in
        a relevant interaction zone (e.g., near food, in a bathroom).

        Args:
            dt (float): The time delta since the last frame, in seconds.
        """
        # --- Hunger ---
        if self.near_food:
            self.hunger += (100.0 / 8.0) * dt  # Heal fully over 8 seconds
        else:
            self.hunger -= self.hunger_decay * dt

        # --- Bathroom ---
        if self.in_bathroom:
            self.bathroom += (100.0 / 8.0) * dt  # Heal fully over 8 seconds
        else:
            self.bathroom -= self.bathroom_decay * dt

        # --- Fatigue ---
        if self.near_rest:
            self.fatigue += (100.0 / 15.0) * dt  # Heal fully over 15 sec
        elif self.near_caffeine:
            self.fatigue += (100.0 / 5.0) * dt   # Heal fully over 5 sec
        else:
            self.fatigue -= self.fatigue_decay * dt

        # --- Failure conditions ---
        if self.hunger <= 0:
            self.failure_reason = "hunger"
        elif self.fatigue <= 0:
            self.failure_reason = "fatigue"
        elif self.bathroom <= 0:
            self.failure_reason = "bathroom"

        self._clamp()
            

    def _clamp(self):
        """Ensures that all need values remain within the 0-100 range."""
        self.hunger = max(0, min(100, self.hunger))
        self.fatigue = max(0, min(100, self.fatigue))
        self.bathroom = max(0, min(100, self.bathroom))

    def is_low(self, attr, threshold=20):
        """
        Checks if a specific need has fallen below a given threshold.

        Args:
            attr (str): The name of the need attribute to check (e.g., "hunger").
            threshold (int, optional): The value to compare against. Defaults to 20.

        Returns:
            bool: True if the need is at or below the threshold, False otherwise.
        """
        return getattr(self, attr, 100) <= threshold