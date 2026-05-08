# AlphaForge Backend

This directory contains the FastAPI backend for the AlphaForge stock screener.

## Startup

1. Install dependencies:
   ```bash
   cd stock_picker_backend
   python -m pip install -r requirements.txt
   ```

2. Set an admin token in `.env` (optional):
   ```text
   ADMIN_TOKEN=super-secret-token
   ```

3. Run the API server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Useful endpoints

- `GET /stocks/top?limit=100`
- `GET /stocks/{ticker}`
- `GET /stocks/search?q=NVDA`
- `POST /stocks/screener`
- `POST /stocks/refresh` (requires `X-Admin-Token` header)
- `GET /stocks/watchlist`
- `POST /stocks/watchlist`

## Notes

- The backend loads `us_stock_picker_results.csv` from the workspace root into SQLite.
- The refresh endpoint runs the existing engine script at the workspace root and then updates the database.
