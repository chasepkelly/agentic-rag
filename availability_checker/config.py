from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import List

import yaml


@dataclass
class Resort:
    name: str
    resort_id: str = ""


@dataclass
class SearchWindow:
    start_date: date
    end_date: date
    min_nights: int = 1
    max_nights: int = 14


@dataclass
class Guests:
    adults: int = 2
    children: int = 0


@dataclass
class EmailConfig:
    enabled: bool = False
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password_env: str = "SMTP_PASSWORD"
    from_addr: str = ""
    to_addrs: List[str] = field(default_factory=list)


@dataclass
class Notifications:
    email: EmailConfig = field(default_factory=EmailConfig)


@dataclass
class Config:
    resort: Resort
    search_window: SearchWindow
    room_types: List[str]
    guests: Guests
    notifications: Notifications
    alert_cooldown_hours: int = 24
    state_file: str = "./.state/seen.json"


def load_config(path: Path) -> Config:
    raw = yaml.safe_load(Path(path).read_text())

    sw = raw["search_window"]
    if sw["start_date"] >= sw["end_date"]:
        raise ValueError("search_window.start_date must be before end_date")

    email_raw = raw.get("notifications", {}).get("email", {})

    return Config(
        resort=Resort(**raw["resort"]),
        search_window=SearchWindow(
            start_date=_as_date(sw["start_date"]),
            end_date=_as_date(sw["end_date"]),
            min_nights=int(sw.get("min_nights", 1)),
            max_nights=int(sw.get("max_nights", 14)),
        ),
        room_types=list(raw.get("room_types") or []),
        guests=Guests(**(raw.get("guests") or {})),
        notifications=Notifications(email=EmailConfig(**email_raw)),
        alert_cooldown_hours=int(raw.get("alert_cooldown_hours", 24)),
        state_file=raw.get("state_file", "./.state/seen.json"),
    )


def _as_date(v) -> date:
    if isinstance(v, date):
        return v
    return date.fromisoformat(str(v))
