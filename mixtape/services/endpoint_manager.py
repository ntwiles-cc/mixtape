import shutil
from typing import Optional

from mixtape.core import storage
from mixtape.core.models import Endpoint, EndpointCreate, EndpointUpdate
from mixtape.core.pattern_matcher import find_endpoint


def get_endpoint(service_id: str, endpoint_id: str) -> Optional[Endpoint]:
    data = storage.read_json(storage.endpoint_file(service_id, endpoint_id))
    if data is None:
        return None
    return Endpoint(**data)


def list_endpoints(service_id: str) -> list[Endpoint]:
    ep_ids = storage.list_dirs(storage.endpoints_dir(service_id))
    endpoints = []
    for eid in ep_ids:
        ep = get_endpoint(service_id, eid)
        if ep:
            endpoints.append(ep)
    return endpoints


def create_endpoint(service_id: str, payload: EndpointCreate) -> Endpoint:
    endpoint = Endpoint(
        service_id=service_id,
        method=payload.method.upper(),
        pattern=payload.pattern,
    )
    storage.write_json(
        storage.endpoint_file(service_id, endpoint.id),
        endpoint.model_dump(),
    )
    return endpoint


def update_endpoint(
    service_id: str, endpoint_id: str, payload: EndpointUpdate
) -> Endpoint:
    endpoint = get_endpoint(service_id, endpoint_id)
    if endpoint is None:
        raise KeyError(endpoint_id)
    updates = payload.model_dump(exclude_none=True)
    if "method" in updates:
        updates["method"] = updates["method"].upper()
    updated = endpoint.model_copy(update=updates)
    storage.write_json(
        storage.endpoint_file(service_id, endpoint_id),
        updated.model_dump(),
    )
    return updated


def delete_endpoint(service_id: str, endpoint_id: str) -> None:
    ep_dir = storage.endpoint_dir(service_id, endpoint_id)
    if not ep_dir.exists():
        raise KeyError(endpoint_id)
    shutil.rmtree(ep_dir)


def set_default_tape(service_id: str, endpoint_id: str, tape_id: Optional[str]) -> Endpoint:
    endpoint = get_endpoint(service_id, endpoint_id)
    if endpoint is None:
        raise KeyError(endpoint_id)
    updated = endpoint.model_copy(update={"default_tape": tape_id})
    storage.write_json(
        storage.endpoint_file(service_id, endpoint_id),
        updated.model_dump(),
    )
    return updated


def resolve_endpoint(service_id: str, method: str, path: str) -> Optional[Endpoint]:
    endpoints = list_endpoints(service_id)
    return find_endpoint(endpoints, method, path)
