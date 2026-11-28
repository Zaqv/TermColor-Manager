import sys
import time

BAR_WIDTH = 30


def render(current, total, label=""):
    ratio = current / total if total else 1
    filled = int(BAR_WIDTH * ratio)
    bar = "█" * filled + "░" * (BAR_WIDTH - filled)
    percent = int(ratio * 100)
    sys.stdout.write(f"\r[{bar}] {percent}% {label}")
    sys.stdout.flush()
    if current >= total:
        sys.stdout.write("\n")


def run_steps(steps, delay=0.08):
    total = len(steps)
    for index, label in enumerate(steps, start=1):
        render(index, total, label)
        time.sleep(delay)
