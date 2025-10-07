"""
player.py: Defines the Player class for the game.

This module contains the Player class, which encapsulates all logic for the
player character, including its state, appearance, animation, and position
within the game world. It handles loading player sprites, processing animations,
and providing methods for drawing and collision detection.
"""
import os
import pygame # type: ignore
from player_state import PlayerState


class Player(pygame.sprite.Sprite):
    """
    Represents the player character in the game.

    This class manages the player's visual representation (sprite), animation,
    position, and interaction with the game world. It inherits from
    pygame.sprite.Sprite to integrate with Pygame's sprite groups.
    """
    def __init__(self, world_pos, sprite_sheet_path=None, scale=2):
        """
        Initializes the player.

        Args:
            world_pos (tuple): The initial (x, y) position of the player in
                               world coordinates (pixels).
            sprite_sheet_path (str, optional): The file path to the sprite sheet.
                                               If None, a default path is used.
            scale (int, optional): The factor by which to scale the player's sprite.
                                   Defaults to 2.
        """
        super().__init__()
        self.state = PlayerState() # begin the player with a fresh state

        # Default path relative to the project if none supplied
        if sprite_sheet_path is None:
            base_dir = os.path.dirname(os.path.dirname(__file__))  # project/game/engine -> project/game
            sprite_sheet_path = os.path.join(base_dir, "assets", "player_assets", "walk.png")

        sprite_sheet_path = os.path.abspath(sprite_sheet_path)
        self.sprite_sheet = pygame.image.load(sprite_sheet_path).convert_alpha()

        # animation layout
        self.rows = 3
        self.columns = 8

        self.current_row = 0  # animation frame index (row)
        self.current_col = 0  # direction/column

        # load raw frames from sheet
        self.frames = self._load_frames()

        # scale frames (uniform scale)
        if scale != 1:
            scaled = []
            for row in self.frames:
                srow = []
                for frame in row:
                    w, h = frame.get_size()
                    srow.append(pygame.transform.scale(frame, (w * scale, h * scale)))
                scaled.append(srow)
            self.frames = scaled

        self.image = self.frames[self.current_row][self.current_col]

        # world_pos expected in pixels within the map (x,y)
        self.world_x, self.world_y = world_pos

        # rect used for size; drawing uses bottom-center alignment
        self.rect = self.image.get_rect()
        self.rect.centerx = self.world_x
        self.rect.bottom = self.world_y

        # animation timing
        self.animation_timer = 0.0
        self.animation_speed = 0.15

    def _load_frames(self):
        """
        Slices the sprite sheet into a 2D list of animation frames.

        This internal method divides the sprite sheet into individual frames based
        on the specified number of rows and columns, trims any transparent
        padding, and stores them for animation.

        Returns:
            list: A 2D list where `frames[row][col]` is a single animation frame.
        """
        sheet_rect = self.sprite_sheet.get_rect()
        frame_width = sheet_rect.width // self.columns
        frame_height = sheet_rect.height // self.rows

        # Debug: print computed frame sizes to help diagnose duplicate rendering
        try:
            if sheet_rect.width % self.columns != 0 or sheet_rect.height % self.rows != 0:
                print("WARNING: sprite sheet dimensions are not divisible by rows/columns — frame slicing may overlap or leave gaps.")
        except Exception:
            pass
        frames = []
        for row in range(self.rows):
            row_frames = []
            for col in range(self.columns):
                rect = pygame.Rect(col * frame_width, row * frame_height, frame_width, frame_height)
                frame = self.sprite_sheet.subsurface(rect).copy()
                frame = self._trim_transparent(frame)  # NEW LINE
                row_frames.append(frame)
            frames.append(row_frames)
        return frames
    
    def _trim_transparent(self, surface):
        """Crop transparent edges from a surface."""
        rect = surface.get_bounding_rect()
        return surface.subsurface(rect).copy()


    def update(self, dt, direction=None):
        """
        Updates the player's animation state.

        This method should be called once per frame. It advances the animation
        frame based on the elapsed time and the player's current direction.

        Args:
            dt (float): The time delta since the last frame, in seconds.
            direction (int, optional): The current direction of movement, which
                                       corresponds to a column in the sprite sheet.
                                       If None, the animation does not advance.
        """
        if direction is not None:
            self.current_col = direction
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0.0
                self.current_row = (self.current_row + 1) % self.rows
            self.image = self.frames[self.current_row][self.current_col]

    def draw_at(self, surface, screen_x, screen_y):
        """
        Draws the player on the screen, anchored at the bottom-center.

        Args:
            surface (pygame.Surface): The surface to draw the player on.
            screen_x (int): The x-coordinate on the screen for the player's anchor.
            screen_y (int): The y-coordinate on the screen for the player's anchor.
        """
        img = self.image
        rect = img.get_rect()
        draw_x = int(screen_x - rect.width // 2)
        draw_y = int(screen_y - rect.height)
        surface.blit(img, (draw_x, draw_y))

    def get_hitbox_world(self):
        """
        Calculates a tight hitbox for the player in world coordinates.

        This method generates a bounding box that fits snugly around the
        non-transparent pixels of the current sprite frame. This is more
        accurate for collision detection than using the full sprite rectangle.

        Returns:
            pygame.Rect: A rectangle representing the hitbox in world coordinates.
        """
        img = self.image
        iw, ih = img.get_size()

        # Build a mask and find bounding rect(s) of non-transparent pixels
        mask = pygame.mask.from_surface(img)
        rects = mask.get_bounding_rects()

        if rects:
            bbox = rects[0]
        else:
            # Fallback to full image rect
            bbox = pygame.Rect(0, 0, iw, ih)

        # Convert bbox (which is relative to image top-left) into world coordinates.
        # The image is drawn with bottom-center anchored at (world_x, world_y), so
        # image top-left in world coords is (world_x - iw//2, world_y - ih).
        img_world_x = int(self.world_x - iw // 2)
        img_world_y = int(self.world_y - ih)

        world_rect = pygame.Rect(img_world_x + bbox.x, img_world_y + bbox.y, bbox.width, bbox.height) # type: ignore
        return world_rect

    def get_hitbox_screen(self, game_map):
        """
        Converts the player's world hitbox to screen coordinates.

        This is useful for debugging, as it allows the hitbox to be drawn on
        the screen in the correct position and scale.

        Args:
            game_map (GameMap): The game map object, which tracks the last
                                draw transform.

        Returns:
            pygame.Rect or None: The hitbox in screen coordinates, or None if the
                                 map has not been drawn yet.
        """
        if not hasattr(game_map, '_last_draw') or game_map._last_draw is None:
            return None

        ld = game_map._last_draw
        wr = self.get_hitbox_world()

        # Convert top-left world point to screen
        sx, sy = game_map.world_to_screen(wr.x, wr.y)

        # Convert width/height by the same scale factors used during world_to_screen
        scale_x = ld['scale_w'] / ld['map_width']
        scale_y = ld['scale_h'] / ld['map_height']
        sw = int(wr.width * scale_x)
        sh = int(wr.height * scale_y)

        return pygame.Rect(sx, sy, sw, sh)