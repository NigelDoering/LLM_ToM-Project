# Office Simulation Game

This project is a simple 2D office simulation game built with Python and Pygame. The player can navigate an office environment, interact with objects, and perform tasks.

## Setup and Installation

This project uses `uv` to manage the Python environment and dependencies. The required packages are listed in the `game/environment.yml` file.

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed on your system.

### Environment Setup

1.  **Create the virtual environment:**
    Open your terminal and navigate to the root of the project directory. Then, run the following command to create a virtual environment named `.venv` from the `environment.yml` file:

    ```bash
    uv venv -p 3.10
    ```

2.  **Sync dependencies**
    Next, sync the environment with the dependencies listed in the `environment.yml` file:
    ```bash
    uv pip sync game/environment.yml
    ```

3.  **Activate the virtual environment:**
    Activate the newly created environment:
    ```bash
    source .venv/bin/activate
    ```

## How to Run the Project

Once the environment is set up and activated, you can run the game from the `game/engine` directory:

```bash
cd game/engine
python main.py
```

This will launch the game window, and you can control the player using the arrow keys.

## Project Structure and File Descriptions

Here is a breakdown of the important files and directories in the project:

-   **`game/`**: The main directory containing all game-related files.
    -   **`assets/`**: Contains all game assets, such as tile sets for the map and player character sprites.
    -   **`engine/`**: The core game logic.
        -   `main.py`: The main entry point of the game. It initializes Pygame, handles the game loop, and manages player interactions.
        -   `player.py`: Defines the `Player` class, which manages the player's state, movement, and animations.
        -   `map.py`:  This file is in both the `game/` and `game/engine` directories. It is responsible for loading and rendering the game map from a TMX file.
        -   `dialogue_box.py`: Manages the display of dialogue boxes in the game.
        -   `interact_zones.py`: Defines zones in the game that the player can interact with.
        -   `task_manager.py`: Manages tasks that the player can be assigned.
        -   `ui.py`: Handles the user interface, such as displaying the player's state.
    -   **`environment.yml`**: A file that lists the project's dependencies for `conda` and `pip`.
    -   **`office_map.tmx`**: The TMX file that defines the game's map layout, created with the Tiled Map Editor.
-   **`tiled_project/`**: Contains the Tiled project files for map creation.
-   **`utils/`**: A directory for utility scripts (currently empty).
-   **`README.md`**: The file you are currently reading. It provides an overview of the project and instructions on how to set it up and run it.
