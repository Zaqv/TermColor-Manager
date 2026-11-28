import importlib.util
import os
import sys

from . import paths, logger
from .apps import registry
from .apps.base import AppHandler


def load_plugins():
    paths.ensure_directories()
    loaded = 0
    if not os.path.isdir(paths.PLUGINS_DIR):
        return loaded

    for entry in sorted(os.listdir(paths.PLUGINS_DIR)):
        if not entry.endswith(".py"):
            continue
        plugin_path = os.path.join(paths.PLUGINS_DIR, entry)
        module_name = f"termcolor_manager_plugin_{entry[:-3]}"
        try:
            spec = importlib.util.spec_from_file_location(module_name, plugin_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
        except Exception as exc:
            logger.warn(f"Failed to load plugin {entry}: {exc}")
            continue

        found_handler = False
        for attribute_name in dir(module):
            attribute = getattr(module, attribute_name)
            if (
                isinstance(attribute, type)
                and issubclass(attribute, AppHandler)
                and attribute is not AppHandler
            ):
                registry.register_plugin_handler(attribute)
                found_handler = True
                loaded += 1

        if not found_handler:
            logger.warn(f"Plugin {entry} does not define an AppHandler subclass")

    return loaded
