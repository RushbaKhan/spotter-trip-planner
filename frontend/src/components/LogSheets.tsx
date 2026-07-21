import { useState } from "react";
import type { TripPlan } from "../types";
import LogSheetGrid from "./LogSheetGrid";
import "./LogSheets.css";

interface Props {
  plan: TripPlan;
}

export default function LogSheets({ plan }: Props) {
  const [activeDay, setActiveDay] = useState(0);

  if (plan.log_days.length === 0) {
    return (
      <p className="no-logs">No log sheets generated — trip may be illegal or incomplete.</p>
    );
  }

  return (
    <div className="log-sheets">
      {plan.log_days.length > 1 && (
        <div className="day-tabs no-print">
          {plan.log_days.map((day, i) => (
            <button
              key={day.date}
              className={`day-tab ${i === activeDay ? "active" : ""}`}
              onClick={() => setActiveDay(i)}
            >
              Day {i + 1}
              <span className="tab-date">{day.date}</span>
            </button>
          ))}
        </div>
      )}

      <div className="log-view no-print">
        <LogSheetGrid day={plan.log_days[activeDay]} />
      </div>

      {/* Print: all days */}
      <div className="print-only">
        {plan.log_days.map((day) => (
          <div key={day.date} className="log-sheet-page">
            <LogSheetGrid day={day} />
          </div>
        ))}
      </div>
    </div>
  );
}
