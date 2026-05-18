import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List

from .checker import AvailabilityResult


class SeenStore:
    """Tracks recently-notified availabilities so we don't spam alerts."""

    def __init__(self, path: Path, cooldown_hours: int):
        self.path = Path(path)
        self.cooldown = timedelta(hours=max(0, cooldown_hours))
        self._data: dict = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text())
        except (json.JSONDecodeError, OSError):
            return {}

    def filter_new(self, results: List[AvailabilityResult]) -> List[AvailabilityResult]:
        if self.cooldown.total_seconds() == 0:
            return list(results)
        now = datetime.now(timezone.utc)
        fresh: List[AvailabilityResult] = []
        for r in results:
            last_iso = self._data.get(r.fingerprint)
            if last_iso is None:
                fresh.append(r)
                continue
            try:
                last_dt = datetime.fromisoformat(last_iso)
            except ValueError:
                fresh.append(r)
                continue
            if now - last_dt >= self.cooldown:
                fresh.append(r)
        return fresh

    def mark_seen(self, results: List[AvailabilityResult]) -> None:
        if not results:
            return
        now_iso = datetime.now(timezone.utc).isoformat()
        for r in results:
            self._data[r.fingerprint] = now_iso
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._data, indent=2, sort_keys=True))
