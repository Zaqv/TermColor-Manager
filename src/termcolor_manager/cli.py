import argparse
import subprocess
import sys

from . import __version__
from . import banner, boot, config, history, logger, paths, plugin_loader, profiles
from .apps import registry
from .menu import run_menu


def build_parser():
    parser = argparse.ArgumentParser(prog="termcolor", add_help=True)
    parser.add_argument("--verbose", action="store_true", help="enable debug logging")
    parser.add_argument("--no-banner", action="store_true", help="disable banner for this run")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("update", help="update termcolor manager from git repository")
    subparsers.add_parser("version", help="show current version")
    subparsers.add_parser("history", help="show recent change history")
    subparsers.add_parser("reset", help="reset configuration to defaults")

    uninstall_parser = subparsers.add_parser("uninstall", help="remove termcolor manager from this system")
    uninstall_parser.add_argument("-y", "--yes", action="store_true", help="do not ask for confirmation")
    uninstall_parser.add_argument("--keep-data", action="store_true", help="keep backups, profiles and history")
    uninstall_parser.add_argument("--restore", action="store_true", help="restore original tool settings first")

    profile_parser = subparsers.add_parser("profiles", help="manage saved color profiles")
    profile_parser.add_argument("action", choices=["list", "apply", "delete"], nargs="?", default="list")
    profile_parser.add_argument("name", nargs="?")

    return parser


def _pip_install(extra_args):
    return subprocess.run(
        [sys.executable, "-m", "pip", "install", "--user", *extra_args, "--upgrade", paths.INSTALL_DIR],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def cmd_update():
    logger.info("Checking for updates...")
    result = subprocess.run(
        ["git", "-C", paths.INSTALL_DIR, "pull"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        logger.error(result.stderr.strip() or "Update failed")
        logger.failed("Could not update TermColor Manager")
        return 1

    logger.success("Repository updated")
    logger.info("Reinstalling package...")
    install_result = _pip_install([])
    if install_result.returncode != 0 and "externally-managed-environment" in install_result.stderr:
        install_result = _pip_install(["--break-system-packages"])
    if install_result.returncode != 0:
        logger.error(install_result.stderr.strip() or "Reinstall failed")
        logger.failed("Update did not complete")
        return 1

    logger.success("TermColor Manager updated successfully")
    return 0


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


def cmd_profiles(args):
    if args.action == "list":
        names = profiles.list_profiles()
        if not names:
            logger.info("No saved profiles")
            return 0
        for name in names:
            sys.stdout.write(f"- {name}\n")
        return 0

    if args.name is None:
        logger.error("Profile name is required")
        return 1

    if args.action == "delete":
        if profiles.delete_profile(args.name):
            logger.success(f"Profile {args.name} deleted")
            return 0
        logger.error("Profile not found")
        return 1

    data = profiles.load_profile(args.name)
    if data is None:
        logger.error("Profile not found")
        return 1
    for app_name in data.get("apps", []):
        handler = registry.get_by_name(app_name)
        if handler and handler.is_installed():
            logger.info(f"Applying color to {handler.display_name}...")
            handler.apply_color(data["color"])
            logger.success("Color applied")
    return 0


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    logger.set_verbose(args.verbose)
    plugin_loader.load_plugins()

    if args.command == "update":
        return cmd_update()
    if args.command == "version":
        sys.stdout.write(f"TermColor Manager v{__version__}\n")
        return 0
    if args.command == "history":
        return cmd_history()
    if args.command == "reset":
        return cmd_reset()
    if args.command == "profiles":
        return cmd_profiles(args)
    if args.command == "uninstall":
        from .uninstall import run_uninstall

        return run_uninstall(
            assume_yes=args.yes,
            keep_data=args.keep_data,
            restore=True if args.restore else (False if args.yes else None),
        )

    cfg = config.load()
    banner_enabled = cfg.get("banner_enabled", True) and not args.no_banner
    hex_for_banner = cfg.get("last_color")

    sys.stdout.write(banner.render_banner(hex_for_banner, banner_enabled))
    boot.run_boot_sequence()
    run_menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
