# Davar / Rails migration notes

Bore is the calendar reference implementation. Davar should port or consume
this domain rather than invent a second algorithm.

Do not implement Rails in this repository.

## Ownership

```text
Bore
  calendar domain
  observation ingestion
  confirmation rules
  sunset
  i18n dictionaries
  tests
  Scriptable consumer

Davar Rails
  port/adopt the Bore domain
  backend / API
  web UI
  mobile UI
  future Davar CLI
  future native widgets
```

The long-term user-facing CLI belongs to Davar. Bore keeps only developer
commands such as `sync-new-moon-observations` and `generate-output`.

```text
Bore calendar domain/services
        ↓
Davar Rails calendar domain/services
        ↓
 ┌──────┼─────────┬──────────┐
 API   Web       Mobile      CLI
```

Do not map `bore.sh` or `python -m cli` onto a future Rails CLI. Those
Bore commands are ingestion/debug tooling. `davar calendar today` and
similar product commands should call the same Rails domain the API uses.

## Suggested object map

| Bore | Likely Rails equivalent |
| --- | --- |
| `NewMoonObservation` | `NewMoonObservation` model |
| `SourceEntry` | `NewMoonSourceEntry` model |
| `MonthConfirmation` | `MonthConfirmation` model |
| `BiblicalDate` / `BiblicalMonth` | value objects or models |
| `CalendarDay` | serializer / read model |
| `CalendarEvent` | value object; IDs stay stable |
| `IsraeliNewMoonSocietySource` | source adapter / Active Job |
| `ObservationSyncService` | `SyncNewMoonObservationsJob` |
| `AvivDeterminationPolicy` | policy object; keep unresolved until the Aviv PR |
| `SunsetCalculator` (`sunset_on`) | `SunsetCalculator` service |
| `biblical_date_at` | same service method |
| `MoadimCalculator` | `MoadimCalculator` service |
| `CalendarBuilder` | `CalendarBuilder` service |
| `CalendarSerializer` | JSON:API / serializer |
| `calendar/localization/locales/*.yml` | `config/locales/*.yml` |
| Scriptable widget | later native widget; still a consumer, not a rules engine |

## Persistence

Observations, source-entry hashes, and confirmations are the source of
truth. Generated JSON is a consumer artifact.

Keep provenance on every confirmed month:

- source
- report URL / entry id
- observer
- location
- unaided vs aided
- ingested_at

## I18n

Stable IDs (`pesach`, `aviv`, `yom_teruah`) stay in the domain. Rails I18n
should translate those IDs. Spanish spellings must remain:

- Pesaj
- Jag Ha'Matzot
- Yom Truah
- Yom Ha'Kipurim
- Sucot
- Shavuot

## Non-goals for Davar UI work

The Davar UI issue must not redefine calendar rules, Aviv determination,
or observation confirmation. Those stay in Bore until they are ported.
