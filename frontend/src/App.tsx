import { useCallback, useState } from "react";
import { createTrip } from "./api";
import type { TripPlan } from "./types";
import TripForm from "./components/TripForm";
import TripSummary from "./components/TripSummary";
import TripMap from "./components/TripMap";
import LogSheets from "./components/LogSheets";
import "./App.css";

const SAMPLE = {
  current_location: "Dallas, TX",
  pickup_location: "Houston, TX",
  dropoff_location: "Chicago, IL",
  current_cycle_used_hrs: 20,
};

export default function App() {
  const [plan, setPlan] = useState<TripPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = useCallback(async (data: typeof SAMPLE) => {
    setLoading(true);
    setError(null);
    setPlan(null);
    try {
      const result = await createTrip(data);
      setPlan(result);
    } catch (err: unknown) {
      let msg = "Trip planning failed";
      if (err && typeof err === "object") {
        if ("response" in err) {
          const resp = (err as { response?: { data?: { detail?: string }; status?: number } }).response;
          msg = resp?.data?.detail || `Server error (${resp?.status ?? "unknown"})`;
        } else if ("message" in err) {
          msg = String((err as { message: string }).message);
        }
      }
      if (msg === "Network Error") {
        msg = "Cannot reach backend. Check VITE_API_BASE_URL on Vercel is set to https://rushbakhan.pythonanywhere.com";
      }
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className="app">
      <header className="header no-print">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">⬡</span>
            <div>
              <h1>Spotter Trip Planner</h1>
              <p>FMCSA Hours-of-Service compliant trip planning</p>
            </div>
          </div>
        </div>
      </header>

      <main className="main">
        <section className="panel form-panel no-print">
          <TripForm
            initial={SAMPLE}
            loading={loading}
            onSubmit={handleSubmit}
          />
          {error && <div className="error-banner">{error}</div>}
        </section>

        {loading && (
          <div className="loading-state no-print">
            <div className="spinner" />
            <p>Planning route and generating log sheets…</p>
          </div>
        )}

        {plan && !loading && (
          <>
            <section className="panel no-print">
              <TripSummary plan={plan} />
            </section>

            <section className="panel map-panel no-print">
              <h2>Route Map</h2>
              <TripMap plan={plan} />
            </section>

            {plan.stops.length > 0 && (
              <section className="panel no-print">
                <h2>Trip Itinerary</h2>
                <ol className="itinerary">
                  {plan.stops.map((stop, i) => (
                    <li key={i}>
                      <span className={`stop-badge stop-${stop.type.toLowerCase()}`}>
                        {stop.type.replace(/_/g, " ")}
                      </span>
                      <div>
                        <strong>{stop.location}</strong>
                        <span className="stop-time">
                          {new Date(stop.time).toLocaleString()}
                        </span>
                        {stop.remark && (
                          <span className="stop-remark">{stop.remark}</span>
                        )}
                      </div>
                    </li>
                  ))}
                </ol>
              </section>
            )}

            <section className="panel log-panel">
              <div className="log-header no-print">
                <h2>Daily Log Sheets</h2>
                <button className="btn-secondary" onClick={() => window.print()}>
                  Print Logs
                </button>
              </div>
              <LogSheets plan={plan} />
            </section>
          </>
        )}
      </main>

      <footer className="footer no-print">
        <p>
          Spotter AI Assessment — Property-carrying CMV, 70-hour/8-day cycle.
          Not a certified ELD.
        </p>
      </footer>
    </div>
  );
}
