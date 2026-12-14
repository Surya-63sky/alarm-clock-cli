"""CLI entry point and background alarm scheduler."""

import sys
import threading
from datetime import datetime, time as dtime

from alarm_manager import AlarmManager, DuplicateAlarmError

try:
    import winsound

    def _beep() -> None:
        winsound.Beep(1000, 400)
except ImportError:  # non-Windows platforms

    def _beep() -> None:
        print("\a", end="", flush=True)

MENU = """
================================
       PYTHON ALARM CLOCK
================================
1. Set Alarm
2. View Alarms
3. Delete Alarm
4. Toggle Alarm On/Off
5. Exit
"""


def parse_time(raw: str) -> dtime:
    raw = raw.strip()
    try:
        hour_str, minute_str = raw.split(":")
        hour, minute = int(hour_str), int(minute_str)
    except (ValueError, IndexError):
        raise ValueError("Time must be in HH:MM 24-hour format, e.g. 07:30")
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Time must be in HH:MM 24-hour format, e.g. 07:30")
    return dtime(hour=hour, minute=minute)


class Scheduler:
    """Polls the alarm manager once a second on a background thread."""

    def __init__(self, manager: AlarmManager, poll_interval: float = 1.0):
        self._manager = manager
        self._poll_interval = poll_interval
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        self._thread.join(timeout=2)

    def _run(self) -> None:
        while not self._stop_event.is_set():
            due = self._manager.get_due_alarms(datetime.now())
            for alarm in due:
                self._announce(alarm)
            self._stop_event.wait(self._poll_interval)

    @staticmethod
    def _announce(alarm) -> None:
        label = f" - {alarm.label}" if alarm.label else ""
        print(f"\n*** ALARM: {alarm.alarm_time.strftime('%H:%M')}{label} ***\n")
        _beep()


def run_cli(manager: AlarmManager) -> None:
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()

        if choice == "1":
            raw_time = input("Enter alarm time (HH:MM): ")
            label = input("Label (optional): ").strip()
            try:
                alarm_time = parse_time(raw_time)
                alarm = manager.add_alarm(alarm_time, label)
                print(f"Alarm created: {alarm}")
            except (ValueError, DuplicateAlarmError) as exc:
                print(f"Error: {exc}")

        elif choice == "2":
            alarms = manager.list_alarms()
            if not alarms:
                print("No alarms set.")
            for alarm in alarms:
                print(alarm)

        elif choice == "3":
            raw_id = input("Enter alarm ID to delete: ").strip()
            if not raw_id.isdigit() or not manager.delete_alarm(int(raw_id)):
                print("No alarm with that ID.")
            else:
                print("Alarm deleted.")

        elif choice == "4":
            raw_id = input("Enter alarm ID to toggle: ").strip()
            new_state = manager.toggle_alarm(int(raw_id)) if raw_id.isdigit() else None
            if new_state is None:
                print("No alarm with that ID.")
            else:
                print(f"Alarm is now {'ON' if new_state else 'OFF'}.")

        elif choice == "5":
            print("Goodbye.")
            return

        else:
            print("Invalid option. Choose 1-5.")


def main() -> None:
    manager = AlarmManager()
    scheduler = Scheduler(manager)
    scheduler.start()
    try:
        run_cli(manager)
    except (KeyboardInterrupt, EOFError):
        print("\nShutting down.")
    finally:
        scheduler.stop()


if __name__ == "__main__":
    sys.exit(main())
