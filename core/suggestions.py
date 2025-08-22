from collections import Counter
from datetime import datetime, timedelta
from typing import List, Dict
from core.scanner import ScanResult
from core.rule_engine import Rule, ExtensionCondition, DateCondition, NameContainsCondition, MoveAction

# Configuration for suggestions
MIN_FILES_FOR_EXT_SUGGESTION = 5
ARCHIVE_AGE_DAYS = 365
MIN_FILES_FOR_ARCHIVE_SUGGESTION = 5

# Mapping common extensions to folder names
EXT_TO_FOLDER_MAP: Dict[str, str] = {
    (".jpg", ".jpeg", ".png", ".gif", ".bmp"): "Images",
    (".pdf", ".docx", ".doc", ".txt", ".pptx"): "Documents",
    (".zip", ".rar", ".7z", ".tar.gz"): "Archives",
    (".mp3", ".wav", ".flac"): "Music",
    (".mp4", ".mkv", ".avi", ".mov"): "Videos",
}

def generate_suggestions(scan_result: ScanResult) -> List[Rule]:
    """Analyzes a scan result and generates a list of suggested sorting rules."""
    suggestions = []
    if not scan_result or not scan_result.files:
        return []

    # 1. Suggest rules based on common file extensions
    ext_counts = Counter(file.path.split('.')[-1].lower() for file in scan_result.files if '.' in file.path)
    
    # Group extensions by target folder
    folder_to_exts: Dict[str, List[str]] = {}
    for exts, folder in EXT_TO_FOLDER_MAP.items():
        for ext in exts:
            clean_ext = ext.lstrip('.')
            if ext_counts[clean_ext] >= MIN_FILES_FOR_EXT_SUGGESTION:
                if folder not in folder_to_exts:
                    folder_to_exts[folder] = []
                folder_to_exts[folder].append(ext)

    for folder, exts in folder_to_exts.items():
        rule_name = f"Group {folder}"
        suggestions.append(
            Rule(name=rule_name, 
                 conditions=[ExtensionCondition(exts)], 
                 action=MoveAction(folder))
        )

    # 2. Suggest an archive rule for old files
    now = datetime.now()
    archive_threshold_date = now - timedelta(days=ARCHIVE_AGE_DAYS)
    old_files_count = sum(1 for file in scan_result.files 
                          if datetime.fromtimestamp(file.mod_time) < archive_threshold_date)

    if old_files_count >= MIN_FILES_FOR_ARCHIVE_SUGGESTION:
        suggestions.append(
            Rule(name="Archive Old Files",
                 conditions=[DateCondition(days=ARCHIVE_AGE_DAYS, mode='older')],
                 action=MoveAction(f"Archive/{now.year - 1}"))
        )

    # Note: Suggestions for common prefixes/suffixes can be added here

    # Filter out suggestions that might already exist in user's rules later
    return suggestions
