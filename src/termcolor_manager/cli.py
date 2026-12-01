import argparse
import os
import sys

from . import __version__
from . import boot, config, history, logger, profiles, updates
from .apps.wrappers import remove_legacy_rainbow_wrappers
from .menu import apply_saved_preset, run_menu


def build_parser():
    parser = argparse.ArgumentParser(prog="termcolor", add_help=True)
    parser.add_argument("--verbose", action="store_true", help="enable debug logging")
    parser.add_argument("--no-banner", action="store_true", help="disable banner for this run")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("update", help="update termcolor manager to the latest version tag")
    subparsers.add_parser("version", help="show current version")
    subparsers.add_parser("history", help="show recent change history")
    subparsers.add_parser("reset", help="reset configuration to defaults")

    uninstall_parser = subparsers.add_parser("uninstall", help="remove termcolor manager from this system")
    uninstall_parser.add_argument("-y", "--yes", action="store_true", help="do not ask for confirmation")
    uninstall_parser.add_argument("--keep-data", action="store_true", help="keep backups, presets and history")
    uninstall_parser.add_argument("--restore", action="store_true", help="restore original tool settings first")

    preset_parser = subparsers.add_parser(
        "presets", aliases=["profiles"], help="manage saved color presets"
    )
    preset_parser.add_argument(
        "action",
        choices=["list", "apply", "delete", "import", "export"],
        nargs="?",
        default="list",
    )
    preset_parser.add_argument("name", nargs="?")
    preset_parser.add_argument("path", nargs="?")
    preset_parser.add_argument("--overwrite", action="store_true")

    return parser


def cmd_update():
    logger.info("Checking for updates...")
    try:
        tag = updates.latest_tag()
    except (OSError, ValueError) as exc:
        logger.error(f"Could not check for updates: {exc}")
        return 1
    if tag is None:
        logger.error("No version tags were found")
        return 1
    if updates.parse_version(tag) is None:
        logger.error(f"Could not compare versions: {tag}")
        return 1
    if not updates.is_newer(tag, __version__):
        logger.success("TermColor Manager is already up to date")
        return 0
    try:
        return 0 if updates.update_to_tag(tag) else 1
    except OSError as exc:
        logger.error(f"Could not install the new version: {exc}")
        return 1


def cmd_history():
    entries = history.list_entries()
    if not entries:
        logger.info("No history entries yet")
        return 0
    for entry in entries:
        sys.stdout.write(
            f"{entry['timestamp']}  {entry['app']:<20} #{entry['color']}  {entry['status']}\n"
        )
    return 0


def cmd_reset():
    config.reset()
    logger.success("Configuration reset to defaults")
    return 0


def cmd_presets(args):
    if args.action == "list":
        names = profiles.list_profiles()
        if not names:
            logger.info("No saved presets")
            return 0
        for name in names:
            sys.stdout.write(f"- {name}\n")
        return 0

    if args.name is None:
        logger.error("Preset name or file path is required")
        return 1

    if args.action == "delete":
        try:
            deleted = profiles.delete_profile(args.name)
        except (OSError, ValueError) as exc:
            logger.error(f"Could not delete preset: {exc}")
            return 1
        if deleted:
            logger.success(f"Preset {args.name} deleted")
            return 0
        logger.error("Preset not found")
        return 1

    if args.action == "import":
        if args.path:
            logger.error("Import accepts one source JSON path")
            return 1
        try:
            path = profiles.import_profile(args.name, overwrite=args.overwrite)
        except (OSError, ValueError) as exc:
            logger.error(str(exc))
            return 1
        logger.success(f"Preset imported to {path}")
        return 0

    if args.action == "export":
        if not args.path:
            logger.error("Export destination path is required")
            return 1
        try:
            path = profiles.export_profile(
                args.name, args.path, overwrite=args.overwrite
            )
        except (OSError, ValueError) as exc:
            logger.error(str(exc))
            return 1
        logger.success(f"Preset exported to {path}")
        return 0

    try:
        return 0 if apply_saved_preset(args.name) else 1
    except (OSError, ValueError) as exc:
        logger.error(f"Could not apply preset: {exc}")
        return 1


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    logger.set_verbose(args.verbose)
    if args.command == "update":
        return cmd_update()
    if args.command == "version":
        sys.stdout.write(f"TermColor Manager v{__version__}\n")
        return 0
    if args.command == "history":
        return cmd_history()
    if args.command == "reset":
        return cmd_reset()
    if args.command in ("presets", "profiles"):
        return cmd_presets(args)
    if args.command == "uninstall":
        from .uninstall import run_uninstall

        return run_uninstall(
            assume_yes=args.yes,
            keep_data=args.keep_data,
            restore=True if args.restore else (False if args.yes else None),
        )

    if updates.check_for_updates():
        logger.info("Restarting with the updated version...")
        restart_args = sys.argv[1:] if argv is None else argv
        try:
            os.execv(
                sys.executable,
                [sys.executable, "-m", "termcolor_manager", *restart_args],
            )
        except OSError as exc:
            logger.error(f"Could not restart with the updated version: {exc}")
            return 1
        return 0

    cfg = config.load()
    banner_enabled = cfg.get("banner_enabled", True) and not args.no_banner
    remove_legacy_rainbow_wrappers()
    boot.run_boot_sequence()
    run_menu(banner_enabled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
