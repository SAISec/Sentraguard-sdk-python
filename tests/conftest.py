"""Shared pytest fixtures. Network is mocked with respx unless a test is
marked ``live``."""

from __future__ import annotations

import os

import pytest

import sentraguard
from sentraguard import config as sg_config

BASE_URL = "http://testserver"
API = BASE_URL + "/api/v1"


@pytest.fixture(autouse=True)
def _isolate_env(tmp_path, monkeypatch):
    """Point the creds file at a temp dir and clear SENTRAGUARD_* env vars so
    tests never read or write the developer's real ~/.sentraguard."""
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path / ".sentraguard"))
    for var in (
        sg_config.ENV_BASE_URL,
        sg_config.ENV_API_KEY,
        sg_config.ENV_SETUP_TOKEN,
        sg_config.ENV_ACCESS_TOKEN,
        sg_config.ENV_DEVICE_ID,
    ):
        monkeypatch.delenv(var, raising=False)
    sentraguard.reset_default_client()
    yield
    sentraguard.reset_default_client()


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def api() -> str:
    return API


@pytest.fixture
def client():
    from sentraguard import SentraGuard

    sg = SentraGuard(base_url=BASE_URL, api_key="test-key")
    yield sg
    sg.close()


def allow_payload(**over):
    data = {
        "valid": True,
        "action": "allow",
        "riskLevel": "low",
        "riskScore": 0.01,
        "jailbreak": None,
        "reasons": [],
        "metadata": {"analysisId": "a1"},
    }
    data.update(over)
    return data


def block_payload(reason="prompt injection detected"):
    return {
        "valid": False,
        "action": "block",
        "riskLevel": "high",
        "riskScore": 0.98,
        "jailbreak": {"detected": True, "score": 0.97, "method": "heuristic"},
        "reasons": [reason],
        "metadata": {"analysisId": "a2"},
    }


def is_live() -> bool:
    return bool(os.environ.get("SENTRAGUARD_BASE_URL"))
