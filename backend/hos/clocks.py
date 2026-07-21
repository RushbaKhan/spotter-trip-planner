"""Four simultaneous HOS clock state."""

from dataclasses import dataclass, field

from .constants import (
    BREAK_AFTER_DRIVE_HOURS,
    MAX_CYCLE_HOURS,
    MAX_DRIVE_HOURS,
    MAX_WINDOW_HOURS,
    MIN_OFF_DUTY_RESET_HOURS,
)


@dataclass
class HOSClocks:
    """Tracks all four FMCSA clocks in hours (float)."""

    cycle_used_hrs: float = 0.0
    drive_since_reset_hrs: float = 0.0
    window_since_reset_hrs: float = 0.0
    drive_since_break_hrs: float = 0.0
    on_duty: bool = False

    def remaining_drive_hrs(self) -> float:
        return max(0.0, MAX_DRIVE_HOURS - self.drive_since_reset_hrs)

    def remaining_window_hrs(self) -> float:
        return max(0.0, MAX_WINDOW_HOURS - self.window_since_reset_hrs)

    def remaining_before_break_hrs(self) -> float:
        return max(0.0, BREAK_AFTER_DRIVE_HOURS - self.drive_since_break_hrs)

    def remaining_cycle_hrs(self) -> float:
        return max(0.0, MAX_CYCLE_HOURS - self.cycle_used_hrs)

    def max_drive_chunk_hrs(self) -> float:
        """Longest continuous drive allowed right now."""
        if not self.on_duty:
            return 0.0
        return min(
            self.remaining_drive_hrs(),
            self.remaining_window_hrs(),
            self.remaining_before_break_hrs(),
        )

    def needs_break(self) -> bool:
        return self.drive_since_break_hrs >= BREAK_AFTER_DRIVE_HOURS

    def needs_daily_reset(self) -> bool:
        return (
            self.drive_since_reset_hrs >= MAX_DRIVE_HOURS
            or self.window_since_reset_hrs >= MAX_WINDOW_HOURS
        )

    def cycle_exhausted(self) -> float:
        return self.cycle_used_hrs >= MAX_CYCLE_HOURS

    def apply_drive(self, hours: float) -> None:
        self.drive_since_reset_hrs += hours
        self.window_since_reset_hrs += hours
        self.drive_since_break_hrs += hours
        self.cycle_used_hrs += hours

    def apply_on_duty(self, hours: float) -> None:
        self.window_since_reset_hrs += hours
        self.cycle_used_hrs += hours

    def apply_off_duty(self, hours: float, is_sleeper: bool = False) -> None:
        """Apply rest; reset daily clocks after 10h consecutive off-duty."""
        if hours >= MIN_OFF_DUTY_RESET_HOURS:
            self.drive_since_reset_hrs = 0.0
            self.window_since_reset_hrs = 0.0
            self.drive_since_break_hrs = 0.0
        elif hours >= 0.5 and not is_sleeper:
            # 30-minute break resets break clock only
            self.drive_since_break_hrs = 0.0

    def apply_cycle_restart(self) -> None:
        self.cycle_used_hrs = 0.0
        self.drive_since_reset_hrs = 0.0
        self.window_since_reset_hrs = 0.0
        self.drive_since_break_hrs = 0.0
