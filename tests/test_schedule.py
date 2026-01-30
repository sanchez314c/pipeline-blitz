#!/usr/bin/env python3
"""Tests for lib/schedule.py"""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))

from schedule import is_work_hour, snap_to_work_hour, generate_work_dates, snap_date


class TestIsWorkHour:
    def test_monday_evening_is_work(self):
        # Monday 8 PM
        dt = datetime(2025, 11, 10, 20, 0, 0)
        assert is_work_hour(dt) is True

    def test_monday_afternoon_is_not_work(self):
        # Monday 2 PM
        dt = datetime(2025, 11, 10, 14, 0, 0)
        assert is_work_hour(dt) is False

    def test_monday_early_morning_is_work(self):
        # Monday 1:30 AM (late night from Sunday)
        dt = datetime(2025, 11, 10, 1, 30, 0)
        assert is_work_hour(dt) is True

    def test_monday_3am_is_not_work(self):
        # Monday 3 AM (past the 2:30 AM cutoff)
        dt = datetime(2025, 11, 10, 3, 0, 0)
        assert is_work_hour(dt) is False

    def test_saturday_morning_is_work(self):
        # Saturday 10 AM
        dt = datetime(2025, 11, 15, 10, 0, 0)
        assert is_work_hour(dt) is True

    def test_saturday_3am_is_not_work(self):
        # Saturday 3 AM
        dt = datetime(2025, 11, 15, 3, 0, 0)
        assert is_work_hour(dt) is False

    def test_sunday_noon_is_work(self):
        # Sunday 12 PM
        dt = datetime(2025, 11, 16, 12, 0, 0)
        assert is_work_hour(dt) is True

    def test_friday_morning_is_work(self):
        # Friday 9 AM
        dt = datetime(2025, 11, 14, 9, 0, 0)
        assert is_work_hour(dt) is True

    def test_friday_3am_is_not_work(self):
        # Friday 3 AM
        dt = datetime(2025, 11, 14, 3, 0, 0)
        assert is_work_hour(dt) is False

    def test_wednesday_midnight_is_work(self):
        # Wednesday 11:59 PM
        dt = datetime(2025, 11, 12, 23, 59, 0)
        assert is_work_hour(dt) is True


class TestSnapToWorkHour:
    def test_already_in_work_window_unchanged(self):
        dt = datetime(2025, 11, 15, 14, 30, 0)  # Saturday 2:30 PM
        snapped = snap_to_work_hour(dt)
        assert snapped == dt

    def test_weekday_snaps_to_evening(self):
        dt = datetime(2025, 11, 10, 10, 0, 0)  # Monday 10 AM
        snapped = snap_to_work_hour(dt)
        assert snapped.hour == 17

    def test_weekend_snaps_to_day(self):
        dt = datetime(2025, 11, 15, 3, 0, 0)  # Saturday 3 AM
        snapped = snap_to_work_hour(dt)
        assert 9 <= snapped.hour <= 22

    def test_snap_preserves_date(self):
        dt = datetime(2025, 11, 10, 10, 0, 0)
        snapped = snap_to_work_hour(dt)
        assert snapped.year == 2025
        assert snapped.month == 11
        assert snapped.day == 10


class TestGenerateWorkDates:
    def test_generates_correct_count(self):
        dates = generate_work_dates('2025-07-01', '2025-12-31', 10)
        assert len(dates) == 10

    def test_dates_are_sorted(self):
        dates = generate_work_dates('2025-07-01', '2025-12-31', 20)
        for i in range(len(dates) - 1):
            assert dates[i] <= dates[i + 1]

    def test_dates_within_range(self):
        start = datetime(2025, 7, 1)
        end = datetime(2025, 12, 31)
        dates = generate_work_dates('2025-07-01', '2025-12-31', 10)
        for d in dates:
            assert d >= start
            assert d <= end.replace(hour=23, minute=59, second=59)

    def test_single_date(self):
        dates = generate_work_dates('2025-07-01', '2025-12-31', 1)
        assert len(dates) == 1

    def test_two_dates(self):
        dates = generate_work_dates('2025-07-01', '2025-12-31', 2)
        assert len(dates) == 2
        assert dates[0] <= dates[1]


class TestSnapDate:
    def test_returns_iso_string(self):
        result = snap_date('2025-11-10T10:00:00')
        assert isinstance(result, str)
        # Should parse without error
        datetime.fromisoformat(result)

    def test_snaps_weekday_morning(self):
        result = snap_date('2025-11-10T10:00:00')  # Monday 10 AM
        dt = datetime.fromisoformat(result)
        assert dt.hour >= 17  # Should snap to evening
