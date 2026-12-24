"""Synthetic/read-only matrix contract extending existing local-lab and TestQL (LAB-01).

Never creates a third lab and refuses mounting the Docker socket into untrusted runs.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

LAB_MATRIX_SCHEMA = "tellmesh.urisys.local-lab-matrix/v1"
SUPPORTED_PROTOCOLS: tuple[str, ...] = (
    "ftp",
    "sftp",
    "http",
    "s3",
    "mqtt",
    "rest",
    "pypi",
    "npm",
    "peripherals",
)
SUPPORTED_PROFILES: tuple[str, ...] = (
    "fedora",
    "windows",
    "macos",
    "pwa",
    "tauri",
    "embedded",
)
FORBIDDEN_MOUNT_SUBSTRINGS: tuple[str, ...] = ("docker.sock", "podman.sock")


def build_local_lab_matrix(
    *,
    protocols: Sequence[str] = SUPPORTED_PROTOCOLS,
    profiles: Sequence[str] = SUPPORTED_PROFILES,
    mounts: Sequence[str] = (),
    permissions: Sequence[str] = ("read_only",),
    ttl_seconds: int = 900,
    offline_replay: bool = True,
    extends_lab: str = "local-lab+testql",
) -> dict[str, Any]:
    """Build a bounded offline-replay lab matrix over existing local-lab/TestQL."""
    if extends_lab != "local-lab+testql":
        raise ValueError("must extend existing local-lab+testql instead of creating a third lab")
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int) or ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be a positive integer")
    for mount in mounts:
        lower = str(mount).lower()
        if any(token in lower for token in FORBIDDEN_MOUNT_SUBSTRINGS):
            raise ValueError(f"forbidden container socket mount: {mount!r}")
    for proto in protocols:
        if proto not in SUPPORTED_PROTOCOLS:
            raise ValueError(f"unsupported protocol: {proto!r}")
    for prof in profiles:
        if prof not in SUPPORTED_PROFILES:
            raise ValueError(f"unsupported profile: {prof!r}")

    return {
        "schema": LAB_MATRIX_SCHEMA,
        "extends": extends_lab,
        "creates_third_lab": False,
        "mode": "synthetic_read_only",
        "offline_replay": bool(offline_replay),
        "permissions": list(permissions),
        "ttl_seconds": ttl_seconds,
        "docker_socket_mounted": False,
        "protocols": list(protocols),
        "profiles": list(profiles),
        "live_executed": False,
    }
