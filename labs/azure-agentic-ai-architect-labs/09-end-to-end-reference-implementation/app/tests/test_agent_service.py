"""The invoke endpoint needs an API key and returns its safe error, not a crash."""
import importlib.util
import pathlib
import sys
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

for name in ("azure", "azure.identity", "azure.identity.aio", "azure.ai", "azure.ai.projects",
             "azure.ai.projects.aio", "azure.ai.projects.models"):
    sys.modules.setdefault(name, MagicMock())

spec = importlib.util.spec_from_file_location("agent_service", pathlib.Path(__file__).parents[1] / "agent-service.py")
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


def test_invoke_needs_key_and_reports_safe_error(monkeypatch):
    client = TestClient(service.app)
    body = {"prompt": "hi"}
    monkeypatch.delenv("API_KEY", raising=False)
    assert client.post("/agents/invoke", json=body).status_code == 401
    monkeypatch.setenv("API_KEY", "k")
    assert client.post("/agents/invoke", json=body, headers={"X-API-Key": "no"}).status_code == 401
    response = client.post("/agents/invoke", json=body, headers={"X-API-Key": "k"})
    assert response.status_code == 503
    assert response.json()["detail"]["error_code"] == "SVC_001"
