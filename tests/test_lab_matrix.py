"""Tests for LAB-01 local-lab/TestQL synthetic matrix contract."""

import pytest

from urisys.lab_matrix import (
    SUPPORTED_PROFILES,
    SUPPORTED_PROTOCOLS,
    build_local_lab_matrix,
)


def test_matrix_extends_local_lab_and_covers_all_protocols_and_profiles():
    matrix = build_local_lab_matrix(offline_replay=True, ttl_seconds=600)
    assert matrix["extends"] == "local-lab+testql"
    assert matrix["creates_third_lab"] is False
    assert matrix["docker_socket_mounted"] is False
    assert matrix["offline_replay"] is True
    assert matrix["ttl_seconds"] == 600
    assert matrix["live_executed"] is False
    assert tuple(matrix["protocols"]) == SUPPORTED_PROTOCOLS
    assert tuple(matrix["profiles"]) == SUPPORTED_PROFILES


def test_docker_socket_mount_and_third_lab_are_rejected():
    with pytest.raises(ValueError, match="forbidden container socket mount"):
        build_local_lab_matrix(mounts=["/var/run/docker.sock:/var/run/docker.sock"])
    with pytest.raises(ValueError, match="local-lab\\+testql"):
        build_local_lab_matrix(extends_lab="third-lab")
