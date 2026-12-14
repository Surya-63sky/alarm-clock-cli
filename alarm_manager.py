"""Alarm management: create, list, delete and detect due alarms.

Kept independent of the CLI and of real wall-clock time so it can be
unit tested deterministically (see tests/test_alarm_manager.py).
"""

import threading
from datetime import datetime, time
from typing import Optional

from alarm import Alarm


class DuplicateAlarmError(Exception):
    """Raised when an alarm already exists for the given time."""


class AlarmManager:
    def __init__(self) -> None:
        self._alarms: dict[int, Alarm] = {}
        self._lock = threading.Lock()

    def add_alarm(self, alarm_time: time, label: str = "") -> Alarm:
        with self._lock:
            if any(a.alarm_time == alarm_time for a in self._alarms.values()):
                raise DuplicateAlarmError(
                    f"An alarm is already set for {alarm_time.strftime('%H:%M')}"
                )
            alarm = Alarm(alarm_time=alarm_time, label=label)
            self._alarms[alarm.id] = alarm
            return alarm

    def list_alarms(self) -> list[Alarm]:
        with self._lock:
            return sorted(self._alarms.values(), key=lambda a: a.alarm_time)

    def delete_alarm(self, alarm_id: int) -> bool:
        with self._lock:
            return self._alarms.pop(alarm_id, None) is not None

    def toggle_alarm(self, alarm_id: int) -> Optional[bool]:
        """Flip an alarm's active state. Returns the new state, or None if not found."""
        with self._lock:
            alarm = self._alarms.get(alarm_id)
            if alarm is None:
                return None
            alarm.active = not alarm.active
            return alarm.active

    def get_due_alarms(self, now: datetime) -> list[Alarm]:
        """Return active alarms whose time matches `now` and haven't fired today.

        Marks each returned alarm as triggered for `now`'s date, so a
        one-minute-resolution scheduler loop won't fire it twice. Using the
        caller-supplied `now` (rather than datetime.now()) keeps this method
        pure and trivially testable with simulated times.
        """
        due = []
        today = now.date()
        with self._lock:
            for alarm in self._alarms.values():
                if not alarm.active:
                    continue
                if alarm.triggered_today == today:
                    continue
                if (alarm.alarm_time.hour, alarm.alarm_time.minute) == (now.hour, now.minute):
                    alarm.triggered_today = today
                    due.append(alarm)
        return due
