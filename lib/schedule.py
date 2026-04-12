#!/usr/bin/env python3
"""
schedule.py — Work-schedule-aware date assignment

Snaps a datetime to the nearest valid work window:
  Mon-Thu: 5:00 PM - 2:30 AM (next day)
  Fri-Sun: 8:00 AM - 12:00 AM (midnight)

Usage:
  python3 schedule.py "2025-11-15T14:00:00"           # snap one date
  python3 schedule.py --range "2025-07-01" "2026-04-07" 10  # generate N dates across range
"""

import sys
from datetime import datetime, timedelta
import random


# Work windows (hour ranges, local time)
WEEKDAY_START = 17    # 5 PM
WEEKDAY_END = 26.5    # 2:30 AM next day (represented as 26.5 for math)
WEEKEND_START = 8     # 8 AM
WEEKEND_END = 24      # midnight


def is_work_hour(dt):
    """Check if a datetime falls within a valid work window."""
    dow = dt.weekday()  # 0=Mon, 6=Sun
    hour = dt.hour + dt.minute / 60.0

    if dow < 4:  # Mon-Thu
        # 5PM-midnight same day OR midnight-2:30AM
        if hour >= WEEKDAY_START or hour < 2.5:
            return True
    elif dow == 4:  # Friday
        if hour >= WEEKEND_START:
            return True
    else:  # Sat-Sun
        if WEEKEND_START <= hour < WEEKEND_END:
            return True
    return False


def snap_to_work_hour(dt):
    """Snap a datetime to the nearest valid work window."""
    if is_work_hour(dt):
        return dt

    dow = dt.weekday()
    hour = dt.hour

    if dow < 4:  # Mon-Thu: snap to evening
        return dt.replace(hour=17, minute=random.randint(0, 59), second=random.randint(0, 59))
    elif dow == 4:  # Friday
        if hour < WEEKEND_START:
            return dt.replace(hour=random.randint(8, 11), minute=random.randint(0, 59))
        return dt.replace(hour=random.randint(17, 23), minute=random.randint(0, 59))
    else:  # Weekend
        return dt.replace(hour=random.randint(9, 22), minute=random.randint(0, 59))


def generate_work_dates(start_str, end_str, count):
    """Generate N dates spread across a date range, within work windows."""
    start = datetime.fromisoformat(start_str)
    end = datetime.fromisoformat(end_str)
    total_seconds = (end - start).total_seconds()

    dates = []
    for i in range(count):
        # Spread evenly with slight jitter
        fraction = i / max(count - 1, 1)
        jitter = random.uniform(-0.02, 0.02) * total_seconds
        offset = fraction * total_seconds + jitter
        offset = max(0, min(offset, total_seconds))

        dt = start + timedelta(seconds=offset)
        dt = snap_to_work_hour(dt)

        # Add some minute/second randomness for natural feel
        dt = dt.replace(
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )
        dates.append(dt)

    return sorted(dates)


def snap_date(date_str):
    """Snap a single date string to a valid work hour."""
    dt = datetime.fromisoformat(date_str)
    snapped = snap_to_work_hour(dt)
    return snapped.isoformat()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  schedule.py <datetime>                    # snap one date")
        print('  schedule.py --range <start> <end> <count>  # generate dates')
        sys.exit(1)

    if sys.argv[1] == "--range":
        start = sys.argv[2]
        end = sys.argv[3]
        count = int(sys.argv[4])
        dates = generate_work_dates(start, end, count)
        for d in dates:
            print(d.isoformat())
    else:
        print(snap_date(sys.argv[1]))
