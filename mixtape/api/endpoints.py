from typing import Optional

from fastapi import APIRouter, HTTPException

from mixtape.core.models import Endpoint, EndpointCreate, EndpointUpdate
from mixtape.services import endpoint_manager, service_manager

router = APIRouter(
    prefix="/api/services/{service_id}/endpoints",
    tags=["endpoints"],
)


def _require_service(service_id: str) -> None:
    if service_manager.get_service(service_id) is None:
        raise HTTPException(status_code=404, detail="Service not found")


@router.get("", response_model=list[Endpoint])
def list_endpoints(service_id: str):
    _require_service(service_id)
    return endpoint_manager.list_endpoints(service_id)


@router.post("", response_model=Endpoint, status_code=201)
def create_endpoint(service_id: str, payload: EndpointCreate):
    _require_service(service_id)
    return endpoint_manager.create_endpoint(service_id, payload)


@router.get("/{endpoint_id}", response_model=Endpoint)
def get_endpoint(service_id: str, endpoint_id: str):
    _require_service(service_id)
    ep = endpoint_manager.get_endpoint(service_id, endpoint_id)
    if ep is None:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return ep


@router.put("/{endpoint_id}", response_model=Endpoint)
def update_endpoint(service_id: str, endpoint_id: str, payload: EndpointUpdate):
    _require_service(service_id)
    try:
        return endpoint_manager.update_endpoint(service_id, endpoint_id, payload)
    except KeyError:
        raise HTTPException(status_code=404, detail="Endpoint not found")


@router.delete("/{endpoint_id}", status_code=204)
def delete_endpoint(service_id: str, endpoint_id: str):
    _require_service(service_id)
    try:
        endpoint_manager.delete_endpoint(service_id, endpoint_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Endpoint not found")


@router.put("/{endpoint_id}/default-tape", response_model=Endpoint)
def set_default_tape(
    service_id: str, endpoint_id: str, tape_id: Optional[str] = None
):
    _require_service(service_id)
    try:
        return endpoint_manager.set_default_tape(service_id, endpoint_id, tape_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Endpoint not found")
