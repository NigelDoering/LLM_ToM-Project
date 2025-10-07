"""
main.py: Entry point for the office simulation game.

This module initializes pygame, loads game assets, and runs the main game loop.
It orchestrates player input, movement, collision detection, interactions with
the game world, and all rendering.

The logic is broken down into helper functions for clarity:
  - Initialization: _init_pygame, collect_*, spawn_player
  - Per-frame updates: _handle_input, _clamp_proposed, _check_blocked,
    _process_interact_zones, _assign_task, _update_task_progress
  - Rendering: draw_*
"""
# game/main.py

import os
import pygame # type: ignore
from map import GameMap # type: ignore
from player import Player
import pytmx # type: ignore
from ui import draw_player_state_hud
from interact_zones import InteractZone
from task_manager import get_random_failure_task
from dialogue_box import DialogueBox



def _init_pygame():
    """
    Initialize pygame, the display, and the game clock.

    Returns:
        tuple: (screen, clock, font) for use in the main loop.
    """
    pygame.init()
    screen = pygame.display.set_mode((1024, 1024), pygame.RESIZABLE)
    pygame.display.set_caption("Office Simulation")
    clock = pygame.time.Clock()
    pygame.font.init()
    my_font = pygame.font.SysFont("Arial", 20)
    return screen, clock, my_font


def collect_collision_rects(game_map):
    """Populate game_map.wall_rects from the TMX Collision object layer or fall back to object type/name."""
    wall_rects = []
    layer = None
    try:
        layer = game_map.tmx_data.get_layer_by_name("Collision")
    except Exception:
        layer = None

    if layer is not None:
        objs = getattr(layer, 'objects', None) or list(layer)
    else:
        objs = [o for o in game_map.tmx_data.objects if getattr(o, 'type', None) == 'Collision' or getattr(o, 'name', None) == 'Collision']

    for obj in objs:
        ox = getattr(obj, 'x', 0)
        oy = getattr(obj, 'y', 0)
        ow = getattr(obj, 'width', 0)
        oh = getattr(obj, 'height', 0)
        if ow and oh:
            wall_rects.append(pygame.Rect(ox, oy, ow, oh))
        else:
            pts = getattr(obj, 'points', None)
            if pts:
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                minx, maxx = min(xs), max(xs)
                miny, maxy = min(ys), max(ys)
                wall_rects.append(pygame.Rect(ox + minx, oy + miny, maxx - minx, maxy - miny))

    game_map.wall_rects = wall_rects


def collect_interact_zones(game_map):
    """Populate game_map.interact_zones from Rooms and Interactable layers."""
    interact_zones = []

    # --- Rooms (e.g., bathroom) ---
    try:
        room_layer = game_map.tmx_data.get_layer_by_name("Rooms")
        for obj in room_layer:  # ✅ iterate directly
            name = getattr(obj, 'name', '') or ''
            if name.lower() == "bathroom":
                rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                interact_zones.append(InteractZone(rect, ["bathroom"]))
    except Exception as e:
        print(f"[WARN] Could not load 'Rooms' layer: {e}")

    # --- Interactables with 'use' property ---
    try:
        interact_layer = game_map.tmx_data.get_layer_by_name("Interactable")
        for obj in interact_layer:  # ✅ iterate directly
            props = getattr(obj, 'properties', {}) or {}
            if isinstance(props, dict) and "use" in props:
                use_string = props["use"]
                uses = [u.strip().lower() for u in use_string.split(",")]
                rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                interact_zones.append(InteractZone(rect, uses))

    except Exception as e:
        print(f"[WARN] Could not load 'Interactable' layer: {e}")

    game_map.interact_zones = interact_zones


def spawn_player(game_map):
    """
    Create the player sprite at the 'player' spawn point from the TMX map.

    Args:
        game_map (GameMap): The loaded map object.

    Returns:
        Player: The initialized player object.
    """
    player_obj = game_map.get_object('player')
    if player_obj:
        player_world_pos = (player_obj.x, player_obj.y)
    else:
        player_world_pos = (0, 0)
    return Player(player_world_pos)


def _handle_input():
    """
    Process keyboard input for player movement.

    Returns:
        tuple: A normalized (x, y) movement vector.
    """
    keys = pygame.key.get_pressed()
    move_x = 0.0
    move_y = 0.0
    if keys[pygame.K_LEFT]:
        move_x -= 1.0
    if keys[pygame.K_RIGHT]:
        move_x += 1.0
    if keys[pygame.K_UP]:
        move_y -= 1.0
    if keys[pygame.K_DOWN]:
        move_y += 1.0

    # Normalize diagonal movement
    if move_x != 0 and move_y != 0:
        diag = (2 ** 0.5) / 2.0
        move_x *= diag
        move_y *= diag

    return move_x, move_y


