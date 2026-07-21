export interface LogEntry {
  duty_status: string;
  start: string;
  end: string;
  location: string;
  remark: string;
}

export interface LogDay {
  date: string;
  total_miles: number;
  off_duty_hrs: number;
  sleeper_hrs: number;
  driving_hrs: number;
  on_duty_hrs: number;
  entries: LogEntry[];
}

export interface TripStop {
  type: string;
  location: string;
  lat: number;
  lng: number;
  time: string;
  remark: string;
}

export interface TripPlan {
  is_legal: boolean;
  not_legal_reason: string;
  start_at: string;
  end_at: string;
  total_miles: number;
  total_drive_hours: number;
  cycle_used_at_end: number;
  warnings: string[];
  stops: TripStop[];
  log_days: LogDay[];
  route_geometry: number[][];
  legs: { from: string; to: string; distance_miles: number; duration_hours: number }[];
}

export interface TripFormData {
  current_location: string;
  pickup_location: string;
  dropoff_location: string;
  current_cycle_used_hrs: number;
}

export interface GeocodeResult {
  label: string;
  lat: number;
  lng: number;
}
