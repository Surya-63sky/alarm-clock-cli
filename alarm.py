"""Alarm data model."""

from dataclasses import dataclass, field
from datetime import date, time
from typing import Optional
import itertools

_id_counter = itertools.count(1)


@dataclass
class Alarm:
    """Represents a single alarm: a time of day, an optional label, and state."""

    alarm_time: time
    label: str = ""
    active: bool = True
    id: int = field(default_factory=lambda: next(_id_counter))
    triggered_today: Optional[date] = None

    def __str__(self) -> str:
        status = "ON" if self.active else "OFF"
        label_part = f" ({self.label})" if self.label else ""
        return f"[{self.id}] {self.alarm_time.strftime('%H:%M')}{label_part} - {status}"
