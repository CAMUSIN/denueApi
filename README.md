# DENUE API

REST API built with FastAPI and PostgreSQL to query DENUE (Directorio Estadístico Nacional de Unidades Económicas) data.

## Features

- **Search & Filter**: Search establishments by name, sector, location, size, and more
- **Lead Generation**: Find potential clients with filters like:
  - Companies without website or email
  - By sector (e.g., Manufacturing)
  - By location (state, municipality, postal code)
  - Recently added businesses
  - Companies in industrial parks
- **Statistics**: Get insights about businesses by size, location, and digital presence
- **Geographic Search**: Find businesses within a radius of coordinates

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure database connection in `.env`:
```
POSTGRES_SERVER=localhost
POSTGRES_PORT=5433
POSTGRES_USER=postgres
POSTGRES_PASSWORD=denue2025
POSTGRES_DB=denue2025
```

3. Run the API:
```bash
python app/main.py
```

Or with uvicorn:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

### General
- `GET /health` - Health check
- `GET /datasets` - List loaded datasets
- `GET /datasets/{dataset_id}` - Get dataset details

### Establishments
- `GET /establecimientos` - Search establishments with filters
- `GET /establecimientos/{id}` - Get establishment by ID

### Statistics
- `GET /stats/resumen` - General statistics
- `GET /stats/por-entidad` - Statistics by state
- `GET /stats/sin-web` - Statistics about businesses without website

## Example Queries

### Find manufacturing companies in Durango without website:
```
GET /establecimientos?sector=31&cve_ent=10&needs_website=true&tam_empresa=mediana
```

### Find medium-sized companies added recently:
```
GET /establecimientos?tam_empresa=mediana&min_date_alta=2024-01-01
```

### Find companies in industrial parks:
```
GET /establecimientos?in_industrial_park=true&has_phone=true
```

## Query Parameters

- `q`: Free text search (name, business name, activity)
- `tam_empresa`: Company size (micro, pequena, mediana, grande)
- `sector`: 2-digit SCIAN sector code (e.g., "31" for Manufacturing)
- `cve_scian`: Exact SCIAN code
- `cve_ent`: State code
- `cve_mun`: Municipality code
- `cp`: Postal code
- `needs_website`: Filter companies without website
- `needs_email`: Filter companies without email
- `has_phone`: Filter companies with phone
- `in_industrial_park`: Filter companies in industrial parks
- `min_date_alta`: Filter by minimum registration date
- `lat`, `lon`, `radio_km`: Geographic radius search
- `limit`: Results per page (default: 50)
- `offset`: Pagination offset (default: 0)
- `order_by`: Sort by (nom_est, fecha_alta, tam_empresa)

## License

MIT
