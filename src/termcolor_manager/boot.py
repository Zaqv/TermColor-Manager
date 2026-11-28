from . import logger, system
from .apps import registry


def run_boot_sequence():
    logger.info("Detecting system...")
    logger.step_delay()
    distro = system.detect_distro()
    logger.success(f"System detected: {distro}")

    logger.info("Detecting terminal...")
    logger.step_delay()
    terminal = system.detect_terminal()
    logger.success(f"Terminal detected: {terminal}")

    logger.info("Looking for aesthetic tools...")
    logger.step_delay()
    detected = registry.detect_installed()
    logger.success(f"Tools found: {len(detected)}")

    logger.info("Loading TermColor Manager...")
    logger.step_delay()
    logger.success("Initialization complete")

    return {"distro": distro, "terminal": terminal, "detected": detected}