def _clamp_proposed(proposed_x, proposed_y, player, game_map):
    """
    Prevent the player from moving outside the map boundaries.

    Args:
        proposed_x (float): The player's intended x-position.
        proposed_y (float): The player's intended y-position.
        player (Player): The player object.
        game_map (GameMap): The map object.

    Returns:
        tuple: The clamped (x, y) position.
    """
    map_w = game_map.tmx_data.width * game_map.tmx_data.tilewidth
    map_h = game_map.tmx_data.height * game_map.tmx_data.tileheight
    pw, ph = player.image.get_size()

    min_midx = pw // 2
    max_midx = map_w - (pw // 2)
    min_midbottom_y = ph
    max_midbottom_y = map_h

    if proposed_x < min_midx:
        proposed_x = min_midx
    elif proposed_x > max_midx:
        proposed_x = max_midx

    if proposed_y < min_midbottom_y:
        proposed_y = min_midbottom_y
    elif proposed_y > max_midbottom_y:
        proposed_y = max_midbottom_y

    return proposed_x, proposed_y


def _check_blocked(player_rect, wall_rects):
    """
    Check if the player's rectangle collides with any wall.
    """
    for wall in wall_rects:
        if player_rect.colliderect(wall):
            return True
    return False


def _process_interact_zones(game_map, player, dt):
    """
    Check for player interaction with special zones and apply their effects.

    Args:
        game_map (GameMap): The map object containing interact zones.
        player (Player): The player object.
        dt (float): The time delta since the last frame.
    """
    player_hitbox = player.get_hitbox_world()

    # Reset all zone-related flags before applying effects
    player.state.in_bathroom = False
    player.state.near_food = False
    player.state.near_rest = False
    player.state.near_caffeine = False

    # Check each interact zone for overlap and apply effects
    for zone in getattr(game_map, 'interact_zones', []):
        if zone.check_overlap(player_hitbox):
            zone.apply_effect(player.state, dt)

    # Apply time-based updates (e.g. refill if timers pass thresholds)
    player.state.update(dt)

    from task_manager import get_random_failure_task

def _assign_task(player_state, dialogue_box):
    """
    Assigns a new task to the player if they have a failure state.

    Args:
        player_state (PlayerState): The current state of the player.
        dialogue_box (DialogueBox): The UI element for showing messages.
    """
    if player_state.current_task is not None:
        return False

    if player_state.failure_reason:
        task = get_random_failure_task(player_state.failure_reason)
        if task:
            print(f"[TASK ASSIGNED] Failure recovery: {task['task']}")
            player_state.current_task = task
            player_state.task_timer = 0.0
            dialogue_box.show_message(task["task"])
    return 

def _update_task_progress(game_map, player, dialogue_box, dt):
    """
    Updates the player's current task progress if they are in a recovery zone.

    Args:
        game_map (GameMap): The map object.
        player (Player): The player object.
        dialogue_box (DialogueBox): The UI element for showing messages.
        dt (float): The time delta since the last frame.
    """
    task = player.state.current_task
    if not task:
        return

    recovery_point = task.get("recovery_point", "").lower()
    required_time = float(task.get("recovery_time", 5.0))
    player_hitbox = player.get_hitbox_world()

    for zone in getattr(game_map, 'interact_zones', []):
        if recovery_point in zone.uses and zone.check_overlap(player_hitbox):
            player.state.task_timer += dt

            # Compute the % complete
            progress_ratio = min(player.state.task_timer / required_time, 1.0)

            # Update the corresponding bar gradually
            reason = player.state.failure_reason
            if reason == "hunger":
                player.state.hunger = progress_ratio * 100.0
            elif reason == "fatigue":
                player.state.fatigue = progress_ratio * 100.0
            elif reason == "bathroom":
                player.state.bathroom = progress_ratio * 100.0

            if player.state.task_timer >= required_time:
                print(f"[TASK COMPLETE] {task['task']}")
                player.state.current_task = None
                player.state.task_timer = 0.0
                player.state.failure_reason = None
                dialogue_box.visible = False

            return

def main():
    """
    The main entry point and game loop for the simulation.
    """
    # Refactored main: use helper functions for clarity
    screen, clock, font = _init_pygame()
    dialogue_box = DialogueBox(screen, font, width=760, height=100)

    # path to top-level map from engine/ folder
    base = os.path.dirname(os.path.dirname(__file__))
    map_path = os.path.join(base, "office_map.tmx")
    game_map = GameMap(map_path)

    # Prepare collision & interact zones
    collect_collision_rects(game_map)
    collect_interact_zones(game_map)

    # Spawn player
    player = spawn_player(game_map)

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Input and movement
        move_x, move_y = _handle_input()

        # Movement speed in pixels per second
        speed = 120.0
        proposed_x = player.world_x + move_x * speed * dt
        proposed_y = player.world_y + move_y * speed * dt

        # Clamp proposed position to map bounds
        proposed_x, proposed_y = _clamp_proposed(proposed_x, proposed_y, player, game_map)

        # Create a collision rect with same alignment as drawing (midbottom)
        player_rect = player.image.get_rect()
        player_rect.midbottom = (proposed_x, proposed_y)

        # Check for collisions
        blocked = _check_blocked(player_rect, getattr(game_map, 'wall_rects', []))

        # Only move if not colliding
        if not blocked:
            player.world_x = proposed_x
            player.world_y = proposed_y
            player.rect.midbottom = (player.world_x, player.world_y)

        # Determine animation direction based on last input (0=down,1=left,2=right,3=up)
        direction = None
        if move_x < 0:
            direction = 1
        elif move_x > 0:
            direction = 2
        elif move_y < 0:
            direction = 3
        elif move_y > 0:
            direction = 0

        # Update player animation/state
        player.update(dt, direction)
        dialogue_box.update(dt) 

        # Run core update steps
        _process_interact_zones(game_map, player, dt)
        _assign_task(player.state, dialogue_box)
        _update_task_progress(game_map, player, dialogue_box, dt)

        # Draw world and UI
        game_map.draw(screen)
        sx, sy = game_map.world_to_screen(player.world_x, player.world_y)
        player.draw_at(screen, sx, sy)
        dialogue_box.draw(screen)
        draw_player_state_hud(screen, player.state)

        pygame.display.flip()

    pygame.quit()




if __name__ == "__main__":
    main()