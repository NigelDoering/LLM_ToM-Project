"""
task_manager.py: Manages loading and retrieving tasks for the player.

This module is responsible for loading task definitions from a JSON file,
specifically tasks that are assigned to the player when one of their needs
(like hunger or fatigue) drops to zero. It provides a function to get a
random task based on the reason for the failure.
"""

import json
import os
import random

# Load once and reuse
FAILURE_TASKS = {}

def load_failure_tasks():
    """
    Loads and parses the failure tasks from the JSON file.

    This function reads `tasks/failure_tasks.json`, which is expected to be a
    list of task objects. It then organizes this data into a dictionary where
    keys are the `failure_reason` (e.g., "hunger") and values are lists of
    corresponding tasks. This allows for efficient lookups.

    The loaded data is stored in the global `FAILURE_TASKS` dictionary.
    """
    global FAILURE_TASKS
    path = os.path.join(os.path.dirname(__file__), 'tasks/failure_tasks.json')
    with open(path, 'r') as f:
        data = json.load(f)

    # Convert flat list to dict keyed by failure_reason
    failure_dict = {}
    for entry in data:
        reason = entry.get("failure_reason")
        if not reason:
            continue
        failure_dict.setdefault(reason, []).append({
            "task": entry["task"],
            "recovery_point": entry["recovery_point"],
            "recovery_time": entry["recovery_time"]
        })
    FAILURE_TASKS = failure_dict

def get_random_failure_task(reason):
    """
    Selects a random failure task for a given reason.

    If the tasks have not been loaded yet, this function will trigger the
    loading process.

    Args:
        reason (str): The reason for the failure, which corresponds to a key
                      in the loaded tasks dictionary (e.g., "hunger", "fatigue").

    Returns:
        dict or None: A dictionary representing a single task, or None if no
                      tasks are found for the given reason.
    """
    if not FAILURE_TASKS:
        load_failure_tasks()

    if reason not in FAILURE_TASKS:
        print(f"[WARN] No failure tasks defined for reason: {reason}")
        return None

    tasks = FAILURE_TASKS[reason]
    return random.choice(tasks) if isinstance(tasks, list) and tasks else None