import json
import os
from typing import List
from dataclasses import asdict

# Note: We are storing dicts, not PlannedChange objects directly in the JSON

STATE_FILE_NAME = ".sorter_undo.json"

def save_state(changes: List[dict], directory: str):
    """Saves the list of changes to a state file in the target directory."""
    state_path = os.path.join(directory, STATE_FILE_NAME)
    try:
        with open(state_path, 'w') as f:
            json.dump(changes, f, indent=4)
        print(f"State saved to {state_path}")
        return True
    except IOError as e:
        print(f"Error saving state file: {e}")
        return False

def load_state(directory: str) -> List[dict]:
    """Loads the list of changes from a state file."""
    state_path = os.path.join(directory, STATE_FILE_NAME)
    if not os.path.exists(state_path):
        return []
    
    try:
        with open(state_path, 'r') as f:
            return json.load(f)
    except (IOError, json.JSONDecodeError) as e:
        print(f"Error loading state file: {e}")
        return []
