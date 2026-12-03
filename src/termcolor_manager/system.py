import os
import platform
import shutil
import subprocess
import sys


def detect_distro():
    os_release = "/etc/os-release"
    if os.path.isfile(os_release):
        data = {}
        with open(os_release, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if "=" in line:
                    key, _, value = line.partition("=")
                    data[key] = value.strip('"')
        name = data.get("NAME") or data.get("ID") or platform.system()
        version = data.get("VERSION_ID", "")
        return f"{name} {version}".strip()
    return platform.system()


def detect_terminal():
    term_program = os.environ.get("TERM_PROGRAM")
    if term_program:
        return term_program
    for var, name in (
        ("KITTY_WINDOW_ID", "Kitty"),
        ("ALACRITTY_SOCKET", "Alacritty"),
        ("WEZTERM_EXECUTABLE", "WezTerm"),
        ("KONSOLE_VERSION", "Konsole"),
        ("GHOSTTY_RESOURCES_DIR", "Ghostty"),
    ):
        if os.environ.get(var):
            return name
    term = os.environ.get("TERM", "")
    if term == "linux":
        return "TTY"
    return term or "unknown"


def which(binary_name):
    return shutil.which(binary_name)


def is_installed(binary_name):
    return which(binary_name) is not None


def can_change_terminal_colors():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return True
    try:
        import select
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            sys.stdout.write("\033]4;255;?\033\\")
            sys.stdout.flush()
            ready, _, _ = select.select([fd], [], [], 0.3)
            response = ""
            if ready:
                response = os.read(fd, 100).decode(errors="ignore")
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return "rgb:" in response
    except Exception:
        return True


def run_command(args, check=False, timeout=None, cwd=None):
    try:
        return subprocess.run(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=check,
            timeout=timeout,
            cwd=cwd,
        )
    except FileNotFoundError:
        return None
