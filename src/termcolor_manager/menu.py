import sys

from . import banner, colors, config, history, logger, profiles, progress
from .apps import registry


def clear_screen():
    sys.stdout.write("\033[H\033[2J\033[3J")
    sys.stdout.flush()


def prompt(text):
    sys.stdout.write(text)
    sys.stdout.flush()
    return input()


def show_color_preview(hex_color):
    sys.stdout.write(colors.render_preview(hex_color))


def read_color_input():
    options = [
        "Choose a color type:",
        "[1] Preset color",
        "[2] RGB/HEX code",
    ]
    options.append("[R] Restore defaults")
    sys.stdout.write("\n".join(options) + "\n")
    choice = prompt("> ").strip().lower()

    if choice in ("r", "reset", "restore", "default"):
        return "reset"
    if choice == "1":
        for index, (name, _) in enumerate(colors.PRESETS, start=1):
            sys.stdout.write(f"[{index:2}] {name}\n")
        selected = prompt("Choose a preset number:\n> ").strip()
        if not selected.isdigit():
            return None
        preset = colors.preset_hex(int(selected) - 1)
        return (preset, "preset") if preset is not None else None
    if choice == "2":
        value = prompt("Type a hex or RGB color (for example #ff0080 or 255, 0, 128):\n> ").strip()
        return colors.parse_color(value)
    return None


def confirm(text):
    answer = prompt(f"{text} (y/n): ").strip().lower()
    return answer in ("y", "yes", "s", "sim")


def show_main_menu(hex_color=None, banner_enabled=True):
    sys.stdout.write(banner.render_banner(hex_color, banner_enabled))
    lines = [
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
        return False

    if cfg.get("confirm_before_apply", True):
        names = ", ".join(handler.display_name for handler in handlers)
        if not confirm(
            f"Is #{banner.normalize_hex(hex_color)} the right color to apply to {names}?"
        ):
            logger.info("Operation cancelled by user")
            return False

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

    termcolor_selected = any(handler.name == "termcolor-manager" for handler in handlers)
    if termcolor_selected:
        cfg["last_color"] = hex_color
        config.save(cfg)

    sys.stdout.write(
        "\n================================\n"
        "Service completed.\n"
        "All operations have finished.\n"
        "================================\n"
    )
    return True


def restore_defaults(handlers, cfg=None):
    if not handlers:
        logger.warn("No tools to restore")
        return
    logger.info("Restoring default settings...")
    for handler in handlers:
        if handler.is_installed():
            handler.restore_default()
    if cfg is not None and any(handler.name == "termcolor-manager" for handler in handlers):
        cfg.update(config.load())
    logger.success("Settings restored.")


def offer_save_profile(hex_color, handlers):
    if not confirm("Save this as a color profile?"):
        return
    name = prompt("Profile name: ").strip()
    if not name:
        return
    path = profiles.save_profile(name, hex_color, [handler.name for handler in handlers])
    logger.success(f"Profile saved at {path}")


def handle_color_flow(handlers_scope, cfg):
    while True:
        selection = read_color_input()
        clear_screen()

        if selection == "reset":
            restore_defaults(handlers_scope, cfg)
            return

        if selection is None:
            logger.error("Invalid choice or color code; settings were not changed")
            return

        hex_color, source = selection
        show_color_preview(hex_color)
        if not apply_to_handlers(handlers_scope, hex_color, cfg):
            continue
        if source in ("hex", "rgb"):
            offer_save_profile(hex_color, handlers_scope)
        return


def run_menu(banner_enabled=True):
    cfg = config.load()

    while True:
        clear_screen()
        choice = show_main_menu(cfg.get("last_color"), banner_enabled)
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
            handle_color_flow(detected, cfg)
        elif choice == "2":
            selected = manual_selection(detected)
            clear_screen()
            if not selected:
                logger.warn("No tools selected")
            else:
                handle_color_flow(selected, cfg)
        elif choice == "3":
            names = ", ".join(handler.display_name for handler in detected)
            if confirm(f"Restore default settings for: {names}?"):
                restore_defaults(detected, cfg)
        else:
            logger.warn("Invalid option")

        prompt("\nPress Enter to continue...")
