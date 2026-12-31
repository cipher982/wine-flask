# Wine - thiswinedoesnotexist.com

## Architecture

**Application:** FastAPI serving https://thiswinedoesnotexist.com

**Data Storage:**
- `DATA_DIR` (default `data`) holds `wine_data.db` and `bottles/<name>.png`
- The container mounts the data folder read-only
- The app opens SQLite read-only in place and serves bottle images at `/bottles/<name>`

**Deployment:**
- Single container, internal port 8000
- Mount the data folder read-only at `/app/data` or set `DATA_DIR` to its mount path
- No separate database container or object store

**Scripts:**
- `scripts/csv_to_sqlite.py` - Convert `wine_data.csv` into `data/wine_data.db`
