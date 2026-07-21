import { useState, useCallback } from "react";
import AutocompleteInput from "./AutocompleteInput";
import type { TripFormData } from "../types";
import "./TripForm.css";

interface Props {
  initial: TripFormData;
  loading: boolean;
  onSubmit: (data: TripFormData) => void;
}

export default function TripForm({ initial, loading, onSubmit }: Props) {
  const [form, setForm] = useState<TripFormData>(initial);

  const handleChange = useCallback(
    (field: keyof TripFormData, value: string | number) => {
      setForm((prev) => ({ ...prev, [field]: value }));
    },
    []
  );

  const handleGeolocate = useCallback(async () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(async (pos) => {
      try {
        const { reverseGeocode } = await import("../api");
        const address = await reverseGeocode(
          pos.coords.latitude,
          pos.coords.longitude
        );
        handleChange("current_location", address);
      } catch {
        handleChange(
          "current_location",
          `${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`
        );
      }
    });
  }, [handleChange]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(form);
  };

  return (
    <form className="trip-form" onSubmit={handleSubmit}>
      <h2>Plan a Trip</h2>
      <p className="form-desc">
        Enter four fields — current location, pickup, dropoff, and cycle hours
        used. The system computes the route, mandatory stops, and FMCSA daily
        logs.
      </p>

      <div className="form-grid">
        <div className="field">
          <label htmlFor="current">Current Location</label>
          <div className="input-row">
            <AutocompleteInput
              id="current"
              value={form.current_location}
              onChange={(v) => handleChange("current_location", v)}
              placeholder="e.g. Dallas, TX"
            />
            <button
              type="button"
              className="btn-icon"
              onClick={handleGeolocate}
              title="Use my location"
            >
              📍
            </button>
          </div>
        </div>

        <div className="field">
          <label htmlFor="pickup">Pickup Location</label>
          <AutocompleteInput
            id="pickup"
            value={form.pickup_location}
            onChange={(v) => handleChange("pickup_location", v)}
            placeholder="e.g. Houston, TX"
          />
        </div>

        <div className="field">
          <label htmlFor="dropoff">Dropoff Location</label>
          <AutocompleteInput
            id="dropoff"
            value={form.dropoff_location}
            onChange={(v) => handleChange("dropoff_location", v)}
            placeholder="e.g. Chicago, IL"
          />
        </div>

        <div className="field">
          <label htmlFor="cycle">
            Current Cycle Used (hours)
            <span className="hint">0–70 hr / 8-day</span>
          </label>
          <input
            id="cycle"
            type="number"
            min={0}
            max={70}
            step={0.5}
            value={form.current_cycle_used_hrs}
            onChange={(e) =>
              handleChange("current_cycle_used_hrs", parseFloat(e.target.value) || 0)
            }
          />
        </div>
      </div>

      <button type="submit" className="btn-primary" disabled={loading}>
        {loading ? "Planning…" : "Plan Trip"}
      </button>
    </form>
  );
}
