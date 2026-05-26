from typing import Optional

from mixtape.core.models import Endpoint


def match_path(pattern: str, path: str) -> bool:
    """
    Match a request path against a wildcard pattern.

    Rules:
    - Segments split by '/'; empty segments (from leading '/') are ignored.
    - '*' matches any single segment.
    - Literal segments must match exactly.
    - Segment counts must be equal.
    """
    pattern_parts = [p for p in pattern.split("/") if p]
    path_parts = [p for p in path.split("/") if p]

    if len(pattern_parts) != len(path_parts):
        return False

    return all(
        pp == rp or pp == "*"
        for pp, rp in zip(pattern_parts, path_parts)
    )


def _specificity(pattern: str) -> int:
    """Return the number of wildcard segments (lower = more specific)."""
    return sum(1 for p in pattern.split("/") if p == "*")


def find_endpoint(
    endpoints: list[Endpoint],
    method: str,
    path: str,
) -> Optional[Endpoint]:
    """
    Return the most-specific matching endpoint for the given method + path,
    or None if no endpoint matches.
    """
    candidates = [
        ep for ep in endpoints
        if ep.method.upper() == method.upper() and match_path(ep.pattern, path)
    ]

    if not candidates:
        return None

    return min(candidates, key=lambda ep: _specificity(ep.pattern))
