import os

from fastapi import HTTPException

LOCAL_VERSION = "local"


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
