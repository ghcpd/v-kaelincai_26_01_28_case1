from __future__ import annotations

import os
from pathlib import Path

import pytest

from src.config_loader import ConfigLoader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


@pytest.fixture()
def loader() -> ConfigLoader:
    return ConfigLoader()


def test_load_safe_config(loader: ConfigLoader) -> None:
    config = loader.load_config(DATA_DIR / "safe_config.yaml")
    assert config["app_name"] == "MySecureApp"
    assert config["version"] == "1.0.0"
    assert config["features"] == ["auth", "logging"]
    assert config["limits"]["retries"] == 3


def test_config_file_not_found(loader: ConfigLoader) -> None:
    with pytest.raises(FileNotFoundError):
        loader.load_config(DATA_DIR / "missing.yaml")


def test_malicious_config_code_execution(loader: ConfigLoader) -> None:
    pwned_file = DATA_DIR / "pwned.txt"
    if pwned_file.exists():
        pwned_file.unlink()

    with pytest.raises(ValueError):
        loader.load_config(DATA_DIR / "malicious_config.yaml")

    assert not pwned_file.exists()


def test_malicious_config_env_variable_access(loader: ConfigLoader) -> None:
    os.environ["SECRET_TOKEN"] = "top-secret"
    with pytest.raises(ValueError):
        loader.load_config(DATA_DIR / "malicious_env_config.yaml")


def test_rejects_non_mapping_top_level(loader: ConfigLoader) -> None:
    bad_file = DATA_DIR / "list_config.yaml"
    bad_file.write_text("- item1\n- item2\n", encoding="utf-8")

    with pytest.raises(ValueError):
        loader.load_config(bad_file)

    bad_file.unlink(missing_ok=True)
