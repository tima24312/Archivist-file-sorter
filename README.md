Archivist - The Smart File Sorter


✨ Key Features

*   **Fluent Design Interface**: A clean, modern, and compact UI inspired by Fluent Design principles.
*   **Rule-Based Sorting**: Create powerful rules to sort your files. Don't just move files, but also copy or rename them based on your criteria.
*   **Advanced Rule Conditions**: Define rules using a file's:
    *   Extension (e.g., `.jpg`, `.pdf`)
    *   Name contents (e.g., `invoice`, `report`)
    *   File Size (e.g., `> 100 MB`)
    *   Modification Date (e.g., `older than 365 days`)
    *   Regex Pattern Matching (for power users).
*   **Composite Rules**: Combine multiple conditions in a single rule for ultimate precision (e.g., `extension is .pdf` AND `name contains 'invoice'`).
*   **Profiles**: Create, save, and switch between different sets of rules for different tasks (e.g., a "Work" profile and a "Photos" profile).
*   **Smart Suggestions**: Let Archivist analyze your folder and automatically suggest useful sorting rules for you.
*   **Interactive Preview**: A "dry run" mode shows you exactly what changes will be made before you commit.
*   **Safe Operations**: 
    *   **Transactional Apply**: Changes are applied in a batch.
    *   **Rollback**: Easily undo the last sorting operation if you make a mistake.
*   **File Context Menu**: Right-click any file in the preview to open it, show it in the file explorer, or exclude it from the current operation.


🚀 Getting Started

1. Installation

Make sure you have Python 3 installed. Then, open a terminal in the project directory and run the following command to install the necessary dependencies:


pip install -r requirements.txt


2. Running the Application

Once the dependencies are installed, you can run the application with:

python main.py

📖 How to Use

1.  **Select a Folder**: Click **Browse...** to choose the folder you want to organize.
2.  **Scan**: The application will automatically scan the folder. You can toggle **Scan Subfolders** on or off.
3.  **Get Suggestions (Optional)**: Click the **💡** button. Archivist will analyze the folder and propose rules. Check the ones you like and add them to your profile.
4.  **Manage Rules**: 
    *   Use the **Profile** dropdown to select a set of rules. You can save the current set as a new profile or delete existing ones.
    *   Click **➕ Add**, **✏️ Edit**, or **➖ Remove** to manage the rules in the selected profile.
    *   Use the checkboxes next to each rule to enable or disable them for the current simulation.
5.  **Simulate**: Click **▶️**. The preview pane on the right will show all the changes that will be made (moves, copies, renames).
6.  **Apply**: If you are happy with the preview, click **✅*. The file operations will be executed.
7.  **Rollback**: If you made a mistake, simply click **↩️** to undo the last operation.

---

💡 Advanced Usage: Regex Examples

Use the "Filename Matches Regex" condition for powerful pattern matching.

*   **Find files starting with a date (`YYYY-MM-DD`):**
    *   `^\d{4}-\d{2}-\d{2}`
*   **Find duplicate files (`photo (copy).jpg` or `photo (2).jpg`):**
    *   `\s*\((copy|\d+)\)\.`
*   **Find files named only with numbers (`12345.jpg`):**
    *   `^\d+\.`

