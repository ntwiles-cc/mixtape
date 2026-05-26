import pytest

from mixtape.core.models import Endpoint
from mixtape.core.pattern_matcher import _match_path, find_endpoint


class TestMatchPath:
    def test_exact_match(self):
        assert _match_path("/users/profile", "/users/profile")

    def test_wildcard_single_segment(self):
        assert _match_path("/users/*/profile", "/users/42/profile")

    def test_wildcard_no_match_wrong_count(self):
        assert not _match_path("/users/*/profile", "/users/profile")

    def test_wildcard_no_match_wrong_last_segment(self):
        assert not _match_path("/users/*/profile", "/users/42/settings")

    def test_multiple_wildcards(self):
        assert _match_path("/a/*/b/*/c", "/a/x/b/y/c")

    def test_no_match_different_depth(self):
        assert not _match_path("/a/b", "/a/b/c")


class TestFindEndpoint:
    def _ep(self, method: str, pattern: str, ep_id: str = "ep1") -> Endpoint:
        return Endpoint(id=ep_id, service_id="svc", method=method, pattern=pattern)

    def test_returns_none_when_no_endpoints(self):
        assert find_endpoint([], "GET", "/users/1") is None

    def test_returns_matching_endpoint(self):
        ep = self._ep("GET", "/users/*")
        assert find_endpoint([ep], "GET", "/users/1") == ep

    def test_ignores_wrong_method(self):
        ep = self._ep("POST", "/users/*")
        assert find_endpoint([ep], "GET", "/users/1") is None

    def test_prefers_more_specific(self):
        generic = self._ep("GET", "/users/*/profile", ep_id="generic")
        specific = self._ep("GET", "/users/42/profile", ep_id="specific")
        result = find_endpoint([generic, specific], "GET", "/users/42/profile")
        assert result is not None
        assert result.id == "specific"

    def test_method_case_insensitive(self):
        ep = self._ep("get", "/ping")
        assert find_endpoint([ep], "GET", "/ping") is not None
