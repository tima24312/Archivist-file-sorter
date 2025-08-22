from dataclasses import dataclass, field
from typing import List, Any
from core.scanner import FileInfo
import os
import datetime
import re

# --- Base Classes for Conditions and Actions ---

class Condition:
    def matches(self, file: FileInfo) -> bool:
        raise NotImplementedError

class Action:
    def execute(self, file: FileInfo) -> str:
        """Returns the new path for the file."""
        raise NotImplementedError

# --- Concrete Conditions ---

class ExtensionCondition(Condition):
    def __init__(self, extensions: List[str]):
        self.extensions = [ext.lower() for ext in extensions]
    def matches(self, file: FileInfo) -> bool:
        file_ext = os.path.splitext(file.path)[1].lower()
        return file_ext in self.extensions

class NameContainsCondition(Condition):
    def __init__(self, keywords: List[str], case_sensitive: bool = False):
        self.keywords = [k.lower() for k in keywords] if not case_sensitive else keywords
        self.case_sensitive = case_sensitive
    def matches(self, file: FileInfo) -> bool:
        filename = os.path.basename(file.path)
        if not self.case_sensitive:
            filename = filename.lower()
        return any(keyword in filename for keyword in self.keywords)

class RegexCondition(Condition):
    def __init__(self, pattern: str):
        try:
            self.regex = re.compile(pattern)
        except re.error:
            self.regex = None
    def matches(self, file: FileInfo) -> bool:
        if not self.regex:
            return False
        return self.regex.search(os.path.basename(file.path)) is not None

class SizeCondition(Condition):
    def __init__(self, size_mb: int, mode: str = 'greater'):
        self.size_bytes = size_mb * 1024 * 1024
        self.mode = mode # 'greater' or 'less'
    def matches(self, file: FileInfo) -> bool:
        if self.mode == 'greater':
            return file.size > self.size_bytes
        elif self.mode == 'less':
            return file.size < self.size_bytes
        return False

class DateCondition(Condition):
    def __init__(self, days: int, mode: str = 'older'):
        self.days = days
        self.mode = mode # 'older' or 'newer'
    def matches(self, file: FileInfo) -> bool:
        file_mod_time = datetime.datetime.fromtimestamp(file.mod_time)
        now = datetime.datetime.now()
        delta = now - file_mod_time
        if self.mode == 'older':
            return delta.days > self.days
        elif self.mode == 'newer':
            return delta.days < self.days
        return False

# --- Concrete Actions ---

class MoveAction(Action):
    def __init__(self, target_folder: str):
        self.target_folder = target_folder
    def execute(self, file: FileInfo) -> str:
        filename = os.path.basename(file.path)
        return os.path.join(self.target_folder, filename)

class CopyAction(Action):
    def __init__(self, target_folder: str):
        self.target_folder = target_folder
    def execute(self, file: FileInfo) -> str:
        filename = os.path.basename(file.path)
        return os.path.join(self.target_folder, filename)

class RenameAction(Action):
    def __init__(self, pattern: str):
        self.pattern = pattern # e.g., "{date}_{name}{ext}"

    def execute(self, file: FileInfo) -> str:
        directory = os.path.dirname(file.path)
        name, ext = os.path.splitext(os.path.basename(file.path))
        
        date_str = datetime.datetime.fromtimestamp(file.mod_time).strftime('%Y-%m-%d')

        new_name = self.pattern.format(
            name=name,
            ext=ext,
            date=date_str
        )
        return os.path.join(directory, new_name)


# --- Rule and Engine ---

@dataclass
class Rule:
    name: str
    conditions: List[Condition]
    action: Action

@dataclass
class PlannedChange:
    file: FileInfo
    new_path: str
    rule_name: str
    action: Action # Pass the action itself for later execution

class RuleEngine:
    def __init__(self, rules: List[Rule]):
        self.rules = rules
    def process_files(self, files: List[FileInfo]) -> List[PlannedChange]:
        changes = []
        for file in files:
            for rule in self.rules:
                if all(cond.matches(file) for cond in rule.conditions):
                    new_path = rule.action.execute(file)
                    # Prevent moving/renaming to the same path
                    if new_path != file.path:
                        changes.append(PlannedChange(file, new_path, rule.name, rule.action))
                    break
        return changes