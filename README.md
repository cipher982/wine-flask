# Wine
Hosting repo for https://github.com/cipher982/this-wine-does-not-exist

The linked repository above contains all the code and notebooks for building the dataset of wines, training the various models, and producing the results. This repository is built around providing a web server built around Python that allows the work to be presented on a wider scale.

### Link
www.thiswinedoesnotexist.com

### Architecture

**Application:** FastAPI web server serving AI-generated wine content (performance-oriented framework, not Flask)

**Data Storage:** A local data folder (`DATA_DIR`, default `data`) mounted read-only into the container:
- `wine_data.db`: SQLite database of wine descriptions (5.3 MB, 9,483 records)
- `bottles/`: AI-generated bottle label images

The app opens the SQLite database read-only in place and serves bottle images from `/bottles/<name>`.

**Deployment:**
- Single container with the data folder mounted read-only
- No separate database service or object store

**Development:**
Place `wine_data.db` and the bottle images under `data/`, create a `.env` from `.env.example`, then run:

```bash
docker compose -f docker-compose.local.yml up
```

To build the SQLite database from a `wine_data.csv` export:

```bash
uv run python scripts/csv_to_sqlite.py
```

### Sample Page

<img src="https://raw.githubusercontent.com/cipher982/this-wine-does-not-exist/master/images/page_sample.png" alt="sample-wine-page" width="700"/>

### Historical Notes

The `notebooks/` directory contains legacy migration scripts from the original Firestore -> PostgreSQL -> SQLite migration path. These are preserved for reference but are no longer used in production.
