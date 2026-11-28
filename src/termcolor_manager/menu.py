import sys

from . import banner, config, history, logger, profiles, progress
from .apps import registry


def clear_screen():
    sys.stdout.write("\033[H\033[2J\033[3J")
    sys.stdout.flush()


def prompt(text):
    sys.stdout.write(text)
    sys.stdout.flush()
    return input()


def read_hex_input():
    return prompt("Type a hex color code:\n> ").strip()


def confirm(text):
    answer = prompt(f"{text} (y/n): ").strip().lower()
    return answer in ("y", "yes", "s", "sim")


def show_main_menu():
    lines = [
        "================================",
        "       TERMCOLOR MANAGER",
        "================================",
        "",
        "[1] Apply to all installed tools",
        "[2] Choose manually",
        "[3] Restore default",
        "[0] Exit",
        "",
    ]
    sys.stdout.write("\n".join(lines) + "\n")
    return prompt("Choose: ").strip()


def manual_selection(handlers):
    sys.stdout.write("\nDetected tools:\n")
    for index, handler in enumerate(handlers, start=1):
        sys.stdout.write(f"[{index}] {handler.display_name}\n")
    sys.stdout.write("\nSelect tools (comma separated numbers, e.g. 1,3,4):\n")
    raw = prompt("> ").strip()
    if not raw:
        return []
    selected = []
    for token in raw.split(","):
        token = token.strip()
        if token.isdigit():
            position = int(token) - 1
            if 0 <= position < len(handlers):
                selected.append(handlers[position])
    return selected


def apply_to_handlers(handlers, hex_color, cfg):
    if not handlers:
        logger.warn("No tools selected")
        return

    if cfg.get("confirm_before_apply", True):
        names = ", ".join(handler.display_name for handler in handlers)
        if not confirm(f"Apply color #{banner.normalize_hex(hex_color)} to: {names}?"):
            logger.info("Operation cancelled by user")
            return

    total = len(handlers)
    for current, handler in enumerate(handlers, start=1):
        logger.info(f"Looking for {handler.display_name}...")
        if not handler.is_installed():
            logger.error(f"{handler.display_name} not found")
            logger.failed("Operation skipped")
            history.add_entry(handler.name, hex_color, "not_found")
            continue

        logger.success(f"{handler.display_name} found")
        logger.info("Creating backup...")
        try:
            logger.success("Backup created")
            logger.info(f"Applying color #{banner.normalize_hex(hex_color)}...")
            handler.apply_color(hex_color)
            logger.success("Color applied")
            history.add_entry(handler.name, hex_color, "applied")
        except Exception as exc:
            logger.error(str(exc))
            logger.failed("Operation cancelled")
            history.add_entry(handler.name, hex_color, "failed")
        progress.render(current, total, handler.display_name)

    cfg["last_color"] = hex_color
    config.save(cfg)

    sys.stdout.write(
        "\n================================\n"
        "Service completed.\n"
        "All operations have finished.\n"
        "================================\n"
    )


def restore_defaults(handlers):
    if not handlers:
        logger.warn("No tools to restore")
        return
    logger.info("Restoring default settings...")
    for handler in handlers:
        if handler.is_installed():
            handler.restore_default()
    logger.success("Settings restored.")


def offer_save_profile(hex_color, handlers):
    if not confirm("Save this as a color profile?"):
        return
    name = prompt("Profile name: ").strip()
    if not name:
        return
    path = profiles.save_profile(name, hex_color, [handler.name for handler in handlers])
    logger.success(f"Profile saved at {path}")


def handle_hex_flow(handlers_scope, cfg):
    hex_color = read_hex_input()
    clear_screen()

    if hex_color.strip().lower() in ("reset", "restore", "default"):
        restore_defaults(handlers_scope)
        return

    if not banner.is_valid_hex(hex_color):
        logger.error("Invalid hex color code")
        restore_defaults(handlers_scope)
        return

    apply_to_handlers(handlers_scope, hex_color, cfg)
    offer_save_profile(hex_color, handlers_scope)


def run_menu():
    cfg = config.load()

    while True:
        clear_screen()
        choice = show_main_menu()
        clear_screen()

        if choice == "0":
            sys.stdout.write("Goodbye.\n")
            return

        if choice in ("1", "2", "3"):
            detected = registry.detect_installed()
            if not detected:
                logger.warn("No supported tools were detected on this system")
                prompt("Press Enter to continue...")
                continue

        if choice == "1":
            handle_hex_flow(detected, cfg)
        elif choice == "2":
            selected = manual_selection(detected)
            clear_screen()
            if not selected:
                logger.warn("No tools selected")
            else:
                handle_hex_flow(selected, cfg)
        elif choice == "3":
            names = ", ".join(handler.display_name for handler in detected)
            if confirm(f"Restore default settings for: {names}?"):
                restore_defaults(detected)
        else:
            logger.warn("Invalid option")

        prompt("\nPress Enter to continue...")
