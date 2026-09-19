from calendar.localization.i18n import SUPPORTED_LOCALES, load_localization
from calendar.models.enums import Locale

SPANISH_EVENTS = {
    "pesach": "Pesaj",
    "hag_hamatzot": "Jag Ha'Matzot",
    "yom_teruah": "Yom Truah",
    "yom_hakipurim": "Yom Ha'Kipurim",
    "sukkot": "Sucot",
    "shavuot": "Shavuot",
}


def test_all_required_locales_are_present():
    i18n = load_localization()
    assert set(SUPPORTED_LOCALES) == {item.value for item in Locale}
    for locale in SUPPORTED_LOCALES:
        assert i18n.month_name(locale, "aviv")
        assert i18n.event_name(locale, "pesach")
        assert i18n.lookup(locale, "ui", "rabbinic")


def test_spanish_festival_spellings_are_exact():
    i18n = load_localization()
    for event_id, expected in SPANISH_EVENTS.items():
        assert i18n.event_name("es", event_id) == expected


def test_hebrew_arabic_and_farsi_use_native_scripts():
    i18n = load_localization()
    assert "פסח" in i18n.event_name("he", "pesach")
    assert any("\u0600" <= char <= "\u06FF" for char in i18n.event_name("ar", "pesach"))
    assert any("\u0600" <= char <= "\u06FF" for char in i18n.event_name("fa", "pesach"))
    assert i18n.lookup("he", "ui", "direction") == "rtl"
    assert i18n.lookup("ar", "ui", "direction") == "rtl"
    assert i18n.lookup("fa", "ui", "direction") == "rtl"


def test_event_ids_are_not_translated_keys():
    i18n = load_localization()
    assert i18n.event_name("es", "yom_teruah") != "yom_teruah"
    assert "yom_teruah" in load_localization().locales["es"]["events"]
