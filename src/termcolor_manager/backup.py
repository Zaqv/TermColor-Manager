import os
import shutil
import time

from . import paths, logger


def backup_file(target_path, app_name):
    paths.ensure_directories()
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    os.makedirs(app_backup_dir, exist_ok=True)
    filename = os.path.basename(target_path)

    if first_backup(app_name, filename) is not None:
        return None

    absent_marker = os.path.join(app_backup_dir, f"{filename}.absent")
    if os.path.exists(absent_marker):
        return None

    if not os.path.isfile(target_path):
        with open(absent_marker, "w", encoding="utf-8"):
            pass
        return None

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    backup_path = os.path.join(app_backup_dir, f"{filename}.{timestamp}.bak")
    shutil.copy2(target_path, backup_path)
    logger.debug(f"Backup stored at {backup_path}")
    return backup_path


def first_backup(app_name, filename):
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    if not os.path.isdir(app_backup_dir):
        return None
    candidates = [
        os.path.join(app_backup_dir, entry)
        for entry in os.listdir(app_backup_dir)
        if entry.startswith(f"{filename}.") and entry.endswith(".bak")
    ]
    if not candidates:
        return None
    candidates.sort()
    return candidates[0]


def restore_file(target_path, app_name):
    filename = os.path.basename(target_path)
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    absent_marker = os.path.join(app_backup_dir, f"{filename}.absent")
    if os.path.isfile(absent_marker):
        if os.path.exists(target_path):
            os.remove(target_path)
        return True

    backup_path = first_backup(app_name, filename)
    if backup_path is None:
        return False
    shutil.copy2(backup_path, target_path)
    return True
