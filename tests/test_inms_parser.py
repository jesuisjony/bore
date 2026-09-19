from datetime import date, time

from calendar.models.enums import SourceStatus, VisibilityMethod
from calendar.sources.israeli_new_moon_society import hash_content
from tests.conftest import FETCHED_AT, fixture_html, fixture_meta


def test_parses_mixed_unaided_and_aided_tishrey_5787(source):
    meta = fixture_meta("tishrey-5787.meta.txt")
    result = source.parse_report(
        fixture_html("tishrey-5787.description.html"),
        source_entry_id=meta["guid"],
        source_url=meta["link"],
        fetched_at=FETCHED_AT,
    )
    assert result.status == SourceStatus.OK
    unaided = [item for item in result.observations if item.visibility_method == VisibilityMethod.UNAIDED]
    aided = [item for item in result.observations if item.visibility_method == VisibilityMethod.AIDED]
    assert len(unaided) == 1
    assert unaided[0].observer == "Roy Hoffman"
    assert unaided[0].location == "Maale Adumim"
    assert unaided[0].country == "IL"
    assert unaided[0].observed_on == date(2026, 9, 12)
    assert unaided[0].observed_at == time(18, 54)
    assert {item.observer for item in aided} == {"Roy Hoffman", "Simcha Borer"}
    simcha = next(item for item in aided if item.observer == "Simcha Borer")
    assert simcha.observed_at == time(19, 0)
    assert all(item.visibility_method != VisibilityMethod.UNAIDED or item.observer != "Simcha Borer" for item in result.observations)


def test_parses_iyar_unaided_and_aided_on_same_rows(source):
    result = source.parse_report(
        fixture_html("iyar-5786.description.html"),
        source_entry_id="iyar-5786",
        source_url="https://moonsocil.blogspot.com/2026/04/iyar-5786.html",
        fetched_at=FETCHED_AT,
    )
    unaided = [item for item in result.observations if item.visibility_method.value == "unaided"]
    aided = [item for item in result.observations if item.visibility_method.value == "aided"]
    assert len(unaided) >= 5
    assert {item.observer for item in aided} <= {item.observer for item in unaided}
    assert all(item.observed_on == date(2026, 4, 18) for item in result.observations)


def test_parses_multiple_unaided_elul_5786(source):
    result = source.parse_report(
        fixture_html("elul-5786.description.html"),
        source_entry_id="elul-5786",
        source_url="https://moonsocil.blogspot.com/2026/08/elul-5786.html",
        fetched_at=FETCHED_AT,
    )
    unaided = [item for item in result.observations if item.visibility_method == VisibilityMethod.UNAIDED]
    assert len(unaided) == 6
    assert {item.observed_on for item in unaided} == {date(2026, 8, 14)}
    assert all(item.country == "IL" for item in unaided)


def test_parses_shvat_and_keeps_us_observation_separate(source):
    result = source.parse_report(
        fixture_html("shvat-5786.description.html"),
        source_entry_id="shvat-5786",
        source_url="https://moonsocil.blogspot.com/2026/01/new-moon-shvat-5786.html",
        fetched_at=FETCHED_AT,
    )
    israel = [item for item in result.observations if item.country == "IL"]
    abroad = [item for item in result.observations if item.country != "IL"]
    assert len(israel) >= 5
    assert all(item.observed_on == date(2026, 1, 20) for item in israel)
    assert abroad
    assert all(item.country != "IL" for item in abroad)


def test_prediction_only_posts_do_not_invent_observations(source):
    for name in ("sivan-5786.description.html", "nissan-5786.description.html", "tishrey-5787-prediction-only.description.html"):
        result = source.parse_report(
            fixture_html(name),
            source_entry_id=name,
            source_url="https://moonsocil.blogspot.com/example",
            fetched_at=FETCHED_AT,
        )
        assert result.observations == ()
        assert result.status == SourceStatus.OK
        assert result.reason == "no_observation_table"


def test_does_not_use_rabbinic_title_as_observation_evidence(source):
    html = "<p>New moon Tishrey 5787 will be visible if conditions allow.</p>"
    result = source.parse_report(
        html,
        source_entry_id="narrative",
        source_url="https://example.test",
        fetched_at=FETCHED_AT,
    )
    assert result.observations == ()


def test_content_hash_changes_when_post_is_updated():
    before = hash_content(fixture_html("tishrey-5787-prediction-only.description.html"))
    after = hash_content(fixture_html("tishrey-5787.description.html"))
    assert before != after
