import type { TripPlan } from "../types";
import "./TripSummary.css";

interface Props {
  plan: TripPlan;
}

function fmtHours(h: number): string {
  const hrs = Math.floor(h);
  const mins = Math.round((h - hrs) * 60);
  return mins > 0 ? `${hrs}h ${mins}m` : `${hrs}h`;
}

export default function TripSummary({ plan }: Props) {
  const cycleRemaining = 70 - plan.cycle_used_at_end;

  return (
    <div className="summary">
      <div className={`verdict ${plan.is_legal ? "legal" : "illegal"}`}>
        <span className="verdict-icon">{plan.is_legal ? "✓" : "✗"}</span>
        <div>
          <strong>{plan.is_legal ? "Legal Trip" : "Trip Not Legal"}</strong>
          {!plan.is_legal && plan.not_legal_reason && (
            <p>{plan.not_legal_reason}</p>
          )}
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat">
          <span className="stat-label">Total Miles</span>
          <span className="stat-value">{plan.total_miles.toFixed(1)}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Drive Time</span>
          <span className="stat-value">{fmtHours(plan.total_drive_hours)}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Trip Duration</span>
          <span className="stat-value">
            {fmtHours(
              (new Date(plan.end_at).getTime() -
                new Date(plan.start_at).getTime()) /
                3600000
            )}
          </span>
        </div>
        <div className="stat">
          <span className="stat-label">Cycle at End</span>
          <span className="stat-value">
            {plan.cycle_used_at_end.toFixed(1)} / 70 hr
          </span>
        </div>
        <div className="stat">
          <span className="stat-label">Cycle Remaining</span>
          <span className="stat-value">{cycleRemaining.toFixed(1)} hr</span>
        </div>
        <div className="stat">
          <span className="stat-label">Log Days</span>
          <span className="stat-value">{plan.log_days.length}</span>
        </div>
      </div>

      {plan.warnings.length > 0 && (
        <div className="warnings">
          {plan.warnings.map((w, i) => (
            <p key={i}>⚠ {w}</p>
          ))}
        </div>
      )}

      {plan.legs.length > 0 && (
        <div className="legs">
          <h3>Route Legs</h3>
          <ul>
            {plan.legs.map((leg, i) => (
              <li key={i}>
                {leg.from} → {leg.to}: {leg.distance_miles.toFixed(0)} mi (
                {fmtHours(leg.duration_hours)})
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
