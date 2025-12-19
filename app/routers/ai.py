from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import logging

from app.core.database import get_db
from app.models.models import Establecimiento, ScrapedWebsite, AIInteraction, User
from app.models.schemas import ScrapedWebsiteResponse, AIInteractionResponse
from app.core.scraper import scraper_service
from app.core.ai_service import ai_service
from app.routers.deps import get_current_active_user

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze/{establecimiento_id}", response_model=ScrapedWebsiteResponse)
async def analyze_business(
    establecimiento_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 1. Get establishment
    query = select(Establecimiento).where(Establecimiento.d_llave == establecimiento_id)
    result = await db.execute(query)
    est = result.scalar_one_or_none()
    
    if not est:
        raise HTTPException(status_code=404, detail="Establishment not found")
    
    if not est.sitio_web:
        raise HTTPException(status_code=400, detail="Establishment has no website to analyze")

    # 2. Scrape website
    scrape_result = await scraper_service.scrape_website(est.sitio_web)
    
    if scrape_result["status"] == "error":
        # Save error state
        db_scraped = ScrapedWebsite(
            establecimiento_id=establecimiento_id,
            url=scrape_result["url"],
            status="error",
            error_message=scrape_result.get("error_message")
        )
        db.add(db_scraped)
        await db.commit()
        await db.refresh(db_scraped)
        return db_scraped

    # 3. AI Analysis
    analysis = await ai_service.analyze_business(est.nom_est, scrape_result["content_markdown"])
    
    # 4. Save to DB
    db_scraped = ScrapedWebsite(
        establecimiento_id=establecimiento_id,
        url=scrape_result["url"],
        status="completed",
        title=scrape_result.get("title"),
        description=scrape_result.get("description"),
        content_markdown=scrape_result.get("content_markdown"),
        found_emails=scrape_result.get("found_emails"),
        social_media_links=scrape_result.get("social_media_links"),
        ai_extracted_services=analysis.get("services"),
        ai_business_description=analysis.get("business_description"),
        ai_target_market=analysis.get("target_market"),
        ai_pain_points=analysis.get("pain_points"),
        ai_tech_stack=analysis.get("tech_stack")
    )
    
    # Log AI interaction
    ai_log = AIInteraction(
        user_id=current_user.id,
        interaction_type="business_analysis",
        provider=ai_service.provider,
        model=ai_service.model,
        prompt_text=f"Analyze {est.nom_est}",
        response_text=str(analysis),
        prompt_tokens=0,
        completion_tokens=0
    )
    
    db.add(db_scraped)
    db.add(ai_log)
    await db.commit()
    await db.refresh(db_scraped)
    
    return db_scraped

@router.post("/generate-email/{establecimiento_id}")
async def generate_email(
    establecimiento_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 1. Check if we have analysis
    query = select(ScrapedWebsite).where(
        ScrapedWebsite.establecimiento_id == establecimiento_id,
        ScrapedWebsite.status == "completed"
    ).order_by(ScrapedWebsite.scrape_date.desc())
    result = await db.execute(query)
    scraped = result.scalar_one_or_none()
    
    if not scraped:
        # Try to analyze first
        scraped = await analyze_business(establecimiento_id, db, current_user)
        if scraped.status != "completed":
            raise HTTPException(status_code=400, detail="Could not analyze business for email generation")

    # 2. Get establishment name
    est_query = select(Establecimiento.nom_est).where(Establecimiento.d_llave == establecimiento_id)
    est_res = await db.execute(est_query)
    est_name = est_res.scalar()

    # 3. Generate email
    analysis = {
        "services": scraped.ai_extracted_services,
        "business_description": scraped.ai_business_description
    }
    email_content = await ai_service.generate_outreach_email(est_name, analysis)
    
    # Log AI interaction
    ai_log = AIInteraction(
        user_id=current_user.id,
        interaction_type="email_generation",
        provider=ai_service.provider,
        model=ai_service.model,
        prompt_text=f"Generate email for {est_name}",
        response_text=email_content,
        prompt_tokens=0,
        completion_tokens=0
    )
    db.add(ai_log)
    await db.commit()
    
    return {"email": email_content}
