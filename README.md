# Sydney Smart Weather Planner — ICT905

A Flask web mashup combining:
1. OpenStreetMap Nominatim geocoding
2. Open-Meteo weather forecast API
3. Leaflet/OpenStreetMap map display

## Run locally

```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

macOS/Linux:
```bash
source venv/bin/activate
```

Install:
```bash
pip install -r requirements.txt
python app.py
```

Open:
http://127.0.0.1:5000

## Suggested Render deployment

- Service type: Web Service
- Language: Python
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Health check path: `/health`

## IMPORTANT before assessment submission

- Run and test the application yourself.
- Replace or refine the User-Agent if your lecturer requires contact details.
- Capture your own screenshots of local execution, GitHub repository, Render deployment logs/dashboard, live URL, successful valid search, invalid location and mobile view.
- Record actual test results; do not submit invented test evidence.
- Check current API terms/attribution before final submission.
