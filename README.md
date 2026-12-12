# Beeline

Beeline is an interactive bus map for Metro Vancouver, named after Vancouver’s B-Line service. Pick a route to see its buses, then click a marker to see the vehicle ID and when its position was last reported.

The map uses React, TypeScript, and Leaflet. It checks the FastAPI backend about every 30 seconds. The backend caches TransLink positions for two minutes. If a refresh fails, the map labels the last known positions as stale.

## Run locally

Open two Git Bash terminals at the repository root. These commands use Python 3.13 and Node.js 24 on Windows. You can try the map with demo buses before adding an API key.

**Backend**

```bash
cd backend
py -3.13 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m uvicorn main:app --reload
```

**Frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite. On later runs, start each server with the last command in its block.

## Use live data

Copy `backend/.env.example` to `backend/.env`, set `TRANSLINK_API_KEY` in that file, and restart the backend. You can get a key through the [TransLink developer portal](https://www.translink.ca/about-us/doing-business-with-translink/app-developer-resources).

Public route numbers and names come from `backend/routes.txt`. To refresh them, replace it with `routes.txt` from the latest schedule archive and restart the backend. [TransLink schedule download](https://www.translink.ca/about-us/doing-business-with-translink/app-developer-resources/gtfs/gtfs-data)
