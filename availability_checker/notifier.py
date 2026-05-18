import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage
from typing import List

from .checker import AvailabilityResult


class Notifier(ABC):
    @abstractmethod
    def notify(self, results: List[AvailabilityResult]) -> None:
        ...


class ConsoleNotifier(Notifier):
    def notify(self, results: List[AvailabilityResult]) -> None:
        if not results:
            print("[console] No new availability.")
            return
        print(f"[console] Found {len(results)} new availability result(s):")
        for r in results:
            line = f"  - {r.room_type}: {r.check_in} → {r.check_out}"
            if r.total_price is not None:
                line += f" (${r.total_price:.2f} total)"
            print(line)


class EmailNotifier(Notifier):
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_password: str,
        from_addr: str,
        to_addrs: List[str],
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_addr = from_addr
        self.to_addrs = to_addrs

    def notify(self, results: List[AvailabilityResult]) -> None:
        if not results:
            return
        msg = EmailMessage()
        msg["Subject"] = (
            f"Fort Wilderness: {len(results)} available stay"
            f"{'s' if len(results) != 1 else ''} found"
        )
        msg["From"] = self.from_addr
        msg["To"] = ", ".join(self.to_addrs)
        msg.set_content(self._format(results))

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as s:
            s.starttls()
            s.login(self.smtp_user, self.smtp_password)
            s.send_message(msg)

    @staticmethod
    def _format(results: List[AvailabilityResult]) -> str:
        lines = ["Availability found at Fort Wilderness:", ""]
        for r in results:
            lines.append(f"• {r.room_type}")
            lines.append(f"    Check-in:  {r.check_in}")
            lines.append(f"    Check-out: {r.check_out}")
            if r.nightly_price is not None:
                lines.append(f"    Nightly:   ${r.nightly_price:.2f}")
            if r.total_price is not None:
                lines.append(f"    Total:     ${r.total_price:.2f}")
            if r.booking_url:
                lines.append(f"    Book:      {r.booking_url}")
            lines.append("")
        lines.append("— availability_checker")
        return "\n".join(lines)
