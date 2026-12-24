"""
Loads the project's timers: every .py file in timers/ and its subfolders (sorted, so the order is the same on every
machine), except timers/system/ and files starting with '_'.  Each file's declare_timers() declares its timers.
"""
import importlib.util
import logging
from pathlib import Path

timer_logger = logging.getLogger("timer_logger")


def discover_timers() -> list:
    timers_dir = Path(__file__).resolve().parent.parent
    loaded = []
    for path in sorted(timers_dir.rglob("*.py")):
        relative = path.relative_to(timers_dir)
        if relative.parts[0] == "system" or any(part.startswith("_") for part in relative.parts):
            continue
        module_name = "timers." + ".".join(relative.with_suffix("").parts)
        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if hasattr(module, "declare_timers"):
            module.declare_timers()
            loaded.append(str(relative))
        else:
            timer_logger.warning(f"Timers: {relative} has no declare_timers() - skipped")
    return loaded
