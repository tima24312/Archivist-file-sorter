from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, 
    QDialogButtonBox, QLabel
)
from PyQt5.QtCore import Qt
from typing import List
from core.rule_engine import Rule, Condition, MoveAction, CopyAction, RenameAction

class SuggestionDialog(QDialog):
    def __init__(self, suggestions: List[Rule], parent=None):
        super().__init__(parent)
        self.suggestions = suggestions  # Store the suggestions
        self.setWindowTitle("Smart Suggestions")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<b>We've analyzed your folder and suggest the following rules:</b>"))

        self.list_widget = QListWidget()
        for rule in self.suggestions:
            # Use a custom widget or just text with a tooltip for better descriptions
            item = QListWidgetItem(f"{rule.name}")
            item.setToolTip(self.describe_rule(rule))
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked) # Check all by default
            self.list_widget.addItem(item)
        
        layout.addWidget(self.list_widget)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def describe_rule(self, rule: Rule) -> str:
        """Creates a simple, human-readable description of a rule."""
        condition_parts = []
        for cond in rule.conditions:
            # This can be expanded to be more descriptive
            condition_parts.append(cond.__class__.__name__.replace("Condition", ""))
        
        action_part = rule.action.__class__.__name__.replace("Action", "")

        conditions_str = " and ".join(condition_parts)
        return f"IF {conditions_str} THEN {action_part}"

    def get_selected_rules(self) -> List[Rule]:
        """Returns the rules that are checked in the list."""
        selected_rules = []
        for i in range(self.list_widget.count()):
            if self.list_widget.item(i).checkState() == Qt.Checked:
                selected_rules.append(self.suggestions[i])
        return selected_rules