from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_SERVER = "http://192.168.1.8:8188"
ENV_KEY = "COMFYUI_URL"


class ConfigError(ValueError):
    pass


def parse_env_line(line: str) -> str | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    if stripped.startswith("export "):
        stripped = stripped[len("export "):].lstrip()
    if "=" not in stripped:
        return None
    key, value = stripped.split("=", 1)
    if key.strip() != ENV_KEY:
        return None
    value = value.strip()
    for marker in (" #", "\t#"):
        index = value.find(marker)
        if index != -1:
            value = value[:index].rstrip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1]
    return value


def find_env_file(start: str | Path) -> Path | None:
    current = Path(start).resolve()
    if current.is_file():
        current = current.parent
    for directory in (current, *current.parents):
        candidate = directory / ".env"
        if candidate.is_file():
            return candidate
        if (directory / ".git").exists():
            break
    return None


def read_env_server(env_file: str | Path) -> str | None:
    path = Path(env_file)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ConfigError(f"cannot read {path}: {error}") from error
    value = None
    for number, line in enumerate(lines, 1):
        parsed = parse_env_line(line)
        if parsed is None:
            continue
        if not parsed:
            raise ConfigError(f"{path}:{number}: {ENV_KEY} is empty")
        value = parsed
    return value


def normalize_server(value: str) -> str:
    server = value.strip().rstrip("/")
    parts = urlsplit(server)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ConfigError(f"invalid ComfyUI URL {value!r}; expected http(s)://host[:port]")
    if parts.path not in ("", "/") or parts.query or parts.fragment:
        raise ConfigError(f"invalid ComfyUI URL {value!r}; path, query and fragment are not allowed")
    if parts.username or parts.password:
        raise ConfigError(f"invalid ComfyUI URL {value!r}; credentials are not allowed")
    return server


def resolve_server(
    cli: str | None = None,
    env_file: str | Path | None = None,
    start: str | Path | None = None,
) -> tuple[str, str]:
    if cli:
        return normalize_server(cli), "cli"
    if env_file:
        path = Path(env_file).resolve()
        if not path.is_file():
            raise ConfigError(f"env file not found: {path}")
    else:
        path = find_env_file(Path(start or Path.cwd()))
    if path is not None:
        value = read_env_server(path)
        if value:
            return normalize_server(value), f"env:{path}"
    return DEFAULT_SERVER, "default"
