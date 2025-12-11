from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from typing import List, Dict, Any

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "DENUE API"}

@router.get("/datasets")
async def list_datasets(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT * FROM denue_dataset"))
        datasets = result.mappings().all()
        return {"data": datasets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/datasets/{dataset_id}")
async def get_dataset(dataset_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            text("SELECT * FROM denue_dataset WHERE id = :id"), 
            {"id": dataset_id}
        )
        dataset = result.mappings().first()
        if not dataset:
            raise HTTPException(status_code=404, detail="Dataset not found")
        return dataset
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
