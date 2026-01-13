from pathlib import Path
import shutil
import difflib

BACKUP_SUFFIX = ".bak"


def backup_file(file_path: str):
    file = Path(file_path)
    backup = file.with_suffix(file.suffix + BACKUP_SUFFIX)
    shutil.copy(file, backup)
    return backup


def restore_backup(file_path: str):
    file = Path(file_path)
    backup = file.with_suffix(file.suffix + BACKUP_SUFFIX)

    if not backup.exists():
        raise FileNotFoundError("No backup found to restore")

    shutil.copy(backup, file)


def apply_edit(file_path: str, new_content: str):
    file = Path(file_path)
    backup_file(file_path)

    old_content = file.read_text()
    file.write_text(new_content)

    diff = difflib.unified_diff(
        old_content.splitlines(),
        new_content.splitlines(),
        lineterm=""
    )

    return "\n".join(diff)
