from datetime import datetime, timezone

from calendar.models.enums import MonthStatus, NewMoonSource, VisibilityMethod
from calendar.models.new_moon_observation import NewMoonObservation
from calendar.rules.confirmation import qualifies_for_automatic_confirmation
from calendar.sources.store import CalendarStore
from calendar.sources.sync import ObservationSyncService, apply_confirmations
from tests.conftest import fixture_html, fixture_meta


def _rss(guid: str, link: str, title: str, html: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<title>INMS</title>
<item>
<title>{title}</title>
<link>{link}</link>
<guid>{guid}</guid>
<pubDate>Tue, 08 Sep 2026 12:02:35 +0000</pubDate>
<description><![CDATA[{html}]]></description>
</item>
</channel></rss>
"""


def test_aided_only_does_not_confirm_month():
    observation = NewMoonObservation(
        id="aided",
        source=NewMoonSource.ISRAELI_NEW_MOON_SOCIETY,
        source_entry_id="entry",
        source_url="https://example.test",
        observed_on=__import__("datetime").date(2026, 9, 12),
        observed_at=None,
        observer="Simcha Borer",
        location="Modiin Ilit",
        country="IL",
        visibility_method=VisibilityMethod.AIDED,
        verified=True,
        raw_source_hash="x",
        fetched_at=datetime(2026, 9, 13, tzinfo=timezone.utc),
    )
    assert not qualifies_for_automatic_confirmation(observation)
    confirmations = apply_confirmations((observation,), observation.fetched_at)
    assert confirmations[0].status == MonthStatus.PENDING
    assert confirmations[0].reason == "no_unaided_observation"


def test_us_unaided_does_not_confirm_month():
    observation = NewMoonObservation(
        id="us",
        source=NewMoonSource.ISRAELI_NEW_MOON_SOCIETY,
        source_entry_id="entry",
        source_url="https://example.test",
        observed_on=__import__("datetime").date(2026, 1, 19),
        observed_at=None,
        observer="Larry Acheson",
        location="Plano Texas",
        country="US",
        visibility_method=VisibilityMethod.UNAIDED,
        verified=True,
        raw_source_hash="x",
        fetched_at=datetime(2026, 1, 20, tzinfo=timezone.utc),
    )
    assert not qualifies_for_automatic_confirmation(observation)
    confirmations = apply_confirmations((observation,), observation.fetched_at)
    assert confirmations[0].status == MonthStatus.PENDING


def test_unaided_israel_confirms_and_is_idempotent(tmp_path):
    meta = fixture_meta("tishrey-5787.meta.txt")
    rss = _rss(meta["guid"], meta["link"], meta["title"], fixture_html("tishrey-5787.description.html"))
    store = CalendarStore(tmp_path)
    service = ObservationSyncService(store=store)
    first = service.sync(rss_xml=rss, fetched_at=datetime(2026, 9, 15, tzinfo=timezone.utc))
    second = service.sync(rss_xml=rss, fetched_at=datetime(2026, 9, 16, tzinfo=timezone.utc))
    assert first.parsed == 1
    assert second.unchanged == 1
    assert second.parsed == 0
    observations = store.load_observations()
    assert len(observations) == 3
    confirmations = store.load_confirmations()
    assert len(confirmations) == 1
    confirmation = next(iter(confirmations.values()))
    assert confirmation.status == MonthStatus.CONFIRMED
    assert confirmation.unaided is True
    assert "Roy Hoffman" in confirmation.observers


def test_updated_post_is_reparsed(tmp_path):
    meta = fixture_meta("tishrey-5787.meta.txt")
    before = _rss(
        meta["guid"],
        meta["link"],
        meta["title"],
        fixture_html("tishrey-5787-prediction-only.description.html"),
    )
    after = _rss(meta["guid"], meta["link"], meta["title"], fixture_html("tishrey-5787.description.html"))
    store = CalendarStore(tmp_path)
    service = ObservationSyncService(store=store)
    first = service.sync(rss_xml=before, fetched_at=datetime(2026, 9, 8, tzinfo=timezone.utc))
    assert first.observations_upserted == 0
    assert store.load_confirmations() == {}
    second = service.sync(rss_xml=after, fetched_at=datetime(2026, 9, 13, tzinfo=timezone.utc))
    assert second.parsed == 1
    assert store.load_observations()
    confirmation = next(iter(store.load_confirmations().values()))
    assert confirmation.status == MonthStatus.CONFIRMED
