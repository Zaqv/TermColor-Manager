import os
import shutil
import time

from . import paths, logger


def backup_file(target_path, app_name):
    paths.ensure_directories()
    if not os.path.isfile(target_path):
        return None
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    os.makedirs(app_backup_dir, exist_ok=True)
    filename = os.path.basename(target_path)
    backup_path = os.path.join(app_backup_dir, f"{filename}.{timestamp}.bak")
    # Avoid overwriting a backup when multiple changes happen within one second.
    suffix = 1
    while os.path.exists(backup_path):
        backup_path = os.path.join(app_backup_dir, f"{filename}.{timestamp}-{suffix}.bak")
        suffix += 1
    shutil.copy2(target_path, backup_path)
    logger.debug(f"Backup stored at {backup_path}")
    return backup_path


def _backups(app_name, filename):
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    if not os.path.isdir(app_backup_dir):
        return []
    return sorted(os.path.join(app_backup_dir, entry) for entry in os.listdir(app_backup_dir) if entry.startswith(filename) and entry.endswith(".bak"))


def latest_backup(app_name, filename):
    candidates = _backups(app_name, filename)
    return candidates[-1] if candidates else None


def restore_file(target_path, app_name):
    """Restore the earliest snapshot: subsequent snapshots may already be modified."""
    candidates = _backups(app_name, os.path.basename(target_path))
    if not candidates:
        return False
    shutil.copy2(candidates[0], target_path)
    return True
