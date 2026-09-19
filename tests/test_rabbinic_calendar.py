from datetime import date

from calendar.services.rabbinic_calendar import gregorian_to_rabbinic


def test_known_rabbinic_dates():
    assert gregorian_to_rabbinic(date(2024, 10, 3)) == (5785, "tishrei", 1)
    assert gregorian_to_rabbinic(date(2025, 4, 13)) == (5785, "nisan", 15)
    assert gregorian_to_rabbinic(date(2025, 9, 23)) == (5786, "tishrei", 1)
    assert gregorian_to_rabbinic(date(2026, 4, 2)) == (5786, "nisan", 15)
    assert gregorian_to_rabbinic(date(2026, 9, 12)) == (5787, "tishrei", 1)
