import os
import sys
import traceback
from pathlib import Path
from typing import List

from .checker import DisneyFortWildernessChecker, SearchQuery
from .config import Config, load_config
from .notifier import ConsoleNotifier, EmailNotifier, Notifier
from .state import SeenStore


def run(config_path: Path, dry_run: bool = False) -> int:
    cfg = load_config(config_path)

    query = _build_query(cfg)
    print(
        f"Checking {cfg.resort.name} between "
        f"{cfg.search_window.start_date} and {cfg.search_window.end_date} "
        f"({cfg.search_window.min_nights}-{cfg.search_window.max_nights} nights)..."
    )

    checker = DisneyFortWildernessChecker()
    try:
        results = checker.check(query)
    except NotImplementedError as e:
        print(f"[stub] {e}", file=sys.stderr)
        return 0
    except Exception:
        print("Checker raised an unexpected error:", file=sys.stderr)
        traceback.print_exc()
        return 1

    store = SeenStore(Path(cfg.state_file), cfg.alert_cooldown_hours)
    new_results = store.filter_new(results)

    notifiers = _build_notifiers(cfg, dry_run=dry_run)
    for n in notifiers:
        try:
            n.notify(new_results)
        except Exception:
            print(f"Notifier {type(n).__name__} failed:", file=sys.stderr)
            traceback.print_exc()

    if not dry_run:
        store.mark_seen(new_results)

    return 0


def _build_query(cfg: Config) -> SearchQuery:
    return SearchQuery(
        resort_id=cfg.resort.resort_id,
        resort_name=cfg.resort.name,
        start_date=cfg.search_window.start_date,
        end_date=cfg.search_window.end_date,
        min_nights=cfg.search_window.min_nights,
        max_nights=cfg.search_window.max_nights,
        room_types=cfg.room_types,
        adults=cfg.guests.adults,
        children=cfg.guests.children,
    )


def _build_notifiers(cfg: Config, dry_run: bool) -> List[Notifier]:
    notifiers: List[Notifier] = [ConsoleNotifier()]
    if dry_run:
        return notifiers

    email_cfg = cfg.notifications.email
    if email_cfg.enabled:
        password = os.environ.get(email_cfg.smtp_password_env, "")
        if not password:
            print(
                f"Email enabled but env var {email_cfg.smtp_password_env} is unset; "
                "skipping email notifier.",
                file=sys.stderr,
            )
        elif not email_cfg.to_addrs:
            print("Email enabled but no to_addrs configured; skipping.", file=sys.stderr)
        else:
            notifiers.append(EmailNotifier(
                smtp_host=email_cfg.smtp_host,
                smtp_port=email_cfg.smtp_port,
                smtp_user=email_cfg.smtp_user,
                smtp_password=password,
                from_addr=email_cfg.from_addr,
                to_addrs=email_cfg.to_addrs,
            ))
    return notifiers
