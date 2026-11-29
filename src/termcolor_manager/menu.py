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


def read_color_input(rainbow_supported=False):
    options = [
        "Choose a color type:",
        "[1] Preset color",
        "[2] Hex code",
        "[3] RGB code",
    ]
    if rainbow_supported:
        options.append("[4] Animated rainbow")
    options.append("[R] Restore defaults")
    sys.stdout.write("\n".join(options) + "\n")
    choice = prompt("> ").strip().lower()

    if choice in ("r", "reset", "restore", "default"):
        return "reset"
    if choice == "4" and rainbow_supported:
        return "rainbow"
    if choice == "1":
        for index, (name, _) in enumerate(colors.PRESETS, start=1):
            sys.stdout.write(f"[{index:2}] {name}\n")
        selected = prompt("Choose a preset number:\n> ").strip()
        if not selected.isdigit():
            return None
        return colors.preset_hex(int(selected) - 1)
    if choice == "2":
        return colors.normalize_color(prompt("Type a hex color code:\n> ").strip(), "hex")
    if choice == "3":
        value = prompt("Type an RGB color (for example 255, 0, 128):\n> ").strip()
        return colors.normalize_color(value, "rgb")
    return None


def confirm(text):
    answer = prompt(f"{text} (y/n): ").strip().lower()
    return answer in ("y", "yes", "s", "sim")


def show_main_menu(hex_color=None, banner_enabled=True, banner_rainbow=False):
    if banner_enabled and banner_rainbow:
        banner.animate_banner()
    else:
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
        return

    rainbow_mode = hex_color == "rainbow"
    applicable_handlers = handlers
    if rainbow_mode:
        applicable_handlers = [handler for handler in handlers if handler.supports_rainbow]
        for handler in handlers:
            if not handler.supports_rainbow:
                logger.warn(f"Rainbow mode is not supported by {handler.display_name}; skipped")
        if not applicable_handlers:
            logger.warn(
                "Rainbow mode is supported by Figlet, Lolcat, Pokemon Colorscripts, Pokego, "
                "and the TermColor Manager banner"
            )
            return

    if cfg.get("confirm_before_apply", True):
        names = ", ".join(handler.display_name for handler in applicable_handlers)
        description = "rainbow colors" if rainbow_mode else f"color #{banner.normalize_hex(hex_color)}"
        if not confirm(f"Apply {description} to: {names}?"):
            logger.info("Operation cancelled by user")
            return

    total = len(applicable_handlers)
    for current, handler in enumerate(applicable_handlers, start=1):
        logger.info(f"Looking for {handler.display_name}...")
        if not handler.is_installed():
            logger.error(f"{handler.display_name} not found")
            logger.failed("Operation skipped")
            history.add_entry(handler.name, "rainbow" if rainbow_mode else hex_color, "not_found")
            continue

        logger.success(f"{handler.display_name} found")
        logger.info("Creating backup...")
        try:
            logger.success("Backup created")
            if rainbow_mode:
                logger.info("Applying rainbow colors...")
                handler.apply_rainbow()
            else:
                logger.info(f"Applying color #{banner.normalize_hex(hex_color)}...")
                handler.apply_color(hex_color)
            logger.success("Color applied")
            history.add_entry(handler.name, "rainbow" if rainbow_mode else hex_color, "applied")
        except Exception as exc:
            logger.error(str(exc))
            logger.failed("Operation cancelled")
            history.add_entry(handler.name, "rainbow" if rainbow_mode else hex_color, "failed")
        progress.render(current, total, handler.display_name)

    termcolor_selected = any(
        handler.name == "termcolor-manager" for handler in applicable_handlers
    )
    if termcolor_selected:
        if rainbow_mode:
            cfg["banner_rainbow"] = True
        else:
            cfg["last_color"] = hex_color
            cfg["banner_rainbow"] = False
        config.save(cfg)

    sys.stdout.write(
        "\n================================\n"
        "Service completed.\n"
        "All operations have finished.\n"
        "================================\n"
    )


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
    rainbow_supported = any(handler.supports_rainbow for handler in handlers_scope)
    hex_color = read_color_input(rainbow_supported)
    clear_screen()

    if hex_color == "reset":
        restore_defaults(handlers_scope, cfg)
        return

    if hex_color is None:
        logger.error("Invalid choice or color code; settings were not changed")
        return

    apply_to_handlers(handlers_scope, hex_color, cfg)
    if hex_color != "rainbow":
        offer_save_profile(hex_color, handlers_scope)


def run_menu(banner_enabled=True):
    cfg = config.load()

    while True:
        clear_screen()
        choice = show_main_menu(
            cfg.get("last_color"),
            banner_enabled,
            cfg.get("banner_rainbow", False),
        )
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
