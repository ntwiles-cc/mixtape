import shutil
from typing import Optional

from mixtape.core import storage
from mixtape.core.models import Service, ServiceCreate, ServiceUpdate


def get_service(service_id: str) -> Optional[Service]:
    data = storage.read_json(storage.service_file(service_id))
    if data is None:
        return None
    return Service(**data)


def list_services() -> list[Service]:
    ids = storage.list_dirs(storage.services_root_dir())
    services = []
    for sid in ids:
        svc = get_service(sid)
        if svc:
            services.append(svc)
    return services


def create_service(payload: ServiceCreate) -> Service:
    if get_service(payload.id) is not None:
        raise ValueError(f"Service '{payload.id}' already exists")
    service = Service(id=payload.id, name=payload.name, upstream=payload.upstream)
    storage.write_json(storage.service_file(service.id), service.model_dump())
    return service


def update_service(service_id: str, payload: ServiceUpdate) -> Service:
    service = get_service(service_id)
    if service is None:
        raise KeyError(service_id)
    updated = service.model_copy(update=payload.model_dump(exclude_none=True))
    storage.write_json(storage.service_file(service_id), updated.model_dump())
    return updated


def delete_service(service_id: str) -> None:
    svc_dir = storage.service_dir(service_id)
    if not svc_dir.exists():
        raise KeyError(service_id)
    shutil.rmtree(svc_dir)
    for pending_id in storage.list_files(storage.pending_dir()):
        pending_path = storage.pending_file(pending_id)
        data = storage.read_json(pending_path)
        if data and data.get("service_id") == service_id:
            storage.delete_path(pending_path)
