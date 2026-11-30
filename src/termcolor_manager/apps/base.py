import os

from .. import backup, logger, system


class AppHandler:
    name = "base"
    display_name = "Base"
    binary_names = []
    config_paths = []
    requires_restart = False
    restart_command = None
    reload_command = None

    def is_installed(self):
        for binary in self.binary_names:
            if system.is_installed(binary):
                return True
        for path in self.config_paths:
            if os.path.isfile(os.path.expanduser(path)):
                return True
        return False

    def existing_config_path(self):
        for path in self.config_paths:
            expanded = os.path.expanduser(path)
            if os.path.isfile(expanded):
                return expanded
        return None

    def apply_color(self, hex_color):
        raise NotImplementedError

    def restore_default(self):
        config_path = self.existing_config_path()
        if config_path is None:
            return False
        restored = backup.restore_file(config_path, self.name)
        if restored:
            self.try_reload()
        return restored

    def try_restart(self):
        if not self.requires_restart or not self.restart_command:
            return
        result = system.run_command(self.restart_command)
        if result is not None and result.returncode == 0:
            logger.success(f"{self.display_name} restarted")
        else:
            logger.warn(f"Could not auto restart {self.display_name}")

    def try_reload(self):
        if not self.reload_command:
            return False
        result = system.run_command(self.reload_command)
        if result is None:
            logger.info(f"{self.display_name} config saved; reload command is unavailable")
            return False
        if result.returncode == 0:
            logger.success(f"{self.display_name} reloaded")
            return True
        if result.returncode == 1:
            logger.info(f"{self.display_name} is not running; changes apply when it starts")
            return False
        logger.warn(f"{self.display_name} could not reload; changes apply when it starts")
        return False
