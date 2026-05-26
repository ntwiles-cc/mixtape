from mixtape.core import storage
from mixtape.core.models import Settings, SettingsUpdate


def get_settings() -> Settings:
    data = storage.read_json(storage.settings_file())
    if data is None:
        return Settings()
    return Settings(**data)


def update_settings(payload: SettingsUpdate) -> Settings:
    updated = get_settings().model_copy(update=payload.model_dump())
    storage.write_json(storage.settings_file(), updated.model_dump())
    return updated
