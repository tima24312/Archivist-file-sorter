from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, 
    QPushButton, QLabel, QComboBox, QDialogButtonBox, QFrame,
    QStackedWidget, QWidget, QSpinBox, QScrollArea, QMessageBox
)
from PyQt5.QtCore import Qt
from functools import partial
from core.rule_engine import (
    Rule, ExtensionCondition, NameContainsCondition, RegexCondition,
    SizeCondition, DateCondition, MoveAction, RenameAction, CopyAction, Condition
)

class ConditionRow(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Has Extension In", "Name Contains", "Filename Matches Regex", "Size Is", "Date Is"])
        layout.addWidget(self.type_combo)
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("values, separated, by, comma")
        self.stacked_widget.addWidget(self.text_edit)
        size_widget = QWidget()
        size_layout = QHBoxLayout(size_widget)
        self.size_mode_combo = QComboBox()
        self.size_mode_combo.addItems(["greater than", "less than"])
        self.size_spinbox = QSpinBox()
        self.size_spinbox.setRange(1, 10000)
        self.size_unit_combo = QComboBox()
        self.size_unit_combo.addItems(["MB", "KB", "GB"])
        size_layout.addWidget(self.size_mode_combo)
        size_layout.addWidget(self.size_spinbox)
        size_layout.addWidget(self.size_unit_combo)
        self.stacked_widget.addWidget(size_widget)
        date_widget = QWidget()
        date_layout = QHBoxLayout(date_widget)
        self.date_mode_combo = QComboBox()
        self.date_mode_combo.addItems(["older than", "newer than"])
        self.date_spinbox = QSpinBox()
        self.date_spinbox.setRange(1, 10000)
        self.date_spinbox.setSuffix(" days")
        date_layout.addWidget(self.date_mode_combo)
        date_layout.addWidget(self.date_spinbox)
        self.stacked_widget.addWidget(date_widget)
        self.type_combo.currentIndexChanged.connect(self.update_input_widget)
        self.remove_button = QPushButton("➖")
        layout.addWidget(self.remove_button)

    def update_input_widget(self, index):
        if index == 2: # Regex
            self.text_edit.setPlaceholderText("your-regex-pattern")
        else: # Extension or Name Contains
            self.text_edit.setPlaceholderText("values, separated, by, comma")
        
        if index <= 2: self.stacked_widget.setCurrentIndex(0)
        elif index == 3: self.stacked_widget.setCurrentIndex(1)
        elif index == 4: self.stacked_widget.setCurrentIndex(2)

class RuleEditorDialog(QDialog):
    def __init__(self, parent=None, rule_to_edit=None):
        super().__init__(parent)
        self.setWindowTitle("Rule Editor")
        self.setMinimumWidth(550)
        self.condition_rows = []
        self.setup_ui()
        self.setup_connections()
        if rule_to_edit:
            self.populate_data(rule_to_edit)
        else:
            self.add_condition_row()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(QLabel("<b>Rule Name:</b>"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g., Sort Holiday Pictures")
        main_layout.addWidget(self.name_edit)
        main_layout.addWidget(QFrame(frameShape=QFrame.HLine))
        main_layout.addWidget(QLabel("<b>Conditions</b> (IF file matches ALL of these):"))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        self.conditions_layout = QVBoxLayout(scroll_content)
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)
        self.add_cond_button = QPushButton("➕ Add Condition")
        main_layout.addWidget(self.add_cond_button)
        main_layout.addWidget(QFrame(frameShape=QFrame.HLine))
        main_layout.addWidget(QLabel("<b>Action</b> (THEN...)"))
        self.action_type_combo = QComboBox()
        self.action_type_combo.addItems(["Move to Subfolder", "Copy to Subfolder", "Rename File"])
        main_layout.addWidget(self.action_type_combo)
        self.action_stacked_widget = QStackedWidget()
        main_layout.addWidget(self.action_stacked_widget)
        self.move_copy_edit = QLineEdit()
        self.move_copy_edit.setPlaceholderText("e.g., Images/Holidays")
        self.action_stacked_widget.addWidget(self.move_copy_edit)
        rename_widget = QWidget()
        rename_layout = QVBoxLayout(rename_widget)
        rename_layout.setContentsMargins(0,0,0,0)
        self.rename_action_edit = QLineEdit()
        self.rename_action_edit.setPlaceholderText("e.g., Holiday_{date}_{name}{ext}")
        self.rename_action_edit.setToolTip("Placeholders: {name}, {ext}, {date} (YYYY-MM-DD)")
        rename_layout.addWidget(self.rename_action_edit)
        self.action_stacked_widget.addWidget(rename_widget)
        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        main_layout.addWidget(self.button_box)

    def setup_connections(self):
        self.add_cond_button.clicked.connect(self.add_condition_row)
        self.action_type_combo.currentIndexChanged.connect(self.update_action_widget)
        self.button_box.accepted.connect(self.validate_and_accept)
        self.button_box.rejected.connect(self.reject)

    def update_action_widget(self, index):
        if index <= 1: self.action_stacked_widget.setCurrentIndex(0)
        else: self.action_stacked_widget.setCurrentIndex(1)

    def validate_and_accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Validation Error", "Rule name cannot be empty.")
            return

        action_type = self.action_type_combo.currentText()
        if action_type in ["Move to Subfolder", "Copy to Subfolder"]:
            if not self.move_copy_edit.text().strip():
                QMessageBox.warning(self, "Validation Error", "Subfolder name cannot be empty for this action.")
                return
        elif action_type == "Rename File":
            if not self.rename_action_edit.text().strip():
                QMessageBox.warning(self, "Validation Error", "Rename pattern cannot be empty for this action.")
                return

        super().accept()

    def add_condition_row(self, condition: Condition = None):
        row = ConditionRow()
        row.remove_button.clicked.connect(partial(self.remove_condition_row, row))
        self.conditions_layout.addWidget(row)
        self.condition_rows.append(row)
        if condition: self.populate_condition_row(row, condition)

    def remove_condition_row(self, row_widget):
        if len(self.condition_rows) > 1:
            self.condition_rows.remove(row_widget)
            row_widget.deleteLater()

    def populate_data(self, rule: Rule):
        self.name_edit.setText(rule.name)
        if isinstance(rule.action, (MoveAction, CopyAction)):
            self.action_type_combo.setCurrentText("Move to Subfolder" if isinstance(rule.action, MoveAction) else "Copy to Subfolder")
            self.move_copy_edit.setText(rule.action.target_folder)
        elif isinstance(rule.action, RenameAction):
            self.action_type_combo.setCurrentText("Rename File")
            self.rename_action_edit.setText(rule.action.pattern)
        for cond in rule.conditions:
            self.add_condition_row(cond)

    def populate_condition_row(self, row: ConditionRow, cond: Condition):
        if isinstance(cond, ExtensionCondition):
            row.type_combo.setCurrentText("Has Extension In")
            row.text_edit.setText(", ".join(cond.extensions))
        elif isinstance(cond, NameContainsCondition):
            row.type_combo.setCurrentText("Name Contains")
            row.text_edit.setText(", ".join(cond.keywords))
        elif isinstance(cond, RegexCondition):
            row.type_combo.setCurrentText("Filename Matches Regex")
            row.text_edit.setText(cond.regex.pattern if cond.regex else "")
        elif isinstance(cond, SizeCondition):
            row.type_combo.setCurrentText("Size Is")
            row.size_mode_combo.setCurrentText(f"{cond.mode} than")
            if cond.size_bytes % (1024**3) == 0: row.size_spinbox.setValue(cond.size_bytes//(1024**3)); row.size_unit_combo.setCurrentText("GB")
            elif cond.size_bytes % (1024**2) == 0: row.size_spinbox.setValue(cond.size_bytes//(1024**2)); row.size_unit_combo.setCurrentText("MB")
            else: row.size_spinbox.setValue(cond.size_bytes//1024); row.size_unit_combo.setCurrentText("KB")
        elif isinstance(cond, DateCondition):
            row.type_combo.setCurrentText("Date Is")
            row.date_mode_combo.setCurrentText(f"{cond.mode} than")
            row.date_spinbox.setValue(cond.days)

    def get_rule_from_data(self) -> Rule:
        rule_name = self.name_edit.text().strip()
        conditions = []
        for row in self.condition_rows:
            cond_type = row.type_combo.currentText()
            condition = None
            if cond_type == "Has Extension In":
                vals = [v.strip() for v in row.text_edit.text().split(',') if v]
                if vals: condition = ExtensionCondition([v if v.startswith('.') else '.' + v for v in vals])
            elif cond_type == "Name Contains":
                vals = [v.strip() for v in row.text_edit.text().split(',') if v]
                if vals: condition = NameContainsCondition(vals)
            elif cond_type == "Filename Matches Regex":
                val = row.text_edit.text().strip()
                if val: condition = RegexCondition(val)
            elif cond_type == "Size Is":
                mode = row.size_mode_combo.currentText().split(' ')[0]
                size_val = row.size_spinbox.value()
                unit = row.size_unit_combo.currentText()
                multiplier = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}
                size_bytes = size_val * multiplier[unit]
                condition = SizeCondition(size_mb=0, mode=mode)
                condition.size_bytes = size_bytes
            elif cond_type == "Date Is":
                mode = row.date_mode_combo.currentText().split(' ')[0]
                days = row.date_spinbox.value()
                condition = DateCondition(days, mode)
            if condition: conditions.append(condition)
        if not conditions: return None
        action = None
        action_type = self.action_type_combo.currentText()
        if action_type == "Move to Subfolder":
            val = self.move_copy_edit.text().strip()
            if val: action = MoveAction(val)
        elif action_type == "Copy to Subfolder":
            val = self.move_copy_edit.text().strip()
            if val: action = CopyAction(val)
        elif action_type == "Rename File":
            val = self.rename_action_edit.text().strip()
            if val: action = RenameAction(val)
        if rule_name and conditions and action:
            return Rule(name=rule_name, conditions=conditions, action=action)
        return None