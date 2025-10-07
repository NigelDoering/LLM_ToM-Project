"""
map.py: Defines the GameMap class for loading and rendering TMX maps.

This module provides a class that handles loading a TMX (Tiled Map Editor) file,
rendering it to the screen with aspect-ratio-preserving scaling (letterboxing),
and converting coordinates between world (map) space and screen space.
"""

import pytmx
import pygame
from pytmx.util_pygame import load_pygame


class GameMap:
    """Manages loading, rendering, and coordinate conversion for a TMX map."""
    def __init__(self, filename, border_color=(255, 255, 255), border_thickness=4):
        """
        Initializes the game map by loading a TMX file.

        Args:
            filename (str): The path to the .tmx file.
            border_color (tuple, optional): The RGB color for the map's border.
                                            Defaults to (255, 255, 255).
            border_thickness (int, optional): The thickness of the border in pixels.
                                              Defaults to 4.
        """
        # Load the TMX map using an absolute path to avoid relative path resolution issues
        self.tmx_data = load_pygame(filename)
        # Border settings (color tuple, thickness in pixels)
        self.border_color = border_color
        self.border_thickness = border_thickness
        self.interact_zones = []

    def draw(self, screen):
        """
        Renders the map to the screen, scaled to fit with a letterbox effect.

        This method draws all visible tile layers from the TMX file onto a
        single surface, then scales that surface to fit the screen while
        maintaining its aspect ratio. It also draws an optional border.

        Args:
            screen (pygame.Surface): The main display surface to draw on.
        """
        # Create a full map surface
        map_width = self.tmx_data.width * self.tmx_data.tilewidth
        map_height = self.tmx_data.height * self.tmx_data.tileheight
        map_surface = pygame.Surface((map_width, map_height), pygame.SRCALPHA)

        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer: # type: ignore
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        map_surface.blit(tile, (x * self.tmx_data.tilewidth, y * self.tmx_data.tileheight))

        # Scale map to current window size while preserving aspect by letterboxing
        window_w, window_h = screen.get_size()
        map_ratio = map_width / map_height
        window_ratio = window_w / window_h

        if window_ratio > map_ratio:
            # window is wider than map: match height, center horizontally
            scale_h = window_h
            scale_w = int(map_ratio * scale_h)
        else:
            # window is taller (or equal): match width, center vertically
            scale_w = window_w
            scale_h = int(scale_w / map_ratio)

        scaled_map = pygame.transform.smoothscale(map_surface, (scale_w, scale_h))

        # center the scaled map on screen
        x = (window_w - scale_w) // 2
        y = (window_h - scale_h) // 2
        screen.fill((0, 0, 0))
        screen.blit(scaled_map, (x, y))

        # Draw border rectangle around the scaled map
        rect = pygame.Rect(x, y, scale_w, scale_h)
        if self.border_thickness > 0:
            pygame.draw.rect(screen, self.border_color, rect, self.border_thickness)

        # Save last draw transform for coordinate conversions (world -> screen)
        self._last_draw = {
            'offset_x': x,
            'offset_y': y,
            'scale_w': scale_w,
            'scale_h': scale_h,
            'map_width': map_width,
            'map_height': map_height,
        }

    def world_to_screen(self, world_x, world_y):
        """
        Convert map/world pixel coordinates to screen coordinates.

        This uses the scaling and offset information from the last `draw` call
        to translate a point from the map's coordinate system to the screen's
        coordinate system.

        Args:
            world_x (int or float): The x-coordinate in the map's pixel space.
            world_y (int or float): The y-coordinate in the map's pixel space.

        Returns:
            tuple: The corresponding (x, y) coordinates on the screen.
        """
        if not hasattr(self, '_last_draw'):
            return world_x, world_y
        ld = self._last_draw
        sx = int(world_x * (ld['scale_w'] / ld['map_width']) + ld['offset_x'])
        sy = int(world_y * (ld['scale_h'] / ld['map_height']) + ld['offset_y'])
        return sx, sy

    def get_object(self, name):
        """
        Find and return the first TMX object with a matching name.

        Args:
            name (str): The name of the object to find.

        Returns:
            pytmx.TiledObject or None: The first object found with the given name,
                                     or None if no object is found.
        """
        for obj in self.tmx_data.objects:
            if getattr(obj, 'name', None) == name:
                return obj
        return None