"""Build daily log sheets from HOS events."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta

from .constants import DRIVING, DUTY_ROW, LOG_GRID_MINUTES, OFF_DUTY, ON_DUTY, SLEEPER_BERTH
from .types import HOSEvent, LogDay, LogEntry


def _hours_between(start: datetime, end: datetime) -> float:
    return (end - start).total_seconds() / 3600


def _split_event_by_day(event: HOSEvent) -> list[tuple[str, datetime, datetime]]:
    """Split an event spanning midnight into per-day segments."""
    segments = []
    current_start = event.start
    while current_start.date() < event.end.date():
        day_end = datetime.combine(current_start.date(), datetime.max.time()).replace(
            hour=23, minute=59, second=59, microsecond=999999
        )
        day_end = day_end.replace(hour=0, minute=0, second=0) + timedelta(days=1)
        segments.append((current_start.date().isoformat(), current_start, day_end))
        current_start = day_end
    segments.append((current_start.date().isoformat(), current_start, event.end))
    return segments


def _fill_gaps(entries: list[LogEntry], date_str: str) -> list[LogEntry]:
    """Fill gaps in a day's timeline with OFF_DUTY segments."""
    day_start = datetime.fromisoformat(date_str + "T00:00:00")
    day_end = day_start + timedelta(days=1)
    if not entries:
        return [
            LogEntry(OFF_DUTY, day_start, day_end, "", "")
        ]

    filled: list[LogEntry] = []
    cursor = day_start
    for entry in sorted(entries, key=lambda e: e.start):
        if entry.start > cursor:
            filled.append(LogEntry(OFF_DUTY, cursor, entry.start, "", ""))
        filled.append(entry)
        cursor = max(cursor, entry.end)

    if cursor < day_end:
        filled.append(LogEntry(OFF_DUTY, cursor, day_end, "", ""))
    return filled


def build_log_days(events: list[HOSEvent]) -> list[LogDay]:
    day_entries: dict[str, list[LogEntry]] = defaultdict(list)
    day_miles: dict[str, float] = defaultdict(float)

    for event in events:
        for date_str, seg_start, seg_end in _split_event_by_day(event):
            remark = event.remark if seg_start == event.start else ""
            location = event.location if seg_start == event.start else event.location
            day_entries[date_str].append(
                LogEntry(
                    duty_status=event.duty_status,
                    start=seg_start,
                    end=seg_end,
                    location=location,
                    remark=remark,
                )
            )
            if event.duty_status == DRIVING:
                total_hrs = _hours_between(event.start, event.end)
                seg_hrs = _hours_between(seg_start, seg_end)
                if total_hrs > 0:
                    day_miles[date_str] += event.miles * (seg_hrs / total_hrs)

    log_days = []
    for date_str in sorted(day_entries.keys()):
        entries = _fill_gaps(day_entries[date_str], date_str)
        totals = _compute_totals(entries)
        log_days.append(
            LogDay(
                date=date_str,
                entries=entries,
                total_miles=day_miles.get(date_str, 0.0),
                off_duty_hrs=totals[OFF_DUTY],
                sleeper_hrs=totals[SLEEPER_BERTH],
                driving_hrs=totals[DRIVING],
                on_duty_hrs=totals[ON_DUTY],
            )
        )
    return log_days


def _compute_totals(entries: list[LogEntry]) -> dict[str, float]:
    totals = {OFF_DUTY: 0.0, SLEEPER_BERTH: 0.0, DRIVING: 0.0, ON_DUTY: 0.0}
    for entry in entries:
        totals[entry.duty_status] += _hours_between(entry.start, entry.end)
    return totals


def snap_to_grid(dt: datetime) -> datetime:
    """Snap datetime to nearest 15-minute grid line."""
    minute = dt.minute
    snapped = round(minute / LOG_GRID_MINUTES) * LOG_GRID_MINUTES
    if snapped >= 60:
        return dt.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    return dt.replace(minute=snapped, second=0, microsecond=0)


def minutes_from_midnight(dt: datetime) -> int:
    return dt.hour * 60 + dt.minute
