import json
import os
from typing import List, Dict, Any
from core.rule_engine import (
    Rule, ExtensionCondition, NameContainsCondition, 
    SizeCondition, DateCondition, MoveAction, RenameAction, CopyAction,
    RegexCondition
)

PROFILES_DIR = "profiles"

def get_profile_path(profile_name: str) -> str:
    """Constructs the full path for a given profile name."""
    if not os.path.exists(PROFILES_DIR):
        os.makedirs(PROFILES_DIR)
    return os.path.join(PROFILES_DIR, f"{profile_name}.json")

def get_profile_names() -> List[str]:
    """Scans the profiles directory and returns a list of profile names."""
    if not os.path.exists(PROFILES_DIR):
        return []
    profiles = []
    for filename in os.listdir(PROFILES_DIR):
        if filename.endswith(".json"):
            profiles.append(os.path.splitext(filename)[0])
    return sorted(profiles)

def save_rules(profile_name: str, rules: List[Rule]):
    """Saves the list of rules to a specific profile file."""
    if not profile_name: return
    rules_path = get_profile_path(profile_name)
    serializable_rules = [serialize_rule(r) for r in rules if r]
    try:
        with open(rules_path, 'w') as f:
            json.dump(serializable_rules, f, indent=4)
    except IOError as e:
        print(f"Error saving profile {profile_name}: {e}")

def load_rules(profile_name: str) -> List[Rule]:
    """Loads rules from a specific profile file."""
    if not profile_name: return []
    rules_path = get_profile_path(profile_name)
    if not os.path.exists(rules_path):
        return []
    try:
        with open(rules_path, 'r') as f:
            data = json.load(f)
            return [deserialize_rule(d) for d in data if d]
    except (IOError, json.JSONDecodeError) as e:
        print(f"Error loading profile {profile_name}: {e}")
        return []

def delete_profile(profile_name: str):
    """Deletes a profile file."""
    if not profile_name: return
    try:
        os.remove(get_profile_path(profile_name))
    except OSError as e:
        print(f"Error deleting profile {profile_name}: {e}")

def rename_profile(old_name: str, new_name: str):
    """Renames a profile file."""
    if not old_name or not new_name or old_name == new_name:
        return
    try:
        os.rename(get_profile_path(old_name), get_profile_path(new_name))
    except OSError as e:
        print(f"Error renaming profile {old_name} to {new_name}: {e}")

def serialize_rule(rule: Rule) -> Dict[str, Any]:
    conditions = []
    for cond in rule.conditions:
        if isinstance(cond, ExtensionCondition): conditions.append({"type": "extension", "value": cond.extensions})
        elif isinstance(cond, NameContainsCondition): conditions.append({"type": "name_contains", "value": cond.keywords, "case_sensitive": cond.case_sensitive})
        elif isinstance(cond, SizeCondition): conditions.append({"type": "size", "value": cond.size_bytes, "mode": cond.mode})
        elif isinstance(cond, DateCondition): conditions.append({"type": "date", "value": cond.days, "mode": cond.mode})
        elif isinstance(cond, RegexCondition): conditions.append({"type": "regex", "value": cond.regex.pattern if cond.regex else ""})
    action = None
    if isinstance(rule.action, MoveAction): action = {"type": "move", "value": rule.action.target_folder}
    elif isinstance(rule.action, RenameAction): action = {"type": "rename", "value": rule.action.pattern}
    elif isinstance(rule.action, CopyAction): action = {"type": "copy", "value": rule.action.target_folder}
    if not action or not conditions: return None
    return {"name": rule.name, "conditions": conditions, "action": action}

def deserialize_rule(data: Dict[str, Any]) -> Rule:
    conditions = []
    for cond_data in data["conditions"]:
        cond_type = cond_data.get("type")
        if cond_type == "extension": conditions.append(ExtensionCondition(cond_data["value"]))
        elif cond_type == "name_contains": conditions.append(NameContainsCondition(cond_data["value"], cond_data.get("case_sensitive", False)))
        elif cond_type == "size": 
            size_in_bytes = cond_data.get("value") if cond_data.get("value", 0) > 10000 else cond_data.get("value", 0) * 1024 * 1024
            condition = SizeCondition(size_mb=0, mode=cond_data.get("mode", 'greater'))
            condition.size_bytes = size_in_bytes
            conditions.append(condition)
        elif cond_type == "date": conditions.append(DateCondition(cond_data["value"], cond_data.get("mode", 'older')))
        elif cond_type == "regex": conditions.append(RegexCondition(cond_data["value"]))
    action = None
    action_data = data.get("action", {})
    action_type = action_data.get("type")
    if action_type == "move": action = MoveAction(action_data["value"])
    elif action_type == "rename": action = RenameAction(action_data["value"])
    elif action_type == "copy": action = CopyAction(action_data["value"])
    if not action or not conditions: return None
    return Rule(name=data["name"], conditions=conditions, action=action)