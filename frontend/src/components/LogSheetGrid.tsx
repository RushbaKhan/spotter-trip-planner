import type { LogDay } from "../types";
import "./LogSheetGrid.css";

interface Props {
  day: LogDay;
}

const ROW_LABELS = [
  "Off Duty",
  "Sleeper Berth",
  "Driving",
  "On Duty (Not Driving)",
];

const STATUS_TO_ROW: Record<string, number> = {
  OFF_DUTY: 0,
  SLEEPER_BERTH: 1,
  DRIVING: 2,
  ON_DUTY: 3,
};

const ROW_COLORS = ["#94a3b8", "#a78bfa", "#3b82f6", "#f59e0b"];

const GRID_LEFT = 80;
const GRID_TOP = 120;
const GRID_WIDTH = 720;
const GRID_HEIGHT = 120;
const ROW_HEIGHT = 30;
const QUARTERS = 96; // 15-min increments

function timeToX(iso: string, dateStr: string): number {
  const d = new Date(iso);
  const dayStart = new Date(dateStr + "T00:00:00");
  const minutes = (d.getTime() - dayStart.getTime()) / 60000;
  return GRID_LEFT + (minutes / (24 * 60)) * GRID_WIDTH;
}

function fmtTime(iso: string): string {
  const d = new Date(iso);
  let h = d.getHours();
  const m = d.getMinutes();
  const ampm = h >= 12 ? "PM" : "AM";
  h = h % 12 || 12;
  return m > 0 ? `${h}:${m.toString().padStart(2, "0")} ${ampm}` : `${h} ${ampm}`;
}

function fmtDuration(hrs: number): string {
  const h = Math.floor(hrs);
  const m = Math.round((hrs - h) * 60);
  if (h === 0) return `${m}m`;
  if (m === 0) return `${h}h`;
  return `${h}h ${m}m`;
}

function decimalHours(hrs: number): string {
  return (Math.round(hrs * 100) / 100).toFixed(2);
}

