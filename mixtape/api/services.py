from fastapi import APIRouter, HTTPException

from mixtape.core.models import Service, ServiceCreate, ServiceUpdate
from mixtape.services import service_manager

router = APIRouter(prefix="/api/services", tags=["services"])


@router.get("", response_model=list[Service])
def list_services():
    return service_manager.list_services()


@router.post("", response_model=Service, status_code=201)
def create_service(payload: ServiceCreate):
    try:
        return service_manager.create_service(payload)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.get("/{service_id}", response_model=Service)
def get_service(service_id: str):
    svc = service_manager.get_service(service_id)
    if svc is None:
        raise HTTPException(status_code=404, detail="Service not found")
    return svc


@router.put("/{service_id}", response_model=Service)
def update_service(service_id: str, payload: ServiceUpdate):
    try:
        return service_manager.update_service(service_id, payload)
    except KeyError:
        raise HTTPException(status_code=404, detail="Service not found")


@router.delete("/{service_id}", status_code=204)
def delete_service(service_id: str):
    try:
        service_manager.delete_service(service_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Service not found")
