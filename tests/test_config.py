from __future__ import annotations

from sentraguard import config as sg_config


def test_default_base_url(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    cfg = sg_config.resolve_config()
    assert cfg.base_url == sg_config.DEFAULT_BASE_URL


def test_env_precedence(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    monkeypatch.setenv(sg_config.ENV_BASE_URL, "http://env-host:9000")
    monkeypatch.setenv(sg_config.ENV_API_KEY, "env-key")
    cfg = sg_config.resolve_config()
    assert cfg.base_url == "http://env-host:9000"
    assert cfg.api_key == "env-key"


def test_explicit_overrides_env(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    monkeypatch.setenv(sg_config.ENV_BASE_URL, "http://env-host:9000")
    cfg = sg_config.resolve_config(base_url="http://explicit:1234", api_key="k")
    assert cfg.base_url == "http://explicit:1234"


def test_creds_file_used_when_no_env(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    sg_config.save_credentials(base_url="http://file-host:8080", api_key="file-key", device_id="dev-1")
    cfg = sg_config.resolve_config()
    assert cfg.base_url == "http://file-host:8080"
    assert cfg.api_key == "file-key"
    assert cfg.device_id == "dev-1"


def test_save_credentials_roundtrip(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    path = sg_config.save_credentials(base_url="http://x", api_key="abc", organization_id="org9")
    assert path.exists()
    cfg = sg_config.resolve_config()
    assert cfg.api_key == "abc"


def test_generate_device_id_reuses_cached(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    sg_config.save_credentials(base_url="http://x", device_id="stable-id")
    assert sg_config.generate_device_id() == "stable-id"


def test_generate_device_id_new_when_absent(monkeypatch, tmp_path):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    did = sg_config.generate_device_id()
    assert did.startswith("sdk-")
