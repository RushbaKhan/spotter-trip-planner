# Spotter Trip Planner

A full-stack **Hours of Service (HOS) trip planner** for property-carrying CMV drivers, built for the Spotter AI Full Stack Developer assessment.

Given four inputs — current location, pickup, dropoff, and current cycle hours used — the app computes a truck route, mandatory HOS stops, and **FMCSA-compliant daily log sheets** that match the paper log format shown in the [Schneider log book walkthrough](https://www.youtube.com/watch?v=whxe41XYXS8).

## Features

- **Trip planning** with current → pickup → dropoff routing (deadhead leg when needed)
- **HOS compliance engine** enforcing all four FMCSA clocks simultaneously:
  - 11-hour driving limit (§395.3(a)(3))
  - 14-hour driving window (§395.3(a)(2))
  - 30-minute break after 8 cumulative driving hours (§395.3(a)(3)(ii))
  - 70-hour / 8-day cycle (§395.3(b))
  - 10-hour off-duty reset and 34-hour cycle restart
- **Fuel stops** every 1,000 miles (1 hour on-duty)
- **Pickup/dropoff** — 1 hour on-duty each
- **Interactive Leaflet map** with route polyline and stop markers
- **FMCSA paper log sheets** — 24-hour grid, 15-minute increments, 4 duty rows, remarks, totals
- **Multi-day trips** with tabbed log views and print support
- **Location autocomplete** via Nominatim geocoding
- **Browser geolocation** for current location

## Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5, Django REST Framework |
| Frontend | React 18, TypeScript, Vite |
| Maps | Leaflet, OpenStreetMap tiles, Nominatim, OSRM |
| Tests | pytest, pytest-django |

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py runserver
# → http://127.0.0.1:8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

Open the app and click **Plan Trip** with the pre-filled Dallas → Houston → Chicago example.

## API

### `POST /api/trips/`

```json
{
  "current_location": "Dallas, TX",
  "pickup_location": "Houston, TX",
  "dropoff_location": "Chicago, IL",
  "current_cycle_used_hrs": 20.0
}
```

Returns route geometry, stops, HOS warnings, and daily log data.

### `GET /api/geocode/?text=...`

Location autocomplete for form inputs.

### `GET /api/health/`

Health check endpoint.

## Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

## Deployment

### Backend (Railway / Render)

1. Deploy the `backend/` folder
2. Set environment variables from `.env.example`
3. Start command: `gunicorn spotter.wsgi --bind 0.0.0.0:$PORT`

### Frontend (Vercel)

1. Deploy the `frontend/` folder
2. Set `VITE_API_BASE_URL` to your backend URL
3. Update `vercel.json` rewrite destination to match backend URL

## Project Structure

```
backend/
├── hos/           Pure Python HOS simulator (clocks, scheduler, log builder)
├── maps/          Nominatim geocoding + OSRM routing
├── api/           Django REST endpoints
├── spotter/       Django project settings
└── tests/         Unit and integration tests

frontend/
└── src/
    ├── components/   TripForm, TripMap, LogSheetGrid, etc.
    ├── api.ts        API client
    └── types.ts      TypeScript interfaces
```

## Assessment Assumptions

- Property-carrying driver, 70-hour/8-day cycle
- No adverse driving conditions
- Fuel stop every 1,000 miles
- 1 hour on-duty for pickup and dropoff
- Free map APIs only (Nominatim + OSRM)

## Disclaimer

This is an assessment project demonstrating HOS trip planning logic. It is **not** a certified ELD or legal compliance product.

## Sample Trip

| Field | Value |
|-------|-------|
| Current | Dallas, TX |
| Pickup | Houston, TX |
| Dropoff | Chicago, IL |
| Cycle Used | 20 hours |

Expected: multi-day legal trip with daily log sheets, rest breaks, and fuel stops as needed.
