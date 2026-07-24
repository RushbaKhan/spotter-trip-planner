import axios from "axios";
import type { GeocodeResult, TripFormData, TripPlan } from "./types";

// Use same-origin /api — Vercel rewrites proxy to PythonAnywhere (no CORS issues)
const client = axios.create({
  baseURL: "",
  headers: { "Content-Type": "application/json" },
  timeout: 60000,
});

export async function createTrip(data: TripFormData): Promise<TripPlan> {
  const resp = await client.post<TripPlan>("/api/trips/", data);
  return resp.data;
}

export async function searchLocations(text: string): Promise<GeocodeResult[]> {
  const resp = await client.get<GeocodeResult[]>("/api/geocode/", {
    params: { text },
  });
  return resp.data;
}

export async function reverseGeocode(
  lat: number,
  lng: number
): Promise<string> {
  const resp = await client.get<{ address: string }>("/api/reverse-geocode/", {
    params: { lat, lng },
  });
  return resp.data.address;
}
