from fastapi import APIRouter

from mixtape.core.models import Settings, SettingsUpdate
from mixtape.services import settings_manager

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=Settings)
def get_settings():
    return settings_manager.get_settings()


@router.put("", response_model=Settings)
def update_settings(payload: SettingsUpdate):
    return settings_manager.update_settings(payload)
