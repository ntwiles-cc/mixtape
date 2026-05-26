from typing import Optional

from mixtape.core.models import Log, LogCreate, LogLevel
from mixtape.core.storage import delete_path, list_files, log_file, logs_dir, read_json, write_json


def create_log(payload: LogCreate) -> Log:
    log = Log(**payload.model_dump())
    write_json(log_file(log.id), log.model_dump())
    return log


def list_logs(
    level: Optional[LogLevel] = None,
    service: Optional[str] = None,
) -> list[Log]:
    logs = []
    for log_id in list_files(logs_dir()):
        data = read_json(log_file(log_id))
        if data is None:
            continue
        log = Log(**data)
        if level is not None and log.level != level:
            continue
        if service is not None and log.service != service:
            continue
        logs.append(log)
    return sorted(logs, key=lambda l: l.timestamp, reverse=True)


def get_log(log_id: str) -> Optional[Log]:
    data = read_json(log_file(log_id))
    if data is None:
        return None
    return Log(**data)


def delete_log(log_id: str) -> None:
    if read_json(log_file(log_id)) is None:
        raise KeyError(log_id)
    delete_path(log_file(log_id))


def clear_logs(
    level: Optional[LogLevel] = None,
    service: Optional[str] = None,
) -> None:
    for log_id in list_files(logs_dir()):
        data = read_json(log_file(log_id))
        if data is None:
            continue
        log = Log(**data)
        if level is not None and log.level != level:
            continue
        if service is not None and log.service != service:
            continue
        delete_path(log_file(log_id))
