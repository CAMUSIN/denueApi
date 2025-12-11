from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.models.schemas import StatsResumen, StatsEntidad, StatsSinWeb
from typing import List

router = APIRouter()

@router.get("/stats/resumen", response_model=StatsResumen)
async def get_stats_resumen(db: AsyncSession = Depends(get_db)):
    """Get general statistics about establishments"""
    try:
        # Total establishments
        total_result = await db.execute(text("SELECT COUNT(*) FROM denue_establecimiento"))
        total = total_result.scalar()
        
        # Total by size
        size_result = await db.execute(text("""
            SELECT tam_empresa, COUNT(*) as count 
            FROM denue_establecimiento 
            WHERE tam_empresa IS NOT NULL
            GROUP BY tam_empresa
        """))
        total_por_tamano = {row[0]: row[1] for row in size_result.all()}
        
        # Percentage without website by size
        sin_web_result = await db.execute(text("""
            SELECT 
                tam_empresa,
                COUNT(*) as total,
                SUM(CASE WHEN sitio_web IS NULL OR sitio_web = '' THEN 1 ELSE 0 END) as sin_web
            FROM denue_establecimiento
            WHERE tam_empresa IS NOT NULL
            GROUP BY tam_empresa
        """))
        porcentaje_sin_web = {}
        for row in sin_web_result.all():
            if row[1] > 0:
                porcentaje_sin_web[row[0]] = round((row[2] / row[1]) * 100, 2)
        
        # Top sectors (using first 2 digits of SCIAN)
        sector_result = await db.execute(text("""
            SELECT 
                SUBSTRING(cve_scian, 1, 2) as sector,
                COUNT(*) as count
            FROM denue_establecimiento
            WHERE cve_scian IS NOT NULL
            GROUP BY sector
            ORDER BY count DESC
            LIMIT 10
        """))
        top_sectores = {row[0]: row[1] for row in sector_result.all()}
        
        return {
            "total_establecimientos": total,
            "total_por_tamano": total_por_tamano,
            "porcentaje_sin_web": porcentaje_sin_web,
            "top_sectores": top_sectores
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/stats/por-entidad", response_model=List[StatsEntidad])
async def get_stats_por_entidad(db: AsyncSession = Depends(get_db)):
    """Get statistics by state/entity"""
    try:
        result = await db.execute(text("""
            SELECT 
                nom_ent as entidad,
                COUNT(*) as total,
                SUM(CASE WHEN sitio_web IS NULL OR sitio_web = '' THEN 1 ELSE 0 END) as sin_web_count,
                SUM(CASE WHEN dir_elec_1 IS NULL OR dir_elec_1 = '' THEN 1 ELSE 0 END) as sin_email_count
            FROM denue_establecimiento
            WHERE nom_ent IS NOT NULL
            GROUP BY nom_ent
            ORDER BY total DESC
        """))
        
        stats = []
        for row in result.all():
            stats.append({
                "entidad": row[0],
                "total": row[1],
                "sin_web_count": row[2],
                "sin_email_count": row[3]
            })
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/stats/sin-web", response_model=List[StatsSinWeb])
async def get_stats_sin_web(db: AsyncSession = Depends(get_db)):
    """Get statistics about businesses without website by size"""
    try:
        # Get stats by company size
        size_result = await db.execute(text("""
            SELECT 
                tam_empresa,
                COUNT(*) as total,
                SUM(CASE WHEN sitio_web IS NULL OR sitio_web = '' THEN 1 ELSE 0 END) as sin_web
            FROM denue_establecimiento
            WHERE tam_empresa IS NOT NULL
            GROUP BY tam_empresa
        """))
        
        stats = []
        for row in size_result.all():
            tam_empresa = row[0]
            total = row[1]
            sin_web = row[2]
            porcentaje = round((sin_web / total) * 100, 2) if total > 0 else 0
            
            # Get top entities for this size without website
            top_entidades_result = await db.execute(text("""
                SELECT 
                    nom_ent,
                    COUNT(*) as count
                FROM denue_establecimiento
                WHERE tam_empresa = :tam_empresa
                AND (sitio_web IS NULL OR sitio_web = '')
                AND nom_ent IS NOT NULL
                GROUP BY nom_ent
                ORDER BY count DESC
                LIMIT 10
            """), {"tam_empresa": tam_empresa})
            
            top_entidades = [
                {"entidad": ent_row[0], "count": ent_row[1]} 
                for ent_row in top_entidades_result.all()
            ]
            
            stats.append({
                "tamano": tam_empresa,
                "total": sin_web,
                "porcentaje": porcentaje,
                "top_entidades": top_entidades
            })
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
