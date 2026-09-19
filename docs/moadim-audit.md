# Moadim rule audit

Bore now emits only appointments whose civil placement is fixed once a
Biblical month is identified. Counting-based dates are documented here and
left unresolved.

Aviv identity itself is out of scope. See the dedicated Aviv issue.

## Implemented from explicit Scripture dates

| Event ID | Rule | Text |
| --- | --- | --- |
| `pesach` | 14th of the first month | Exodus 12:6; Leviticus 23:5 |
| `hag_hamatzot` | 15th–20th of the first month | Leviticus 23:6–8 |
| `hag_hamatzot_last` | 21st of the first month, seventh day of unleavened bread | Leviticus 23:8 |
| `yom_teruah` | 1st of the seventh month | Leviticus 23:24; Numbers 29:1 |
| `yom_hakipurim` | 10th of the seventh month | Leviticus 23:27 |
| `sukkot` | 15th–20th of the seventh month | Leviticus 23:34–36 |
| `sukkot_last` | 21st of the seventh month | Leviticus 23:34–36 |
| `shemini_atzeret` | 22nd of the seventh month | Leviticus 23:36 |
| `rosh_hodesh` | first daytime of a confirmed month | Numbers 10:10; 28:11–15 |
| `shabbat` | the Saturday civil lookup date after local Friday sunset | Exodus 20:8–11 |

These event IDs are stable. Display names are localized separately.

Aviv 1 is the head of months (Exodus 12:2). Bore does **not** label it
`rosh_hashanah`. That name is rabbinic and refers to the seventh month.

## Unresolved: Bikurim, Omer, Shavuot

Leviticus 23:11, 15–16 starts the fifty-day count on "the day after the
Sabbath" when the sheaf is waved. The repository already disagreed with
itself:

- README: Aviv 16
- generator: Aviv 21
- a common alternative: the Sunday after the weekly Sabbath during
  Unleavened Bread

Bore does not choose. `MoadimCalculator` will not emit `bikurim`, `omer`,
or `shavuot` until a later project decision.

## Intentionally not implemented

| Topic | Why |
| --- | --- |
| Aviv 10 lamb selection | Exodus 12:3 is preparation, not listed among the moadim of Leviticus 23 |
| New-moon work prohibition | Scripture marks the day; it does not settle a Sabbath-like work stoppage |
| Diaspora second days | Rabbinic diaspora practice, not a Biblical observation rule |
| Conjunction or 30-day default | Forbidden as a silent fallback for month confirmation |

## Rabbinic dates

The rabbinic object on each day uses the conventional arithmetical Hebrew
calendar and traditional month names. It is reference data only. Biblical
month IDs are never copied from it.
