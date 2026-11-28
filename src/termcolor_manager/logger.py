import sys
import time

RESET = "\033[0m"
COLOR_INFO = "\033[38;2;90;170;255m"
COLOR_SUCCESS = "\033[38;2;90;220;120m"
COLOR_ERROR = "\033[38;2;235;80;80m"
COLOR_FAILED = "\033[38;2;235;80;80m"
COLOR_WARN = "\033[38;2;235;190;80m"
COLOR_DEBUG = "\033[38;2;170;120;235m"

_verbose = False


def set_verbose(value):
    global _verbose
    _verbose = value


def is_verbose():
    return _verbose


def _emit(tag, color, message):
    sys.stdout.write(f"{color}[{tag}]{RESET} {message}\n")
    sys.stdout.flush()


def info(message):
    _emit("INFO", COLOR_INFO, message)


def success(message):
    _emit("SUCCESS", COLOR_SUCCESS, message)


def error(message):
    _emit("ERROR", COLOR_ERROR, message)


def failed(message):
    _emit("FAILED", COLOR_FAILED, message)


def warn(message):
    _emit("WARN", COLOR_WARN, message)


def debug(message):
    if _verbose:
        _emit("DEBUG", COLOR_DEBUG, message)


def step_delay(seconds=0.12):
    time.sleep(seconds)
