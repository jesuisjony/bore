// Bore Scriptable widget — presentation consumer only.
// Calendar rules live in the Bore domain, not here.

const CONFIG = {
  jsonUrl: "https://raw.githubusercontent.com/jhonnyisaacc/bore/main/data/output/calendar.json",
  locale: "es",
  latitude: null,
  longitude: null,
  timezone: null,
  colors: {
    background: "#fefefe",
    accentRed: "#d9534f",
    black: Color.black(),
    gray: Color.gray(),
    lightGray: Color.lightGray(),
    darkGray: Color.darkGray()
  },
  fonts: {
    day: Font.boldSystemFont(48),
    monthYear: Font.systemFont(16),
    body: Font.systemFont(14),
    event: Font.boldSystemFont(14)
  }
};

const RTL_LOCALES = ["he", "ar", "fa"];
const SUPPORTED_LOCALES = ["es", "en", "he", "pt", "ar", "fa"];

function toISODate(value) {
  const year = value.getFullYear();
  const month = String(value.getMonth() + 1).padStart(2, "0");
  const day = String(value.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function addDays(value, amount) {
  const next = new Date(value.getTime());
  next.setDate(next.getDate() + amount);
  return next;
}

function rad(value) {
  return (value * Math.PI) / 180;
}

function localSunset(civilDate, latitude, longitude, timezoneOffsetHours) {
  const start = new Date(civilDate.getFullYear(), 0, 0);
  const n = Math.floor((civilDate - start) / 86400000);
  const gamma = (2 * Math.PI / 365) * (n - 1);
  const eqtime = 229.18 * (
    0.000075
    + 0.001868 * Math.cos(gamma)
    - 0.032077 * Math.sin(gamma)
    - 0.014615 * Math.cos(2 * gamma)
    - 0.040849 * Math.sin(2 * gamma)
  );
  const decl =
    0.006918
    - 0.399912 * Math.cos(gamma)
    + 0.070257 * Math.sin(gamma)
    - 0.006758 * Math.cos(2 * gamma)
    + 0.000907 * Math.sin(2 * gamma)
    - 0.002697 * Math.cos(3 * gamma)
    + 0.00148 * Math.sin(3 * gamma);
  const cosHa =
    Math.cos(rad(90.833)) / (Math.cos(rad(latitude)) * Math.cos(decl))
    - Math.tan(rad(latitude)) * Math.tan(decl);
  if (cosHa >= 1 || cosHa <= -1) {
    return null;
  }
  const ha = (Math.acos(Math.min(1, Math.max(-1, cosHa))) * 180) / Math.PI;
  const minutes = 720 - 4 * (longitude + ha) - eqtime + timezoneOffsetHours * 60;
  const sunset = new Date(civilDate.getTime());
  sunset.setHours(0, 0, 0, 0);
  sunset.setMinutes(minutes);
  return sunset;
}

async function resolveCoordinates() {
  if (CONFIG.latitude != null && CONFIG.longitude != null) {
    return { latitude: CONFIG.latitude, longitude: CONFIG.longitude };
  }
  try {
    Location.setAccuracyToKilometer();
    const here = await Location.current();
    return { latitude: here.latitude, longitude: here.longitude };
  } catch (error) {
    console.log(`location unavailable: ${error}`);
    return null;
  }
}

function lookupISODate(now, coordinates) {
  if (!coordinates) {
    return { iso: toISODate(now), sunsetResolved: false };
  }
  const offsetHours = -now.getTimezoneOffset() / 60;
  const sunset = localSunset(now, coordinates.latitude, coordinates.longitude, offsetHours);
  if (!sunset) {
    return { iso: toISODate(now), sunsetResolved: false };
  }
  if (now >= sunset) {
    return { iso: toISODate(addDays(now, 1)), sunsetResolved: true };
  }
  return { iso: toISODate(now), sunsetResolved: true };
}

function localeBundle(payload, locale) {
  const chosen = SUPPORTED_LOCALES.includes(locale) ? locale : "en";
  return payload.locales?.[chosen] || payload.locales?.en || {};
}

function t(bundle, section, key, fallback) {
  return bundle?.[section]?.[key] || fallback || key;
}

function isRtl(locale) {
  return RTL_LOCALES.includes(locale);
}

function formatMonth(bundle, biblical) {
  if (!biblical || !biblical.month_id) {
    if (biblical?.year_start_status === "unresolved") {
      return t(bundle, "ui", "year_start_unresolved", "Year start unresolved");
    }
    return t(bundle, "ui", "month_pending", "Month pending");
  }
  return t(bundle, "months", biblical.month_id, biblical.month_id);
}

function formatEvents(bundle, entry) {
  const ids = entry?.events || [];
  return ids
    .filter((eventId) => eventId !== "rosh_hodesh" || ids.length === 1)
    .map((eventId) => t(bundle, "events", eventId, eventId));
}

async function loadCalendar(url) {
  const request = new Request(url);
  return request.loadJSON();
}

function addStyledText(widget, text, options = {}) {
  const {
    font = CONFIG.fonts.body,
    color = CONFIG.colors.lightGray,
    rtl = false
  } = options;
  const textElement = widget.addText(text);
  textElement.font = font;
  textElement.textColor = color;
  if (rtl) {
    textElement.rightAlignText();
  } else {
    textElement.centerAlignText();
  }
  return textElement;
}

function buildWidget(entry, civilDate, locale, bundle, sunsetResolved) {
  const widget = new ListWidget();
  widget.setPadding(12, 12, 12, 12);
  widget.backgroundColor = new Color(CONFIG.colors.background);
  const rtl = isRtl(locale);
  const biblical = entry?.biblical || {};
  const dayLabel = biblical.day != null ? String(biblical.day) : "—";

  addStyledText(widget, dayLabel, {
    font: CONFIG.fonts.day,
    color: CONFIG.colors.black,
    rtl
  });
  addStyledText(widget, formatMonth(bundle, biblical), {
    font: CONFIG.fonts.monthYear,
    color: CONFIG.colors.gray,
    rtl
  });

  widget.addSpacer(8);

  const gregorian = civilDate.toLocaleDateString(locale, {
    weekday: "short",
    day: "numeric",
    month: "short",
    year: "numeric"
  });
  addStyledText(widget, gregorian, { rtl });

  if (entry?.rabbinic) {
    const rabbinicMonth = t(bundle, "rabbinic_months", entry.rabbinic.month_id, entry.rabbinic.month_id);
    const rabbinicLabel = t(bundle, "ui", "rabbinic", "Rabbinic");
    addStyledText(
      widget,
      `${rabbinicLabel}: ${entry.rabbinic.day} ${rabbinicMonth} ${entry.rabbinic.year}`,
      { rtl }
    );
  }

  widget.addSpacer(4);

  const events = formatEvents(bundle, entry);
  if (events.length) {
    addStyledText(widget, events.join(" · "), {
      font: CONFIG.fonts.event,
      color: new Color(CONFIG.colors.accentRed),
      rtl
    });
  }

  if (!sunsetResolved) {
    addStyledText(widget, t(bundle, "ui", "location_required", "Location required for local sunset"), {
      color: CONFIG.colors.darkGray,
      rtl
    });
  }

  return widget;
}

async function main() {
  const locale = SUPPORTED_LOCALES.includes(CONFIG.locale) ? CONFIG.locale : "en";
  const now = new Date();
  const coordinates = await resolveCoordinates();
  const lookup = lookupISODate(now, coordinates);
  let payload = {};
  let entry = null;
  try {
    payload = await loadCalendar(CONFIG.jsonUrl);
    entry = payload.days?.[lookup.iso] || payload.days?.[toISODate(now)] || null;
  } catch (error) {
    console.log(`calendar fetch failed: ${error}`);
  }
  const bundle = localeBundle(payload, locale);
  const widget = buildWidget(entry, now, locale, bundle, lookup.sunsetResolved);
  if (config.runsInWidget) {
    Script.setWidget(widget);
  } else {
    widget.presentMedium();
  }
  Script.complete();
}

main();
