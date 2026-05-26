from typing import Optional

from fastapi import APIRouter, HTTPException

from mixtape.core.models import Log, LogCreate, LogLevel
from mixtape.services import log_manager

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.get("", response_model=list[Log])
def list_logs(level: Optional[LogLevel] = None, service: Optional[str] = None):
    return log_manager.list_logs(level=level, service=service)


@router.post("", response_model=Log, status_code=201)
def create_log(payload: LogCreate):
    return log_manager.create_log(payload)


@router.get("/{log_id}", response_model=Log)
def get_log(log_id: str):
    log = log_manager.get_log(log_id)
    if log is None:
        raise HTTPException(status_code=404, detail="Log not found")
    return log


@router.delete("/{log_id}", status_code=204)
def delete_log(log_id: str):
    try:
        log_manager.delete_log(log_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Log not found")


@router.delete("", status_code=204)
def clear_logs(level: Optional[LogLevel] = None, service: Optional[str] = None):
    log_manager.clear_logs(level=level, service=service)
