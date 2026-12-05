import pytest

from fastapi import HTTPException
from src.authentication import authenticate_api_key


@pytest.fixture
def configured_keys(monkeypatch):

    monkeypatch.setenv(
        "NORTHLINE_ENGINEER_KEY",
        "test-engineer-key"
    )

    monkeypatch.setenv(
        "NORTHLINE_PM_KEY",
        "test-program-manager-key"
    )


def test_engineer_authentication(configured_keys):

    identity = authenticate_api_key(
        "test-engineer-key"
    )

    assert identity.user_id == "alice"
    assert identity.role == "engineer"


def test_program_manager_authentication(configured_keys):

    identity = authenticate_api_key(
        "test-program-manager-key"
    )

    assert identity.user_id == "bob"
    assert identity.role == "program_manager"


def test_invalid_key_rejected(configured_keys):

    with pytest.raises(HTTPException) as error:
        authenticate_api_key("invalid-key")

    assert error.value.status_code == 401


def test_missing_key_rejected(configured_keys):

    with pytest.raises(HTTPException) as error:
        authenticate_api_key(None)

    assert error.value.status_code == 401


def test_missing_server_configuration_rejected(monkeypatch):

    monkeypatch.delenv(
        "NORTHLINE_ENGINEER_KEY",
        raising=False
    )

    monkeypatch.delenv(
        "NORTHLINE_PM_KEY",
        raising=False
    )

    with pytest.raises(HTTPException) as error:
        authenticate_api_key("test-engineer-key")

    assert error.value.status_code == 401


def test_duplicate_credentials_rejected(monkeypatch):

    monkeypatch.setenv(
        "NORTHLINE_ENGINEER_KEY",
        "duplicate-key"
    )

    monkeypatch.setenv(
        "NORTHLINE_PM_KEY",
        "duplicate-key"
    )

    with pytest.raises(HTTPException) as error:
        authenticate_api_key("duplicate-key")

    assert error.value.status_code == 401