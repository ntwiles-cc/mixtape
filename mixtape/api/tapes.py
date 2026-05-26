from fastapi import APIRouter, HTTPException

from mixtape.core.models import Tape, TapeCreate, TapeUpdate
from mixtape.services import endpoint_manager, service_manager, tape_manager

router = APIRouter(
    prefix="/api/services/{service_id}/endpoints/{endpoint_id}/tapes",
    tags=["tapes"],
)


def _require_endpoint(service_id: str, endpoint_id: str) -> None:
    if service_manager.get_service(service_id) is None:
        raise HTTPException(status_code=404, detail="Service not found")
    if endpoint_manager.get_endpoint(service_id, endpoint_id) is None:
        raise HTTPException(status_code=404, detail="Endpoint not found")


@router.get("", response_model=list[Tape])
def list_tapes(service_id: str, endpoint_id: str):
    _require_endpoint(service_id, endpoint_id)
    return tape_manager.list_tapes(service_id, endpoint_id)


@router.post("", response_model=Tape, status_code=201)
def create_tape(service_id: str, endpoint_id: str, payload: TapeCreate):
    _require_endpoint(service_id, endpoint_id)
    return tape_manager.create_tape(service_id, endpoint_id, payload)


@router.get("/{tape_id}", response_model=Tape)
def get_tape(service_id: str, endpoint_id: str, tape_id: str):
    _require_endpoint(service_id, endpoint_id)
    tape = tape_manager.get_tape(service_id, endpoint_id, tape_id)
    if tape is None:
        raise HTTPException(status_code=404, detail="Tape not found")
    return tape


@router.put("/{tape_id}", response_model=Tape)
def update_tape(service_id: str, endpoint_id: str, tape_id: str, payload: TapeUpdate):
    _require_endpoint(service_id, endpoint_id)
    try:
        return tape_manager.update_tape(service_id, endpoint_id, tape_id, payload)
    except KeyError:
        raise HTTPException(status_code=404, detail="Tape not found")


@router.delete("/{tape_id}", status_code=204)
def delete_tape(service_id: str, endpoint_id: str, tape_id: str):
    _require_endpoint(service_id, endpoint_id)
    try:
        tape_manager.delete_tape(service_id, endpoint_id, tape_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Tape not found")
