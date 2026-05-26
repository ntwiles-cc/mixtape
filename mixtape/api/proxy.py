from typing import Any, Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, Response

from mixtape.core import storage
from mixtape.core.models import LogLevel, PendingEndpoint
from mixtape.services import endpoint_manager, log_manager, service_manager, settings_manager, tape_manager
from mixtape.services.request_forwarder import forward_and_record

router = APIRouter(prefix="/proxy", tags=["proxy"])

_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]


@router.api_route("/{service_id}/{path:path}", methods=_METHODS)
async def proxy(service_id: str, path: str, request: Request):
    method = request.method
    full_path = f"/{path}"

    try:
        service = service_manager.get_service(service_id)
        if service is None:
            _write_log(
                level=LogLevel.error,
                message=f"{method} {full_path} — no service matched '{service_id}'",
                service=service_id,
                metadata={"method": method, "path": full_path, "source": "error"},
            )
            raise HTTPException(status_code=404, detail="Service not found")

        endpoint = endpoint_manager.resolve_endpoint(service_id, method, full_path)
        proxy_mode = settings_manager.get_settings().proxy_mode

        # Serve default tape if available
        if proxy_mode != "upstream_only" and endpoint is not None and endpoint.default_tape:
            tape = tape_manager.get_tape(service_id, endpoint.id, endpoint.default_tape)
            if tape is not None:
                level = LogLevel.info
                _write_log(
                    level=level,
                    message=f"{method} {full_path} {tape.status} — tape playback (endpoint: {endpoint.id})",
                    service=service_id,
                    metadata={
                        "method": method,
                        "path": full_path,
                        "status": tape.status,
                        "endpoint_id": endpoint.id,
                        "matched_endpoint": True,
                        "source": "tape",
                    },
                )
                return Response(
                    content=tape.body.encode() if tape.body else b"",
                    status_code=tape.status,
                    headers=_safe_headers(tape.headers),
                )

        # Forward to upstream if available
        if proxy_mode != "tapes_only" and service.upstream:
            matched = endpoint is not None
            pending_id = None if matched else _save_pending(request, service_id, method, full_path)
            result = await forward_and_record(request, service, endpoint.id if matched else None, full_path)
            status = result["status"]
            level = LogLevel.success if status < 400 else LogLevel.info
            log_ref = f"(endpoint: {endpoint.id})" if matched else f"(new pending: {pending_id})"
            _write_log(
                level=level,
                message=f"{method} {full_path} {status} — upstream {log_ref}",
                service=service_id,
                metadata={
                    "method": method,
                    "path": full_path,
                    "status": status,
                    "endpoint_id": endpoint.id if matched else None,
                    "matched_endpoint": matched,
                    "source": "upstream",
                },
            )
            return Response(
                content=result["body"],
                status_code=result["status"],
                headers=_safe_headers(result["headers"]),
            )

        # No tape, no upstream
        if endpoint is None:
            _save_pending(request, service_id, method, full_path)

        _write_log(
            level=LogLevel.error,
            message=f"{method} {full_path} 503 — no tape and no upstream",
            service=service_id,
            metadata={
                "method": method,
                "path": full_path,
                "status": 503,
                "matched_endpoint": endpoint is not None,
                "source": "error",
            },
        )
        raise HTTPException(
            status_code=503,
            detail="No tape configured and no upstream available",
        )

    except HTTPException:
        raise
    except Exception as exc:
        _write_log(
            level=LogLevel.error,
            message=f"{method} {full_path} — unhandled exception: {type(exc).__name__}: {exc}",
            service=service_id,
            metadata={"method": method, "path": full_path, "source": "error", "exception": type(exc).__name__},
        )
        raise


def _write_log(
    level: LogLevel,
    message: str,
    service: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> None:
    from mixtape.core.models import LogCreate
    log_manager.create_log(LogCreate(level=level, message=message, service=service, metadata=metadata))


def _safe_headers(headers: dict) -> dict:
    skip = {"content-length", "transfer-encoding", "connection"}
    return {k: v for k, v in headers.items() if k.lower() not in skip}


def _save_pending(request: Request, service_id: str, method: str, path: str) -> str:
    for pid in storage.list_files(storage.pending_dir()):
        data = storage.read_json(storage.pending_file(pid))
        if data and data.get("service_id") == service_id and data.get("method") == method and data.get("raw_path") == path:
            return pid

    pending = PendingEndpoint(
        service_id=service_id,
        method=method,
        raw_path=path,
        request={
            "headers": dict(request.headers),
            "query": str(request.url.query),
        },
    )
    storage.write_json(storage.pending_file(pending.id), pending.model_dump())
    return pending.id
