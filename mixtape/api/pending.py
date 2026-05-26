from fastapi import APIRouter, HTTPException

from mixtape.core import storage
from mixtape.core.models import AcceptPendingRequest, EndpointCreate, PendingEndpoint
from mixtape.core.pattern_matcher import match_path
from mixtape.services import endpoint_manager, service_manager, tape_manager

router = APIRouter(prefix="/api/pending", tags=["pending"])


def _get_pending(pending_id: str) -> PendingEndpoint | None:
    data = storage.read_json(storage.pending_file(pending_id))
    if data is None:
        return None
    return PendingEndpoint(**data)


@router.get("", response_model=list[PendingEndpoint])
def list_pending():
    ids = storage.list_files(storage.pending_dir())
    result = []
    for pid in ids:
        p = _get_pending(pid)
        if p:
            result.append(p)
    return result


@router.get("/{pending_id}", response_model=PendingEndpoint)
def get_pending(pending_id: str):
    p = _get_pending(pending_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pending endpoint not found")
    return p


@router.post("/{pending_id}/accept", response_model=PendingEndpoint)
def accept_pending(pending_id: str, payload: AcceptPendingRequest):
    p = _get_pending(pending_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pending endpoint not found")
    if service_manager.get_service(payload.service_id) is None:
        raise HTTPException(status_code=404, detail="Service not found")

    endpoint = endpoint_manager.create_endpoint(
        payload.service_id,
        EndpointCreate(method=p.method, pattern=payload.pattern),
    )

    if payload.tape:
        tape = tape_manager.create_tape(payload.service_id, endpoint.id, payload.tape)
        endpoint_manager.set_default_tape(payload.service_id, endpoint.id, tape.id)

    storage.delete_path(storage.pending_file(pending_id))
    for other_id in storage.list_files(storage.pending_dir()):
        other = _get_pending(other_id)
        if other and other.method.upper() == endpoint.method.upper() and match_path(payload.pattern, other.raw_path):
            storage.delete_path(storage.pending_file(other_id))
    return p


@router.delete("/{pending_id}", status_code=204)
def discard_pending(pending_id: str):
    path = storage.pending_file(pending_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Pending endpoint not found")
    storage.delete_path(path)
