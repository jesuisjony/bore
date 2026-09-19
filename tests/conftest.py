from datetime import datetime, timezone
from pathlib import Path

import pytest

from calendar.paths import FIXTURES_DIR, REPO_ROOT
from calendar.sources.israeli_new_moon_society import IsraeliNewMoonSocietySource

INMS_FIXTURES = FIXTURES_DIR / "israeli_new_moon_society"
FETCHED_AT = datetime(2026, 9, 19, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def source() -> IsraeliNewMoonSocietySource:
    return IsraeliNewMoonSocietySource()


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


def fixture_html(name: str) -> str:
    return (INMS_FIXTURES / name).read_text(encoding="utf-8")


def fixture_meta(name: str) -> dict[str, str]:
    path = INMS_FIXTURES / name
    data = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        data[key] = value
    return data
