import os
from dataclasses import dataclass, field
from typing import List

@dataclass
class FileInfo:
    path: str
    size: int
    mod_time: float
    is_dir: bool = False

@dataclass
class ScanResult:
    total_files: int = 0
    total_dirs: int = 0
    total_size: int = 0
    files: List[FileInfo] = field(default_factory=list)

def scan_directory(path: str, recursive: bool = True) -> ScanResult:
    """
    Scans a directory and returns statistics and a list of files.
    Can perform a recursive or top-level-only scan.
    """
    result = ScanResult()
    
    if not recursive:
        # Non-recursive scan using os.scandir for efficiency
        try:
            for entry in os.scandir(path):
                if entry.is_dir():
                    result.total_dirs += 1
                elif entry.is_file():
                    try:
                        stat = entry.stat()
                        result.total_files += 1
                        result.total_size += stat.st_size
                        result.files.append(FileInfo(
                            path=entry.path,
                            size=stat.st_size,
                            mod_time=stat.st_mtime
                        ))
                    except (IOError, OSError) as e:
                        print(f"Could not access {entry.path}: {e}")
        except (IOError, OSError) as e:
            print(f"Could not scan directory {path}: {e}")
    else:
        # Recursive scan using os.walk
        for root, dirs, files in os.walk(path):
            result.total_dirs += len(dirs)
            for name in files:
                file_path = os.path.join(root, name)
                try:
                    stat = os.stat(file_path)
                    result.total_files += 1
                    result.total_size += stat.st_size
                    result.files.append(FileInfo(
                        path=file_path,
                        size=stat.st_size,
                        mod_time=stat.st_mtime
                    ))
                except (IOError, OSError) as e:
                    print(f"Could not access {file_path}: {e}")
    
    return result

def format_size(size_bytes):
    """Formats size in bytes to a human-readable string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes/1024:.2f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes/1024**2:.2f} MB"
    else:
        return f"{size_bytes/1024**3:.2f} GB"