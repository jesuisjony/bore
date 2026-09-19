import json
from datetime import date, datetime, timezone

from calendar.models.enums import MonthStatus, NewMoonSource, YearStartStatus
from calendar.models.month_confirmation import MonthConfirmation
from calendar.rules.forbidden_names import contains_babylonian_month_name
from calendar.serialization.serializer import SCHEMA_VERSION, CalendarSerializer
from calendar.services.aviv_policy import ManualAvivAnchor, ManualAvivDeterminationPolicy
from calendar.services.calendar_builder import CalendarBuilder


def test_versioned_schema_is_deterministic():
    confirmation = MonthConfirmation(
        id="inms:a",
        status=MonthStatus.CONFIRMED,
        observed_on=date(2026, 8, 14),
        starts_on_evening=date(2026, 8, 14),
        source=NewMoonSource.ISRAELI_NEW_MOON_SOCIETY,
        source_entry_id="a",
        source_url="https://example.test/a",
        observation_ids=("obs",),
        observers=("Gadi",),
        locations=("Givat Shmuel",),
        unaided=True,
        ingested_at=datetime(2026, 8, 15, tzinfo=timezone.utc),
        reason="unaided_israel_observation",
    )
    generated = datetime(2026, 9, 19, 15, 0, tzinfo=timezone.utc)
    builder = CalendarBuilder()
    months, days, decision = builder.build((confirmation,), through=date(2026, 8, 16))
    serializer = CalendarSerializer()
    first = serializer.serialize(
        months=months,
        days=days,
        confirmations=(confirmation,),
        decision=decision,
        generated_at=generated,
    )
    second = serializer.serialize(
        months=months,
        days=days,
        confirmations=(confirmation,),
        decision=decision,
        generated_at=generated,
    )
    assert first == second
    assert first["schema_version"] == SCHEMA_VERSION
    assert "6025" not in json.dumps(first)
    day = first["days"]["2026-08-15"]
    assert day["biblical"]["day"] == 1
    assert "yehudim" not in day
    assert "rabbinic" in day
    assert isinstance(day["events"], list)


def test_biblical_payload_never_uses_babylonian_month_ids():
    confirmations = (
        MonthConfirmation(
            id="inms:aviv",
            status=MonthStatus.CONFIRMED,
            observed_on=date(2026, 3, 20),
            starts_on_evening=date(2026, 3, 20),
            source=NewMoonSource.ISRAELI_NEW_MOON_SOCIETY,
            source_entry_id="aviv",
            source_url="https://example.test/aviv",
            observation_ids=("a",),
            observers=("A",),
            locations=("Jerusalem",),
            unaided=True,
            ingested_at=datetime(2026, 3, 21, tzinfo=timezone.utc),
            reason="unaided_israel_observation",
        ),
    )
    policy = ManualAvivDeterminationPolicy((ManualAvivAnchor(starts_on_evening=date(2026, 3, 20)),))
    months, days, decision = CalendarBuilder(aviv_policy=policy).build(confirmations, through=date(2026, 4, 5))
    payload = CalendarSerializer().serialize(
        months=months,
        days=days,
        confirmations=confirmations,
        decision=decision,
        generated_at=datetime(2026, 4, 6, tzinfo=timezone.utc),
    )
    for day in payload["days"].values():
        assert not contains_babylonian_month_name(day["biblical"]["month_id"])
        assert day["rabbinic"]["month_id"]
    assert payload["year_start_status"] == YearStartStatus.MANUAL.value
