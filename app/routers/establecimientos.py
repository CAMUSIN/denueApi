from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.models.schemas import EstablecimientoResponse, Establecimiento
from typing import Optional
import math
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/establecimientos")
async def search_establecimientos(
    db: AsyncSession = Depends(get_db),
    q: Optional[str] = None,
    tam_empresa: Optional[str] = None,
    cve_scian: Optional[str] = None,
    sector: Optional[str] = Query(None, description="2-digit sector code (e.g., 31, 32, 33 for Manufacturing)"),
    cve_ent: Optional[str] = None,
    cve_mun: Optional[str] = None,
    cp: Optional[str] = None,
    needs_website: Optional[bool] = None,
    needs_email: Optional[bool] = None,
    has_phone: Optional[bool] = None,
    in_industrial_park: Optional[bool] = None,
    min_date_alta: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    radio_km: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
    order_by: str = "relevance"
):
    # Base query
    query_parts = ["SELECT * FROM denue_establecimiento WHERE 1=1"]
    count_parts = ["SELECT COUNT(*) FROM denue_establecimiento WHERE 1=1"]
    params = {}

    # Filters
    if q:
        # Simple full text search simulation using ILIKE
        query_parts.append("AND (nom_est ILIKE :q OR raz_soc ILIKE :q OR desc_scian ILIKE :q)")
        count_parts.append("AND (nom_est ILIKE :q OR raz_soc ILIKE :q OR desc_scian ILIKE :q)")
        params["q"] = f"%{q}%"
    
    if tam_empresa:
        query_parts.append("AND tam_empresa = :tam_empresa")
        count_parts.append("AND tam_empresa = :tam_empresa")
        params["tam_empresa"] = tam_empresa
        
    if cve_scian:
        query_parts.append("AND cve_scian = :cve_scian")
        count_parts.append("AND cve_scian = :cve_scian")
        params["cve_scian"] = cve_scian
        
    if sector:
        # Sector is usually the first 2 digits of cve_scian
        query_parts.append("AND cve_scian LIKE :sector")
        count_parts.append("AND cve_scian LIKE :sector")
        params["sector"] = f"{sector}%"

    if cve_ent:
        query_parts.append("AND cve_ent = :cve_ent")
        count_parts.append("AND cve_ent = :cve_ent")
        params["cve_ent"] = cve_ent
        
    if cve_mun:
        query_parts.append("AND cve_mun = :cve_mun")
        count_parts.append("AND cve_mun = :cve_mun")
        params["cve_mun"] = cve_mun
        
    if cp:
        query_parts.append("AND cp = :cp")
        count_parts.append("AND cp = :cp")
        params["cp"] = cp

    if needs_website:
        query_parts.append("AND (sitio_web IS NULL OR sitio_web = '')")
        count_parts.append("AND (sitio_web IS NULL OR sitio_web = '')")
        
    if needs_email:
        query_parts.append("AND (dir_elec_1 IS NULL OR dir_elec_1 = '')")
        count_parts.append("AND (dir_elec_1 IS NULL OR dir_elec_1 = '')")
        
    if has_phone:
        query_parts.append("AND (tel_1 IS NOT NULL AND tel_1 != '')")
        count_parts.append("AND (tel_1 IS NOT NULL AND tel_1 != '')")

    if in_industrial_park:
        query_parts.append("AND (nom_CenCom ILIKE '%PARQUE%' OR nom_CenCom ILIKE '%INDUSTRIAL%')")
        count_parts.append("AND (nom_CenCom ILIKE '%PARQUE%' OR nom_CenCom ILIKE '%INDUSTRIAL%')")

    if min_date_alta:
        query_parts.append("AND fecha_alta >= :min_date_alta")
        count_parts.append("AND fecha_alta >= :min_date_alta")
        params["min_date_alta"] = min_date_alta

    # Geo Filter
    if lat is not None and lon is not None and radio_km:
        # Haversine formula approximation or PostGIS if available. 
        # Assuming standard Postgres, using simple bounding box or Euclidean for speed, 
        # but Haversine is better. Let's use a simplified distance check if extensions aren't guaranteed.
        # But user said "PostgreSQL (psycopg2/psycopg3)", didn't explicitly say PostGIS.
        # I'll use the Haversine formula in SQL.
        # 6371 km earth radius
        haversine = """
        AND (
            6371 * acos(
                cos(radians(:lat)) * cos(radians(coord_y)) * cos(radians(coord_x) - radians(:lon)) +
                sin(radians(:lat)) * sin(radians(coord_y))
            )
        ) <= :radio_km
        """
        query_parts.append(haversine)
        count_parts.append(haversine)
        params["lat"] = lat
        params["lon"] = lon
        params["radio_km"] = radio_km

    # Sorting
    if order_by == "nom_est":
        query_parts.append("ORDER BY nom_est")
    elif order_by == "fecha_alta":
        query_parts.append("ORDER BY fecha_alta DESC")
    elif order_by == "tam_empresa":
        query_parts.append("ORDER BY tam_empresa")
    else:
        # Default sort
        query_parts.append("ORDER BY d_llave")

    # Pagination
    query_parts.append("LIMIT :limit OFFSET :offset")
    params["limit"] = limit
    params["offset"] = offset

    # Execute Count
    try:
        count_query = text(" ".join(count_parts))
        # Use a separate params dict for count to avoid passing limit/offset
        count_params = {k: v for k, v in params.items() if k not in ["limit", "offset"]}
        logger.info(f"Executing count query: {count_query} with params {count_params}")
        count_result = await db.execute(count_query, count_params)
        total = count_result.scalar()
        logger.info(f"Total count: {total}")
    except Exception as e:
        logger.error(f"Error counting establishments: {str(e)}", exc_info=True)
        total = 0

    # Execute Search
    try:
        # Add pagination params
        params["limit"] = limit
        params["offset"] = offset
        final_query = text(" ".join(query_parts))
        logger.info(f"Executing search query: {final_query} with params {params}")
        result = await db.execute(final_query, params)
        rows = result.mappings().all()
        logger.info(f"Found {len(rows)} rows")
    except Exception as e:
        logger.error(f"Error searching establishments: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    # Map to Schema
    data = []
    for row in rows:
        item = dict(row)
        
        # Handle address fields if they are split (some versions of DENUE have numextnum/numextalf)
        # But our current schema has 'numext' directly.
        # We'll check if the split fields exist, otherwise use 'numext'
        if 'numextnum' in item or 'numextalf' in item:
            item['numext'] = f"{item.get('numextnum', '') or ''} {item.get('numextalf', '') or ''}".strip()
        if 'numintnum' in item or 'numintalf' in item:
            item['numint'] = f"{item.get('numintnum', '') or ''} {item.get('numintalf', '') or ''}".strip()
        
        # Lead gen flags logic
        if 'needs_website' not in item or item['needs_website'] is None:
             item['needs_website'] = not bool(item.get('sitio_web'))
        if 'needs_email' not in item or item['needs_email'] is None:
             item['needs_email'] = not bool(item.get('dir_elec_1'))
        if 'has_phone' not in item or item['has_phone'] is None:
             item['has_phone'] = bool(item.get('tel_1'))

        data.append(item)

    pages = math.ceil(total / limit) if limit > 0 else 0

    return {
        "data": data,
        "pagination": {
            "total": total,
            "limit": limit,
            "offset": offset,
            "pages": pages
        },
        "filters_applied": {
            "q": q,
            "tam_empresa": tam_empresa,
            "cve_scian": cve_scian,
            "sector": sector,
            "cve_ent": cve_ent,
            "cve_mun": cve_mun,
            "cp": cp,
            "needs_website": needs_website,
            "needs_email": needs_email,
            "has_phone": has_phone,
            "in_industrial_park": in_industrial_park
        }
    }

@router.get("/establecimientos/{id}")
async def get_establecimiento(id: int, db: AsyncSession = Depends(get_db)):
    query = text("SELECT * FROM denue_establecimiento WHERE d_llave = :id")
    result = await db.execute(query, {"id": id})
    row = result.mappings().first()
    
    if not row:
        raise HTTPException(status_code=404, detail="Establecimiento not found")
        
    item = dict(row)
    item['numext'] = f"{row.get('numextnum', '') or ''} {row.get('numextalf', '') or ''}".strip()
    item['numint'] = f"{row.get('numintnum', '') or ''} {row.get('numintalf', '') or ''}".strip()
    
    # Compute lead gen flags if not in DB
    if 'needs_website' not in item:
        item['needs_website'] = not bool(item.get('sitio_web'))
    if 'needs_email' not in item:
        item['needs_email'] = not bool(item.get('dir_elec_1'))
    if 'has_phone' not in item:
        item['has_phone'] = bool(item.get('tel_1'))
    
    return item
