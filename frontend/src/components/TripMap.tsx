import { useEffect } from "react";
import { MapContainer, TileLayer, Polyline, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import type { TripPlan } from "../types";
import "leaflet/dist/leaflet.css";

// Fix default marker icons in Vite bundler
delete (L.Icon.Default.prototype as unknown as { _getIconUrl?: unknown })._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

const STOP_COLORS: Record<string, string> = {
  PICKUP: "#3b82f6",
  DROPOFF: "#22c55e",
  FUEL: "#f59e0b",
  REST: "#6b7280",
  BREAK: "#8b5cf6",
  CYCLE_RESTART: "#ec4899",
};

function makeIcon(color: string) {
  return L.divIcon({
    className: "custom-marker",
    html: `<div style="background:${color};width:14px;height:14px;border-radius:50%;border:2px solid white;box-shadow:0 1px 4px rgba(0,0,0,0.4)"></div>`,
    iconSize: [14, 14],
    iconAnchor: [7, 7],
  });
}

interface Props {
  plan: TripPlan;
}

export default function TripMap({ plan }: Props) {
  const coords = plan.route_geometry.map(([lng, lat]) => [lat, lng] as [number, number]);

  const center: [number, number] =
    coords.length > 0
      ? coords[Math.floor(coords.length / 2)]
      : [39.8283, -98.5795];

  useEffect(() => {
    // noop — ensures leaflet CSS loads
  }, []);

  if (coords.length === 0) {
    return <p className="map-empty">No route geometry available.</p>;
  }

  return (
    <MapContainer center={center} zoom={5} scrollWheelZoom className="trip-map">
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <Polyline positions={coords} color="#3b82f6" weight={4} opacity={0.85} />
      {plan.stops.map((stop, i) => (
        <Marker
          key={i}
          position={[stop.lat, stop.lng]}
          icon={makeIcon(STOP_COLORS[stop.type] || "#6b7280")}
        >
          <Popup>
            <strong>{stop.type.replace(/_/g, " ")}</strong>
            <br />
            {stop.location}
            <br />
            <small>{new Date(stop.time).toLocaleString()}</small>
            {stop.remark && (
              <>
                <br />
                <em>{stop.remark}</em>
              </>
            )}
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}
