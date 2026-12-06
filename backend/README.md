# OneEV India Backend

FastAPI backend for the OneEV India EV charging station discovery platform.

## Architecture

- **Framework**: FastAPI (Python 3.12+)
- **Database**: PostgreSQL + PostGIS (geospatial queries)
- **ORM**: SQLAlchemy 2.0 with GeoAlchemy2
- **Validation**: Pydantic v2
- **Async**: Native async/await support

## Project Structure

```
backend/
├── app/
│   ├── core/           # Configuration, database setup
│   ├── models/         # SQLAlchemy models (DB tables)
│   ├── schemas/        # Pydantic schemas (API contracts)
│   ├── api/v1/         # API route handlers
│   └── utils/          # Utility functions (connector normalization)
├── scripts/            # Data ingestion scripts
├── requirements.txt    # Python dependencies
├── docker-compose.yml  # Local development stack
├── Dockerfile          # Container image
└── .env.example        # Environment variables template
```

## Quick Start (Docker)

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Start services
docker-compose up -d

# 3. API available at http://localhost:8000
#    Swagger docs at http://localhost:8000/docs
```

## Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL with PostGIS (via Docker)
docker run -d \
  --name oneevindia-postgres \
  -e POSTGRES_DB=oneevindia \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgis/postgis:16-3.4

# 4. Set DATABASE_URL in .env
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/oneevindia

# 5. Run the API server
uvicorn app.main:app --reload --port 8000
```

## Data Ingestion

### BEE Official Dataset
```bash
# Download the BEE Excel file from:
# https://beeindia.gov.in/show_content.php?lang=1&level=2&lid=67&ls_id=345

# Ingest the data
python scripts/ingest_bee_data.py path/to/BEE_EV_Charging_Stations.xlsx
```

### Community Dataset (GitHub)
```bash
# Ingest from GitHub directly
python scripts/ingest_community_data.py --url https://raw.githubusercontent.com/reclaimchennai/india-ev-charging-dataset/main/data/india_ev_charging_stations.csv

# Or from local file
python scripts/ingest_community_data.py --file path/to/local.csv
```

### Data Quality Report
```bash
# Run quality report on existing data
python scripts/ingest_bee_data.py --report-only
python scripts/ingest_community_data.py --dedupe-report
```

## API Endpoints

### Stations
- `GET /api/v1/stations` - List stations with filters
  - `lat`, `lon`, `radius_km` - Geographic search
  - `city`, `state` - Location filters
  - `operator_id` - Filter by operator
  - `connector_type` - Filter by connector (CCS2, Type 2, etc.)
  - `power_type` - AC or DC
  - `min_power_kw` - Minimum charging power
  - `vehicle_id` - Filter by vehicle compatibility
  - `limit`, `offset` - Pagination

- `GET /api/v1/stations/{station_id}` - Station details
- `GET /api/v1/operators` - List all operators
- `GET /api/v1/connectors` - List all connector types

### Vehicles
- `GET /api/v1/vehicles` - List vehicles (with manufacturer/model filters)
- `POST /api/v1/vehicles` - Create vehicle record
- `GET /api/v1/vehicles/{vehicle_id}` - Vehicle details
- `GET /api/v1/vehicles/{vehicle_id}/compatible-stations` - Find compatible stations

## Database Schema

Key tables:
- `operators` - Charging point operators
- `data_sources` - Data provenance tracking
- `stations` - Physical charging locations (with PostGIS geometry)
- `evses` - Electric Vehicle Supply Equipment units
- `connectors` - Individual connectors with normalized types
- `tariffs` - Pricing information
- `vehicles` - Vehicle master catalogue
- `station_reports` - Community reports

## Connector Normalization

The system normalizes various source connector labels to standard codes:
- **DC**: CCS2, CHAdeMO, Bharat DC-001, GB/T
- **AC**: Type 2, Type 1, Bharat AC-001, GB/T AC
- **Light EV**: Light EV AC, Light EV DC

See `app/utils/connector_normalizer.py` for full mapping.

## Data Quality Status

Stations have a `data_quality_status` field:
- `LIVE_VERIFIED` - Recent live status from operator API
- `LISTED_AVAILABILITY_UNKNOWN` - Directory listing only
- `REPORTED_UNAVAILABLE` - Operator/community reports unavailable
- `COMMUNITY_REPORTED_ISSUE` - User-reported issues
- `STALE_DATA` - Data older than configured threshold

## Deployment

### Render (Free Tier)
1. Connect GitHub repository
2. Create Web Service from `backend/` directory
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add PostgreSQL database (managed, NOT Render's free tier which expires in 30 days)
6. Set `DATABASE_URL` environment variable

### Database Providers (Free Tier with PostGIS)
- **Neon** (Recommended): Serverless Postgres with PostGIS
- **Aiven**: Managed PostgreSQL with PostGIS
- **Supabase**: PostgreSQL with PostGIS extension

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `BACKEND_CORS_ORIGINS` | CORS allowed origins | `["http://localhost:3000"]` |
| `LIVE_VERIFIED_THRESHOLD_HOURS` | Max age for "live" status | 1 |
| `STALE_DATA_THRESHOLD_HOURS` | Max age before "stale" | 72 |

## Testing

```bash
# Run API health check
curl http://localhost:8000/health

# Test stations endpoint
curl "http://localhost:8000/api/v1/stations?city=Mumbai&limit=5"

# Test with vehicle compatibility
curl "http://localhost:8000/api/v1/vehicles/1/compatible-stations?lat=19.0760&lon=72.8777&radius_km=10"
```

## Next Steps

1. **Add vehicle master data** - Populate `vehicles` table with Indian EV specs
2. **Implement CPO API integrations** - Add live status polling adapters
3. **Add authentication** - For user reports and favorites
4. **Set up Alembic migrations** - For schema versioning
5. **Add monitoring** - Health checks, metrics, logging
