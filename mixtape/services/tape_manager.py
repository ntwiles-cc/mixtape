from typing import Any, Optional

from mixtape.core import storage
from mixtape.core.models import Tape, TapeCreate, TapeUpdate
from mixtape.services import endpoint_manager


def get_tape(service_id: str, endpoint_id: str, tape_id: str) -> Optional[Tape]:
    data = storage.read_json(storage.tape_file(service_id, endpoint_id, tape_id))
    if data is None:
        return None
    return Tape(**data)


def list_tapes(service_id: str, endpoint_id: str) -> list[Tape]:
    tape_ids = storage.list_files(storage.tapes_dir(service_id, endpoint_id))
    tapes = []
    for tid in tape_ids:
        tape = get_tape(service_id, endpoint_id, tid)
        if tape:
            tapes.append(tape)
    return tapes


def create_tape(service_id: str, endpoint_id: str, payload: TapeCreate) -> Tape:
    tape = Tape(
        endpoint_id=endpoint_id,
        status=payload.status,
        headers=payload.headers,
        body=payload.body,
        description=payload.description,
    )
    storage.write_json(
        storage.tape_file(service_id, endpoint_id, tape.id),
        tape.model_dump(),
    )
    endpoint = endpoint_manager.get_endpoint(service_id, endpoint_id)
    if endpoint and endpoint.default_tape is None:
        endpoint_manager.set_default_tape(service_id, endpoint_id, tape.id)
    return tape


def update_tape(
    service_id: str, endpoint_id: str, tape_id: str, payload: TapeUpdate
) -> Tape:
    tape = get_tape(service_id, endpoint_id, tape_id)
    if tape is None:
        raise KeyError(tape_id)
    updated = tape.model_copy(update=payload.model_dump(exclude_none=True))
    storage.write_json(
        storage.tape_file(service_id, endpoint_id, tape_id),
        updated.model_dump(),
    )
    return updated


def delete_tape(service_id: str, endpoint_id: str, tape_id: str) -> None:
    path = storage.tape_file(service_id, endpoint_id, tape_id)
    if not path.exists():
        raise KeyError(tape_id)
    storage.delete_path(path)
    endpoint = endpoint_manager.get_endpoint(service_id, endpoint_id)
    if endpoint and endpoint.default_tape == tape_id:
        remaining = [t for t in list_tapes(service_id, endpoint_id) if t.id != tape_id]
        next_default = max(remaining, key=lambda t: t.created_at).id if remaining else None
        endpoint_manager.set_default_tape(service_id, endpoint_id, next_default)


def record_tape(
    service_id: str,
    endpoint_id: str,
    status: int,
    headers: dict[str, str],
    body: Any,
    description: Optional[str] = None,
) -> Tape:
    return create_tape(
        service_id,
        endpoint_id,
        TapeCreate(status=status, headers=headers, body=body, description=description),
    )
