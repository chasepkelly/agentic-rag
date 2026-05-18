from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional


@dataclass
class SearchQuery:
    resort_id: str
    resort_name: str
    start_date: date
    end_date: date
    min_nights: int
    max_nights: int
    room_types: List[str]
    adults: int
    children: int


@dataclass
class AvailabilityResult:
    resort_name: str
    room_type: str
    check_in: date
    check_out: date
    nightly_price: Optional[float] = None
    total_price: Optional[float] = None
    booking_url: Optional[str] = None
    raw: dict = field(default_factory=dict)

    @property
    def fingerprint(self) -> str:
        return f"{self.resort_name}|{self.room_type}|{self.check_in}|{self.check_out}"


class AvailabilityChecker(ABC):
    @abstractmethod
    def check(self, query: SearchQuery) -> List[AvailabilityResult]:
        ...


class DisneyFortWildernessChecker(AvailabilityChecker):
    """Polls disneyworld.disney.go.com for Fort Wilderness availability.

    STUB. The framework is wired end-to-end but the actual availability
    lookup is not implemented. See README.md → "Wiring the real check"
    for the three suggested approaches (AJAX reverse-engineering,
    Playwright, or third-party API).

    The implementation should:
      1. Iterate stay lengths from query.min_nights..query.max_nights.
      2. For each (check_in, check_out) inside the search window, query
         Disney for availability at query.resort_id.
      3. Filter by query.room_types (or include all if empty).
      4. Return one AvailabilityResult per available (room_type, stay).
    """

    BOOKING_BASE_URL = "https://disneyworld.disney.go.com/resorts/"

    def check(self, query: SearchQuery) -> List[AvailabilityResult]:
        raise NotImplementedError(
            "DisneyFortWildernessChecker.check is a stub. "
            "Implement the real availability lookup before running. "
            "See README.md → 'Wiring the real check'."
        )
