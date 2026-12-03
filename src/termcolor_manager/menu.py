import os
import shutil
import subprocess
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


def is_up_key(key):
    return key in ("up", "w")


def is_down_key(key):
    return key in ("down", "s")


def read_key():
    if not sys.stdin.isatty():
        return prompt("> ").strip().lower()

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            return {"H": "up", "P": "down"}.get(msvcrt.getwch(), "")
        if key in ("\r", "\n"):
            return "enter"
        if key == "\x1b":
            return "escape"
        return key.lower()

    import termios
    import tty

    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    try:
        tty.setraw(file_descriptor)
        key = sys.stdin.read(1)
        if key == "\x03":
            raise KeyboardInterrupt
        if key == "\x1b":
            sequence = sys.stdin.read(2)
            return {"\x1b[A": "up", "\x1b[B": "down"}.get(key + sequence, "escape")
        if key in ("\r", "\n"):
            return "enter"
        return key.lower()
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)


def select_option(title, options, render_content=None):
    selected = 0
    while True:
        clear_screen()
        if render_content is not None:
            render_content()
        sys.stdout.write(f"{title} (↑/↓, Enter, Esc = Back)\n\n")
        for index, option in enumerate(options):
            marker = ">" if index == selected else " "
            sys.stdout.write(f"{marker} {option}\n")

        key = read_key()
        if is_up_key(key):
            selected = (selected - 1) % len(options)
        elif is_down_key(key):
            selected = (selected + 1) % len(options)
        elif key == "enter":
            clear_screen()
            return selected
        elif key in ("escape", "q"):
            clear_screen()
            return None
        elif key.isdigit() and 1 <= int(key) <= len(options):
            clear_screen()
            return int(key) - 1
        elif not sys.stdin.isatty():
            return None


def select_preset():
    selected = 0
    while True:
        clear_screen()
        columns, rows = shutil.get_terminal_size((80, 24))
        visible_count = max(1, min(len(colors.PRESETS), rows - 6))
        first_visible = max(0, min(selected - visible_count + 1, len(colors.PRESETS) - visible_count))
        last_visible = first_visible + visible_count
        sys.stdout.write("Choose a preset color (↑/↓, Enter, Esc)\n\n")
        if columns >= 62:
            left_width = 25
            preview_lines = colors.render_color_cube(colors.preset_hex(selected), width=32, height=14)
            red, green, blue = colors.PRESETS[selected][1]
            preview_lines.extend(
                ["", f"#{colors.preset_hex(selected)}", f"RGB {red}, {green}, {blue}"]
            )
            listed = []
            for index in range(first_visible, last_visible):
                marker = ">" if index == selected else " "
                listed.append(f"{marker} [{index + 1:2}] {colors.PRESETS[index][0]}")
            line_count = max(len(listed), len(preview_lines))
            for index in range(line_count):
                left = listed[index] if index < len(listed) else ""
                right = preview_lines[index] if index < len(preview_lines) else ""
                sys.stdout.write(f"{left:<{left_width}}  {right}\n")
        else:
            for index in range(first_visible, last_visible):
                marker = ">" if index == selected else " "
                sys.stdout.write(f"{marker} [{index + 1:2}] {colors.PRESETS[index][0]}\n")
            show_color_preview(colors.preset_hex(selected))

        key = read_key()
        if is_up_key(key):
            selected = (selected - 1) % len(colors.PRESETS)
        elif is_down_key(key):
            selected = (selected + 1) % len(colors.PRESETS)
        elif key == "enter":
            clear_screen()
            return colors.preset_hex(selected)
        elif key in ("escape", "q"):
            clear_screen()
            return None
        elif key.isdigit() and 1 <= int(key) <= len(colors.PRESETS):
            selected = int(key) - 1
        elif not sys.stdin.isatty():
            return None


def show_color_preview(hex_color):
    sys.stdout.write(colors.render_preview(hex_color))


def read_color_input():
    while True:
        choice = select_option(
            "Choose a color type",
            ("Preset color", "RGB/HEX code", "Restore defaults"),
        )
        if choice is None:
            return "back"
        if choice == 0:
            preset = select_preset()
            if preset is None:
                continue
            return preset, "preset"
        if choice == 1:
            value = prompt(
                "Type a hex or RGB color (for example #ff0080 or 255, 0, 128):\n> "
            ).strip()
            return colors.parse_color(value)
        if choice == 2:
            return "reset"
        return None


def confirm(text):
    answer = prompt(f"{text} (y/n): ").strip().lower()
    return answer in ("y", "yes", "s", "sim")


