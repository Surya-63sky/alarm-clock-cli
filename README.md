# Python CLI Alarm Clock

A command-line alarm clock built in pure Python (standard library only).

## Features

- Set an alarm (`HH:MM`, 24-hour format) with an optional label.
- View all alarms, sorted by time.
- Delete an alarm by ID.
- Enable/disable an alarm without deleting it.
- Multiple alarms, monitored concurrently by a background scheduler while
  the CLI menu stays responsive.
- Input validation (time format, duplicate alarm times, unknown IDs).
- Alarms repeat daily by default (they fire again on each new day at the
  same `HH:MM`), since nothing in the brief ruled that out and it's the
  behavior most people expect from an alarm clock.

## Requirements

Python 3.9+ (standard library only — no third-party dependencies).

## Installation

```bash
git clone <repository-url>
cd alarm-clock
```

No `pip install` needed.

## Run

```bash
python main.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

```
alarm-clock/
├── main.py              # CLI menu + background scheduler thread
├── alarm.py              # Alarm data model
├── alarm_manager.py       # Create/list/delete/toggle alarms, due-alarm detection
├── tests/
│   └── test_alarm_manager.py
└── README.md
```

`main.py` owns user interaction and the scheduler thread. `alarm_manager.py`
owns all alarm state and business rules. `alarm.py` is a plain data record.
Nothing in `alarm_manager.py` touches `input()`/`print()` or the real clock,
which is what makes it directly unit-testable.

## Architecture & design decisions

- **In-memory storage, no database.** Explicitly out of scope for this
  exercise. Alarms do not survive a restart — documented as a known
  limitation rather than silently glossed over.

- **Separate `AlarmManager` from the CLI.** The CLI is a thin loop over
  `AlarmManager` methods; all alarm logic (dedup, due-time matching,
  toggling) lives in one place and can be tested without a terminal.

- **Background scheduler thread.** A `Scheduler` polls
  `AlarmManager.get_due_alarms()` once a second on a daemon thread, so the
  user can keep using the menu while alarms are being watched. The alarm
  manager uses a `threading.Lock` around its internal dict since both the
  CLI thread and the scheduler thread read/write it.

- **Injectable clock, not `time.sleep` in tests.** `get_due_alarms(now)`
  takes `now` as a parameter instead of calling `datetime.now()` internally.
  This is the single most important design decision for testability: unit
  tests simulate arbitrary times (including day rollovers) instantly,
  instead of waiting on the real clock or sleeping in a test suite.

- **One-time-per-day trigger guard.** Each alarm records the date it last
  fired (`triggered_today`). A 1-second polling loop would otherwise fire
  the same alarm ~60 times within its matching minute. Comparing dates
  (not just a boolean) also means the alarm correctly re-arms itself on
  the next day without extra scheduling code — this gives daily repeat for
  free as a side effect of fixing the duplicate-trigger bug.

- **Duplicate alarm times rejected.** Two active alarms at the exact same
  `HH:MM` is almost certainly a user mistake in a single-user CLI tool, so
  it's rejected at creation time with a clear error rather than silently
  allowed (which would just print the alert twice).

## Known limitations

- Alarms are in-memory only; they are lost when the process exits.
- Daily repetition always applies — there's no one-shot-then-forget option
  or weekday-specific scheduling, since that was out of scope for a
  30-minute exercise.
- No snooze functionality.
- No timezone handling; alarms use the machine's local time via
  `datetime.now()`.

## Testing approach

`tests/test_alarm_manager.py` covers, deterministically and without
real-time waits:

- Alarm creation, including duplicate-time rejection.
- Listing (sort order) and deletion (existing/non-existent IDs).
- Toggling an alarm on/off.
- Due-alarm detection: exact match, no match, inactive alarms, deleted
  alarms, no re-fire within the same day, re-fire on a new day, multiple
  alarms due at once.

Run with:

```bash
python -m unittest discover -s tests -v
```
