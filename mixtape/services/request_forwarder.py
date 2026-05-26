from typing import Any, Optional

import httpx
from fastapi import Request

from mixtape.core.models import Service
from mixtape.services import tape_manager


async def forward_and_record(
    request: Request,
    service: Service,
    endpoint_id: Optional[str],
    path: str,
) -> dict[str, Any]:
    """
    Forward the incoming request to the service upstream, record the response
    as a new tape, and return a dict with status, headers, and body.
    """
    upstream_url = service.upstream.rstrip("/") + "/" + path.lstrip("/")
    if request.url.query:
        upstream_url = f"{upstream_url}?{request.url.query}"

    # Strip hop-by-hop headers before forwarding
    skip = {"host", "content-length", "transfer-encoding", "connection"}
    request_headers = {k: v for k, v in request.headers.items() if k.lower() not in skip}

    body_bytes = await request.body()

    async with httpx.AsyncClient() as client:
        upstream_response = await client.request(
            method=request.method,
            url=upstream_url,
            headers=request_headers,
            content=body_bytes,
            follow_redirects=True,
        )

    response_headers = dict(upstream_response.headers)

    if endpoint_id is not None:
        tape_manager.record_tape(
            service_id=service.id,
            endpoint_id=endpoint_id,
            status=upstream_response.status_code,
            headers=response_headers,
            body=upstream_response.content,
            description="Recorded from upstream",
        )

    return {
        "status": upstream_response.status_code,
        "headers": response_headers,
        "body": upstream_response.content,
    }
