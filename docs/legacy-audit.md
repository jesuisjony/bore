# Legacy Bore audit

This document records what the previous repository actually did. Legacy
behavior is evidence, not a specification.

## Files inspected

- `json_maker.py`
- `6025.json`
- `scriptable.js`
- `bore.sh`
- `README.md`

## Hardcoded calendar

`json_maker.py` generated one civil-year file from a hand-maintained month
table. Each month stored a Gregorian sighting date, a fixed duration, a
Bore year (`6025`), and a rabbinic month name under the label `yehudim`.

The generator assumed:

- sighting day `X` produces Biblical day 1 on civil date `X+1`
- sunset is irrelevant except as that `+1` convention
- Aviv was already known
- month lengths could be typed in advance

`ConfigManager.get_default_months()` only covered ten months and left a
gap around 2025-09-24 in the generated JSON.

## Sunset

`scriptable.js` and `bore.sh` both used `sunsetHour = 18`. After 18:00 they
looked up the next civil date in `6025.json`. That is not local sunset.

## Year 6025

The custom Bore year appeared in:

- generator config
- output filename `6025.json`
- every `bore` display string
- Scriptable parsing of `"10 Aviv 6025"`

It is not a Biblical year number and has been removed.

## Biblical vs rabbinic names

Biblical output already used Aviv, Ziv, Etanim, Bul, and ordinals for some
months. Rabbinic names (`Nisán`, `Iyyar`, `Sivan`, ...) were mixed into the
same entry as `yehudim` and were easy to treat as if they named the Biblical
month.

## New-moon inputs

Month starts were typed by a maintainer after consulting
whenisthenewmoon.com and NASA imagery. There was no observation model, no
unaided/aided distinction, and no provenance.

## Moadim conflicts

| Event | README | `json_maker.py` / `6025.json` |
| --- | --- | --- |
| Bikurim / Omer start | Aviv 16 | Aviv 21 |
| Shavuot | Aviv +50 from Aviv 16 | 50th day from Aviv 21 |
| Aviv 10 preparation | documented | not generated |
| Shemini Atzeret | Etanim 22 | not generated |
| Last day of Sukkot | Etanim 21 | not generated |
| Aviv 1 | called Rosh Hashanah | emitted as `Rosh Hashanah` |

Aviv 1 as "Rosh Hashanah" borrows rabbinic new-year language. Scripture
makes the first month the head of months; it does not give that rabbinic
name to Aviv 1.

## Duplicated logic

Generator, `bore.sh`, and Scriptable each implemented:

- JSON lookup
- 18:00 day rollover
- field display

Scriptable also parsed preformatted date strings instead of structured
fields.

## What was not preserved

- yearly hardcoded month tables
- Bore year 6025
- fixed 18:00 sunset
- `yehudim` as the public label
- automatic Omer/Bikurim/Shavuot dates
- NASA / conjunction data as an observation authority
- user-facing `bore today` CLI behavior
