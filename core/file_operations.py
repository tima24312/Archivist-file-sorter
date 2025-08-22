import os
import shutil
from typing import List, Tuple, Dict, Any
from core.rule_engine import PlannedChange, MoveAction, CopyAction, RenameAction

def execute_changes(changes: List[PlannedChange]) -> Tuple[int, List]:
    """
    Executes the planned file operations based on the action type.
    """
    success_count = 0
    errors = []

    for change in changes:
        original_path = change.file.path
        new_path = change.new_path

        try:
            destination_dir = os.path.dirname(new_path)
            if not os.path.exists(destination_dir):
                os.makedirs(destination_dir, exist_ok=True)
            
            if isinstance(change.action, (MoveAction, RenameAction)):
                shutil.move(original_path, new_path)
                print(f"Moved/Renamed: {original_path} -> {new_path}")
            elif isinstance(change.action, CopyAction):
                shutil.copy2(original_path, new_path) # copy2 preserves metadata
                print(f"Copied: {original_path} -> {new_path}")
            
            success_count += 1
        except (IOError, OSError) as e:
            print(f"Error applying change for {original_path}: {e}")
            errors.append((change, str(e)))
    
    return success_count, errors

def rollback_changes(changes: List[Dict[str, Any]]) -> Tuple[int, List]:
    """
    Rolls back file operations based on the saved action type.
    """
    success_count = 0
    errors = []

    for change in changes:
        original_path = change.get('original_path')
        new_path = change.get('new_path')
        action_type = change.get('action_type')

        if not original_path or not new_path or not action_type:
            errors.append((change, "Invalid change data for rollback."))
            continue

        try:
            if action_type in ["move", "rename"]:
                # Move the file back to its original location
                if os.path.exists(new_path):
                    original_dir = os.path.dirname(original_path)
                    if not os.path.exists(original_dir):
                        os.makedirs(original_dir, exist_ok=True)
                    shutil.move(new_path, original_path)
                    print(f"Rolled back (move): {new_path} -> {original_path}")
                    success_count += 1
                else:
                    errors.append((change, f"File not found at new path: {new_path}"))
            
            elif action_type == "copy":
                # Delete the copied file
                if os.path.exists(new_path):
                    os.remove(new_path)
                    print(f"Rolled back (delete copy): {new_path}")
                    success_count += 1
                # No error if it's already gone

        except (IOError, OSError) as e:
            print(f"Error rolling back change for {new_path}: {e}")
            errors.append((change, str(e)))
    
    return success_count, errors