def show_main_menu(hex_color=None, banner_enabled=True):
    options = (
        "Apply to all installed tools",
        "Choose manually",
        "Restore default",
        "Import / export Preset",
        "Exit",
    )
    selected = 0
    while True:
        clear_screen()
        sys.stdout.write(banner.render_banner(hex_color, banner_enabled))
        sys.stdout.write("Choose an option (↑/↓, Enter, Esc = Exit)\n\n")
        for index, option in enumerate(options):
            marker = ">" if index == selected else " "
            key = "0" if index == len(options) - 1 else str(index + 1)
            sys.stdout.write(f"{marker} [{key}] {option}\n")
        key = read_key()
        if is_up_key(key):
            selected = (selected - 1) % len(options)
        elif is_down_key(key):
            selected = (selected + 1) % len(options)
        elif key == "enter":
            clear_screen()
            return ("1", "2", "3", "4", "0")[selected]
        elif key.isdigit() and key in ("0", "1", "2", "3", "4"):
            clear_screen()
            return key
        elif key in ("escape", "q"):
            clear_screen()
            return "0"
        elif not sys.stdin.isatty():
            return ""


def manual_selection(handlers):
    if not handlers:
        return []
    if not sys.stdin.isatty():
        sys.stdout.write("\nDetected tools:\n")
        for index, handler in enumerate(handlers, start=1):
            sys.stdout.write(f"[{index}] {handler.display_name}\n")
        sys.stdout.write("\nSelect tools (comma separated numbers, e.g. 1,3,4; 0 = Back):\n")
        raw = prompt("> ").strip()
        if raw.lower() in ("0", "q", "back", "voltar"):
            return None
        selected = []
        for token in raw.split(","):
            token = token.strip()
            if token.isdigit():
                position = int(token) - 1
                if 0 <= position < len(handlers):
                    selected.append(handlers[position])
        return list(dict.fromkeys(selected))

    selected = set()
    current = 0
    while True:
        clear_screen()
        sys.stdout.write(
            "Choose tools (↑/↓, Enter to select; Enter again on a selected tool to apply; "
            "Space to remove; Esc = Back)\n\n"
        )
        for index, handler in enumerate(handlers):
            marker = ">" if index == current else " "
            checked = "x" if handler in selected else " "
            sys.stdout.write(f"{marker} [{checked}] {handler.display_name}\n")
        if selected:
            names = ", ".join(handler.display_name for handler in handlers if handler in selected)
            sys.stdout.write(f"\nSelected: {names}\n")

        key = read_key()
        if is_up_key(key):
            current = (current - 1) % len(handlers)
        elif is_down_key(key):
            current = (current + 1) % len(handlers)
        elif key in (" ", "space"):
            handler = handlers[current]
            if handler in selected:
                selected.remove(handler)
            else:
                selected.add(handler)
        elif key == "enter":
            handler = handlers[current]
            if handler in selected:
                clear_screen()
                return [item for item in handlers if item in selected]
            selected.add(handler)
        elif key in ("escape", "q"):
            clear_screen()
            return None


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


def restore_selection(detected, cfg):
    while True:
        scope = select_option(
            "Restore defaults",
            ("All installed supported tools", "Choose tools manually", "Cancel"),
        )
        if scope == 0:
            selected = detected
        elif scope == 1:
            selected = manual_selection(detected)
            if selected is None:
                continue
        else:
            return

        if not selected:
            logger.warn("No tools selected")
            return

        names = ", ".join(handler.display_name for handler in selected)
        if confirm(f"Restore default settings for: {names}?"):
            restore_defaults(selected, cfg)
        return


def offer_save_preset(hex_color, handlers):
    if not confirm("Save this as a preset?"):
        return
    name = prompt("Preset name: ").strip()
    if not name:
        return
    try:
        path = profiles.save_profile(
            name, hex_color, [handler.name for handler in handlers]
        )
    except (OSError, ValueError) as exc:
        logger.error(f"Could not save preset: {exc}")
        return
    logger.success(f"Preset saved at {path}")


def _show_preset_names(names):
    if not names:
        logger.info("No saved presets")
        return
    sys.stdout.write("\nSaved presets:\n")
    for index, name in enumerate(names, start=1):
        sys.stdout.write(f"  {index}. {name}\n")


def _choose_preset_name(names, instruction):
    if not names:
        logger.info("No saved presets")
        return None
    _show_preset_names(names)
    raw = prompt(f"\n{instruction} (number or name, 0 = Back): ").strip()
    if raw in ("0", ""):
        return None
    if raw.isdigit() and 1 <= int(raw) <= len(names):
        return names[int(raw) - 1]
    if raw in names:
        return raw
    logger.error("Preset not found")
    return None


def _show_preset_details(data):
    red, green, blue = banner.hex_to_rgb(data["color"])
    sys.stdout.write(f"Preset: {data['name']}\n")
    sys.stdout.write(f"HEX: #{data['color']}\n")
    sys.stdout.write(f"RGB: {red}, {green}, {blue}\n")
    sys.stdout.write(f"Applications: {', '.join(data['apps'])}\n\n")
    show_color_preview(data["color"])


