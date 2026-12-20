"""Python 3.9+. Merge missing keys in memory so upgrades never rewrite local choices."""
import json
import os
from pathlib import Path
import shutil
import sys

NAME = "redteam-kit"
PREFIX = NAME.upper().replace("-", "_")
DEFAULTS = Path(__file__).with_name("defaults.json")


def config_path():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    if not base.is_absolute():
        raise ValueError("XDG_CONFIG_HOME must be absolute.")
    return base / NAME / "config.json"


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("version")) is not int:
        raise ValueError("Check the configuration version.")
    return data


def fill(defaults, current):
    result = defaults.copy()
    for key, value in current.items():
        if key in defaults and isinstance(defaults[key], dict) and isinstance(value, dict):
            value = fill(defaults[key], value)
        result[key] = value
    return result


def load(directory=None):
    path = config_path()
    defaults = read(DEFAULTS)
    local = read(path) if path.exists() else {}
    if not 1 <= local.get("version", 1) <= defaults["version"]:
        raise ValueError("Use a compatible release. Keep the existing configuration.")
    effective = fill(defaults, local)
    effective["version"] = defaults["version"]
    choice = directory if directory is not None else os.getenv(PREFIX + "_DIRECTORY", local.get("directory", str(Path.home() / defaults["directory"])))
    if not isinstance(choice, str) or not choice:
        raise ValueError("Choose a directory.")
    folder = Path(choice).expanduser().resolve(strict=True)
    if not folder.is_dir():
        raise ValueError("Choose an existing directory.")
    effective["directory"] = str(folder)
    return effective


def setup(directory=None, tools=()):
    if sys.version_info < (3, 9):
        raise ValueError("Install Python 3.9 or newer.")
    for tool in tools:
        if not shutil.which(tool):
            raise ValueError("Install " + tool + " first.")
    cfg = load(directory)
    target = config_path()
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        fd = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print("Existing settings preserved.")
        return
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(cfg, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print("Settings created.")
