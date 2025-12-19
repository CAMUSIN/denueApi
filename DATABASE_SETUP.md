# Configuración de Base de Datos - DENUE CRM

## Estado Actual

✅ **PostgreSQL 17** corriendo en Docker
✅ **Tabla `denue_establecimiento`** creada con estructura completa
✅ **Tablas CRM** creadas (users, crm_leads, scraped_websites, etc.)
✅ **Índices** optimizados para búsquedas por SCIAN, municipio, entidad, CP, coordenadas

## Conexión para Proyecto de Carga

```
Host:     localhost
Port:     5433
User:     postgres
Password: postgres
Database: denue2025
```

### String de Conexión

**PostgreSQL (psycopg2):**
```python
postgresql://postgres:postgres@localhost:5433/denue2025
```

**SQLAlchemy:**
```python
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://postgres:postgres@localhost:5433/denue2025"
)
```

**Pandas:**
```python
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql://postgres:postgres@localhost:5433/denue2025")
df.to_sql('denue_establecimiento', engine, if_exists='append', index=False)
```

## Estructura de la Tabla `denue_establecimiento`

### Columnas Principales:
- **d_llave** (VARCHAR 50, PK): Clave única del establecimiento
- **nom_est** (VARCHAR 255): Nombre del establecimiento
- **raz_soc** (VARCHAR 255): Razón social
- **cve_scian** (VARCHAR 10): Código SCIAN
- **desc_scian** (VARCHAR 255): Descripción actividad económica
- **tam_empresa** (VARCHAR 50): Tamaño de empresa

### Dirección:
- **tipovial, nomvial, numext, numint**
- **nomb_asent** (colonia)
- **cp** (código postal)
- **nom_loc, nom_mun, nom_ent** (localidad, municipio, entidad)

### Coordenadas:
- **coord_x** (DECIMAL): Longitud
- **coord_y** (DECIMAL): Latitud

### Contacto:
- **tel_1** a **tel_5**: Teléfonos
- **dir_elec_1** a **dir_elec_3**: Emails
- **sitio_web**: Sitio web

### Índices Creados:
- Por SCIAN (cve_scian)
- Por municipio (nom_mun)
- Por entidad (nom_ent)
- Por código postal (cp)
- Por tamaño empresa (tam_empresa)
- Por coordenadas (coord_x, coord_y)
- Por email (donde no es NULL)
- Por website (donde no es NULL)

## Verificación

Para verificar que la tabla está lista:

```bash
docker exec postgres_denue_crm psql -U postgres -d denue2025 -c "SELECT COUNT(*) FROM denue_establecimiento"
```

## Comandos Docker Útiles

**Ver contenedores:**
```bash
docker ps
```

**Ver logs de PostgreSQL:**
```bash
docker logs postgres_denue_crm
```

**Reiniciar PostgreSQL:**
```bash
docker-compose restart postgres
```

**Conectarse a psql:**
```bash
docker exec -it postgres_denue_crm psql -U postgres -d denue2025
```

## Siguiente Paso

Ejecuta tu proyecto de carga apuntando a estas credenciales. La base de datos está lista para recibir datos.
