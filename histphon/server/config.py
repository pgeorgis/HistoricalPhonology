import os
from typing import Annotated

from fastapi import Header, HTTPException

LOCAL_VERSION = "local"

# Required on mutating endpoints. A browser cannot send a custom header cross-origin without a
# CORS preflight, which only the allowed origins pass, so other websites cannot trigger them.
ActionHeader = Annotated[str, Header(alias="X-HistPhon-Action", min_length=1)]


def get_own_version() -> str:
    return os.environ.get("HISTPHON_VERSION", LOCAL_VERSION)


def require_local_version() -> None:
    if get_own_version() != LOCAL_VERSION:
        raise HTTPException(
            status_code=403,
            detail="This endpoint is only available on the local backend instance.",
        )


def get_peer_url(version: str) -> str:
    env_var = f"HISTPHON_{version.upper()}_URL"
    url = os.environ.get(env_var)
    if not url:
        raise HTTPException(
            status_code=500,
            detail=f"Peer URL for '{version}' is not configured ({env_var}).",
        )
    return url
