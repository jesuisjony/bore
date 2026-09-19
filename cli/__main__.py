from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from calendar.paths import OUTPUT_DIR, REPO_ROOT
from calendar.serialization.serializer import CalendarSerializer
from calendar.services.aviv_policy import UnresolvedAvivDeterminationPolicy
from calendar.services.calendar_builder import CalendarBuilder
from calendar.sources.israeli_new_moon_society import ISRAELI_NEW_MOON_SOCIETY_RSS
from calendar.sources.store import CalendarStore
from calendar.sources.sync import ObservationSyncService


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bore developer tools. User-facing calendar commands belong to Davar."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sync = sub.add_parser("sync-new-moon-observations", help="Idempotent INMS RSS ingestion")
    sync.add_argument("--rss-url", default=ISRAELI_NEW_MOON_SOCIETY_RSS)
    sync.add_argument("--rss-file", type=Path)
    sync.add_argument("--store-dir", type=Path)

    generate = sub.add_parser("generate-output", help="Serialize the domain calendar for consumers")
    generate.add_argument("--output", type=Path, default=OUTPUT_DIR / "calendar.json")
    generate.add_argument("--store-dir", type=Path)
    generate.add_argument("--through", type=date.fromisoformat)

    args = parser.parse_args(argv)
    if args.command == "sync-new-moon-observations":
        return _sync(args)
    if args.command == "generate-output":
        return _generate(args)
    parser.error(f"unknown command {args.command}")
    return 2


def _sync(args: argparse.Namespace) -> int:
    store = CalendarStore(args.store_dir) if args.store_dir else CalendarStore()
    service = ObservationSyncService(store=store)
    rss_xml = args.rss_file.read_text(encoding="utf-8") if args.rss_file else None
    result = service.sync(rss_xml=rss_xml, rss_url=args.rss_url)
    print(json.dumps(result.__dict__, indent=2, default=str))
    return 0 if result.status.value in {"ok", "unchanged"} else 1


def _generate(args: argparse.Namespace) -> int:
    store = CalendarStore(args.store_dir) if args.store_dir else CalendarStore()
    confirmations = tuple(store.load_confirmations().values())
    builder = CalendarBuilder(aviv_policy=UnresolvedAvivDeterminationPolicy())
    through = args.through or date.today()
    months, days, decision = builder.build(confirmations, through=through)
    payload = CalendarSerializer().serialize(
        months=months,
        days=days,
        confirmations=confirmations,
        decision=decision,
        generated_at=datetime.now(timezone.utc),
    )
    path = CalendarSerializer().write(payload, args.output)
    print(f"wrote {path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