def copy_to_clipboard(text):
    if os.name == "nt":
        commands = (["clip"],)
    elif sys.platform == "darwin":
        commands = (["pbcopy"],)
    else:
        commands = (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"])

    for command in commands:
        if shutil.which(command[0]) is None:
            continue
        try:
            subprocess.run(
                command,
                input=text + "\n",
                text=True,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            logger.warn(f"Could not copy preset code to clipboard: {exc}")
            return False
        return True

    logger.warn("Clipboard tool not found; install wl-clipboard, xclip, or xsel")
    return False


def import_preset_code():
    code = prompt("Paste the preset share code (0 = Back): ").strip()
    if not code or code == "0":
        return
    try:
        data = profiles.decode_profile_code(code)
    except ValueError as exc:
        logger.error(f"Could not read preset code: {exc}")
        return

    if select_option(
        "Import this preset?",
        ("Import preset", "Back"),
        render_content=lambda: _show_preset_details(data),
    ) != 0:
        return

    handlers = registry.detect_installed()
    selected = manual_selection(handlers)
    if selected is None:
        return
    if not selected:
        logger.warn("No installed tools selected for this preset")
        return

    overwrite = False
    try:
        if profiles.load_profile(data["name"]) is not None:
            overwrite = (
                select_option(
                    f"Preset '{data['name']}' already exists",
                    ("Overwrite existing preset", "Back"),
                    render_content=lambda: _show_preset_details(data),
                )
                == 0
            )
            if not overwrite:
                return
        path = profiles.save_profile(
            data["name"],
            data["color"],
            [handler.name for handler in selected],
            overwrite=overwrite,
        )
    except (OSError, ValueError) as exc:
        logger.error(f"Could not import preset: {exc}")
    else:
        logger.success(f"Preset imported to {path}")
        apply_to_handlers(selected, data["color"], config.load())


def export_preset_code():
    names = profiles.list_profiles()
    if not names:
        logger.info("No saved presets")
        return
    options = tuple(names) + ("Back",)
    choice = select_option("Choose a preset to export as a share code", options)
    if choice is None or choice == len(names):
        return
    try:
        data = profiles.load_profile(names[choice])
        if data is None:
            logger.error("Preset not found")
            return
        code = profiles.encode_profile_code(data)
    except (OSError, ValueError) as exc:
        logger.error(f"Could not export preset: {exc}")
        return

    _show_preset_details(data)
    sys.stdout.write("Share code (copy and send this to the recipient):\n")
    sys.stdout.write(f"{code}\n")
    if copy_to_clipboard(code):
        sys.stdout.write("Copied to clipboard! :)\n")
    prompt("\nPress Enter to return to presets...")


def apply_saved_preset(name, choose_apps=False):
    try:
        data = profiles.load_profile(name)
    except (OSError, ValueError) as exc:
        logger.error(f"Could not read preset: {exc}")
        return False
    if data is None:
        logger.error("Preset not found")
        return False

    if choose_apps:
        candidates = registry.detect_installed()
        selected = manual_selection(candidates)
        if selected is None:
            return False
    else:
        selected = []
        for app_name in data["apps"]:
            handler = registry.get_by_name(app_name)
            if handler is None:
                logger.warn(f"Unsupported tool in preset: {app_name}")
                continue
            if not handler.is_installed():
                logger.warn(f"{handler.display_name} is not installed")
                continue
            selected.append(handler)

    if not selected:
        logger.warn("No installed tools selected from this preset")
        return False
    if choose_apps:
        return apply_to_handlers(selected, data["color"], config.load())

    applied = False
    for handler in selected:
        try:
            handler.apply_color(data["color"])
            history.add_entry(handler.name, data["color"], "applied")
            logger.success(f"Applied preset color to {handler.display_name}")
            applied = True
        except Exception as exc:
            history.add_entry(handler.name, data["color"], "failed")
            logger.error(f"Could not apply preset to {handler.display_name}: {exc}")
    return applied


def manage_presets():
    options = (
        "Import preset from share code",
        "Export preset as share code",
        "List saved presets",
        "Apply a saved preset",
        "Delete a preset",
        "Back",
    )
    while True:
        choice = select_option("Import / export Preset", options)
        if choice is None or choice == 5:
            return
        names = profiles.list_profiles()
        if choice == 0:
            import_preset_code()
        elif choice == 1:
            export_preset_code()
        elif choice == 2:
            _show_preset_names(names)
            prompt("\nPress Enter to continue...")
        elif choice == 3:
            name = _choose_preset_name(names, "Choose a preset to apply")
            if name:
                apply_saved_preset(name, choose_apps=True)
                prompt("\nPress Enter to continue...")
        elif choice == 4:
            name = _choose_preset_name(names, "Choose a preset to delete")
            if name and confirm(f"Delete preset '{name}'?"):
                try:
                    if profiles.delete_profile(name):
                        logger.success(f"Preset '{name}' deleted")
                    else:
                        logger.error("Preset not found")
                except (OSError, ValueError) as exc:
                    logger.error(f"Could not delete preset: {exc}")
                prompt("\nPress Enter to continue...")


def handle_color_flow(handlers_scope, cfg):
    while True:
        selection = read_color_input()
        clear_screen()

        if selection == "back":
            return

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
            offer_save_preset(hex_color, handlers_scope)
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
            if selected is None:
                continue
            clear_screen()
            if not selected:
                logger.warn("No tools selected")
            else:
                handle_color_flow(selected, cfg)
        elif choice == "3":
            restore_selection(detected, cfg)
        elif choice == "4":
            manage_presets()
        else:
            logger.warn("Invalid option")

        prompt("\nPress Enter to continue...")
