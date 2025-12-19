from pydantic import BaseModel, Field, EmailStr, HttpUrl, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from uuid import UUID

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False

class UserCreate(UserBase):
    password: str

class UserUpdate(UserBase):
    password: Optional[str] = None

class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# DENUE Schemas
class Dataset(BaseModel):
    id: str
    nombre: str
    descripcion: Optional[str] = None
    fecha_carga: date
    registros: int

class EstablecimientoBase(BaseModel):
    d_llave: str
    nom_est: Optional[str] = None
    raz_soc: Optional[str] = None
    cve_scian: Optional[str] = None
    desc_scian: Optional[str] = None
    estr_poc: Optional[str] = None
    tam_empresa: Optional[str] = None
    
    # Address
    tipovial: Optional[str] = None
    nomvial: Optional[str] = None
    numext: Optional[str] = None # Combined numextnum/alf
    numint: Optional[str] = None # Combined numintnum/alf
    colonia: Optional[str] = Field(None, alias="nomb_asent")
    cp: Optional[str] = None
    municipio: Optional[str] = Field(None, alias="nom_mun")
    entidad: Optional[str] = Field(None, alias="nom_ent")
    
    # Geo
    latitud: Optional[float] = Field(None, alias="coord_y")
    longitud: Optional[float] = Field(None, alias="coord_x")
    
    # Contact
    telefono: Optional[str] = Field(None, alias="tel_1")
    email: Optional[str] = Field(None, alias="dir_elec_1")
    website: Optional[str] = Field(None, alias="sitio_web")
    
    # Lead Gen Flags
    needs_website: Optional[bool] = None
    needs_email: Optional[bool] = None
    has_phone: Optional[bool] = None
    
    fecha_alta: Optional[str] = None # Assuming string date from CSV or date object

class Establecimiento(EstablecimientoBase):
    class Config:
        from_attributes = True

class Pagination(BaseModel):
    total: int
    limit: int
    offset: int
    pages: int

class EstablecimientoResponse(BaseModel):
    data: List[Establecimiento]
    pagination: Pagination
    filters_applied: Dict[str, Any]

class StatsResumen(BaseModel):
    total_establecimientos: int
    total_por_tamano: Dict[str, int]
    porcentaje_sin_web: Dict[str, float]
    top_sectores: Dict[str, int]

class StatsEntidad(BaseModel):
    entidad: str
    total: int
    sin_web_count: int
    sin_email_count: int

class StatsSinWeb(BaseModel):
    tamano: str
    total: int
    porcentaje: float
    top_entidades: List[Dict[str, Any]]

# CRM Schemas
class CRMLeadBase(BaseModel):
    establecimiento_id: str
    status: Optional[str] = "new"
    priority: Optional[str] = "medium"
    tags: Optional[List[str]] = []
    notes: Optional[str] = None
    assigned_to: Optional[UUID] = None
    next_followup_date: Optional[datetime] = None

class CRMLeadCreate(CRMLeadBase):
    pass

class CRMLeadUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    assigned_to: Optional[UUID] = None
    next_followup_date: Optional[datetime] = None

class CRMLeadResponse(CRMLeadBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    establecimiento: Optional[Establecimiento] = None

    model_config = ConfigDict(from_attributes=True)

# AI Schemas
class AIInteractionBase(BaseModel):
    interaction_type: str
    provider: str
    model: str
    prompt_text: str
    response_text: str
    prompt_tokens: Optional[int] = 0
    completion_tokens: Optional[int] = 0
    total_cost: Optional[float] = 0.0

class AIInteractionResponse(AIInteractionBase):
    id: UUID
    user_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Scraped Website Schemas
class ScrapedWebsiteBase(BaseModel):
    establecimiento_id: str
    url: str
    status: Optional[str] = "pending"
    title: Optional[str] = None
    description: Optional[str] = None
    content_markdown: Optional[str] = None
    meta_keywords: Optional[List[str]] = []
    ai_extracted_services: Optional[List[str]] = []
    ai_business_description: Optional[str] = None
    ai_target_market: Optional[str] = None
    ai_pain_points: Optional[List[str]] = []
    ai_tech_stack: Optional[List[str]] = []
    ai_competitors: Optional[List[str]] = []
    found_emails: Optional[List[str]] = []
    found_phones: Optional[List[str]] = []
    social_media_links: Optional[Dict[str, Any]] = {}
    has_ecommerce: Optional[bool] = None
    cms_detected: Optional[str] = None
    ssl_enabled: Optional[bool] = None
    mobile_friendly: Optional[bool] = None
    page_load_time_ms: Optional[int] = None
    error_message: Optional[str] = None

class ScrapedWebsiteResponse(ScrapedWebsiteBase):
    id: UUID
    scrape_date: datetime

    model_config = ConfigDict(from_attributes=True)
