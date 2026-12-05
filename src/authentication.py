import os
import secrets

from dataclasses import dataclass
from fastapi import HTTPException


@dataclass(frozen=True)
class Identity:
    user_id: str
    role: str


def authenticate_api_key(api_key: str | None):
    """
    Authenticate a request using a server-configured API key.

    Never trust a role supplied by the requester.
    """

    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    # Fictional local training identities
    configured_users = [
        (
            os.getenv("NORTHLINE_ENGINEER_KEY"),
            Identity("alice", "engineer")
        ),
        (
            os.getenv("NORTHLINE_PM_KEY"),
            Identity("bob", "program_manager")
        )
    ]

    matches = []

    for configured_key, identity in configured_users:

        if configured_key and secrets.compare_digest(
            api_key,
            configured_key
        ):
            matches.append(identity)

    # Reject invalid or ambiguously configured credentials
    if len(matches) != 1:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    return matches[0]
    