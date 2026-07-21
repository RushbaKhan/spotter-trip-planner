"""Shared data types for HOS simulation."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class GeoPoint:
    lat: float
    lng: float
    label: str = ""


@dataclass
class RouteLeg:
    from_point: GeoPoint
    to_point: GeoPoint
    distance_miles: float
    duration_hours: float
    geometry: list[list[float]] = field(default_factory=list)


@dataclass
class HOSEvent:
    duty_status: str
    start: datetime
    end: datetime
    location: str
    remark: str = ""
    stop_type: str = ""
    miles: float = 0.0
    lat: float | None = None
    lng: float | None = None


@dataclass
class TripStop:
    type: str
    location: str
    lat: float
    lng: float
    time: datetime
    remark: str = ""


@dataclass
class LogEntry:
    duty_status: str
    start: datetime
    end: datetime
    location: str
    remark: str = ""


@dataclass
class LogDay:
    date: str
    entries: list[LogEntry]
    total_miles: float = 0.0
    off_duty_hrs: float = 0.0
    sleeper_hrs: float = 0.0
    driving_hrs: float = 0.0
    on_duty_hrs: float = 0.0


@dataclass
class TripPlan:
    is_legal: bool
    not_legal_reason: str
    start_at: datetime
    end_at: datetime
    total_miles: float
    total_drive_hours: float
    cycle_used_at_end: float
    events: list[HOSEvent]
    stops: list[TripStop]
    log_days: list[LogDay]
    route_geometry: list[list[float]]
    legs: list[RouteLeg]
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_legal": self.is_legal,
            "not_legal_reason": self.not_legal_reason,
            "start_at": self.start_at.isoformat(),
            "end_at": self.end_at.isoformat(),
            "total_miles": round(self.total_miles, 2),
            "total_drive_hours": round(self.total_drive_hours, 2),
            "cycle_used_at_end": round(self.cycle_used_at_end, 2),
            "warnings": self.warnings,
            "stops": [
                {
                    "type": s.type,
                    "location": s.location,
                    "lat": s.lat,
                    "lng": s.lng,
                    "time": s.time.isoformat(),
                    "remark": s.remark,
                }
                for s in self.stops
            ],
            "log_days": [
                {
                    "date": d.date,
                    "total_miles": round(d.total_miles, 1),
                    "off_duty_hrs": round(d.off_duty_hrs, 2),
                    "sleeper_hrs": round(d.sleeper_hrs, 2),
                    "driving_hrs": round(d.driving_hrs, 2),
                    "on_duty_hrs": round(d.on_duty_hrs, 2),
                    "entries": [
                        {
                            "duty_status": e.duty_status,
                            "start": e.start.isoformat(),
                            "end": e.end.isoformat(),
                            "location": e.location,
                            "remark": e.remark,
                        }
                        for e in d.entries
                    ],
                }
                for d in self.log_days
            ],
            "route_geometry": self.route_geometry,
            "legs": [
                {
                    "from": leg.from_point.label,
                    "to": leg.to_point.label,
                    "distance_miles": round(leg.distance_miles, 2),
                    "duration_hours": round(leg.duration_hours, 2),
                }
                for leg in self.legs
            ],
        }
