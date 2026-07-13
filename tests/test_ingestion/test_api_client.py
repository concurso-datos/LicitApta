"""Pruebas del cliente SODA2 (construcción de peticiones y manejo de errores)."""

from __future__ import annotations

import pytest

from ingestion.api_client import SocrataApiError, SocrataClient
from utils.config import ApiConfig


class _FakeResponse:
    def __init__(self, status_code: int, payload=None, text: str = ""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        if self._payload is None:
            raise ValueError("sin json")
        return self._payload


class _FakeSession:
    """Sesión falsa que registra las llamadas y responde según una cola."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.headers = {}
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        return self._responses.pop(0)

    def close(self):
        pass


def _cfg(**kw) -> ApiConfig:
    base = dict(
        dataset_id="p6dx-8zbt",
        domain="www.datos.gov.co",
        resource_url="https://www.datos.gov.co/resource/p6dx-8zbt.json",
        metadata_url="https://www.datos.gov.co/api/views/p6dx-8zbt.json",
        timeout_seconds=5,
        max_retries=3,
        backoff_base_seconds=0.0,
        backoff_max_seconds=0.0,
        app_token=None,
    )
    base.update(kw)
    return ApiConfig(**base)


def test_count_total_parses_response():
    session = _FakeSession([_FakeResponse(200, [{"count": "8815647"}])])
    client = SocrataClient(_cfg(), session=session)
    assert client.count_total() == 8815647
    assert session.calls[0]["params"]["$select"] == "count(*)"


def test_fetch_page_builds_cursor_where():
    rows = [{":id": "row-a", "x": "1"}, {":id": "row-b", "x": "2"}]
    session = _FakeSession([_FakeResponse(200, rows)])
    client = SocrataClient(_cfg(), session=session)
    result = client.fetch_page(limit=2, after_cursor="row-prev")
    assert result == rows
    params = session.calls[0]["params"]
    assert params["$order"] == ":id"
    assert params["$limit"] == 2
    assert ":id > 'row-prev'" in params["$where"]


def test_fetch_page_combines_where_and_cursor():
    session = _FakeSession([_FakeResponse(200, [])])
    client = SocrataClient(_cfg(), session=session)
    client.fetch_page(
        limit=10, after_cursor="row-x", where="fecha_de_ultima_publicaci >= '2024-01-01'"
    )
    where = session.calls[0]["params"]["$where"]
    assert "fecha_de_ultima_publicaci >= '2024-01-01'" in where
    assert ":id > 'row-x'" in where
    assert " AND " in where


def test_app_token_header_set_when_present():
    session = _FakeSession([])
    SocrataClient(_cfg(app_token="TESTTOKEN"), session=session)
    assert session.headers.get("X-App-Token") == "TESTTOKEN"


def test_definitive_client_error_raises():
    session = _FakeSession([_FakeResponse(400, text="bad request")])
    client = SocrataClient(_cfg(), session=session)
    with pytest.raises(SocrataApiError):
        client.count_total()
