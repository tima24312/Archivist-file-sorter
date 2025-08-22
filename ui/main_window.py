import os
import subprocess
import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLineEdit, QLabel, QFileDialog, QInputDialog,
                             QSplitter, QFrame, QCheckBox, QMessageBox,
                             QListWidget, QListWidgetItem, QDialog, QComboBox, QHeaderView)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QModelIndex
from PyQt5.QtGui import QStandardItemModel, QStandardItem, QColor
from ui.theme import FLUENT_QSS
from ui.rule_editor_dialog import RuleEditorDialog
from ui.suggestion_dialog import SuggestionDialog
from ui.widgets.file_tree import FilePreviewTree
from core.scanner import scan_directory, format_size, ScanResult
from core.rule_engine import Rule, ExtensionCondition, NameContainsCondition, MoveAction, RenameAction, CopyAction, RuleEngine
from core.state_manager import save_state, load_state
from core.file_operations import execute_changes, rollback_changes
from core.rule_manager import save_rules, load_rules, get_profile_names, delete_profile, rename_profile
from core.suggestions import generate_suggestions

class ScannerThread(QThread):
    scan_finished = pyqtSignal(object)
    def __init__(self, path, recursive):
        super().__init__()
        self.path = path
        self.recursive = recursive
    def run(self):
        result = scan_directory(self.path, self.recursive)
        self.scan_finished.emit(result)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_scan_result = None
        self.planned_changes = []
        self.rules = []
        self.current_profile = ""
        self.setWindowTitle("Archivist - Smart File Sorter")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet(FLUENT_QSS)
        self.setup_ui()
        self.setup_connections()
        self.load_profiles()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(10, 10, 10, 10)
        top_layout = QHBoxLayout()
        top_layout.setSpacing(8)
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Select a folder to scan...")
        self.recursive_checkbox = QCheckBox("Scan Subfolders")
        self.recursive_checkbox.setChecked(True)
        self.browse_button = QPushButton("Browse...")
        top_layout.addWidget(self.path_edit)
        top_layout.addWidget(self.recursive_checkbox)
        top_layout.addWidget(self.browse_button)
        main_layout.addLayout(top_layout)
        main_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(main_splitter)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0,0,5,0)
        profile_box = QFrame()
        profile_box_layout = QVBoxLayout(profile_box)
        profile_box_layout.addWidget(QLabel("<b>Profile</b>"))
        profile_combo_layout = QHBoxLayout()
        self.profile_combo = QComboBox()
        self.rename_profile_button = QPushButton("✏️")
        self.save_profile_button = QPushButton("💾")
        self.delete_profile_button = QPushButton("🗑️")
        profile_combo_layout.addWidget(self.profile_combo)
        profile_combo_layout.addWidget(self.rename_profile_button)
        profile_combo_layout.addWidget(self.save_profile_button)
        profile_combo_layout.addWidget(self.delete_profile_button)
        profile_box_layout.addLayout(profile_combo_layout)
        left_layout.addWidget(profile_box)
        rules_box = QFrame()
        rules_box_layout = QVBoxLayout(rules_box)
        rules_box_layout.addWidget(QLabel("<b>Sorting Rules</b>"))
        self.rules_list_widget = QListWidget()
        rules_box_layout.addWidget(self.rules_list_widget)
        rule_buttons_layout = QHBoxLayout()
        rule_buttons_layout.addStretch()
        self.add_rule_button = QPushButton("➕ Add")
        self.edit_rule_button = QPushButton("✏️ Edit")
        self.remove_rule_button = QPushButton("➖ Remove")
        rule_buttons_layout.addWidget(self.add_rule_button)
        rule_buttons_layout.addWidget(self.edit_rule_button)
        rule_buttons_layout.addWidget(self.remove_rule_button)
        rules_box_layout.addLayout(rule_buttons_layout)
        left_layout.addWidget(rules_box)
        main_splitter.addWidget(left_panel)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(5,0,0,0)
        action_buttons_layout = QHBoxLayout()
        self.stats_label = QLabel("Select a folder to begin.")
        self.stats_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.suggestions_button = QPushButton("💡")
        self.suggestions_button.setEnabled(False)
        self.simulate_button = QPushButton("▶️")
        self.simulate_button.setObjectName("simulate_button")
        self.apply_button = QPushButton("✅")
        self.apply_button.setObjectName("apply_button")
        self.apply_button.setVisible(False)
        self.rollback_button = QPushButton("↩️")
        action_buttons_layout.addWidget(self.stats_label)
        action_buttons_layout.addStretch()
        action_buttons_layout.addWidget(self.suggestions_button)
        action_buttons_layout.addWidget(self.simulate_button)
        action_buttons_layout.addWidget(self.apply_button)
        action_buttons_layout.addWidget(self.rollback_button)
        right_layout.addLayout(action_buttons_layout)
        self.preview_tree = FilePreviewTree()
        self.preview_model = QStandardItemModel()
        self.preview_tree.setModel(self.preview_model)
        self.preview_model.setHorizontalHeaderLabels(['Status', 'Original Path', 'New Path'])
        header = self.preview_tree.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Interactive)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        self.preview_tree.setColumnWidth(1, 350)
        right_layout.addWidget(self.preview_tree)
        main_splitter.addWidget(right_panel)
        main_splitter.setSizes([350, 850])

    def setup_connections(self):
        self.browse_button.clicked.connect(self.browse_folder)
        self.suggestions_button.clicked.connect(self.show_suggestions)
        self.simulate_button.clicked.connect(self.simulate_sorting)
        self.apply_button.clicked.connect(self.apply_changes)
        self.rollback_button.clicked.connect(self.rollback)
        self.add_rule_button.clicked.connect(self.add_rule)
        self.edit_rule_button.clicked.connect(self.edit_rule)
        self.remove_rule_button.clicked.connect(self.remove_rule)
        self.rules_list_widget.itemDoubleClicked.connect(self.edit_rule)
        self.profile_combo.currentIndexChanged.connect(self.profile_changed)
        self.save_profile_button.clicked.connect(self.save_profile)
        self.rename_profile_button.clicked.connect(self.rename_profile)
        self.delete_profile_button.clicked.connect(self.delete_profile)
        self.preview_tree.exclude_file_requested.connect(self.exclude_file)

    def rename_profile(self):
        if not self.current_profile: return
        new_name, ok = QInputDialog.getText(self, "Rename Profile", "Enter new name:", text=self.current_profile)
        if ok and new_name and new_name != self.current_profile:
            if new_name in get_profile_names():
                QMessageBox.warning(self, "Error", "A profile with this name already exists.")
                return
            rename_profile(self.current_profile, new_name)
            self.load_profiles()
            self.profile_combo.setCurrentText(new_name)

    # ... (rest of the methods are mostly unchanged) ...
    def show_suggestions(self):
        if not self.current_scan_result: return
        suggestions = generate_suggestions(self.current_scan_result)
        if not suggestions:
            QMessageBox.information(self, "Suggestions", "No new suggestions found for this folder.")
            return
        dialog = SuggestionDialog(suggestions, self)
        if dialog.exec_() == QDialog.Accepted:
            selected_rules = dialog.get_selected_rules()
            for rule in selected_rules:
                self.add_rule(rule_to_add=rule)

    def add_rule(self, rule_to_add: Rule = None):
        if rule_to_add:
            new_rule = rule_to_add
        else:
            dialog = RuleEditorDialog(self)
            if dialog.exec_() != QDialog.Accepted:
                return
            new_rule = dialog.get_rule_from_data()
        if new_rule:
            self.rules.append(new_rule)
            save_rules(self.current_profile, self.rules)
            self.refresh_rule_list()

    def on_scan_finished(self, scan_result: ScanResult):
        self.current_scan_result = scan_result
        self.planned_changes = []
        self.apply_button.setVisible(False)
        self.suggestions_button.setEnabled(True)
        formatted_size = format_size(scan_result.total_size)
        self.stats_label.setText(f"{scan_result.total_files} files, {scan_result.total_dirs} folders ({formatted_size})")
        self.preview_model.clear()
        self.preview_model.setHorizontalHeaderLabels(['Status', 'Original Path', 'New Path'])
        for file_info in scan_result.files:
            self.preview_model.appendRow([QStandardItem("On standby"), QStandardItem(file_info.path), QStandardItem("")])

    def exclude_file(self, index: QModelIndex):
        file_path_item = self.preview_model.item(index.row(), 1)
        file_path = file_path_item.text()
        status_item = self.preview_model.item(index.row(), 0)
        status_item.setText("Excluded")
        for col in range(self.preview_model.columnCount()):
            self.preview_model.item(index.row(), col).setForeground(QColor("grey"))
        self.planned_changes = [p for p in self.planned_changes if p.file.path != file_path]
        self.stats_label.setText(f"Simulation complete. {len(self.planned_changes)} changes planned.")
        if not self.planned_changes:
            self.apply_button.setVisible(False)

    def load_profiles(self):
        profiles = get_profile_names()
        self.profile_combo.blockSignals(True)
        self.profile_combo.clear()
        self.profile_combo.addItems(profiles)
        self.profile_combo.blockSignals(False)
        if profiles:
            self.profile_changed(0)
        else:
            self.current_profile = "Default"
            self.profile_combo.addItem(self.current_profile)
            self.rules = [
                Rule("Images", [ExtensionCondition([".jpg", ".png"])], MoveAction("Images")),
                Rule("Documents", [ExtensionCondition([".pdf", ".txt"])], MoveAction("Documents"))
            ]
            save_rules(self.current_profile, self.rules)
            self.refresh_rule_list()

    def profile_changed(self, index):
        if index < 0: return
        self.current_profile = self.profile_combo.itemText(index)
        self.rules = load_rules(self.current_profile)
        self.refresh_rule_list()

    def save_profile(self):
        new_name, ok = QInputDialog.getText(self, "Save Profile", "Save profile as:", text=self.current_profile)
        if ok and new_name:
            if new_name != self.current_profile and new_name in get_profile_names():
                reply = QMessageBox.question(self, "Overwrite Profile", f"A profile named '{new_name}' already exists. Overwrite it?",
                                             QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if reply == QMessageBox.No:
                    return
            save_rules(new_name, self.rules)
            self.load_profiles()
            self.profile_combo.setCurrentText(new_name)

    def delete_profile(self):
        if not self.current_profile or len(get_profile_names()) <= 1:
            QMessageBox.warning(self, "Warning", "Cannot delete the last profile.")
            return
        reply = QMessageBox.question(self, "Confirm Deletion", f"Are you sure you want to delete the profile '{self.current_profile}'?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_profile(self.current_profile)
            self.load_profiles()

    def refresh_rule_list(self):
        self.rules_list_widget.clear()
        for rule in self.rules:
            item = QListWidgetItem(rule.name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked)
            self.rules_list_widget.addItem(item)

    def edit_rule(self):
        current_row = self.rules_list_widget.currentRow()
        if current_row < 0: return
        rule_to_edit = self.rules[current_row]
        dialog = RuleEditorDialog(self, rule_to_edit=rule_to_edit)
        if dialog.exec_() == QDialog.Accepted:
            edited_rule = dialog.get_rule_from_data()
            if edited_rule:
                self.rules[current_row] = edited_rule
                save_rules(self.current_profile, self.rules)
                self.refresh_rule_list()

    def remove_rule(self):
        current_row = self.rules_list_widget.currentRow()
        if current_row > -1:
            del self.rules[current_row]
            save_rules(self.current_profile, self.rules)
            self.refresh_rule_list()

    def browse_folder(self):
        self.apply_button.setVisible(False)
        self.suggestions_button.setEnabled(False)
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.path_edit.setText(folder_path)
            self.scan_folder(folder_path)

    def scan_folder(self, path):
        self.apply_button.setVisible(False)
        self.suggestions_button.setEnabled(False)
        self.stats_label.setText(f"Scanning {path}...")
        self.preview_model.clear()
        self.preview_model.setHorizontalHeaderLabels(['Status', 'Original Path', 'New Path'])
        is_recursive = self.recursive_checkbox.isChecked()
        self.scanner_thread = ScannerThread(path, is_recursive)
        self.scanner_thread.scan_finished.connect(self.on_scan_finished)
        self.scanner_thread.start()

    def simulate_sorting(self):
        if not self.current_scan_result or not self.path_edit.text():
            QMessageBox.warning(self, "Warning", "Please scan a folder first!")
            return
        active_rules = []
        for i, rule in enumerate(self.rules):
            if self.rules_list_widget.item(i).checkState() == Qt.Checked:
                if isinstance(rule.action, (MoveAction, CopyAction)):
                    rule.action.target_folder = os.path.join(self.path_edit.text(), os.path.basename(rule.action.target_folder))
                active_rules.append(rule)
        if not active_rules:
            QMessageBox.warning(self, "Warning", "Please select at least one rule to apply.")
            return
        engine = RuleEngine(active_rules)
        self.planned_changes = engine.process_files(self.current_scan_result.files)
        changes_map = {change.file.path: change for change in self.planned_changes}
        for row in range(self.preview_model.rowCount()):
            original_path_item = self.preview_model.item(row, 1)
            original_path = original_path_item.text()
            status_item, _, new_path_item = [self.preview_model.item(row, col) for col in range(3)]
            status_item.setText("On standby")
            new_path_item.setText("")
            for col in range(3):
                self.preview_model.item(row, col).setBackground(QColor("#2d2d2d"))
                self.preview_model.item(row, col).setForeground(QColor("#f0f0f0"))
            if original_path in changes_map:
                change = changes_map[original_path]
                action_name = change.action.__class__.__name__.replace("Action", "")
                status_item.setText(f"{action_name} ({change.rule_name})")
                new_path_item.setText(change.new_path)
                for col in range(3):
                    self.preview_model.item(row, col).setBackground(QColor("#0078d4"))
                    self.preview_model.item(row, col).setForeground(QColor("#ffffff"))
        self.stats_label.setText(f"Simulation complete. {len(self.planned_changes)} changes planned.")
        self.apply_button.setVisible(bool(self.planned_changes))

    def apply_changes(self):
        if not self.planned_changes:
            QMessageBox.information(self, "Information", "No changes to apply.")
            return
        reply = QMessageBox.question(self, 'Confirmation', f"Are you sure you want to apply {len(self.planned_changes)} changes?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            serializable_changes = []
            for change in self.planned_changes:
                action_type = "unknown"
                if isinstance(change.action, (MoveAction, RenameAction)): action_type = "move"
                elif isinstance(change.action, CopyAction): action_type = "copy"
                serializable_changes.append({
                    'original_path': change.file.path,
                    'new_path': change.new_path,
                    'action_type': action_type
                })
            save_state(serializable_changes, self.path_edit.text())
            success_count, errors = execute_changes(self.planned_changes)
            QMessageBox.information(self, "Result", f"Successfully applied {success_count} changes. Failed: {len(errors)}.")
            self.scan_folder(self.path_edit.text())

    def rollback(self):
        base_path = self.path_edit.text()
        if not base_path:
            QMessageBox.warning(self, "Warning", "Please select the folder you want to roll back.")
            return
        changes_to_revert = load_state(base_path)
        if not changes_to_revert:
            QMessageBox.information(self, "Information", "No rollback information found in this folder.")
            return
        reply = QMessageBox.question(self, 'Confirmation', f"Are you sure you want to roll back {len(changes_to_revert)} files?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            success_count, errors = rollback_changes(changes_to_revert)
            QMessageBox.information(self, "Result", f"Successfully rolled back {success_count} files. Failed: {len(errors)}.")
            if os.path.exists(os.path.join(base_path, ".sorter_undo.json")):
                os.remove(os.path.join(base_path, ".sorter_undo.json"))
            self.scan_folder(base_path)