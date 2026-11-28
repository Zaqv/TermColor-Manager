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
    shutil.copy2(target_path, backup_path)
    logger.debug(f"Backup stored at {backup_path}")
    return backup_path


def latest_backup(app_name, filename):
    app_backup_dir = os.path.join(paths.BACKUP_DIR, app_name)
    if not os.path.isdir(app_backup_dir):
        return None
    candidates = [
        os.path.join(app_backup_dir, entry)
        for entry in os.listdir(app_backup_dir)
        if entry.startswith(filename)
    ]
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0]


def restore_file(target_path, app_name):
    filename = os.path.basename(target_path)
    backup_path = latest_backup(app_name, filename)
    if backup_path is None:
        return False
    shutil.copy2(backup_path, target_path)
    return True
