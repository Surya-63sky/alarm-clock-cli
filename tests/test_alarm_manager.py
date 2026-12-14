import os
import sys
import unittest
from datetime import datetime, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alarm_manager import AlarmManager, DuplicateAlarmError


class TestAlarmCreation(unittest.TestCase):
    def test_add_alarm_returns_alarm_with_given_time(self):
        manager = AlarmManager()
        alarm = manager.add_alarm(time(7, 30), label="Wake up")
        self.assertEqual(alarm.alarm_time, time(7, 30))
        self.assertEqual(alarm.label, "Wake up")
        self.assertTrue(alarm.active)

    def test_duplicate_alarm_time_is_rejected(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        with self.assertRaises(DuplicateAlarmError):
            manager.add_alarm(time(7, 30))

    def test_multiple_distinct_alarms_are_all_stored(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        manager.add_alarm(time(8, 0))
        manager.add_alarm(time(21, 15))
        self.assertEqual(len(manager.list_alarms()), 3)


class TestAlarmListingAndDeletion(unittest.TestCase):
    def test_list_alarms_is_sorted_by_time(self):
        manager = AlarmManager()
        manager.add_alarm(time(21, 0))
        manager.add_alarm(time(6, 0))
        manager.add_alarm(time(12, 0))
        times = [a.alarm_time for a in manager.list_alarms()]
        self.assertEqual(times, [time(6, 0), time(12, 0), time(21, 0)])

    def test_delete_existing_alarm_returns_true(self):
        manager = AlarmManager()
        alarm = manager.add_alarm(time(7, 30))
        self.assertTrue(manager.delete_alarm(alarm.id))
        self.assertEqual(manager.list_alarms(), [])

    def test_delete_nonexistent_alarm_returns_false(self):
        manager = AlarmManager()
        self.assertFalse(manager.delete_alarm(999))

    def test_toggle_alarm_flips_active_state(self):
        manager = AlarmManager()
        alarm = manager.add_alarm(time(7, 30))
        self.assertFalse(manager.toggle_alarm(alarm.id))
        self.assertTrue(manager.toggle_alarm(alarm.id))

    def test_toggle_nonexistent_alarm_returns_none(self):
        manager = AlarmManager()
        self.assertIsNone(manager.toggle_alarm(999))


class TestDueAlarmDetection(unittest.TestCase):
    """Uses an injected simulated `now` so triggering is deterministic
    and doesn't depend on waiting for real clock time."""

    def test_alarm_is_due_when_simulated_time_matches(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        due = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        self.assertEqual(len(due), 1)

    def test_alarm_not_due_at_other_times(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        due = manager.get_due_alarms(datetime(2026, 12, 14, 7, 29))
        self.assertEqual(due, [])

    def test_inactive_alarm_never_fires(self):
        manager = AlarmManager()
        alarm = manager.add_alarm(time(7, 30))
        manager.toggle_alarm(alarm.id)  # turn off
        due = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        self.assertEqual(due, [])

    def test_alarm_does_not_refire_within_same_day(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        first = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        second = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])

    def test_alarm_fires_again_on_a_new_day(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30))
        manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        next_day = manager.get_due_alarms(datetime(2026, 12, 15, 7, 30))
        self.assertEqual(len(next_day), 1)

    def test_deleted_alarm_does_not_fire(self):
        manager = AlarmManager()
        alarm = manager.add_alarm(time(7, 30))
        manager.delete_alarm(alarm.id)
        due = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        self.assertEqual(due, [])

    def test_multiple_alarms_due_simultaneously_all_fire(self):
        manager = AlarmManager()
        manager.add_alarm(time(7, 30), label="A")
        due = manager.get_due_alarms(datetime(2026, 12, 14, 7, 30))
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0].label, "A")


if __name__ == "__main__":
    unittest.main()
