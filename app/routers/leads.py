from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models.models import CRMLead, User, Establecimiento
from app.models.schemas import CRMLeadCreate, CRMLeadUpdate, CRMLeadResponse
from app.routers.deps import get_current_active_user

router = APIRouter()

@router.post("/", response_model=CRMLeadResponse)
async def create_lead(
    lead_in: CRMLeadCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if lead already exists for this user and establishment
    query = select(CRMLead).where(
        CRMLead.user_id == current_user.id,
        CRMLead.establecimiento_id == lead_in.establecimiento_id
    )
    result = await db.execute(query)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead already exists for this establishment"
        )
    
    # Verify establishment exists
    est_query = select(Establecimiento).where(Establecimiento.d_llave == lead_in.establecimiento_id)
    est_result = await db.execute(est_query)
    est = est_result.scalar_one_or_none()
    if not est:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Establishment not found"
        )

    db_lead = CRMLead(
        **lead_in.model_dump(),
        user_id=current_user.id
    )
    db.add(db_lead)
    await db.commit()
    await db.refresh(db_lead)
    
    # Attach establishment for response
    db_lead.establecimiento = est
    return db_lead

@router.get("/", response_model=List[CRMLeadResponse])
async def list_leads(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = select(CRMLead).where(CRMLead.user_id == current_user.id)
    if status:
        query = query.where(CRMLead.status == status)
    
    query = query.offset(skip).limit(limit).order_by(CRMLead.created_at.desc())
    result = await db.execute(query)
    leads = result.scalars().all()
    
    # Fetch establishments for these leads
    for lead in leads:
        est_query = select(Establecimiento).where(Establecimiento.d_llave == lead.establecimiento_id)
        est_result = await db.execute(est_query)
        lead.establecimiento = est_result.scalar_one_or_none()
        
    return leads

@router.get("/{lead_id}", response_model=CRMLeadResponse)
async def get_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = select(CRMLead).where(CRMLead.id == lead_id, CRMLead.user_id == current_user.id)
    result = await db.execute(query)
    lead = result.scalar_one_or_none()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    est_query = select(Establecimiento).where(Establecimiento.d_llave == lead.establecimiento_id)
    est_result = await db.execute(est_query)
    lead.establecimiento = est_result.scalar_one_or_none()
    
    return lead

@router.patch("/{lead_id}", response_model=CRMLeadResponse)
async def update_lead(
    lead_id: UUID,
    lead_in: CRMLeadUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = select(CRMLead).where(CRMLead.id == lead_id, CRMLead.user_id == current_user.id)
    result = await db.execute(query)
    db_lead = result.scalar_one_or_none()
    
    if not db_lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    update_data = lead_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_lead, field, value)
    
    await db.commit()
    await db.refresh(db_lead)
    
    est_query = select(Establecimiento).where(Establecimiento.d_llave == db_lead.establecimiento_id)
    est_result = await db.execute(est_query)
    db_lead.establecimiento = est_result.scalar_one_or_none()
    
    return db_lead

@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = delete(CRMLead).where(CRMLead.id == lead_id, CRMLead.user_id == current_user.id)
    result = await db.execute(query)
    await db.commit()
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return {"message": "Lead deleted successfully"}
