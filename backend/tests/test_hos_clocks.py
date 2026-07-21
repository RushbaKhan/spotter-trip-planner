"""HOS clock unit tests."""

import pytest

from hos.clocks import HOSClocks
from hos.constants import (
    BREAK_AFTER_DRIVE_HOURS,
    MAX_CYCLE_HOURS,
    MAX_DRIVE_HOURS,
    MAX_WINDOW_HOURS,
)


class TestHOSClocks:
    def test_initial_state(self):
        clocks = HOSClocks(cycle_used_hrs=20.0)
        assert clocks.remaining_drive_hrs() == MAX_DRIVE_HOURS
        assert clocks.remaining_window_hrs() == MAX_WINDOW_HOURS
        assert clocks.remaining_cycle_hrs() == MAX_CYCLE_HOURS - 20.0

    def test_apply_drive(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(5.0)
        assert clocks.drive_since_reset_hrs == 5.0
        assert clocks.remaining_drive_hrs() == MAX_DRIVE_HOURS - 5.0

    def test_needs_break_after_8_hours(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(BREAK_AFTER_DRIVE_HOURS)
        assert clocks.needs_break()

    def test_daily_reset_after_10h_off(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(11.0)
        clocks.apply_off_duty(10.0)
        assert clocks.drive_since_reset_hrs == 0.0
        assert clocks.window_since_reset_hrs == 0.0

    def test_break_reset_after_30min(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(8.0)
        clocks.apply_off_duty(0.5)
        assert clocks.drive_since_break_hrs == 0.0
        assert clocks.drive_since_reset_hrs == 8.0

    def test_cycle_restart(self):
        clocks = HOSClocks(cycle_used_hrs=70.0)
        clocks.apply_cycle_restart()
        assert clocks.cycle_used_hrs == 0.0

    def test_max_drive_chunk(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(5.0)
        chunk = clocks.max_drive_chunk_hrs()
        assert chunk == pytest.approx(3.0)  # min(11-5, 14-5, 8-5)

    def test_max_drive_chunk_limited_by_window(self):
        clocks = HOSClocks()
        clocks.on_duty = True
        clocks.apply_drive(5.0)
        clocks.apply_on_duty(8.0)
        chunk = clocks.max_drive_chunk_hrs()
        assert chunk == pytest.approx(1.0)  # 14 - 13 window