export default function LogSheetGrid({ day }: Props) {
  const remarks = day.entries
    .filter((e) => e.remark || e.location)
    .map((e) => ({
      time: fmtTime(e.start),
      location: e.location,
      remark: e.remark,
      status: e.duty_status,
    }));

  const onDutyTotal = day.driving_hrs + day.on_duty_hrs;

  return (
    <div className="log-sheet">
      <svg
        viewBox="0 0 820 520"
        className="log-svg"
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Title */}
        <text x={410} y={28} textAnchor="middle" className="log-title">
          DRIVER&apos;S DAILY LOG
        </text>
        <text x={410} y={48} textAnchor="middle" className="log-subtitle">
          (Property-Carrying Vehicle — 24 Hours)
        </text>

        {/* Header fields */}
        <text x={20} y={72} className="log-label">
          Date: <tspan className="log-value">{day.date}</tspan>
        </text>
        <text x={280} y={72} className="log-label">
          Total Miles: <tspan className="log-value">{day.total_miles.toFixed(0)}</tspan>
        </text>
        <text x={520} y={72} className="log-label">
          On-Duty Total:{" "}
          <tspan className="log-value log-highlight">{decimalHours(onDutyTotal)}</tspan>
        </text>

        {/* Hour labels */}
        {Array.from({ length: 25 }, (_, i) => (
          <text
            key={i}
            x={GRID_LEFT + (i / 24) * GRID_WIDTH}
            y={GRID_TOP - 8}
            textAnchor="middle"
            className="hour-label"
          >
            {i === 24 ? "M" : i % 12 || 12}
          </text>
        ))}
        <text x={GRID_LEFT - 4} y={GRID_TOP - 8} textAnchor="end" className="hour-label">
          M
        </text>
        <text x={GRID_LEFT + GRID_WIDTH / 2} y={GRID_TOP - 22} textAnchor="middle" className="noon-label">
          NOON
        </text>

        {/* Grid background */}
        <rect
          x={GRID_LEFT}
          y={GRID_TOP}
          width={GRID_WIDTH}
          height={GRID_HEIGHT}
          fill="#fafafa"
          stroke="#333"
          strokeWidth={1.5}
        />

        {/* Row labels and horizontal lines */}
        {ROW_LABELS.map((label, row) => (
          <g key={row}>
            <text
              x={GRID_LEFT - 8}
              y={GRID_TOP + row * ROW_HEIGHT + ROW_HEIGHT / 2 + 4}
              textAnchor="end"
              className="row-label"
            >
              {label}
            </text>
            {row > 0 && (
              <line
                x1={GRID_LEFT}
                y1={GRID_TOP + row * ROW_HEIGHT}
                x2={GRID_LEFT + GRID_WIDTH}
                y2={GRID_TOP + row * ROW_HEIGHT}
                stroke="#ccc"
                strokeWidth={0.5}
              />
            )}
          </g>
        ))}

        {/* Vertical hour lines */}
        {Array.from({ length: 25 }, (_, i) => (
          <line
            key={i}
            x1={GRID_LEFT + (i / 24) * GRID_WIDTH}
            y1={GRID_TOP}
            x2={GRID_LEFT + (i / 24) * GRID_WIDTH}
            y2={GRID_TOP + GRID_HEIGHT}
            stroke={i % 6 === 0 ? "#999" : "#ddd"}
            strokeWidth={i % 6 === 0 ? 0.8 : 0.4}
          />
        ))}

        {/* 15-minute tick marks */}
        {Array.from({ length: QUARTERS }, (_, i) => {
          if (i % 4 === 0) return null;
          const x = GRID_LEFT + (i / QUARTERS) * GRID_WIDTH;
          return (
            <line
              key={`q${i}`}
              x1={x}
              y1={GRID_TOP}
              x2={x}
              y2={GRID_TOP + GRID_HEIGHT}
              stroke="#eee"
              strokeWidth={0.3}
            />
          );
        })}

        {/* Duty status bars */}
        {day.entries.map((entry, i) => {
          const row = STATUS_TO_ROW[entry.duty_status] ?? 0;
          const x1 = timeToX(entry.start, day.date);
          const x2 = timeToX(entry.end, day.date);
          const y = GRID_TOP + row * ROW_HEIGHT + 4;
          const barH = ROW_HEIGHT - 8;
          const color = ROW_COLORS[row];

          return (
            <g key={i}>
              <rect
                x={Math.max(x1, GRID_LEFT)}
                y={y}
                width={Math.max(x2 - x1, 2)}
                height={barH}
                fill={color}
                opacity={0.85}
                rx={1}
              />
              {/* Status change dot */}
              <circle
                cx={x1}
                cy={GRID_TOP + row * ROW_HEIGHT + ROW_HEIGHT / 2}
                r={3}
                fill="#111"
              />
              {/* Horizontal connector line within row */}
              <line
                x1={x1}
                y1={GRID_TOP + row * ROW_HEIGHT + ROW_HEIGHT / 2}
                x2={Math.max(x2, x1 + 2)}
                y2={GRID_TOP + row * ROW_HEIGHT + ROW_HEIGHT / 2}
                stroke="#111"
                strokeWidth={2}
              />
            </g>
          );
        })}

        {/* Totals row */}
        <text x={20} y={GRID_TOP + GRID_HEIGHT + 24} className="totals-label">
          Totals (must equal 24:00):
        </text>
        {[
          { label: "Off Duty", hrs: day.off_duty_hrs },
          { label: "Sleeper", hrs: day.sleeper_hrs },
          { label: "Driving", hrs: day.driving_hrs },
          { label: "On Duty", hrs: day.on_duty_hrs },
        ].map((t, i) => (
          <text
            key={i}
            x={200 + i * 150}
            y={GRID_TOP + GRID_HEIGHT + 24}
            className="totals-value"
          >
            {t.label}: {fmtDuration(t.hrs)}
          </text>
        ))}

        {/* Remarks section */}
        <text x={20} y={280} className="section-title">
          REMARKS (Location &amp; Activity at Status Changes)
        </text>
        <rect x={20} y={288} width={780} height={140} fill="#fafafa" stroke="#333" strokeWidth={1} />
        {remarks.length === 0 ? (
          <text x={30} y={310} className="remark-text">
            No status changes recorded
          </text>
        ) : (
          remarks.slice(0, 8).map((r, i) => (
            <text key={i} x={30} y={308 + i * 16} className="remark-text">
              <tspan className="remark-time">{r.time}</tspan>
              {" — "}
              <tspan className="remark-loc">{r.location.split(",")[0]}</tspan>
              {r.remark ? `: ${r.remark}` : ""}
            </text>
          ))
        )}

        {/* Footer */}
        <text x={20} y={460} className="log-footer">
          49 CFR Part 395 — Hours of Service of Drivers
        </text>
        <text x={20} y={478} className="log-footer">
          Property-carrying CMV • 70-hour/8-day cycle • Generated by Spotter Trip Planner
        </text>

        {/* Signature line */}
        <line x1={520} y1={470} x2={780} y2={470} stroke="#333" strokeWidth={0.8} />
        <text x={650} y={490} textAnchor="middle" className="sig-label">
          Driver Signature
        </text>
      </svg>
    </div>
  );
}
