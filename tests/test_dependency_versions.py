from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def _locked_versions() -> dict[str, str]:
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    return {package["name"]: package["version"] for package in lock["package"]}


def _version_tuple(version: str) -> tuple[int, int, int]:
    major, minor, patch = version.split(".")[:3]
    return int(major), int(minor), int(patch)


def test_pyproject_requires_migrated_dependency_floors():
    dependencies = _load_pyproject()["project"]["dependencies"]
    assert "apache-airflow>=3.4.1" in dependencies
    assert "prefect>=3.9.9" in dependencies
    assert "structlog>=26.1.0" in dependencies


def test_lockfile_contains_patched_migrated_versions():
    versions = _locked_versions()
    assert _version_tuple(versions["apache-airflow"]) >= (3, 4, 1)
    assert _version_tuple(versions["prefect"]) >= (3, 9, 9)
    assert _version_tuple(versions["structlog"]) >= (26, 1, 0)
    assert _version_tuple(versions["sqlparse"]) >= (0, 6, 1)


def test_lockfile_removes_unpatched_or_legacy_transitives():
    versions = _locked_versions()
    for package in (
        "orjson",
        "ujson",
        "flask",
        "flask-appbuilder",
        "apache-airflow-providers-fab",
    ):
        assert package not in versions


def test_airflow_docker_runtime_matches_locked_version():
    for relative_path in (
        "docker/airflow/Dockerfile",
        "orchestration/airflow/docker-compose.yml",
    ):
        content = (ROOT / relative_path).read_text(encoding="utf-8")
        assert "apache/airflow:3.4.1" in content
