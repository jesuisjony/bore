# Bore

Bore is a Biblical calendar engine. It ingests observed crescent reports,
applies explicit confirmation rules, and exposes a versioned calendar
contract for consumers such as the Scriptable iOS widget.

It is the reference implementation for calendar rules that Davar can later
port into Rails. Bore is not a user-facing CLI product. That CLI belongs
to Davar.

## Calendar principles

- A Biblical month starts only from an observed crescent, not from
  conjunction tables.
- The primary observation source is the
  [Israeli New Moon Society](https://moonsocil.blogspot.com/)
  (האגודה הישראלית לצפייה בירח החדש).
- Feed: `https://moonsocil.blogspot.com/feeds/posts/default?alt=rss`
- Only an **unaided / naked-eye** observation from Israel can confirm a
  month automatically. Aided/binocular seeing is stored separately and
  does not confirm.
- If evidence is missing or unclear, the month stays `pending`. Bore does
  not invent a 30-day default or use another website as authority.
- The Society's rabbinic post titles (`Tishrey`, `Elul`, …) are not
  Biblical month names. The source answers whether the crescent was seen,
  and when.
- Biblical month names are only those found in Scripture: Aviv, Ziv,
  Etanim, Bul. Other months are ordinals.
- Rabbinic dates are secondary, labeled `Rabbinic`, and may use Nisan,
  Iyar, Tishrei, and the rest.
- The Biblical day changes at the consumer's **local sunset**.
- Aviv / year-start determination is a separate unresolved policy. A
  confirmed crescent does not identify Aviv.

Observation source ≠ Biblical calendar interpretation.

NASA phase diagrams and conjunction calculations are useful astronomy.
They are not equivalent to an observed crescent.

## Domain layout

```text
calendar/
  models/
  rules/
  services/
  sources/
  localization/
  serialization/
scriptable.js
cli/          # developer tooling only
tests/
data/
docs/
```

## Developer commands

```text
python -m cli sync-new-moon-observations
python -m cli sync-new-moon-observations --rss-file path/to/feed.xml
python -m cli generate-output
```

`sync-new-moon-observations` is idempotent. It reparses a post when the
content hash changes, which matters because INMS often publishes a
prediction and later updates the same post with results.

Scheduling (cron, GitHub Actions, Cloudflare, Active Job) should call that
command. Scheduling policy is not part of the domain.

There is no user-facing `bore today` command.

## Tests

```text
python -m pytest
```

## Scriptable widget

1. Install Scriptable.
2. Copy `scriptable.js`.
3. Set `CONFIG.locale` to `es`, `en`, `he`, `pt`, `ar`, or `fa`.
4. Point `CONFIG.jsonUrl` at the generated `data/output/calendar.json`.
5. Allow location if you want local sunset; otherwise the widget looks up
   the civil date and reports that sunset could not be computed.

The widget is a presentation consumer. It does not calculate months,
festivals, or month starts.

## Output contract

Generated JSON is a consumer artifact, not the authoritative database.
The store under `data/store/` holds observations, source hashes, and
confirmations.

```json
{
  "schema_version": 1,
  "biblical": {
    "day": 10,
    "month_id": "aviv"
  },
  "rabbinic": {
    "day": 10,
    "month_id": "nisan",
    "year": 5787
  },
  "events": ["pesach"]
}
```

Until Aviv determination exists, `month_id` may be `null` and
`year_start_status` is `unresolved`.

## Documentation

- [Legacy audit](docs/legacy-audit.md)
- [Moadim audit](docs/moadim-audit.md)
- [Rails migration](docs/rails-migration.md)

**shalom**
