import json
from pathlib import Path
from typing import Any, Optional

from filelock import FileLock

from mixtape.core.config import settings


def _data_root() -> Path:
    return Path(settings.data_dir)


def _lock_path(file_path: Path) -> Path:
    return file_path.with_suffix(file_path.suffix + ".lock")


def read_json(path: Path) -> Optional[dict[str, Any]]:
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = FileLock(str(_lock_path(path)))
    with lock:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)


def delete_path(path: Path) -> None:
    if path.exists():
        path.unlink()
    lock = _lock_path(path)
    if lock.exists():
        lock.unlink()


def list_dirs(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [d.name for d in path.iterdir() if d.is_dir()]


def list_files(path: Path, suffix: str = ".json") -> list[str]:
    if not path.exists():
        return []
    return [f.stem for f in path.iterdir() if f.is_file() and f.suffix == suffix]


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------

def services_root_dir() -> Path:
    return _data_root() / "services"


def service_dir(service_id: str) -> Path:
    return services_root_dir() / service_id


def service_file(service_id: str) -> Path:
    return service_dir(service_id) / "service.json"


def endpoints_dir(service_id: str) -> Path:
    return service_dir(service_id) / "endpoints"


def endpoint_dir(service_id: str, endpoint_id: str) -> Path:
    return endpoints_dir(service_id) / endpoint_id


def endpoint_file(service_id: str, endpoint_id: str) -> Path:
    return endpoint_dir(service_id, endpoint_id) / "endpoint.json"


def tapes_dir(service_id: str, endpoint_id: str) -> Path:
    return endpoint_dir(service_id, endpoint_id) / "tapes"


def tape_file(service_id: str, endpoint_id: str, tape_id: str) -> Path:
    return tapes_dir(service_id, endpoint_id) / f"{tape_id}.json"


def pending_dir() -> Path:
    return _data_root() / "pending"


def pending_file(pending_id: str) -> Path:
    return pending_dir() / f"{pending_id}.json"


def settings_file() -> Path:
    return _data_root() / "settings.json"


def logs_dir() -> Path:
    return _data_root() / "logs"


def log_file(log_id: str) -> Path:
    return logs_dir() / f"{log_id}.json"
