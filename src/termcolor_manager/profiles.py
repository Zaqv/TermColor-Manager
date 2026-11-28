import json
import os

from . import paths


def save_profile(name, hex_color, apps):
    paths.ensure_directories()
    profile_path = os.path.join(paths.PROFILES_DIR, f"{name}.json")
    with open(profile_path, "w", encoding="utf-8") as handle:
        json.dump({"name": name, "color": hex_color, "apps": apps}, handle, indent=2)
    return profile_path


def load_profile(name):
    profile_path = os.path.join(paths.PROFILES_DIR, f"{name}.json")
    if not os.path.isfile(profile_path):
        return None
    with open(profile_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def list_profiles():
    paths.ensure_directories()
    return sorted(entry[:-5] for entry in os.listdir(paths.PROFILES_DIR) if entry.endswith(".json"))


def delete_profile(name):
    profile_path = os.path.join(paths.PROFILES_DIR, f"{name}.json")
    if os.path.isfile(profile_path):
        os.remove(profile_path)
        return True
    return False
