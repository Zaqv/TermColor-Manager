import base64
import hashlib
import hmac
import json
import os
import re

from . import colors, paths

PROFILE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_. -]{0,63}$")
PROFILE_CODE_PREFIX = "TCM1"
MAX_PROFILE_CODE_LENGTH = 16_384


def _validate_profile_name(name):
    if not isinstance(name, str) or not PROFILE_NAME_PATTERN.fullmatch(name):
        raise ValueError("Profile name must be 1-64 letters, numbers, spaces, dots, underscores or hyphens.")
    if name in (".", ".."):
        raise ValueError("Invalid profile name")


def validate_profile(data):
    if not isinstance(data, dict):
        raise ValueError("Profile file must contain a JSON object")
    name = data.get("name")
    _validate_profile_name(name)
    color = data.get("color")
    normalized_color = colors.normalize_color(color, "hex") if isinstance(color, str) else None
    if normalized_color is None:
        raise ValueError("Profile must contain a valid HEX color")
    apps = data.get("apps")
    if not isinstance(apps, list) or not apps or any(
        not isinstance(app, str) or not app.strip() for app in apps
    ):
        raise ValueError("Profile must contain a non-empty list of application names")
    return {"name": name, "color": normalized_color, "apps": list(dict.fromkeys(apps))}


def encode_profile_code(data):
    profile = validate_profile(data)
    payload = json.dumps(profile, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    encoded = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
    checksum = hashlib.sha256(payload).hexdigest()[:12]
    code = f"{PROFILE_CODE_PREFIX}.{encoded}.{checksum}"
    if len(code) > MAX_PROFILE_CODE_LENGTH:
        raise ValueError("Profile is too large to share as a code")
    return code


def decode_profile_code(code):
    if not isinstance(code, str) or not code or len(code) > MAX_PROFILE_CODE_LENGTH:
        raise ValueError("Invalid or oversized profile code")
    parts = code.strip().split(".")
    if len(parts) != 3 or parts[0] != PROFILE_CODE_PREFIX:
        raise ValueError("Unrecognized profile code")
    try:
        encoded = parts[1].encode("ascii")
        payload = base64.b64decode(
            encoded + b"=" * (-len(encoded) % 4), altchars=b"-_", validate=True
        )
    except (UnicodeEncodeError, ValueError) as exc:
        raise ValueError("Invalid profile code encoding") from exc

    if not re.fullmatch(r"[0-9a-f]{12}", parts[2]):
        raise ValueError("Invalid profile code checksum")
    checksum = hashlib.sha256(payload).hexdigest()[:12]
    if not hmac.compare_digest(checksum, parts[2]):
        raise ValueError("Profile code is damaged or incomplete")
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Profile code does not contain valid profile data") from exc
    return validate_profile(data)


def _profile_path(name):
    _validate_profile_name(name)
    return os.path.join(paths.PROFILES_DIR, f"{name}.json")


def save_profile(name, hex_color, apps, overwrite=True):
    paths.ensure_directories()
    profile_path = _profile_path(name)
    data = validate_profile({"name": name, "color": hex_color, "apps": apps})
    mode = "w" if overwrite else "x"
    with open(profile_path, mode, encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
    return profile_path


def load_profile(name):
    profile_path = _profile_path(name)
    if not os.path.isfile(profile_path):
        return None
    with open(profile_path, "r", encoding="utf-8") as handle:
        return validate_profile(json.load(handle))


def list_profiles():
    paths.ensure_directories()
    return sorted(entry[:-5] for entry in os.listdir(paths.PROFILES_DIR) if entry.endswith(".json"))


def delete_profile(name):
    profile_path = _profile_path(name)
    if os.path.isfile(profile_path):
        os.remove(profile_path)
        return True
    return False


def import_profile(source, overwrite=False):
    source_path = os.path.expanduser(source)
    try:
        with open(source_path, "r", encoding="utf-8") as handle:
            data = validate_profile(json.load(handle))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid profile JSON: {exc}") from exc

    profile_path = _profile_path(data["name"])
    if os.path.exists(profile_path) and not overwrite:
        raise FileExistsError(f"Profile '{data['name']}' already exists")
    return save_profile(data["name"], data["color"], data["apps"], overwrite=overwrite)


def export_profile(name, destination, overwrite=False):
    data = load_profile(name)
    if data is None:
        raise FileNotFoundError(f"Profile '{name}' was not found")
    destination_path = os.path.abspath(os.path.expanduser(destination))
    mode = "w" if overwrite else "x"
    with open(destination_path, mode, encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    return destination_path
