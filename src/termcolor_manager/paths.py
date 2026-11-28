import os

HOME = os.path.expanduser("~")
CONFIG_DIR = os.path.join(HOME, ".config", "termcolor-manager")
BACKUP_DIR = os.path.join(CONFIG_DIR, "backups")
PLUGINS_DIR = os.path.join(CONFIG_DIR, "plugins")
PROFILES_DIR = os.path.join(CONFIG_DIR, "profiles")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
HISTORY_FILE = os.path.join(CONFIG_DIR, "history.json")
INSTALL_DIR = os.path.join(HOME, ".local", "share", "termcolor-manager")


def ensure_directories():
    for directory in (CONFIG_DIR, BACKUP_DIR, PLUGINS_DIR, PROFILES_DIR):
        os.makedirs(directory, exist_ok=True)
