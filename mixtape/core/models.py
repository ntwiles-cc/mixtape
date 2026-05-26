from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
import uuid

from pydantic import BaseModel, Field


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return str(uuid.uuid4())


class Service(BaseModel):
    id: str
    name: str
    upstream: Optional[str] = None
    created_at: datetime = Field(default_factory=_now)


class ServiceCreate(BaseModel):
    id: str
    name: str
    upstream: Optional[str] = None


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    upstream: Optional[str] = None


class Endpoint(BaseModel):
    id: str = Field(default_factory=_uuid)
    service_id: str
    method: str
    pattern: str
    default_tape: Optional[str] = None
    created_at: datetime = Field(default_factory=_now)


class EndpointCreate(BaseModel):
    method: str
    pattern: str


class EndpointUpdate(BaseModel):
    method: Optional[str] = None
    pattern: Optional[str] = None
    default_tape: Optional[str] = None


class Tape(BaseModel):
    id: str = Field(default_factory=_uuid)
    endpoint_id: str
    status: int
    headers: dict[str, str] = Field(default_factory=dict)
    body: str = None
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=_now)


class TapeCreate(BaseModel):
    status: int
    headers: dict[str, str] = Field(default_factory=dict)
    body: str = None
    description: Optional[str] = None


class TapeUpdate(BaseModel):
    status: Optional[int] = None
    headers: Optional[dict[str, str]] = None
    body: Optional[str] = None
    description: Optional[str] = None


class ProxyMode(str, Enum):
    upstream_only = "upstream_only"
    tapes_only = "tapes_only"
    prefer_tapes = "prefer_tapes"


class Settings(BaseModel):
    proxy_mode: ProxyMode = ProxyMode.prefer_tapes


class SettingsUpdate(BaseModel):
    proxy_mode: ProxyMode


class LogLevel(str, Enum):
    error = "error"
    warn = "warn"
    info = "info"
    success = "success"


class Log(BaseModel):
    id: str = Field(default_factory=_uuid)
    timestamp: datetime = Field(default_factory=_now)
    level: LogLevel
    message: str
    service: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class LogCreate(BaseModel):
    level: LogLevel
    message: str
    service: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class PendingEndpoint(BaseModel):
    id: str = Field(default_factory=_uuid)
    service_id: Optional[str] = None
    method: str
    raw_path: str
    request: dict[str, Any] = Field(default_factory=dict)
    response: Optional[dict[str, Any]] = None
    created_at: datetime = Field(default_factory=_now)


class AcceptPendingRequest(BaseModel):
    service_id: str
    pattern: str
    tape: Optional[TapeCreate] = None
