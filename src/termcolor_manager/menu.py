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


def confirm(text):
    answer = prompt(f"{text} (y/n): ").strip().lower()
    return answer in ("y", "yes", "s", "sim")


def show_main_menu():
    lines = [
        "████████╗███████╗██████╗ ███╗   ███╗ ██████╗ ██████╗",
        "╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██╔════╝██╔═══██╗",
        "   ██║   █████╗  ██████╔╝██╔████╔██║██║     ██║   ██║",
        "   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║     ██║   ██║",
        "   ██║   ███████╗██║  ██║██║ ╚═╝ ██║╚██████╗╚██████╔╝",
        "   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝",
        "                               ╲",
        "                                ╲━━━━━━━ By Zaqv43",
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
    raw = prompt("\nSelect tools (comma separated numbers):\n> ").strip()
    selected = []
    for token in raw.split(","):
        if token.strip().isdigit():
            position = int(token.strip()) - 1
            if 0 <= position < len(handlers):
                selected.append(handlers[position])
    return selected


def choose_color():
    sys.stdout.write("\nColor input type:\n[1] Hex\n[2] RGB (r,g,b)\n[3] Named preset (40 colors)\n[4] Rainbow gradient (Cava)\n")
    mode = prompt("Choose: ").strip()
    if mode == "1":
        value = prompt("Hex color (#RRGGBB):\n> ").strip()
        return colors.normalize_rgb(value)
    if mode == "2":
        value = prompt("RGB color (for example 255, 80, 120):\n> ").strip()
        return colors.normalize_rgb(value)
    if mode == "3":
        names = list(colors.PRESETS)
        for start in range(0, len(names), 2):
            left = f"{start + 1:2}. {names[start]:<14}"
            right = f"{start + 2:2}. {names[start + 1]}" if start + 1 < len(names) else ""
            sys.stdout.write(f"{left}{right}\n")
        choice = prompt("Preset number or name:\n> ").strip().lower()
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            choice = names[int(choice) - 1]
        return colors.resolve(choice)
    if mode == "4":
        return colors.RAINBOW
    raise ValueError("Invalid color choice")


def apply_to_handlers(handlers, color, cfg):
    if not handlers:
        logger.warn("No tools selected")
        return
    applicable = [handler for handler in handlers if color != colors.RAINBOW or getattr(handler, "supports_rainbow", False)]
    unsupported = [handler for handler in handlers if handler not in applicable]
    for handler in unsupported:
        logger.warn(f"{handler.display_name} does not support a multi-color rainbow gradient; skipped")
    if not applicable:
        logger.warn("Rainbow gradient is currently supported by Cava only")
        return
    color_label = "rainbow gradient" if color == colors.RAINBOW else f"#{color}"
    if cfg.get("confirm_before_apply", True):
        names = ", ".join(handler.display_name for handler in applicable)
        if not confirm(f"Apply {color_label} to: {names}?" ):
            logger.info("Operation cancelled by user")
            return
    total = len(applicable)
    for current, handler in enumerate(applicable, start=1):
        logger.info(f"Looking for {handler.display_name}...")
        if not handler.is_installed():
            logger.error(f"{handler.display_name} not found")
            history.add_entry(handler.name, color, "not_found")
            continue
        try:
            logger.info("Applying color configuration...")
            handler.apply_color(color)
            logger.success("Color applied")
            history.add_entry(handler.name, color, "applied")
        except Exception as exc:
            logger.error(str(exc))
            logger.failed("Operation cancelled")
            history.add_entry(handler.name, color, "failed")
        progress.render(current, total, handler.display_name)
    cfg["last_color"] = color
    config.save(cfg)
    sys.stdout.write("\nService completed.\n")


def restore_defaults(handlers):
    if not handlers:
        logger.warn("No tools to restore")
        return
    logger.info("Restoring default settings...")
    for handler in handlers:
        if handler.is_installed() and not handler.restore_default():
            logger.warn(f"No original backup available for {handler.display_name}")
    logger.success("Settings restored.")


def offer_save_profile(color, handlers):
    if color == colors.RAINBOW:
        return
    if not confirm("Save this as a color profile?"):
        return
    name = prompt("Profile name: ").strip()
    if name:
        path = profiles.save_profile(name, color, [handler.name for handler in handlers])
        logger.success(f"Profile saved at {path}")


def handle_color_flow(handlers_scope, cfg):
    try:
        color = choose_color()
    except ValueError as exc:
        logger.error(str(exc))
        return
    clear_screen()
    apply_to_handlers(handlers_scope, color, cfg)
    offer_save_profile(color, handlers_scope)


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
            handle_color_flow(detected, cfg)
        elif choice == "2":
            selected = manual_selection(detected)
            clear_screen()
            if selected:
                handle_color_flow(selected, cfg)
            else:
                logger.warn("No tools selected")
        elif choice == "3":
            names = ", ".join(handler.display_name for handler in detected)
            if confirm(f"Restore default settings for: {names}?"):
                restore_defaults(detected)
        else:
            logger.warn("Invalid option")
        prompt("\nPress Enter to continue...")
