import os
import subprocess
import sys
from PyQt5.QtWidgets import QTreeView, QMenu
from PyQt5.QtCore import pyqtSignal, QModelIndex, Qt

class FilePreviewTree(QTreeView):
    # Signal to be emitted when a user wants to exclude a file
    exclude_file_requested = pyqtSignal(QModelIndex)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, position):
        index = self.indexAt(position)
        if not index.isValid():
            return

        # Get the file path from the second column (index 1)
        file_path_index = index.sibling(index.row(), 1)
        file_path = self.model().data(file_path_index)

        if not file_path or not os.path.exists(file_path):
            return

        menu = QMenu()
        open_action = menu.addAction("📂 Open File")
        show_action = menu.addAction("Show in Explorer")
        menu.addSeparator()
        exclude_action = menu.addAction("❌ Exclude from Sorting")

        action = menu.exec_(self.viewport().mapToGlobal(position))

        if action == open_action:
            self.open_file(file_path)
        elif action == show_action:
            self.show_in_explorer(file_path)
        elif action == exclude_action:
            self.exclude_file_requested.emit(index)

    def open_file(self, file_path):
        try:
            if sys.platform == "win32":
                os.startfile(file_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", file_path])
            else:
                subprocess.run(["xdg-open", file_path])
        except Exception as e:
            print(f"Error opening file: {e}")

    def show_in_explorer(self, file_path):
        try:
            if sys.platform == "win32":
                subprocess.run(['explorer', '/select,', os.path.normpath(file_path)])
            elif sys.platform == "darwin":
                subprocess.run(["open", "-R", file_path])
            else:
                subprocess.run(["xdg-open", os.path.dirname(file_path)])
        except Exception as e:
            print(f"Error showing file in explorer: {e}")
